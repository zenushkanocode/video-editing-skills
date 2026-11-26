#!/usr/bin/env python3
"""Precise words for retake-heavy footage: split the audio at EVERY silence (>= 70 ms), transcribe each voiced
island on its own, and snap every word boundary to the real energy dip. Whisper alone drifts ~150 ms, which is
enough to leave half of a restarted word in a cut.

Usage: PY islands.py <audio16k.wav> <out.json>
out.json: [{"start","end","words":[{"text","start","end"}]}] one entry per island, in time order
(the same chunk format word_assemble.py reads).
"""
import json
import re
import sys
import wave

import numpy as np
from faster_whisper import WhisperModel

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import tight_cut as T  # noqa: E402

HALLU = re.compile(r"thank(s)? (you )?for watching|see you (next|in the)|have a nice day|subscribe", re.I)

wav, outp = sys.argv[1:3]
db, thr = T.load_rms(wav)
on = db > thr
n = len(on)
isl, k = [], 0
while k < n:
    if on[k]:
        j = k
        while j < n and (on[j] or on[j:j + 7].any()):   # gaps under 70 ms stay inside the island
            j += 1
        if j - k >= 10:
            isl.append((k / 100, j / 100))
        k = j
    else:
        k += 1
with wave.open(wav) as w:
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
try:
    m = WhisperModel('medium.en', device='mps', compute_type='float16')
except Exception:
    m = WhisperModel('medium.en', device='cpu', compute_type='int8')


def dip(t, lo, hi):
    """lowest-energy 10 ms frame near t, within [lo, hi]"""
    a, b = int(max(lo, t - .08) * 100), int(min(hi, t + .08) * 100)
    if b <= a:
        return t
    return (a + int(np.argmin(db[a:b]))) / 100


out = []
for a, b in isl:
    a2, b2 = max(0, a - .04), b + .04
    z = np.zeros(int(.3 * sr), dtype=np.float32)       # pad with digital silence, never with neighbouring speech
    clip = np.concatenate([z, x[int(a2 * sr):int(b2 * sr)], z])
    ss, _ = m.transcribe(clip, word_timestamps=True, condition_on_previous_text=False)   # no prompt: it leaks on tiny clips
    a2 -= .3
    words = [w for s in ss for w in s.words if re.sub(r'[^a-z0-9]', '', w.word.lower())]
    text = ' '.join(w.word.strip() for w in words)
    if HALLU.search(text):
        words = [w for w in words if not HALLU.search(w.word)]
        cut = HALLU.search(text)
        keep = len(text[:cut.start()].split())
        words = words[:keep]
    ws = []
    for i, w in enumerate(words):
        s_, e_ = a2 + w.start, a2 + w.end
        ws.append({'text': w.word.strip(), 'start': s_, 'end': e_})
    # exact island edges; inner boundaries snapped to the energy dip between neighbouring words
    for i in range(len(ws)):
        if i == 0:
            ws[i]['start'] = a
        if i == len(ws) - 1:
            ws[i]['end'] = b
        if i > 0:
            t = dip((ws[i - 1]['end'] + ws[i]['start']) / 2, ws[i - 1]['start'] + .05, ws[i]['end'] - .05)
            ws[i - 1]['end'] = ws[i]['start'] = t
    for w in ws:
        w['start'], w['end'] = round(w['start'], 3), round(w['end'], 3)
    out.append({'start': a, 'end': b, 'words': ws})
    print(f"{a:7.2f}-{b:7.2f} | {' '.join(w['text'] for w in ws)}", flush=True)
json.dump(out, open(outp, 'w'), indent=1)
