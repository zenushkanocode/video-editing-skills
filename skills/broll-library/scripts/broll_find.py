#!/usr/bin/env python3
"""Search the B-roll catalog. Usage: PY broll_find.py "cafe laptop morning" [--vertical]"""
import csv
import json
import os
import sys

SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(SK, 'config.json')))
words = [w.lower() for w in sys.argv[1].split()]
vert = '--vertical' in sys.argv
rows = list(csv.DictReader(open(os.path.join(CFG['root'], '02_B-Roll', '_catalog.csv'))))
hits = []
for r in rows:
    text = ' '.join([r['category'], r['description'], r['tags'], r['shot'], r['people']]).lower()
    score = sum(w in text for w in words)
    if score and (not vert or r['orientation'] == 'vertical'):
        hits.append((score, r))
for s, r in sorted(hits, key=lambda x: -x[0])[:20]:
    print(f"[{s}] {r['file']} | {r['description']} | best {r['best']} | {r['shot']} | {r['duration_s']}s {r['orientation']}")
print(f'{len(hits)} matches')
