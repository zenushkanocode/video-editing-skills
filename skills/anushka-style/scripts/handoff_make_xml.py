"""Hand-off package builder. Set these env vars first:
  HANDOFF_EDIT     the edit folder (contains work/index_full.html and renders/layers/)
  HANDOFF_PKG      where to write the package
  HANDOFF_CAMERA   the camera original clip
  HANDOFF_FINAL    the final render
  HANDOFF_SEGMENTS the rough cut's .segments.json"""
"""Build the hand-off package: Media/ + FCP7 XML timeline (Premiere Pro, DaVinci Resolve, Final Cut via XML) + SRT.
Everything is read from the finished edit (work/index_full.html), so the timeline matches the final render."""
import html as H
import json
import os
import re
import shutil
import sys
import subprocess
from urllib.parse import quote

def env(k):
    v = os.environ.get(k)
    if not v:
        sys.exit(f'set {k} first (see the docstring)')
    return os.path.expanduser(v)


E = env('HANDOFF_EDIT')
PKG = env('HANDOFF_PKG')
MED = f'{PKG}/Media'
FPS = 30
FP = shutil.which('ffprobe') or 'ffprobe'
os.makedirs(f'{MED}/SFX', exist_ok=True)

doc = open(f'{E}/work/index_full.html', encoding='utf-8').read()
DUR = float(re.search(r'id="root"[^>]*data-duration="([\d.]+)"', doc).group(1))
NF = round(DUR * FPS)
audio = []
for m in re.finditer(r'<audio ([^>]*)></audio>', doc):
    a = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
    audio.append({'id': a['id'], 'src': H.unescape(a['src']), 'start': float(a['data-start']),
                  'mstart': float(a.get('data-media-start', 0)), 'dur': float(a['data-duration']),
                  'vol': float(a.get('data-volume', 1)), 'track': int(a.get('data-track-index', 0))})


