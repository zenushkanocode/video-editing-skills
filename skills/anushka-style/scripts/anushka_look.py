"""Anushka's look as drop-in pieces for the /video-edit HyperFrames template (build.py).

    import sys; sys.path.insert(0, '<SK>/scripts'); import anushka_look as AL
    html, tw = AL.captions('captions.json', DUR)       # word-by-word captions (references/style-spec.md)
    fh, ft = AL.flashes([3.04, 12.6])                  # white flash frames
    tw += AL.blur_reveal() + AL.zooms([(7.5, 1.12, .5, 9.1)]) + AL.zoom_hold(20.6, 1.22, 1.0)
    gcss, ghtml, gtw = AL.grade()                      # Lumetri preset approximation on '.g' layers
    cues = AL.auto_sfx('captions.json', flashes=[...], zooms=[...])   # her placement rules
    audio = AL.sfx(cues, 'assets/sfx') + AL.music('assets/music/track.mp3', AL.MUSIC_CURVE_DEFAULT(DUR, drop=(19.2, 20.0)))
    css = AL.CSS + gcss                                # append to the template CSS

All times in seconds on the cut. Every element uses autoAlpha + tl.set hard kills, like the template.
"""
import json
import math
import os
import re
import shutil
import subprocess

SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ACCENT_FONT = 'VictoryStriker'
_acc = [f for f in os.listdir(os.path.join(SK, 'assets', 'fonts'))] if os.path.isdir(os.path.join(SK, 'assets', 'fonts')) else []
_acc = [f for f in _acc if re.search(r'victory', f, re.I) and f.lower().endswith(('.otf', '.ttf', '.woff', '.woff2'))]
ACCENT_FACE = (f"@font-face{{font-family:'{ACCENT_FONT}';src:url('{os.path.join(SK, 'assets', 'fonts', _acc[0])}');"
               f"font-display:block}}") if _acc else ''

CSS = ACCENT_FACE + '''
.akl{position:absolute;left:40px;right:40px;z-index:8;text-align:center;white-space:nowrap;pointer-events:none}
.akw{display:inline-block;margin:0 .12em;color:#fff;font-family:'Helvetica Neue',Helvetica,Arial,sans-serif;font-weight:700;
  letter-spacing:-.085em;line-height:1;text-shadow:10px 16px 50px rgba(0,0,0,.75),0 2px 6px rgba(0,0,0,.35);transform-origin:50% 60%}
.akw.acc{''' + (f"font-family:'{ACCENT_FONT}';letter-spacing:-.04em" if _acc else
                 "font-family:'Inter Tight';font-weight:900;font-style:italic;letter-spacing:-.05em") + '''}
#akflash{position:absolute;inset:0;z-index:30;background:#fff;pointer-events:none}
'''


def db(x):
    """dB (relative to clip level) -> linear volume"""
    return round(10 ** (x / 20.0), 4)


def _load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def captions(path, dur, safe_top=220, safe_bottom=1470, prefix='ak', max_w=940):
    """Word-by-word captions. Returns (html list, tween list)."""
    cap = _load(path)
    base = cap.get('base_px', 108)
    tiers = cap.get('tiers', {'base': 1.0, 'emph': 1.45, 'hero': 2.4})
    html, tw = [], []
    for p, ph in enumerate(cap['phrases']):
        a, b = ph['start'], min(ph['end'], dur)
        lines = {}
        for k, w in enumerate(ph['words']):
            lines.setdefault(w['y'], []).append((k, w))
        for y, ws in lines.items():
            # fit the line inside the safe width (35px sides + right UI column): Helvetica Bold caps at -0.085em
            # tracking measure ~0.62em per char (lowercase ~0.52em); shrink every word on the line together
            est = sum(base * tiers[w['tier']] * ((0.62 if w['text'].isupper() else 0.52) + (.08 if w.get('accent') else 0)) * len(w['text']) + .24 * base
                      for _, w in ws)
            fit = min(1.0, max_w / est) if est else 1.0
            size = max(base * tiers[w['tier']] for _, w in ws) * fit
            top = max(safe_top, min(y - size * .5, safe_bottom - size))
            spans = []
            for k, w in ws:
                wid = f'{prefix}{p}-{k}'
                fs = base * tiers[w['tier']] * fit
                spans.append(f'<span id="{wid}" class="akw{" acc" if w.get("accent") else ""}" style="font-size:{fs:.0f}px">{w["text"]}</span>')
                tw.append(f"gsap.set('#{wid}',{{autoAlpha:0}});")
                t = max(a, w['t'])
                if w['tier'] == 'base':
                    tw.append(f"tl.set('#{wid}',{{autoAlpha:1}},{t:.3f});")   # hard cut on: her default
                else:   # Impact-blur style reveal for emphasis / hero words
                    d = .26 if w['tier'] == 'hero' else .18
                    tw.append(f"tl.fromTo('#{wid}',{{autoAlpha:0,scale:1.15,y:20,filter:'blur(18px)'}},{{autoAlpha:1,scale:1,y:0,"
                              f"filter:'blur(0px)',duration:{d},ease:'power3.out',immediateRender:false}},{t - .02:.3f});")
                if b < dur - .01:
                    tw.append(f"tl.set('#{wid}',{{autoAlpha:0}},{b:.3f});")
            html.append(f'<div class="akl" style="top:{top:.0f}px">{"".join(spans)}</div>')
    return html, tw


