#!/usr/bin/env python3
"""cinematic-cuts engine: masking transitions, subject cutouts and filmic finishing for vertical vlogs.

Run with the video-edit venv (numpy + Pillow):  PY = ~/.claude/skills/video-edit/.venv/bin/python

  PY cc.py prep  <src> <out.mp4> [--start S] [--dur D] [--focus 0.5]   trim + reframe to 1080x1920@30
  PY cc.py matte <shot.mp4>                                             AI subject matte -> <shot>.matte.webm
  PY cc.py render <plan.json> [--preview]                               build the edit from a plan
  PY cc.py sheet <video> [--fps 4] [--cols 6]                           contact sheet jpg for checking
  PY cc.py wrap <edit.mp4> <laptop_bg.mp4|jpg> <out.mp4> --quad x1,y1,x2,y2,x3,y3,x4,y4
                                                                         put the edit on a screen (TL,TR,BR,BL)
Plan format and every effect: see ../references/plan-format.md and ../references/effects.md.
"""
import argparse
import json
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
VE = os.path.expanduser('~/.claude/skills/video-edit')
FFMPEG, FFPROBE = 'ffmpeg', 'ffprobe'
W, H, FPS = 1080, 1920, 30

FONTS = {
    'wide': '/System/Library/Fonts/Supplemental/Arial Black.ttf',
    'impact': '/System/Library/Fonts/Supplemental/Impact.ttf',
    'din': '/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf',
    'futura': '/System/Library/Fonts/Supplemental/Futura.ttc',
    'serif': '/System/Library/Fonts/Supplemental/Georgia.ttf',
    'didot': '/System/Library/Fonts/Supplemental/Didot.ttc',
    'helvetica': '/System/Library/Fonts/Helvetica.ttc',
    'mono': '/System/Library/Fonts/Menlo.ttc',
}


# ----------------------------------------------------------------------------------------------- helpers
def ease(p, kind='out'):
    p = min(max(p, 0.0), 1.0)
    if kind == 'linear':
        return p
    if kind == 'in':
        return p * p * p
    if kind == 'inout':
        return 4 * p ** 3 if p < .5 else 1 - (-2 * p + 2) ** 3 / 2
    if kind == 'back':  # overshoot pop
        c1, c3 = 1.70158, 2.70158
        return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2
    return 1 - (1 - p) ** 3


def hexrgb(c):
    c = c.lstrip('#')
    return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


def font(name, size):
    path = FONTS.get(name, name)
    return ImageFont.truetype(path, int(size))