def dur_of(p):
    return float(subprocess.run([FP, '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout.strip() or 0)


def safe(name):
    base, ext = os.path.splitext(name)
    return re.sub(r'[^A-Za-z0-9]+', '_', base).strip('_') + ext


def place(src, sub='', wav=False, name=None):
    """copy a media file into the package (audio as 48k stereo 24-bit WAV, safe names); return its package path"""
    s = src if os.path.isabs(src) else os.path.join(E, src)
    nm = safe(name or os.path.basename(s))
    if wav:
        nm = os.path.splitext(nm)[0] + '.wav'
    os.makedirs(os.path.join(MED, sub), exist_ok=True)
    dst = os.path.join(MED, sub, nm)
    if not os.path.exists(dst):
        if wav:
            subprocess.run(['/opt/homebrew/bin/ffmpeg', '-loglevel', 'error', '-y', '-i', s, '-vn', '-ac', '2', '-ar', '48000',
                            '-c:a', 'pcm_s24le', dst], check=True)
        else:
            shutil.copy2(s, dst)
    return dst


files, fid = {}, [0]


def file_xml(path, kind):
    if path in files:
        return f'<file id="{files[path]}"/>'
    fid[0] += 1
    files[path] = f'file-{fid[0]}'
    d = round(dur_of(path) * FPS)
    url = 'file://localhost' + quote(path)
    media = ''
    if kind in ('video', 'av'):
        media += f'<video><samplecharacteristics><rate><timebase>{FPS}</timebase><ntsc>FALSE</ntsc></rate><width>1080</width><height>1920</height></samplecharacteristics></video>'
    if kind in ('audio', 'av'):
        media += '<audio><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics><channelcount>2</channelcount></audio>'
    return (f'<file id="{files[path]}"><name>{H.escape(os.path.basename(path))}</name><pathurl>{url}</pathurl>'
            f'<rate><timebase>{FPS}</timebase><ntsc>FALSE</ntsc></rate><duration>{d}</duration><media>{media}</media></file>')


cid = [0]


def clip(path, kind, start, end, in_f, name=None, vol=None, enabled=True, track_kind='video'):
    cid[0] += 1
    lvl = ''
    if vol is not None:
        lvl = ('<filter><effect><name>Audio Levels</name><effectid>audiolevels</effectid><effectcategory>audiolevels</effectcategory>'
               f'<effecttype>audiolevels</effecttype><mediatype>audio</mediatype><parameter><parameterid>level</parameterid>'
               f'<name>Level</name><valuemin>0</valuemin><valuemax>3.98109</valuemax><value>{vol:.5f}</value></parameter></effect></filter>')
    link = '' if track_kind == 'video' else '<sourcetrack><mediatype>audio</mediatype><trackindex>1</trackindex></sourcetrack>'
    return (f'<clipitem id="clip-{cid[0]}"><name>{H.escape(name or os.path.basename(path))}</name><enabled>{"TRUE" if enabled else "FALSE"}</enabled>'
            f'<duration>{end - start}</duration><rate><timebase>{FPS}</timebase><ntsc>FALSE</ntsc></rate>'
            f'<start>{start}</start><end>{end}</end><in>{in_f}</in><out>{in_f + end - start}</out>'
            f'{file_xml(path, kind)}{link}{lvl}</clipitem>')


# ---------------- media
src = place(env('HANDOFF_CAMERA'))
ref = place(env('HANDOFF_FINAL'))
lay1 = place(f'{E}/renders/layers/V1_video_zooms_grade_no_text.mp4', 'Layers')
lay2 = place(f'{E}/renders/layers/V2_graphics_transparent.mov', 'Layers')
cuts = json.load(open(env('HANDOFF_SEGMENTS')))
v1, t = [], 0
for c in cuts:                       # every edit point of the final cut, frame-accurate, from the camera original
    n = round((c['out'] - c['in']) * FPS)
    v1.append(clip(src, 'av', t, t + n, round(c['vin'] * FPS) - round(c.get('fh', 0) * FPS), f"Cut {c['id']} (camera original)", enabled=False))
    t += n
vtracks = [[clip(lay1, 'video', 0, NF, 0, 'V1 VIDEO: cuts + zooms + colour grade (no text)')],
           [clip(lay2, 'video', 0, NF, 0, 'V2 GRAPHICS: captions, words behind head, EIMR card, flashes (transparent)')],
           v1,
           [clip(ref, 'av', 0, NF, 0, 'FINAL EXPORT v6 (reference, off)', enabled=False)]]

# ---------------- audio
atracks = {}
for a in audio:
    if a['id'] == 'vox':
        p, name, t = place(a['src'], 'Audio', True, 'A1_Voice_EIMR_fixed.wav'), 'Voice (EIMR fix included)', 1
    elif 'music' in a['src']:
        p, name, t = place(a['src'], 'Audio', True, 'A2_Music_Loser_Instrumental.wav'), 'Music: Tame Impala - Loser (Instrumental)', 2
    else:
        p, name, t = place(a['src'], 'Audio/SFX', True), 'SFX ' + os.path.splitext(os.path.basename(a['src']))[0], 3 + (a['track'] - 10)
    s = round(a['start'] * FPS)
    e = min(NF, s + max(1, round(a['dur'] * FPS)))
    atracks.setdefault(t, []).append(clip(p, 'audio', s, e, round(a['mstart'] * FPS), name, a['vol'], track_kind='audio'))

cam = []
t0 = 0
for c in cuts:
    n = round((c['out'] - c['in']) * FPS)
    cam.append(clip(src, 'av', t0, t0 + n, round(c['in'] * FPS), f"Camera audio {c['id']}", 1.0, enabled=False, track_kind='audio'))
    t0 += n
mix = f'{MED}/Audio/FINAL_MIX_v6.wav'
atracks[90] = cam
atracks[91] = [clip(mix, 'audio', 0, NF, 0, 'FINAL MIX v6 (reference, off)', 1.0, enabled=False, track_kind='audio')]
vx = ''.join(f'<track>{"".join(c)}<enabled>TRUE</enabled><locked>FALSE</locked></track>' for c in vtracks)
ax = ''.join(f'<track>{"".join(atracks[k])}<enabled>TRUE</enabled><locked>FALSE</locked><outputchannelindex>1</outputchannelindex></track>'
             for k in sorted(atracks))
xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE xmeml>
<xmeml version="4"><sequence id="sequence-1"><name>EIMR x Anushka - final v6 (layered)</name><duration>{NF}</duration>
<rate><timebase>{FPS}</timebase><ntsc>FALSE</ntsc></rate>
<timecode><rate><timebase>{FPS}</timebase><ntsc>FALSE</ntsc></rate><string>00:00:00:00</string><frame>0</frame><displayformat>NDF</displayformat></timecode>
<media><video><format><samplecharacteristics><rate><timebase>{FPS}</timebase><ntsc>FALSE</ntsc></rate><width>1080</width><height>1920</height>
<anamorphic>FALSE</anamorphic><pixelaspectratio>square</pixelaspectratio><fielddominance>none</fielddominance></samplecharacteristics></format>{vx}</video>
<audio><format><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics></format>{ax}</audio></media></sequence></xmeml>'''
open(f'{PKG}/EIMR_Anushka_v6_Premiere_Resolve.xml', 'w', encoding='utf-8').write(xml)

# ---------------- captions as SRT (editable text)
cap = json.load(open(f'{E}/captions.json'))


def ts(t):
    ms = int(round(t * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


srt = [f"{i}\n{ts(p['start'])} --> {ts(min(p['end'], DUR))}\n{' '.join(w['text'] for w in p['words'])}\n"
       for i, p in enumerate(cap['phrases'], 1)]
open(f'{PKG}/EIMR_captions_word_by_word.srt', 'w', encoding='utf-8').write('\n'.join(srt))
print('xml written; video tracks', len(vtracks), 'audio tracks', len(atracks), 'clips', cid[0], 'files', len(files))
