#!/usr/bin/env python3
"""Audit a rough cut against her rules. Usage: PY audit_cut.py <cut.mp4> <offcam.npy> <target.txt> [--fps 30]
Needs <cut.mp4>.segments.json (written by tight_cut.py).
Reports: off-camera frames in the output (with output + source times), silences > 0.1 s, repeated words, and a
word diff against the target text. Exit code 1 if anything fails."""
import json
import re
import subprocess
import sys
from difflib import SequenceMatcher

import numpy as np
from faster_whisper import WhisperModel

cut, off_p, target_p = sys.argv[1:4]
fps = 30
off = np.load(off_p)
segs = json.load(open(cut + '.segments.json'))
fail = False

# 1. gaze on every output frame (runs >= 2 frames)
t, bad = 0.0, []
for s in segs:
    fa, fb = int(round(s.get('vin', s['in']) * fps)), int(round(s.get('vout', s['out']) * fps))
    run = None
    for f in range(fa, fb):
        o = f < len(off) and off[f]
        if o and run is None:
            run = f
        if (not o or f == fb - 1) and run is not None:
            end = f + (1 if o else 0)
            if end - run >= 2:
                bad.append((round(t + (run - fa) / fps, 2), round((end - run) / fps, 2), round(run / fps, 2), s['id']))
            run = None
    t += s.get('vout', s['out']) - s.get('vin', s['in'])
print(f'GAZE: {len(bad)} off-camera runs of 2+ frames' + ''.join(f'\n  out {a}s ({d}s) src {src}s {i}' for a, d, src, i in bad))
fail |= bool(bad)

# 2. silences
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', cut, '-af', 'silencedetect=noise=-45dB:d=0.1', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
gaps = re.findall(r'silence_start: ([\d.]+)', r)
print(f'GAPS > 0.1 s: {len(gaps)} {gaps}')
fail |= bool(gaps)

# 3. words: repeats + diff vs target
m = WhisperModel('medium.en', device='cpu', compute_type='int8')
ss, _ = m.transcribe(cut, word_timestamps=True, condition_on_previous_text=False)
words = [(w.word.strip(), w.start) for x in ss for w in x.words]
norm = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())
got = [norm(w) for w, _ in words if norm(w)]
reps = [(words[i][0], round(words[i][1], 2)) for i in range(1, len(words)) if norm(words[i][0]) and norm(words[i][0]) == norm(words[i - 1][0])]
print(f'REPEATED WORDS: {reps}')
fail |= bool(reps)
want = [norm(w) for w in open(target_p).read().split() if norm(w)]
diff = [(op, ' '.join(want[a:b]), ' '.join(got[c:d])) for op, a, b, c, d in SequenceMatcher(None, want, got, autojunk=False).get_opcodes() if op != 'equal']
print('DIFF vs target (Whisper spelling noise like soonicorn/sunicorn is expected):')
for d in diff:
    print('  ', d)
print('TRANSCRIPT:', ' '.join(w for w, _ in words))
print('RESULT:', 'FAIL' if fail else 'PASS')
sys.exit(1 if fail else 0)
