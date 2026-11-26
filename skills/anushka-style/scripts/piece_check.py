#!/usr/bin/env python3
"""Transcribe every piece of a cut on its own (whole-cut transcripts hide repeats) and find repeats at joins.

Usage: PY piece_check.py <audio16k.wav> <segments.json> [--json out.json]
Prints each piece's words with source times, then every join where the last 1-4 words of a piece are spoken again
at the start of the next piece (a restart inside a take). Exit 1 if any are found.
"""
import json
import re
import sys
import wave

import numpy as np
from faster_whisper import WhisperModel

norm = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())
wav, segp = sys.argv[1:3]
segs = json.load(open(segp))
with wave.open(wav) as w:
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
try:
    m = WhisperModel('medium.en', device='mps', compute_type='float16')
except Exception:
    m = WhisperModel('medium.en', device='cpu', compute_type='int8')
pieces = []
for s in segs:
    a, b = s['in'], s['out']
    pad = .25   # a little context so short pieces transcribe; words are kept only if mostly inside the piece
    ss, _ = m.transcribe(x[int(max(0, a - pad) * sr):int((b + pad) * sr)], word_timestamps=True,
                         condition_on_previous_text=False, initial_prompt='EIMR B-School, Soonicorn Fund.')
    ws = []
    for seg in ss:
        for w in seg.words:
            ws_, we_ = max(0, a - pad) + w.start, max(0, a - pad) + w.end
            inside = min(we_, b) - max(ws_, a)
            if inside > .5 * max(we_ - ws_, .05) and norm(w.word):
                ws.append({'text': w.word.strip(), 'start': round(ws_, 3), 'end': round(we_, 3)})
    pieces.append({'id': s['id'], 'in': a, 'out': b, 'words': ws})
    print(f"{s['id']} {a:7.2f}-{b:7.2f} | {' '.join(w['text'] for w in ws)}", flush=True)
bad = []
for p, q in zip(pieces, pieces[1:]):
    pw, qw = [norm(w['text']) for w in p['words']], [norm(w['text']) for w in q['words']]
    for n in range(min(4, len(pw), len(qw)), 0, -1):
        if pw[-n:] == qw[:n]:
            bad.append({'join_after': p['id'], 'src_end': p['out'], 'next_src_in': q['in'], 'words': pw[-n:],
                        'repeat_starts_at': p['words'][-n]['start']})
            break
print(f'\nREPEATS AT JOINS: {len(bad)}')
for b in bad:
    print('  ', b)
if '--json' in sys.argv:
    json.dump({'pieces': pieces, 'repeats': bad}, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1)
sys.exit(1 if bad else 0)