def flashes(times):
    """White flash frames (3-6 frames): up .08s, hold .03s, down .15s."""
    html = ['<div id="akflash"></div>']
    tw = ["gsap.set('#akflash',{autoAlpha:0});"]
    for t in times:
        tw += [f"tl.to('#akflash',{{autoAlpha:1,duration:.08,ease:'power1.in'}},{max(0, t - .08):.3f});",
               f"tl.to('#akflash',{{autoAlpha:0,duration:.15,ease:'power2.out'}},{t + .03:.3f});",
               f"tl.set('#akflash',{{autoAlpha:0}},{t + .19:.3f});"]
    return html, tw


def blur_reveal(t=0.0):
    """First-frame Gaussian blur 18 -> 0 in .12s (NeoSapien opener)."""
    return [f"tl.fromTo('#stage',{{filter:'blur(18px)'}},{{filter:'blur(0px)',duration:.12,ease:'power2.out',immediateRender:false}},{t:.3f});",
            f"tl.set('#stage',{{filter:'none'}},{t + .13:.3f});"]


def zooms(moves, target='#stage'):
    """Push-ins: [(t, to_scale, dur, reset_at)]. reset_at = next cut (scale snaps back to 1 there)."""
    tw = []
    for t, s, d, reset in moves:
        tw.append(f"tl.fromTo('{target}',{{scale:1}},{{scale:{s},duration:{d},ease:'power2.out',immediateRender:false}},{t:.3f});")
        if reset:
            tw.append(f"tl.set('{target}',{{scale:1}},{reset:.3f});")
    return tw


def zoom_hold(t, to=1.22, hold=1.0, d_in=.45, d_out=.4, target='#stage'):
    """Zoom in, hold, back out (100 -> 122 -> 122 -> 100)."""
    return [f"tl.fromTo('{target}',{{scale:1}},{{scale:{to},duration:{d_in},ease:'power2.out',immediateRender:false}},{t:.3f});",
            f"tl.to('{target}',{{scale:1,duration:{d_out},ease:'power2.inOut'}},{t + d_in + hold:.3f});"]


def punch_out(t, frm=1.35, d=.47, target='#stage'):
    """Nested-insert style zoom punch: starts big and settles to 100%."""
    return [f"tl.fromTo('{target}',{{scale:{frm},filter:'blur(6px)'}},{{scale:1,filter:'blur(0px)',duration:{d},ease:'power3.out',immediateRender:false}},{t:.3f});",
            f"tl.set('{target}',{{filter:'none'}},{t + d + .01:.3f});"]


