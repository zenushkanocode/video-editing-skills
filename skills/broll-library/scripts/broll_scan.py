#!/usr/bin/env python3
"""Scan 02_B-Roll/_Inbox: metadata + a 12-frame time-stamped contact sheet per video -> _Inbox/_pending.json.
Skips files that are still growing (syncing). Usage: PY broll_scan.py"""
import json
import os
import subprocess
import sys
import time

SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(SK, 'config.json')))
B = os.path.join(CFG['root'], '02_B-Roll')
INBOX = next((os.path.join(B, d) for d in sorted(os.listdir(B)) if d.startswith('_Inbox')), os.path.join(B, '_Inbox'))
SHEETS = os.path.join(B, '_contact_sheets')
FF, FP = '/opt/homebrew/bin/ffmpeg', '/opt/homebrew/bin/ffprobe'
VID = ('.mov', '.mp4', '.m4v', '.mkv', '.avi', '.mts', '.insv', '.webm')


def probe(p):
    r = subprocess.run([FP, '-v', 'error', '-show_entries',
                        'format=duration:format_tags=creation_time:stream=codec_type,width,height,r_frame_rate:stream_side_data=rotation',
                        '-of', 'json', p], capture_output=True, text=True)
    j = json.loads(r.stdout or '{}')
    v = next((s for s in j.get('streams', []) if s.get('codec_type') == 'video'), {})
    w, h = v.get('width', 0), v.get('height', 0)
    rot = abs(int(next((d.get('rotation', 0) for d in v.get('side_data_list', []) if 'rotation' in d), 0)))
    if rot in (90, 270):
        w, h = h, w
    num, den = (v.get('r_frame_rate', '0/1') + '/1').split('/')[:2]
    return {'duration_s': round(float(j.get('format', {}).get('duration', 0) or 0), 2), 'resolution': f'{w}x{h}',
            'fps': round(float(num) / float(den or 1), 2) if float(den or 1) else 0,
            'orientation': 'vertical' if h > w else 'horizontal' if w > h else 'square',
            'recorded': (j.get('format', {}).get('tags', {}) or {}).get('creation_time', '')[:10]}


def sheet(p, dur, out, n=12, cols=6):
    """12 evenly spaced frames, time-stamped, tiled 6x2 (Pillow)"""
    from PIL import Image, ImageDraw
    ts = [dur * (i + .5) / n for i in range(n)]
    ims = []
    for i, t in enumerate(ts):
        f = f'{out}.{i}.jpg'
        subprocess.run([FF, '-loglevel', 'error', '-y', '-ss', f'{t:.2f}', '-i', p, '-frames:v', '1', '-vf', 'scale=320:-2', f])
        if os.path.exists(f):
            im = Image.open(f).convert('RGB'); os.remove(f)
            d = ImageDraw.Draw(im); d.rectangle((0, 0, 64, 16), fill=(0, 0, 0)); d.text((3, 2), f'{t:.1f}s', fill=(255, 255, 0))
            ims.append(im)
    if not ims:
        return ts
    w, h = ims[0].size
    rows = (len(ims) + cols - 1) // cols
    sh = Image.new('RGB', (cols * w, rows * h), (16, 16, 16))
    for i, im in enumerate(ims):
        sh.paste(im.resize((w, h)), ((i % cols) * w, (i // cols) * h))
    sh.save(out, quality=82)
    return ts


def main():
    os.makedirs(SHEETS, exist_ok=True)
    files = [f for f in sorted(os.listdir(INBOX)) if f.lower().endswith(VID) and not f.startswith('.')]
    pending = []
    for f in files:
        p = os.path.join(INBOX, f)
        s1 = os.path.getsize(p); time.sleep(1); s2 = os.path.getsize(p)
        if s1 != s2 or s1 == 0:
            print('still syncing, skipped:', f); continue
        meta = probe(p)
        if not meta['duration_s']:
            os.makedirs(os.path.join(INBOX, '_problem'), exist_ok=True)
            os.rename(p, os.path.join(INBOX, '_problem', f)); print('unreadable -> _problem:', f); continue
        sh = os.path.join(SHEETS, os.path.splitext(f)[0] + '.jpg')
        sheet(p, meta['duration_s'], sh)
        pending.append({'file': f, 'sheet': sh, **meta})
        print(f"{f}: {meta['duration_s']}s {meta['resolution']} {meta['orientation']} -> {sh}")
    json.dump(pending, open(os.path.join(INBOX, '_pending.json'), 'w'), indent=1)
    print(f'{len(pending)} clips ready to classify; decisions go to broll_file.py')


if __name__ == '__main__':
    main()
