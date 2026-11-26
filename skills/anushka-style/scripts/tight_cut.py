#!/usr/bin/env python3
"""Zero-dead-air rough cut from a list of kept spans (her rule: no void, last take wins).

Usage:
  PY tight_cut.py <source_video> <audio16k.wav> <spans.json> <out.mp4> [--max-pause 0.08] [--preview]

spans.json: [{"id": "s1", "in": 12.31, "out": 18.92, "line": "..."}, ...]  (source seconds, in order)

1. Snaps every span's in/out to the real speech onset/offset in the waveform (Whisper word times drift into silence).
2. Splits spans at internal pauses longer than --max-pause and drops the silence, so nothing inside a take breathes either.
3. Renders with 6 ms audio fades at every join (no clicks), video hard cuts, writes <out>.segments.json.
"""
import json
import subprocess
import sys
import wave

import numpy as np

FF = '/opt/homebrew/bin/ffmpeg'
HOP = 0.01   # 10 ms analysis frames


def load_rms(wav):
    with wave.open(wav) as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    n = int(sr * HOP)
    frames = x[:len(x) // n * n].reshape(-1, n)
    rms = np.sqrt((frames ** 2).mean(1) + 1e-12)
    db = 20 * np.log10(rms)
    speech = np.percentile(db, 90)
    floor = np.percentile(db, 10)
    thr = max(floor + 12, speech - 24)          # adaptive voice threshold: breaths and room tone fall below it
    return db, thr


def voiced(db, thr, a, b):
    i0, i1 = max(0, int(a / HOP)), min(len(db), int(b / HOP))
    return np.where(db[i0:i1] > thr)[0] + i0


def snap(db, thr, a, b, pre=.02, post=.035, search=.25, lo=None, hi=None):
    """tighten [a, b] to the voiced region inside a slightly widened window, never crossing lo/hi
    (lo = end of the excluded word before, hi = start of the excluded word after: no repeat can leak in)"""
    wa = a - .05 if lo is None else max(a - .05, lo + .015)
    wb = b + search if hi is None else min(b + search, hi - .015)
    v = voiced(db, thr, wa, wb)
    if len(v) == 0:
        return a, b
    x, y = max(0, v[0] * HOP - pre), v[-1] * HOP + HOP + post
    if lo is not None:
        x = max(x, lo + .005)
    if hi is not None:
        y = min(y, hi - .005)
    return x, y


def trim_offcam(off, a, b, fps=30):
    """move a forward / b backward past frames where she is not looking at the camera"""
    fa, fb = int(round(a * fps)), int(round(b * fps))
    while fa < fb and fa < len(off) and off[fa]:
        fa += 1
    while fb > fa and fb - 1 < len(off) and off[fb - 1]:
        fb -= 1
    return max(a, fa / fps), min(b, fb / fps)


def split_pauses(db, thr, a, b, max_pause):
    """sub-spans of [a, b] with every silence longer than max_pause removed (keeps max_pause/2 each side)"""
    i0, i1 = int(a / HOP), int(b / HOP)
    on = db[i0:i1] > thr
    out, start, k, n = [], a, 0, len(on)
    gap_min = int(round(max(max_pause, .04) / HOP)) + 5   # any pause > ~0.1 s gets cut (her rule: no void at all)
    while k < n:
        if not on[k]:
            j = k
            while j < n and not on[j]:
                j += 1
            if j - k >= gap_min and k > 0 and j < n:
                keep = max_pause / 2
                out.append((start, i0 * HOP + k * HOP + keep))
                start = i0 * HOP + j * HOP - keep
            k = j
        else:
            k += 1
    out.append((start, b))
    out = [(x, y) for x, y in out if y - x > .08]            # breath / click blips are never kept
    total = sum(y - x for x, y in out)
    while len(out) > 1 and out[0][1] - out[0][0] < .12 and total > .4:   # stray blip before the first real word
        total -= out[0][1] - out[0][0]; out.pop(0)
    while len(out) > 1 and out[-1][1] - out[-1][0] < .12 and total > .4:  # stray blip after the last word
        total -= out[-1][1] - out[-1][0]; out.pop()
    return [(round(x, 3), round(y, 3)) for x, y in out]


def main():
    src, wav, spans_p, out = sys.argv[1:5]
    max_pause = float(sys.argv[sys.argv.index('--max-pause') + 1]) if '--max-pause' in sys.argv else .08
    preview = '--preview' in sys.argv
    db, thr = load_rms(wav)
    spans = json.load(open(spans_p))
    off = np.load(sys.argv[sys.argv.index('--offcam') + 1]) if '--offcam' in sys.argv else None
    segs = []
    for s in spans:
        a, b = snap(db, thr, s['in'], s['out'], lo=s.get('lo'), hi=s.get('hi'))
        if 'vfrom' in s:   # picture borrowed from another moment (clean eyes) under this audio; no pause split
            segs.append({'id': s['id'], 'in': a, 'out': b, 'vin': s['vfrom'], 'vout': s['vfrom'] + (b - a), 'fixed': True})
            continue
        for x, y in split_pauses(db, thr, a, b, max_pause):
            segs.append({'id': s['id'], 'in': x, 'out': y, 'vin': x, 'vout': y, 'fixed': bool(s.get('nofix')), 'locked': bool(s.get('nofix'))})
    fps, notes = 30.0, []
    if off is not None:
        # Gaze at the joins. Audio keeps every word; the PICTURE moves: a glance at the start of a clip is covered by
        # holding the previous clip a few frames longer (J-cut), a glance at the end by starting the next clip's
        # picture early (L-cut). Only if the neighbour is off-camera too are audio and picture trimmed together.
        is_off = lambda t0, t1: bool(off[int(round(t0 * fps)):max(int(round(t0 * fps)) + 1, int(round(t1 * fps)))].any())

        def run_len(t0, direction):
            f, n = int(round(t0 * fps)) if direction > 0 else int(round(t0 * fps)) - 1, 0
            while 0 <= f < len(off) and off[f] and n < 15:
                f += direction; n += 1
            return n / fps
        for k, s in enumerate(segs):
            if s.get('fixed'):
                continue
            head = run_len(s['vin'], +1)
            if head:
                prev = segs[k - 1] if k else None
                if prev and prev.get('locked'):
                    pass   # neighbour is locked in sync: never shift or freeze across it
                elif prev and not is_off(prev['vout'], prev['vout'] + head):
                    prev['vout'] += head; s['vin'] += head; notes.append(f"J-cut {s['id']} +{head:.2f}s")
                elif not voiced(db, thr, s['vin'], s['vin'] + head).size:
                    s['in'] = s['vin'] = s['vin'] + head; notes.append(f"trimmed head {s['id']} {head:.2f}s")
                else:   # never cut a spoken word: hold the first on-camera frame of this clip over the glance
                    s['vin'] += head; s['fh'] = s.get('fh', 0) + head
                    notes.append(f"HOLD first clean frame {s['id']} src {s['vin']:.2f}s for {head:.2f}s")
            tail = run_len(s['vout'], -1)
            if tail:
                nxt = segs[k + 1] if k + 1 < len(segs) else None
                if nxt and nxt.get('locked'):
                    pass
                elif nxt and not is_off(nxt['vin'] - tail, nxt['vin']):
                    s['vout'] -= tail; nxt['vin'] -= tail; notes.append(f"L-cut {s['id']} -{tail:.2f}s")
                elif not voiced(db, thr, s['vout'] - tail, s['vout']).size:
                    s['out'] = s['vout'] = s['vout'] - tail; notes.append(f"trimmed tail {s['id']} {tail:.2f}s")
                else:   # hold the last on-camera frame over the glance
                    s['vout'] -= tail; s['ft'] = s.get('ft', 0) + tail
                    notes.append(f"HOLD last clean frame {s['id']} src {s['vout']:.2f}s for {tail:.2f}s")
        # a clip that is off-camera for its whole length: show the nearest clean frame of a neighbour instead
        for k, s in enumerate(segs):
            if s['vout'] - s['vin'] < 1 / fps:
                d = s['out'] - s['in']
                src_t = segs[k + 1]['vin'] if k + 1 < len(segs) else segs[k - 1]['vout'] - 1 / fps
                s['vin'], s['vout'], s['fh'], s['ft'] = src_t, src_t + 1 / fps, 0, d - 1 / fps
                notes.append(f"HOLD neighbour frame {src_t:.2f}s over fully off-camera clip {s['id']} ({d:.2f}s)")
    segs = [s for s in segs if s['out'] - s['in'] > .05]
    # FRAME-LOCK: every piece is a whole number of frames; picture and sound are cut on the same frame boundaries.
    # (Audio cut to the millisecond + video cut to whole frames drifted up to 2 frames by the end: EIMR "glitches".)
    for s in segs:
        n = max(1, round((s['out'] - s['in']) * fps))
        s['in'] = round(s['in'] * fps) / fps
        s['out'] = s['in'] + n / fps
        fh, ft = round(s.get('fh', 0) * fps), round(s.get('ft', 0) * fps)
        s['fh'], s['ft'] = fh / fps, ft / fps
        s['fi'], s['fn'] = round(s['vin'] * fps), max(1, n - fh - ft)
        s['vin'], s['vout'] = s['fi'] / fps, (s['fi'] + s['fn']) / fps
    total = sum(s['out'] - s['in'] for s in segs)
    parts, vl, al = [], [], []
    for k, s in enumerate(segs):
        d = s['out'] - s['in']
        f = min(.006, d / 4)
        pad = ''
        if s.get('fh') or s.get('ft'):
            pad = f",tpad=start_duration={s.get('fh', 0):.3f}:start_mode=clone:stop_duration={s.get('ft', 0):.3f}:stop_mode=clone"
        parts.append(f"[0:v]trim=start_frame={s['fi']}:end_frame={s['fi'] + s['fn']},setpts=PTS-STARTPTS{pad}[v{k}];"
                     f"[0:a]atrim=start={s['in']:.6f}:end={s['out']:.6f},asetpts=PTS-STARTPTS,"
                     f"afade=t=in:d={f:.3f},afade=t=out:st={d - f:.3f}:d={f:.3f}[a{k}];")
        vl.append(f'[v{k}]'); al.append(f'[a{k}]')
    fc = (''.join(parts) + ''.join(vl) + f'concat=n={len(segs)}:v=1:a=0[v];'
          + ''.join(al) + f'concat=n={len(segs)}:v=0:a=1[a]')
    for n in notes:
        print('  ' + n)
    if preview:
        fc += ';[v]scale=720:-2[vo]'
        vmap, venc = '[vo]', ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23']
    else:
        vmap, venc = '[v]', ['-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-profile:v', 'high']
    script = out + '.filter.txt'
    open(script, 'w').write(fc)
    cmd = [FF, '-loglevel', 'error', '-y', '-i', src, '-/filter_complex', script, '-map', vmap, '-map', '[a]',
           *venc, '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True)
    json.dump(segs, open(out + '.segments.json', 'w'), indent=1)
    print(f'{len(spans)} spans -> {len(segs)} segments, {total:.2f}s, threshold {thr:.1f} dB -> {out}')


if __name__ == '__main__':
    main()
