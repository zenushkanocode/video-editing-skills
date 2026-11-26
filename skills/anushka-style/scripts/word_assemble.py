#!/usr/bin/env python3
"""Word-level take assembly: for every word of the target text, pick the latest clean take in which she is looking at
the camera, with as few cuts as possible. Writes spans.json for tight_cut.py.

Usage: PY word_assemble.py <target.txt> <offcam.npy> <words_a.json> [<words_b.json> ...] --out spans.json [--fps 30]

target.txt   the final script text exactly as she says it (one line per sentence)
offcam.npy   bool per source frame, True = not looking at the camera (gaze.swift + thresholds)
words_*.json transcripts: either a flat list [{text,start,end}] or chunks [{words:[...]}]; every list is a "stream"

Cost per word: off-camera frames inside the word (huge), being an older take than the last occurrence (small).
Cost per transition: a cut (medium). Contiguous words of one stream = no cut. Repeated words inside a take break
contiguity, so a repeat can never survive.
"""
import json
import re
import sys
from difflib import SequenceMatcher

import numpy as np

norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower().replace('soonicorn', 'sunicorn').replace('sonicon', 'sunicorn').replace('sunnicon', 'sunicorn'))


def load_streams(paths):
    streams = []
    for p in paths:
        d = json.load(open(p))
        if d and isinstance(d[0], dict) and 'words' in d[0]:
            for c in d:
                streams.append([w for w in c['words'] if norm(w['text'])])
        else:
            streams.append([w for w in d if norm(w['text'])])
    return [s for s in streams if s]