def grade():
    """Her Lumetri preset (temp -3.5, exposure +.4, contrast +2.9, shadows -15.6, whites -10, blacks -13, sat 70, light vignette).
    Returns (css, html, tweens). Footage layers must carry class 'g' (the template's base video + cutout do)."""
    css = ('#akcool{position:absolute;inset:0;z-index:7;pointer-events:none;mix-blend-mode:soft-light;'
           'background:linear-gradient(180deg,rgba(70,110,150,.10),rgba(60,90,130,.06))}'
           '#akvig{position:absolute;inset:0;z-index:7;pointer-events:none;'
           'background:radial-gradient(110% 70% at 50% 46%,rgba(0,0,0,0) 60%,rgba(0,0,0,.22) 100%)}')
    html = ['<div id="akcool"></div>', '<div id="akvig"></div>']
    tw = ["gsap.set('.g',{filter:'brightness(1.05) contrast(1.06) saturate(.72)'});"]
    return css, html, tw


FFMPEG_GRADE = ("eq=brightness=0.025:contrast=1.06:saturation=0.72,colortemperature=temperature=7000:mix=0.25,"
                "curves=all='0/0.03 0.25/0.22 0.75/0.73 1/0.95',vignette=angle=PI/7")

# role -> (her own file names, tried in order in SK/assets/sfx) , template stand-in
SFX_ROLES = {
    # her files first (installed in SK/assets/sfx on 2026-11-20); names not on disk are skipped automatically
    'click':   (['Click 1.mp3', 'Click 2.mp3', 'Click 3.mp3'], 'click.mp3'),
    'pop':     (['signature-pop.mp3', 'signature-pop-2.mp3'], 'pop.mp3'),
    'whoosh':  (['whoosh-take-flight-384632.mp3', 'whoosh-end-384629.mp3', 'insta-whoosh.mp3', 'insta-tick.mp3'], 'whoosh-short.mp3'),
    'tick':    (['insta-tick.mp3'], 'click-soft.mp3'),
    'shutter': (['cam flash.mp3', 'Camera Shutter 2.wav', 'Old Camera shutter.wav'], 'click.mp3'),
    'impact':  (['Alberto Sueri - Disgusting Gore - Bones Cracking.wav', 'universfield-cinematic-impact-hit-352702.mp3',
                 'Movie trailer impact.wav'], 'impact-bass-1.mp3'),
    'boom':    (['submority-boom-geomorphism-cinematic-trailer-sound-effects-123876.mp3', 'dragon-studio-suspenseful-boom-451863.mp3'], 'impact-bass-1.mp3'),
    'riser':   (['Tension Riser # 5 - Inspire Sound Effects.mp3'], 'whoosh-short.mp3'),
    'glitch':  (['Glitch.wav', 'Glitch3.wav', 'Error soundfx.mp3'], 'click-soft.mp3'),
    'ui':      (['Digital Futuristic UI.m4a', 'Large data loading.wav', 'Selection.mp3'], 'sparkle.mp3'),
    'cash':    (['Cash Money SFX .mp3', 'Money counting.mp3'], 'sparkle.mp3'),
    'type':    (['iphone type.mp3', 'BackSpace.wav'], 'click-soft.mp3'),
    'slide':   (['Slide change.wav', 'Double switch.wav'], 'whoosh-short.mp3'),
}
ROLE_DB = {'click': 0, 'pop': -8, 'whoosh': -9, 'tick': -10, 'shutter': -12, 'impact': -8, 'boom': -14, 'riser': -12,
           'glitch': -14, 'ui': -12, 'cash': -10, 'type': -10, 'slide': -10}   # clicks are quiet files: she leaves them at clip level


def _resolve(role, i, sfx_dir):
    """Prefer her own sound (SK/assets/sfx), else the template stand-in in the project's sfx_dir."""
    mine, stand = SFX_ROLES[role]
    own = [f for f in mine if os.path.exists(os.path.join(SK, 'assets', 'sfx', f))]
    if own:   # copy into the project so the render (which serves the project folder) can read it
        dst_dir = sfx_dir if os.path.isabs(sfx_dir) else os.path.join(os.getcwd(), sfx_dir)
        os.makedirs(dst_dir, exist_ok=True)
        f = own[i % len(own)]
        dst = os.path.join(dst_dir, f)
        if not os.path.exists(dst):
            shutil.copy2(os.path.join(SK, 'assets', 'sfx', f), dst)
        return os.path.join(sfx_dir, f)
    return os.path.join(sfx_dir, stand)


