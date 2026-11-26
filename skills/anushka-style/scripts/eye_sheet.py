#!/usr/bin/env python3
"""Contact sheet of enlarged EYE crops (from gaze.csv face boxes) for source time ranges, time-stamped, to judge
eye contact by eye rather than trusting the tracker.

Usage: PY eye_sheet.py <frames_dir> <gaze.csv> <out.jpg> <a1-b1> [<a2-b2> ...] [--every 2] [--cols 12]
"""
import csv
import sys

from PIL import Image, ImageDraw

frames, gz, outp = sys.argv[1:4]
args = sys.argv[4:]
every = int(args[args.index('--every') + 1]) if '--every' in args else 2
cols = int(args[args.index('--cols') + 1]) if '--cols' in args else 12
rngs = [tuple(map(float, a.split('-'))) for a in args if '-' in a and not a.startswith('--') and a[0].isdigit()]
R = list(csv.DictReader(open(gz)))
TW, TH = 260, 110
tiles = []
for a, b in rngs:
    for f in range(int(a * 30), int(b * 30) + 1, every):
        if f >= len(R):
            break
        r = R[f]
        im = Image.open(f'{frames}/f{f + 1:06d}.jpg')
        W, H = im.size
        if r['face'] == '1' and r['bw']:
            bx, by, bw, bh = (float(r[k]) for k in ('bx', 'by', 'bw', 'bh'))
            x0, x1 = bx * W, (bx + bw) * W
            ytop = (1 - by - bh) * H
            y0, y1 = ytop + .02 * bh * H, ytop + .40 * bh * H
            pad = .08 * bw * W
            crop = im.crop((int(x0 - pad), int(y0), int(x1 + pad), int(y1)))
        else:
            crop = im.crop((0, int(H * .15), W, int(H * .45)))
        crop = crop.resize((TW, TH))
        d = ImageDraw.Draw(crop)
        d.rectangle((0, 0, 58, 13), fill=(0, 0, 0))
        d.text((2, 1), f'{f / 30:.2f}', fill=(255, 255, 0))
        tiles.append(crop)
rows = (len(tiles) + cols - 1) // cols
sheet = Image.new('RGB', (cols * TW, max(1, rows) * TH), (20, 20, 20))
for i, t in enumerate(tiles):
    sheet.paste(t, ((i % cols) * TW, (i // cols) * TH))
sheet.save(outp, quality=85)
print(f'{len(tiles)} tiles -> {outp}')
