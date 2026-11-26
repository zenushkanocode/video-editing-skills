#!/usr/bin/env python3
"""Measure inspiration videos: cut times, cuts/sec, hook changes, loudness, a 16-frame sheet.
Usage: PY inspiration_scan.py <folder or file>  -> 01_Inspiration/_notes/<video>.json + .jpg (write the .md yourself)"""
import json
import os
import re
import subprocess
import sys

SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(SK, 'config.json')))
NOTES = os.path.join(CFG['root'], '01_Inspiration', '_notes')
FF, FP = '/opt/homebrew/bin/ffmpeg', '/opt/homebrew/bin/ffprobe'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from broll_scan import sheet  # noqa: E402

target = os.path.expanduser(sys.argv[1])
vids = [target] if os.path.isfile(target) else [os.path.join(dp, f) for dp, _, fs in os.walk(target) for f in fs
                                                   if f.lower().endswith(('.mp4', '.mov', '.m4v', '.webm')) and '_notes' not in dp]
os.makedirs(NOTES, exist_ok=True)
for v in sorted(vids):
    dur = float(subprocess.run([FP, '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v],
                               capture_output=True, text=True).stdout.strip() or 0)
    if not dur:
        continue
    r = subprocess.run([FF, '-hide_banner', '-i', v, '-vf', "select='gt(scene,0.28)',showinfo", '-an', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    cuts = [round(float(x), 2) for x in re.findall(r'pts_time:([\d.]+)', r)]
    lu = re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run([FF, '-hide_banner', '-i', v, '-af', 'ebur128', '-f', 'null', '-'],
                                                           capture_output=True, text=True).stderr)
    base = os.path.splitext(os.path.basename(v))[0]
    sheet(v, dur, os.path.join(NOTES, base + '.jpg'), n=16, cols=8)
    gaps = [b - a for a, b in zip([0] + cuts, cuts + [dur])]
    res = {'file': v, 'duration_s': round(dur, 2), 'cuts': cuts, 'cuts_per_sec': round(len(cuts) / dur, 2),
           'median_shot_s': round(sorted(gaps)[len(gaps) // 2], 2) if gaps else None,
           'changes_first_3s': sum(1 for c in cuts if c < 3), 'loudness_lufs': float(lu[-1]) if lu else None}
    json.dump(res, open(os.path.join(NOTES, base + '.json'), 'w'), indent=1)
    print(f"{base}: {dur:.1f}s, {len(cuts)} cuts ({res['cuts_per_sec']}/s), median shot {res['median_shot_s']}s, "
          f"hook changes {res['changes_first_3s']}, {res['loudness_lufs']} LUFS -> sheet {base}.jpg")