def _dur(path, _c={}):
    if path not in _c:
        try:
            out = subprocess.run([shutil.which('ffprobe') or 'ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                  '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip()
            _c[path] = min(float(out), 2.5)
        except Exception:
            _c[path] = .6
    return _c[path]


def auto_sfx(captions_path, flashes=(), zooms=(), money_words=r'^[₹$]?\d|lakh|rupee|k$|crore', tech_words=r'^(ai|llm|mcp|claude|chatgpt|app|tool)'):
    """Cue list [(role, t, dB)] following her placement rules (references/sound.md)."""
    cap = _load(captions_path)
    cues = []
    first = cap['phrases'][0]['words'][0]['t'] if cap['phrases'] else 0
    cues.append(('impact', max(0, first - .02), ROLE_DB['impact']))
    k = 0
    for ph in cap['phrases']:
        for w in ph['words']:
            if w['tier'] == 'base':
                continue
            txt = w['text'].lower()
            role = 'cash' if re.search(money_words, txt) else ('glitch' if re.search(tech_words, txt) else ('click' if k % 2 == 0 else 'pop'))
            cues.append((role, w['t'], ROLE_DB[role])); k += 1
    for t in flashes:
        cues.append(('shutter', t - .02, ROLE_DB['shutter']))
    for z in zooms:
        cues.append(('whoosh', z[0] - .07, ROLE_DB['whoosh']))
    return sorted(cues, key=lambda c: c[1])


def sfx(cues, sfx_dir='assets/sfx', track_base=10, dur=None):
    """<audio> tags for [(role_or_file, t, dB)], spread over lanes like the template."""
    out, lanes, used = [], [], {}
    for k, (role, t, lvl) in enumerate(sorted(cues, key=lambda c: c[1])):
        if role in SFX_ROLES:
            used[role] = used.get(role, -1) + 1
            src = _resolve(role, used[role], sfx_dir)
        else:
            src = role
        d = _dur(src) if os.path.exists(src) else .5
        if dur is not None:
            d = min(d, dur - t)
        if d <= 0:
            continue
        lane = next((i for i, end in enumerate(lanes) if end <= t), None)
        if lane is None:
            lanes.append(0); lane = len(lanes) - 1
        lanes[lane] = t + d
        out.append(f'<audio id="aks{k}" src="{src}" data-start="{max(0, t):.3f}" data-duration="{d:.3f}" '
                   f'data-track-index="{track_base + lane}" data-volume="{db(lvl):.3f}"></audio>')
    return out


def MUSIC_CURVE_DEFAULT(dur, hook=3.0, drop=None, switch=None):
    """Her level shape: hook -10 dB, step to -16, then -21, fade over the last 4 s; optional dropout (t0, t1).
    Returns [(start, end, dB)]. switch: time where a 2nd track takes over (handle with two music() calls)."""
    fade = min(4.0, max(1.0, dur * .1))             # 3-5 s fade on real reels, shorter on tiny clips
    hook = min(hook, dur - fade)
    fade_at = dur - fade
    mid = min(max(hook + 4, dur * .45), fade_at)
    segs = [(0, hook, -10), (hook, mid, -16), (mid, fade_at, -21)]
    fade_steps = [-24, -28, -34, -45]
    step = fade / len(fade_steps)
    for i, s in enumerate(fade_steps):
        segs.append((fade_at + i * step, fade_at + (i + 1) * step, s))
    if switch:
        segs = [(a, min(b, switch), v) for a, b, v in segs if a < switch]
    if drop:
        t0, t1 = drop
        out = []
        for a, b, v in segs:
            if b <= t0 or a >= t1:
                out.append((a, b, v))
            else:
                if a < t0:
                    out.append((a, t0, v))
                if b > t1:
                    out.append((t1, b, v))
        segs = out
    return [(round(a, 3), round(b, 3), v) for a, b, v in segs if b - a > .02]


def music(path, curve, track_base=30, media_offset=0.0):
    """Music as stepped-volume <audio> segments that play continuously (media-start follows the cut time)."""
    out = []
    for k, (a, b, v) in enumerate(curve):
        out.append(f'<audio id="akm{track_base}-{k}" src="{path}" data-start="{a:.3f}" data-media-start="{a + media_offset:.3f}" '
                   f'data-duration="{b - a:.3f}" data-track-index="{track_base + (k % 2)}" data-volume="{db(v):.4f}"></audio>')
    return out