def probe_dur(f):
    out = subprocess.run([FFPROBE, '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f],
                         capture_output=True, text=True).stdout.strip()
    return float(out or 0)


def fill_filter(w, h, focus=0.5):
    """scale to cover w x h, crop with horizontal focus (0 left .. 1 right)."""
    return (f"scale={w}:{h}:force_original_aspect_ratio=increase,"
            f"crop={w}:{h}:(iw-{w})*{focus}:(ih-{h})/2")


class Reader:
    """Sequential frame reader (float32 RGB 0..1, or gray for mattes)."""

    def __init__(self, path, start, dur, w, h, gray=False, focus=0.5, alpha_webm=False):
        self.w, self.h, self.gray = w, h, gray
        self.n = 1 if gray else 3
        pre = ['-c:v', 'libvpx-vp9'] if alpha_webm else []
        vf = (('alphaextract,' if alpha_webm else '') + fill_filter(w, h, focus) + f',fps={FPS},'
              + ('format=gray' if gray else 'format=rgb24'))
        img = path.lower().endswith(('.jpg', '.jpeg', '.png'))
        args = [FFMPEG, '-v', 'error'] + (['-loop', '1'] if img else ['-ss', f'{start:.3f}']) + pre + \
               ['-t', f'{dur + 0.5:.3f}', '-i', path, '-vf', vf, '-f', 'rawvideo', '-']
        self.p = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.last = None

    def next(self):
        size = self.w * self.h * self.n
        buf = self.p.stdout.read(size)
        if len(buf) == size:
            a = np.frombuffer(buf, np.uint8).reshape(self.h, self.w, self.n).astype(np.float32) / 255
            self.last = a[..., 0] if self.gray else a
        elif self.last is None:  # unreadable: black / empty matte
            self.last = np.zeros((self.h, self.w) if self.gray else (self.h, self.w, 3), np.float32)
        return self.last  # past the end: hold the last frame

    def close(self):
        try:
            self.p.stdout.close()
            self.p.kill()
        except Exception:
            pass


def over(base, layer, alpha):
    a = alpha[..., None] if alpha.ndim == 2 else alpha
    return base * (1 - a) + layer * a


def soften(m, px):
    """feather a matte by ~px pixels (cheap: downscale-blur-upscale)."""
    if px <= 0:
        return m
    im = Image.fromarray((m * 255).astype(np.uint8))
    s = max(1, int(px // 2))
    small = im.resize((m.shape[1] // s, m.shape[0] // s), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.2))
    return np.asarray(small.resize((m.shape[1], m.shape[0]), Image.BILINEAR), np.float32) / 255


def blur(img, radius):
    """fast approximate gaussian blur on float RGB."""
    h, w = img.shape[:2]
    f = 8
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    small = im.resize((max(1, w // f), max(1, h // f)), Image.BILINEAR).filter(
        ImageFilter.GaussianBlur(max(.5, radius / f)))
    return np.asarray(small.resize((w, h), Image.BILINEAR), np.float32) / 255


def transform(img, scale=1.0, dx=0.0, dy=0.0):
    """zoom about centre then shift (in px). Works for RGB or gray."""
    if abs(scale - 1) < 1e-3 and abs(dx) < .5 and abs(dy) < .5:
        return img
    h, w = img.shape[:2]
    gray = img.ndim == 2
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    inv = 1 / scale
    cx, cy = w / 2, h / 2
    # output (x,y) <- input (a*x + b*y + c, d*x + e*y + f)
    coeffs = (inv, 0, cx - inv * (cx + dx), 0, inv, cy - inv * (cy + dy))
    out = im.transform((w, h), Image.AFFINE, coeffs, resample=Image.BILINEAR)
    a = np.asarray(out, np.float32) / 255
    return a if not gray else a.reshape(h, w)


def text_layer(spec, w, h, t):
    """Render a text element -> (rgb, alpha) for local time t. Returns None if not visible."""
    t0, t1 = spec.get('t0', 0), spec.get('t1', 99)
    if t < t0 or t > t1:
        return None
    txt = spec['text']
    anim = spec.get('anim', 'pop')
    p_in = (t - t0) / max(spec.get('in', 0.18), 1e-3)
    p_out = (t1 - t) / max(spec.get('out', 0.12), 1e-3)
    if anim == 'type':  # letters appear one by one
        k = int(len(txt) * min(1, (t - t0) / max(spec.get('in', 0.4), 1e-3))) or 1
        shown = txt[:k]
    else:
        shown = txt
    k_res = w / W  # sizes are authored for 1080 wide; preview renders smaller
    size = spec.get('size', 190) * k_res
    f = font(spec.get('font', 'wide'), size)
    img = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(img)
    track = spec.get('tracking', 0) * k_res
    # measure full text so typing doesn't re-centre
    widths = [d.textlength(ch, font=f) + track for ch in txt]
    total = sum(widths) - track
    stretch = spec.get('stretch', 1.0)  # horizontal stretch (wide display look)
    if spec.get('fit', True) and total * stretch > w * 0.94:  # never let a title run off the frame
        shrink = w * 0.94 / (total * stretch)
        return text_layer(dict(spec, size=spec.get('size', 190) * shrink, fit=False), w, h, t)
    x = (w - total * stretch) / 2 / stretch + spec.get('dx', 0) * k_res if spec.get('align', 'center') == 'center' \
        else spec.get('x', 60) * k_res
    yv = spec.get('_y', spec.get('y', 0.5))
    y = (0.5 if yv == 'auto' else yv) * h - size * 0.6
    canvas_w = max(1, int(round(w / stretch)))
    img = Image.new('L', (canvas_w, h), 0)
    d = ImageDraw.Draw(img)
    cx = x
    for ch, cw in zip(shown, widths):
        d.text((cx, y), ch, font=f, fill=255)
        cx += cw
    if img.size != (w, h):
        img = img.resize((w, h), Image.BICUBIC)
    a = np.asarray(img, np.float32) / 255
    sc, op = 1.0, 1.0
    if anim == 'pop':
        e = ease(p_in, 'back')
        sc = 0.85 + 0.15 * e
        op = min(1, p_in * 2)
    elif anim == 'fade':
        op = min(1, p_in)
    elif anim == 'rise':
        e = ease(p_in)
        a = transform(a, 1, 0, (1 - e) * 80)
        op = min(1, p_in * 1.5)
    op *= min(1, max(0, p_out))
    if sc != 1.0:
        a = transform(a, sc)
    a = a * op * spec.get('opacity', 1.0)
    if spec.get('glow'):
        g = soften(a, 24) * spec['glow']
        a = np.clip(a + g * 0.0, 0, 1)
    col = hexrgb(spec.get('color', '#ffffff'))
    rgb = np.broadcast_to(col, (h, w, 3))
    if spec.get('gradient'):  # vertical two-colour gradient fill
        c2 = hexrgb(spec['gradient'])
        yy = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
        rgb = col * (1 - yy) + c2 * yy
    return rgb, a


def auto_text_y(matte, size_px, lo=0.18, hi=0.72):
    """Pick the title's vertical centre for text-behind-subject: as much background visible across the band as
    possible, while the person still overlaps it a little (so it reads as *behind* them, like the references)."""
    h = matte.shape[0]
    band = max(4, int(size_px * 0.8))
    occ = matte.mean(axis=1)  # subject coverage per row
    best, best_y = -1, 0.5
    for yc in np.linspace(lo, hi, 28):
        r0 = int(yc * h - band / 2)
        cov = float(occ[max(0, r0):r0 + band].mean())
        score = (1 - cov) - (0.6 if cov < 0.08 else 0)  # want background, but some overlap with the person
        if score > best:
            best, best_y = score, float(yc)
    return best_y


def rec_overlay(w, h, t):
    """camcorder viewfinder overlay for an inset: corners + blinking REC dot + label."""
    img = Image.new('L', (w, h), 0)
    red = Image.new('L', (w, h), 0)
    d, dr = ImageDraw.Draw(img), ImageDraw.Draw(red)
    m, L, th = int(w * .06), int(w * .12), max(2, w // 160)
    for (x, y, sx, sy) in ((m, m, 1, 1), (w - m, m, -1, 1), (m, h - m, 1, -1), (w - m, h - m, -1, -1)):
        d.line([(x, y), (x + sx * L, y)], fill=255, width=th)
        d.line([(x, y), (x, y + sy * L)], fill=255, width=th)
    f = font('helvetica', max(14, w // 11))
    d.text((m + L * 0.3 + w * .07, m + L * 0.25), 'REC', font=f, fill=255)
    if int(t * 2) % 2 == 0:
        r = w // 40
        cx, cy = m + L * 0.3 + r, m + L * 0.25 + w // 22
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    return np.asarray(img, np.float32) / 255, np.asarray(red, np.float32) / 255


# ----------------------------------------------------------------------------------------------- grade
def make_grade(spec):
    if not spec:
        return lambda f, t: f
    kind = spec if isinstance(spec, str) else spec.get('look', 'warm_film')
    opts = {} if isinstance(spec, str) else spec
    looks = {
        # shadows tint, highlights tint, contrast, saturation, black lift, halation, grain
        'warm_film': dict(sh=(-0.02, 0.03, 0.05), hi=(0.06, 0.02, -0.05), con=1.08, sat=1.08, lift=0.035,
                          hal=0.22, grain=0.025),
        'teal_orange': dict(sh=(-0.04, 0.02, 0.06), hi=(0.07, 0.03, -0.06), con=1.12, sat=1.12, lift=0.02,
                            hal=0.15, grain=0.02),
        'faded_kodak': dict(sh=(0.02, 0.01, 0.03), hi=(0.05, 0.03, -0.03), con=0.95, sat=0.92, lift=0.07,
                            hal=0.25, grain=0.035),
        'clean': dict(sh=(0, 0, 0), hi=(0, 0, 0), con=1.04, sat=1.04, lift=0.0, hal=0.0, grain=0.0),
    }
    L = dict(looks.get(kind, looks['warm_film']))
    L.update({k: v for k, v in opts.items() if k in L})
    sh, hi = np.array(L['sh'], np.float32), np.array(L['hi'], np.float32)
    rng = np.random.default_rng(7)
    grain_bank = [rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]

    def g(f, t):
        lum = f @ np.array([.299, .587, .114], np.float32)
        x = (f - 0.5) * L['con'] + 0.5
        lum2 = x @ np.array([.299, .587, .114], np.float32)
        x = lum2[..., None] + (x - lum2[..., None]) * L['sat']
        wsh = np.clip(1 - lum * 2, 0, 1)[..., None]
        whi = np.clip(lum * 2 - 1, 0, 1)[..., None]
        x = x + sh * wsh + hi * whi
        x = L['lift'] + x * (1 - L['lift'])
        if L['hal'] > 0:  # halation: red-orange glow around highlights
            bright = np.clip((lum - 0.72) / 0.28, 0, 1)[..., None] * f
            glow = blur(bright, 40) * np.array([1.0, 0.45, 0.25], np.float32)
            x = 1 - (1 - x) * (1 - glow * L['hal'] * 2.2)
        if L['grain'] > 0:
            n = grain_bank[int(t * FPS) % len(grain_bank)]
            n = np.repeat(np.repeat(n, 2, 0), 2, 1)[:f.shape[0], :f.shape[1]]
            x = x + n[..., None] * L['grain']
        return np.clip(x, 0, 1)

    return g


def light_leak(w, h, p, seed=0, colors=('#ff7a1a', '#ffd23f', '#ff3d2e')):
    """animated warm light-leak layer for progress p 0..1 -> rgb (to be screen-blended), intensity peaks mid."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h // 4, 0:w // 4].astype(np.float32)
    xx /= (w // 4)
    yy /= (h // 4)
    out = np.zeros((h // 4, w // 4, 3), np.float32)
    for i, c in enumerate(colors):
        cx = rng.uniform(-.2, 1.2) + (p - .5) * rng.uniform(.4, 1.0) * (1 if i % 2 else -1)
        cy = rng.uniform(0, 1) + (p - .5) * rng.uniform(-.4, .4)
        r = rng.uniform(.35, .7)
        blob = np.exp(-(((xx - cx) / r) ** 2 + ((yy - cy) / (r * 1.6)) ** 2))
        out += blob[..., None] * hexrgb(c)
    inten = math.sin(math.pi * min(max(p, 0), 1)) ** 0.8
    im = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)
    return np.asarray(im, np.float32) / 255 * inten * 1.0, inten


def screen(a, b):
    return 1 - (1 - a) * (1 - np.clip(b, 0, 1))


# ----------------------------------------------------------------------------------------------- shots
class Shot:
    def __init__(self, spec, idx, plan_dir, w, h):
        self.s, self.idx, self.w, self.h = spec, idx, w, h
        self.src = os.path.join(plan_dir, spec['src'])
        self.inp = float(spec.get('in', 0))
        self.dur = float(spec['dur'])
        self.focus = spec.get('focus', 0.5)
        m = spec.get('matte')
        if m is True or (m is None and os.path.exists(os.path.splitext(self.src)[0] + '.matte.webm')):
            m = os.path.splitext(self.src)[0] + '.matte.webm'
        elif m:
            m = os.path.join(plan_dir, m)
        self.matte_path = m or None
        self.fx = spec.get('fx', [])
        self.rd = self.md = None
        self.k = -1
        self.cache = None
        self.trail = []
        self.extra = {}

    def needs_matte(self):
        return any(f['type'] in ('text_behind', 'silhouette', 'echo', 'subject_glow') for f in self.fx)

    def open(self):
        self.rd = Reader(self.src, self.inp, self.dur, self.w, self.h, focus=self.focus)
        if self.matte_path and os.path.exists(self.matte_path):
            self.md = Reader(self.matte_path, self.inp, self.dur, self.w, self.h, gray=True, focus=self.focus,
                             alpha_webm=self.matte_path.endswith('.webm'))
        elif self.needs_matte():
            sys.exit(f'shot {self.idx} ({self.s["src"]}) uses a matte effect but has no matte: run `cc.py matte`')

    def close(self):
        for r in [self.rd, self.md] + list(self.extra.values()):
            if r:
                r.close()

    def frame(self, k):
        """-> (rgb, matte) of local frame k with in-shot fx applied. Sequential k only."""
        if k == self.k:
            return self.cache
        if self.rd is None:
            self.open()
        while self.k < k:
            self.k += 1
            f = self.rd.next()
            m = self.md.next() if self.md else None
        t = k / FPS
        f, m = self.apply_fx(f.copy(), None if m is None else m.copy(), t)
        self.cache = (f, m)
        return self.cache

    def apply_fx(self, f, m, t):
        sub_rgb = f  # subject pixels before any background treatment
        # --- camera moves first, so mattes stay aligned
        for fx in self.fx:
            if fx['type'] in ('punch', 'zoom'):
                p = (t - fx.get('t0', 0)) / max(fx.get('t1', self.dur) - fx.get('t0', 0), 1e-3)
                s = fx.get('from', 1.0) + (fx.get('to', 1.12) - fx.get('from', 1.0)) * ease(p, fx.get('ease', 'out'))
                if t < fx.get('t0', 0):
                    s = fx.get('from', 1.0)
                f = transform(f, s)
                if m is not None:
                    m = transform(m, s)
            if fx['type'] == 'shake':
                a = fx.get('amp', 10)
                dx, dy = a * math.sin(t * 37.0), a * math.cos(t * 29.0)
                f = transform(f, 1.03, dx, dy)
                if m is not None:
                    m = transform(m, 1.03, dx, dy)
        sub_rgb = f
        msoft = soften(m, 3) if m is not None else None
        bg = f
        layers_behind = []  # (rgb, alpha) drawn between background and subject
        layers_front = []
        for fx in self.fx:
            ty = fx['type']
            if ty == 'text_behind':
                if fx.get('y', 'auto') == 'auto' and '_y' not in fx and msoft is not None:
                    fx['_y'] = auto_text_y(msoft, fx.get('size', 150) / W * self.w)
                    print(f'  shot {self.idx}: text "{fx["text"]}" auto-placed at y={fx["_y"]:.2f}')
                L = text_layer(fx, self.w, self.h, t)
                if L:
                    layers_behind.append(L)
            elif ty == 'text':
                L = text_layer(fx, self.w, self.h, t)
                if L:
                    layers_front.append(L)
            elif ty == 'echo':
                # ghost trail of the subject: delayed copies behind the live subject
                self.trail.append((sub_rgb, msoft))
                lags = fx.get('lags', [4, 8, 12])
                self.trail = self.trail[-(max(lags) + 1):]
                if fx.get('t0', 0) <= t <= fx.get('t1', 99):
                    lags_sorted = sorted(lags, reverse=True)  # oldest ghost first (drawn furthest back, faintest)
                    for i, lag in enumerate(lags_sorted):
                        if len(self.trail) > lag:
                            r, a = self.trail[-1 - lag]
                            op = fx.get('opacity', 0.45) * (i + 1) / len(lags_sorted)
                            layers_behind.append((r, a * op))
            elif ty == 'silhouette':
                # subject shown as a solid colour cut-out, then dissolves to the real person
                t0, hold, fade = fx.get('t0', 0), fx.get('hold', 0.35), fx.get('fade', 0.25)
                if t0 <= t <= t0 + hold + fade:
                    p = ease((t - t0 - hold) / fade, 'inout') if t > t0 + hold else 0
                    col = hexrgb(fx.get('color', '#f4e6d4'))
                    fill = np.broadcast_to(col, f.shape)
                    bgonly = fx.get('reveal_from_bg', True)
                    layers_front.append((fill, msoft * (1 - p)))
                    if bgonly and fx.get('clean_plate'):
                        pass
            elif ty == 'subject_glow':
                if fx.get('t0', 0) <= t <= fx.get('t1', 99):
                    halo = soften(m, fx.get('size', 30))
                    col = hexrgb(fx.get('color', '#ffffff'))
                    layers_behind.append((np.broadcast_to(col, f.shape), np.clip(halo - msoft, 0, 1) * fx.get(
                        'opacity', .8)))
            elif ty == 'pip':
                if fx.get('t0', 0) <= t <= fx.get('t1', 99):
                    key = 'pip' + str(id(fx))
                    bw, bh = int(self.w * fx.get('w', .42)), int(self.w * fx.get('w', .42) * fx.get('aspect', 0.75))
                    if key not in self.extra:
                        self.extra[key] = Reader(os.path.join(self.s.get('_dir', ''), fx['src']), fx.get('in', 0),
                                                 fx.get('t1', self.dur) - fx.get('t0', 0) + .5, bw, bh)
                    inset = self.extra[key].next()
                    p = ease((t - fx.get('t0', 0)) / 0.2, 'back')
                    x, y = int(fx.get('x', .06) * self.w), int(fx.get('y', .3) * self.h)
                    rgb = np.zeros_like(f)
                    al = np.zeros(f.shape[:2], np.float32)
                    rgb[y:y + bh, x:x + bw] = inset
                    al[y:y + bh, x:x + bw] = 1
                    if fx.get('rec', True):
                        lines, dot = rec_overlay(bw, bh, t)
                        rgb[y:y + bh, x:x + bw] = over(rgb[y:y + bh, x:x + bw], np.ones(3, np.float32), lines)
                        rgb[y:y + bh, x:x + bw] = over(rgb[y:y + bh, x:x + bw], hexrgb('#ff2a2a'), dot)
                    if p < 1:
                        rgb, al = transform(rgb, .7 + .3 * p), transform(al, .7 + .3 * p)
                    layers_front.append((rgb, np.clip(al, 0, 1) * min(1, p * 1.5)))
            elif ty == 'flash':
                t0, d = fx.get('t0', 0), fx.get('dur', 0.12)
                if t0 <= t <= t0 + d:
                    a = 1 - (t - t0) / d
                    layers_front.append((np.broadcast_to(hexrgb(fx.get('color', '#ffffff')), f.shape),
                                         np.full(f.shape[:2], a * fx.get('opacity', .9), np.float32)))
        out = bg
        for rgb, a in layers_behind:
            out = over(out, rgb, a)
        if layers_behind and msoft is not None:
            out = over(out, sub_rgb, msoft)  # subject back on top of anything placed behind it
        for rgb, a in layers_front:
            out = over(out, rgb, a)
        return out, msoft


# ----------------------------------------------------------------------------------------------- transitions
def tr_apply(tr, A, B, p, t_abs, w, h):
    """A,B = (rgb, matte). p = 0..1 through the transition."""
    ty = tr.get('type', 'cut')
    a, am = A
    b, bm = B
    if ty == 'cut':
        return b if p >= .5 else a
    if ty == 'dissolve':
        return a * (1 - p) + b * p
    if ty == 'flash':
        wv = 1 - abs(p - .5) * 2
        base = a if p < .5 else b
        return over(base, np.ones(3, np.float32), np.full((h, w), wv ** 1.5, np.float32))
    if ty == 'leak':  # light leak burn, swap at the peak
        layer, inten = light_leak(w, h, p, tr.get('seed', 0))
        base = a if p < .5 else b
        out = screen(base, layer)
        return over(out, np.array([1, .93, .8], np.float32), np.full((h, w), max(0, inten - .6) * 1.1, np.float32))
    if ty == 'rect_reveal':
        # windows of B pop open over A one after another, then B takes the whole frame
        rects = tr.get('rects') or [[.08, .2, .55, .2], [.45, .5, .5, .22], [.1, .68, .6, .2]]
        n = len(rects)
        out = a.copy()
        full_at = tr.get('full_at', .8)
        for i, (rx, ry, rw, rh) in enumerate(rects):
            st = i / n * full_at * .9
            q = ease((p - st) / .18, 'back')
            if p < st:
                continue
            cx, cy = (rx + rw / 2) * w, (ry + rh / 2) * h
            ww, hh = rw * w * min(q, 1.05), rh * h * min(q, 1.05)
            x0, y0, x1, y1 = [int(v) for v in (cx - ww / 2, cy - hh / 2, cx + ww / 2, cy + hh / 2)]
            x0, y0 = max(0, x0), max(0, y0)
            out[y0:y1, x0:x1] = b[y0:y1, x0:x1]
            if tr.get('border', True):
                bwid = 4
                out[y0:y0 + bwid, x0:x1] = 1
                out[max(y0, y1 - bwid):y1, x0:x1] = 1
                out[y0:y1, x0:x0 + bwid] = 1
                out[y0:y1, max(x0, x1 - bwid):x1] = 1
        if p >= full_at:
            q = ease((p - full_at) / (1 - full_at))
            out = out * (1 - q) + b * q
        return out
    if ty == 'shape_reveal':
        # B grows out of a shape (rect / ellipse) placed over A - e.g. a car window or a door frame
        x, y, rw, rh = tr.get('box', [.3, .35, .4, .25])
        shape = tr.get('shape', 'rect')
        q = ease(p, tr.get('ease', 'inout'))
        hold = tr.get('hold', .35)  # first part: B visible only inside the shape
        g = 0 if p < hold else ease((p - hold) / (1 - hold), 'inout')
        cx, cy = (x + rw / 2) * w, (y + rh / 2) * h
        sx, sy = rw * w / 2 * (1 + g * (2.4 / rw)), rh * h / 2 * (1 + g * (2.4 / rh))
        yy, xx = np.ogrid[0:h, 0:w]
        if shape == 'ellipse':
            mask = (((xx - cx) / sx) ** 2 + ((yy - cy) / sy) ** 2 <= 1).astype(np.float32)
        else:
            mask = ((abs(xx - cx) <= sx) & (abs(yy - cy) <= sy)).astype(np.float32)
        mask = soften(mask, 4) * min(1, q * 4)
        return over(a, b, mask)
    if ty == 'panels':
        # vertical strips of B slide in alternating up/down
        n = tr.get('n', 3)
        out = a.copy()
        for i in range(n):
            st = i * .12
            q = ease((p - st) / (1 - .12 * (n - 1)), 'inout')
            if q <= 0:
                continue
            x0, x1 = int(i * w / n), int((i + 1) * w / n)
            off = int((1 - q) * h) * (1 if i % 2 == 0 else -1)
            src = b[:, x0:x1]
            if off > 0:
                out[off:, x0:x1] = src[:h - off]
            elif off < 0:
                out[:h + off, x0:x1] = src[-off:]
            else:
                out[:, x0:x1] = src
        return out
    if ty == 'matte_cut':
        # B's subject arrives first on top of A (slides/scales in), then B's background fills in
        if bm is None:
            sys.exit('matte_cut needs a matte on the incoming shot')
        enter = tr.get('enter', .55)
        q = ease(p / enter, 'out')
        direction = tr.get('from', 'right')
        off = (1 - q) * w * .6
        dx, dy = {'right': (off, 0), 'left': (-off, 0), 'bottom': (0, off), 'top': (0, -off)}.get(direction, (0, 0))
        sub, sm = transform(b, 1, dx, dy), transform(bm, 1, dx, dy)
        base = a if p < enter else a * (1 - ease((p - enter) / (1 - enter), 'inout')) + b * ease(
            (p - enter) / (1 - enter), 'inout')
        return over(base, sub, sm * min(1, q * 2))
    if ty == 'bg_swap':
        # A's subject stays in front while B replaces the world behind them; then A's subject leaves
        if am is None:
            sys.exit('bg_swap needs a matte on the outgoing shot')
        swap = ease(p / tr.get('swap', .35), 'inout')
        world = a * (1 - swap) + b * swap
        leave = tr.get('leave', .6)
        q = ease((p - leave) / (1 - leave), 'in') if p > leave else 0
        direction = tr.get('exit', 'left')
        off = q * w * 1.1 * (-1 if direction == 'left' else 1)
        sub, sm = transform(a, 1, off, 0), transform(am, 1, off, 0)
        return over(world, sub, sm)
    if ty == 'through_subject':
        # B is revealed *inside* A's subject silhouette first (the person becomes a window), then everywhere
        if am is None:
            sys.exit('through_subject needs a matte on the outgoing shot')
        grow = ease((p - tr.get('hold', .45)) / (1 - tr.get('hold', .45)), 'inout') if p > tr.get('hold', .45) else 0
        m = np.clip(am * min(1, p * 5) + grow, 0, 1)
        return over(a, b, m)
    if ty == 'whip':
        d = tr.get('dir', 'left')
        q = ease(p, 'inout')
        sgn = -1 if d == 'left' else 1
        a2 = transform(a, 1, sgn * q * w, 0)
        b2 = transform(b, 1, sgn * (q - 1) * w, 0)
        mix = (a2 + b2)
        k = int(1 + 30 * math.sin(math.pi * p))
        smear = np.cumsum(mix, axis=1)
        sm = (smear[:, k:] - smear[:, :-k]) / k
        mix[:, k // 2:k // 2 + sm.shape[1]] = sm
        return np.clip(mix, 0, 1)
    sys.exit(f'unknown transition {ty}')


# ----------------------------------------------------------------------------------------------- render
def render(plan_path, preview=False):
    plan = json.load(open(plan_path))
    d = os.path.dirname(os.path.abspath(plan_path))
    w, h = (W // 2, H // 2) if preview else (W, H)
    shots = []
    for i, s in enumerate(plan['shots']):
        s['_dir'] = d
        shots.append(Shot(s, i, d, w, h))
    trs = plan.get('transitions', {})  # {"0": {...}} = between shot 0 and 1
    # timeline
    starts, t = [], 0.0
    for i, sh in enumerate(shots):
        starts.append(t)
        tr = trs.get(str(i))
        ov = float(tr.get('dur', 0)) if tr and tr.get('type', 'cut') != 'cut' else 0
        t += sh.dur - ov
    total = starts[-1] + shots[-1].dur
    nfr = int(round(total * FPS))
    grade = make_grade(plan.get('grade', 'warm_film'))
    leaks = plan.get('leaks', [])
    caption = plan.get('caption')
    cap_layer = None
    if caption:
        cap_layer = text_layer(dict(caption, t0=0, t1=1e9, anim='none'), w, h, 0)
    out = plan.get('out', 'render.mp4')
    out = os.path.join(d, ('preview_' if preview else '') + out)
    silent = out + '.video.mp4'
    enc = subprocess.Popen([FFMPEG, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}',
                            '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast' if preview else 'medium',
                            '-crf', '22' if preview else '16', '-pix_fmt', 'yuv420p', silent], stdin=subprocess.PIPE)
    for fi in range(nfr):
        ta = fi / FPS
        active = [i for i, s in enumerate(shots) if starts[i] - 1e-6 <= ta < starts[i] + s.dur - 1e-6]
        if not active:
            active = [len(shots) - 1]
        # close finished shots
        for i, s in enumerate(shots):
            if s.rd and ta >= starts[i] + s.dur:
                s.close()
                s.rd = None
        if len(active) >= 2:
            i, j = active[0], active[1]
            A = shots[i].frame(int(round((ta - starts[i]) * FPS)))
            B = shots[j].frame(int(round((ta - starts[j]) * FPS)))
            tr = trs.get(str(i), {})
            dur = float(tr.get('dur', 0.3))
            p = (ta - starts[j]) / dur
            frame = tr_apply(tr, A, B, p, ta, w, h)
        else:
            i = active[0]
            frame = shots[i].frame(int(round((ta - starts[i]) * FPS)))[0]
            # hard cut transitions with an extra flavour (flash) on the cut frame
        frame = grade(frame, ta)
        for lk in leaks:  # free-floating light leaks over the graded image
            if lk['at'] <= ta <= lk['at'] + lk.get('dur', .4):
                layer, _ = light_leak(w, h, (ta - lk['at']) / lk.get('dur', .4), lk.get('seed', 1))
                frame = screen(frame, layer * lk.get('opacity', .8))
        if cap_layer:
            frame = over(frame, cap_layer[0], cap_layer[1])
        enc.stdin.write((np.clip(frame, 0, 1) * 255).astype(np.uint8).tobytes())
        if fi % 30 == 0:
            print(f'  frame {fi}/{nfr}', flush=True)
    enc.stdin.close()
    enc.wait()
    for s in shots:
        s.close()
    music = plan.get('music')
    if music:
        mp = os.path.join(d, music['src'] if isinstance(music, dict) else music)
        mstart = music.get('in', 0) if isinstance(music, dict) else 0
        vol = music.get('volume', 1.0) if isinstance(music, dict) else 1.0
        subprocess.run([FFMPEG, '-v', 'error', '-y', '-i', silent, '-ss', str(mstart), '-i', mp, '-map', '0:v',
                        '-map', '1:a', '-c:v', 'copy', '-af',
                        f'volume={vol},afade=t=out:st={max(0, total - .5):.2f}:d=.5', '-shortest', '-c:a', 'aac',
                        '-b:a', '192k', out], check=True)
        os.remove(silent)
    else:
        os.replace(silent, out)
    print(f'wrote {out}  ({total:.2f}s, {nfr} frames)')
    return out


# ----------------------------------------------------------------------------------------------- commands
def cmd_prep(a):
    focus = a.focus
    args = [FFMPEG, '-v', 'error', '-y']
    if a.start:
        args += ['-ss', str(a.start)]
    if a.dur:
        args += ['-t', str(a.dur)]
    args += ['-i', a.src, '-vf', fill_filter(W, H, focus) + f',fps={FPS}', '-an', '-c:v', 'libx264', '-crf', '15',
             '-preset', 'medium', '-pix_fmt', 'yuv420p', a.out]
    subprocess.run(args, check=True)
    print(f'wrote {a.out} ({probe_dur(a.out):.2f}s)')


def cmd_matte(a):
    shot = os.path.abspath(a.shot)
    out = os.path.splitext(shot)[0] + '.matte.webm'
    log = out + '.log'
    hf = [os.path.join(VE, '.venv/bin/python'), os.path.join(VE, 'scripts/hf.py'), 'remove-background',
          os.path.basename(shot), '-o', os.path.basename(out), '--quality', 'best']
    with open(log, 'w') as lf:
        r = subprocess.run(hf, cwd=os.path.dirname(shot), stdout=lf, stderr=subprocess.STDOUT)
    if r.returncode != 0:
        sys.exit(f'matte failed, see {log}')
    os.remove(log)
    print(f'wrote {out}')


def cmd_sheet(a):
    out = os.path.splitext(a.video)[0] + '_sheet.jpg'
    subprocess.run([FFMPEG, '-v', 'error', '-y', '-i', a.video, '-vf',
                    f'fps={a.fps},scale=270:-2,tile={a.cols}x{a.rows}:padding=4', '-frames:v', '1', out], check=True)
    print(out)


def cmd_wrap(a):
    q = [float(v) for v in a.quad.split(',')]
    bg = a.bg
    img = bg.lower().endswith(('.jpg', '.jpeg', '.png'))
    dur = probe_dur(a.edit)
    x0, y0, x1, y1, x2, y2, x3, y3 = q
    # perspective: map the edit's corners onto the screen quad (sense=destination), mask with a warped white card
    persp = f"perspective=x0={x0}:y0={y0}:x1={x1}:y1={y1}:x2={x3}:y2={y3}:x3={x2}:y3={y2}:sense=destination"
    pre = ['-loop', '1', '-t', f'{dur}'] if img else ['-stream_loop', '-1', '-t', f'{dur}']
    fc = (f"[0:v]scale=1080:1920,setsar=1[bg];"
          f"[1:v]scale=1080:1920,setsar=1,format=yuv420p,{persp}[vid];"
          f"color=white:s=1080x1920:d={dur},format=gray,{persp}[mk];"
          f"[mk]erosion,gblur=sigma=1.2[mk2];"
          f"[bg][vid][mk2]maskedmerge,format=yuv420p[v]")
    subprocess.run([FFMPEG, '-v', 'error', '-y'] + pre + ['-i', bg, '-i', a.edit, '-filter_complex', fc,
                                                          '-map', '[v]', '-map', '1:a?', '-c:v', 'libx264',
                                                          '-crf', '17', '-c:a', 'copy', '-t', f'{dur}', a.out],
                   check=True)
    print(f'wrote {a.out}')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('prep')
    p.add_argument('src'), p.add_argument('out')
    p.add_argument('--start', type=float, default=0), p.add_argument('--dur', type=float, default=0)
    p.add_argument('--focus', type=float, default=0.5)
    p = sp.add_parser('matte')
    p.add_argument('shot')
    p = sp.add_parser('render')
    p.add_argument('plan'), p.add_argument('--preview', action='store_true')
    p = sp.add_parser('sheet')
    p.add_argument('video'), p.add_argument('--fps', type=float, default=4)
    p.add_argument('--cols', type=int, default=6), p.add_argument('--rows', type=int, default=4)
    p = sp.add_parser('wrap')
    p.add_argument('edit'), p.add_argument('bg'), p.add_argument('out'), p.add_argument('--quad', required=True)
    a = ap.parse_args()
    if a.cmd == 'render':
        render(a.plan, a.preview)
    else:
        {'prep': cmd_prep, 'matte': cmd_matte, 'sheet': cmd_sheet, 'wrap': cmd_wrap}[a.cmd](a)


if __name__ == '__main__':
    main()
