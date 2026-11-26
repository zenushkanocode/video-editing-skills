#!/usr/bin/env python3
"""Rename + move classified inbox clips into their category folders and append the catalog.
Usage: PY broll_file.py decisions.json
decisions.json: [{"file": "IMG_1234.MOV", "category": "Cafe", "description": "...", "slug": "latte_laptop",
                  "shot": "medium", "people": "Anushka", "best": "2.0-6.5, 11-14", "tags": "coffee, window light"}]
Never deletes; name clashes get the next number."""
import csv
import datetime
import json
import os
import re
import sys

SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(SK, 'config.json')))
B = os.path.join(CFG['root'], '02_B-Roll')
INBOX = next((os.path.join(B, d) for d in sorted(os.listdir(B)) if d.startswith('_Inbox')), os.path.join(B, '_Inbox'))
pending = {p['file']: p for p in json.load(open(os.path.join(INBOX, '_pending.json')))}
dec = json.load(open(sys.argv[1]))
rows = []
for d in dec:
    f = d['file']
    src = os.path.join(INBOX, f)
    if not os.path.exists(src):
        print('missing, skipped:', f); continue
    cat = d['category'] if d['category'] in CFG['categories'] else 'Misc'
    meta = pending.get(f, {})
    date = (meta.get('recorded') or datetime.date.today().isoformat()).replace('-', '')
    slug = re.sub(r'[^a-z0-9]+', '_', d.get('slug', 'clip').lower()).strip('_')[:40] or 'clip'
    ext = os.path.splitext(f)[1].lower()
    os.makedirs(os.path.join(B, cat), exist_ok=True)
    n = 1
    while True:
        name = f'{cat}_{date}_{slug}_{n:02d}{ext}'
        dst = os.path.join(B, cat, name)
        if not os.path.exists(dst):
            break
        n += 1
    os.rename(src, dst)
    sh = meta.get('sheet')
    if sh and os.path.exists(sh):
        new_sh = os.path.join(os.path.dirname(sh), os.path.splitext(name)[0] + '.jpg')
        os.rename(sh, new_sh)
    rows.append([f'{cat}/{name}', cat, d.get('description', ''), d.get('shot', ''), d.get('people', ''), d.get('best', ''),
                 d.get('tags', ''), meta.get('duration_s', ''), meta.get('resolution', ''), meta.get('fps', ''),
                 meta.get('orientation', ''), meta.get('recorded', ''), datetime.date.today().isoformat()])
    print(f'{f} -> {cat}/{name}')
with open(os.path.join(B, '_catalog.csv'), 'a', newline='') as fh:
    csv.writer(fh).writerows(rows)
print(f'filed {len(rows)} clips; catalog updated')