def main():
    args = sys.argv[1:]
    out = args[args.index('--out') + 1]
    fps = float(args[args.index('--fps') + 1]) if '--fps' in args else 30.0
    pos = [a for i, a in enumerate(args) if not a.startswith('--') and (i == 0 or not args[i - 1].startswith('--'))]
    target_p, off_p, word_ps = pos[0], pos[1], pos[2:]
    lines = [l.strip() for l in open(target_p) if l.strip()]
    T, line_of = [], []
    for li, l in enumerate(lines):
        for w in l.split():
            if norm(w):
                T.append(norm(w)); line_of.append(li)
    off = np.load(off_p).copy()
    k = 0
    while k < len(off):              # glance runs shorter than 3 frames (100 ms) are detector flicker or blinks
        if off[k]:
            j = k
            while j < len(off) and off[j]:
                j += 1
            if j - k < 3:
                off[k:j] = False
            k = j
        else:
            k += 1
    streams = load_streams(word_ps)

    # occurrences of each target word, aligned LINE BY LINE (a word can only come from a take of its own line)
    occ = [[] for _ in T]   # (start, end, stream, idx)
    starts = [i for i in range(len(T)) if i == 0 or line_of[i] != line_of[i - 1]] + [len(T)]
    for li in range(len(starts) - 1):
        a0, a1 = starts[li], starts[li + 1]
        LT = T[a0:a1]
        for si, s_ in enumerate(streams):
            sw = [norm(w['text']) for w in s_]
            pos = 0
            while pos < len(sw):   # every repeat of this line inside one transcript window counts as its own take
                blocks = [m for m in SequenceMatcher(None, LT, sw[pos:], autojunk=False).get_matching_blocks() if m.size]
                if sum(m.size for m in blocks) < max(min(3, len(LT)), .35 * len(LT)):
                    break   # this window holds no (further) take of this line
                last_b = pos
                for m in blocks:
                    if m.size < min(3, len(LT)):
                        continue
                    for k in range(m.size):
                        w = s_[pos + m.b + k]
                        occ[a0 + m.a + k].append((w['start'], w['end'], si, pos + m.b + k))
                    last_b = max(last_b, pos + m.b + m.size)
                if last_b == pos:
                    break
                # restart just after the first matched word so a later repeat can align from its own start
                pos = pos + blocks[0].b + 1
    # dedupe the same spoken word found by two transcripts (keep the first stream's timing)
    for i in range(len(T)):
        occ[i].sort()
        ded = []
        for o in occ[i]:
            if not ded or o[0] - ded[-1][0] > .15:
                ded.append(o)
        occ[i] = ded
    allstarts = np.array(sorted(w['start'] for st in streams for w in st))

    def between(p, o):   # any spoken word (in any transcript) starting strictly between two picked words?
        lo, hi = p[0] + .06, o[0] - .06
        return hi > lo and np.any((allstarts > lo) & (allstarts < hi) & (np.abs(allstarts - p[0]) > .06))

    missing = [i for i in range(len(T)) if not occ[i]]
    if missing:
        sys.exit('no take found for: ' + ' '.join(T[i] for i in missing))

    def offfrac(a, b, core=True):
        if core and b - a > .65:          # Whisper stretches word starts into the silence before them
            a = b - .6
        fa, fb = int(a * fps), max(int(a * fps) + 1, int(np.ceil(b * fps)))
        return float(off[fa:fb].mean()) if fb <= len(off) else 1.0

    def headfree(a, b):
        # a glance in the first <= 9 frames of a NEW clip is covered by a J-cut (previous shot held), so it is free
        f, n = int(a * fps), 0
        while f < len(off) and off[f] and n < 9:
            f += 1; n += 1
        return offfrac(a + n / fps, b) if a + n / fps < b else 0.0

    CUT, OFF, AGE = 14.0, 600.0, 0.6
    INF = 1e18
    cost = [[INF] * len(o) for o in occ]
    back = [[-1] * len(o) for o in occ]
    for k, o in enumerate(occ[0]):
        cost[0][k] = OFF * headfree(o[0], o[1]) + AGE * (len(occ[0]) - 1 - k)
    for i in range(1, len(T)):
        for k, o in enumerate(occ[i]):
            age = AGE * (len(occ[i]) - 1 - k)
            wc_cont = OFF * offfrac(o[0], o[1]) + age
            wc_cut = OFF * headfree(o[0], o[1]) + age
            best, bj, bw = INF, -1, 0
            for j, p in enumerate(occ[i - 1]):
                contiguous = -.12 <= o[0] - p[1] <= .9 and o[0] > p[0] and not between(p, o)   # next word, nothing in between
                c = cost[i - 1][j] + (wc_cont if contiguous else CUT + wc_cut)
                if c < best:
                    best, bj = c, j
            cost[i][k], back[i][k] = best, bj
    k = int(np.argmin(cost[-1]))
    pick = [None] * len(T)
    for i in range(len(T) - 1, -1, -1):
        pick[i] = occ[i][k]
        k = back[i][k]

    spans, cur = [], None
    for i, o in enumerate(pick):
        if cur and -.12 <= o[0] - cur['out'] <= .9 and o[0] > cur['in'] and not between((cur['lastw'], cur['out']), o):
            cur['out'], cur['last'], cur['stream'], cur['words'], cur['lastw'] = o[1], o[3], o[2], cur['words'] + [T[i]], o[0]
        else:
            if cur:
                spans.append(cur)
            s = streams[o[2]]
            prev_end = s[o[3] - 1]['end'] if o[3] > 0 else o[0] - 1
            cur = {'stream': o[2], 'first': o[3], 'last': o[3], 'in': o[0], 'out': o[1], 'words': [T[i]], 'lastw': o[0],
                   'lo': prev_end}
    spans.append(cur)
    res = []
    for n, sp in enumerate(spans):
        s = streams[sp['stream']]
        nxt = s[sp['last'] + 1]['start'] if sp['last'] + 1 < len(s) else sp['out'] + 1
        res.append({'id': f'w{n:02d}', 'in': round(sp['in'], 3), 'out': round(sp['out'], 3),
                    'lo': round(sp['lo'], 3), 'hi': round(nxt, 3), 'line': ' '.join(sp['words']),
                    'offcam': round(offfrac(sp['in'], sp['out'], core=False), 3)})
    json.dump(res, open(out, 'w'), indent=1)
    print(f'{len(T)} words -> {len(res)} spans; cost {float(np.min(cost[-1])):.1f}')
    for r in res:
        print(f"  {r['id']} {r['in']:7.2f}-{r['out']:7.2f} off {r['offcam']:.2f} | {r['line']}")


if __name__ == '__main__':
    main()
