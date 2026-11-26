"""Stems for the hand-off package. Set HANDOFF_EDIT (edit folder) and HANDOFF_PKG (package folder) first."""
"""Music-only and SFX-only stems (48k stereo WAV, full reel length) from the finished edit's audio placements."""
import html as H, re, subprocess, os
E = os.path.expanduser(os.environ['HANDOFF_EDIT'])
OUT = os.path.join(os.path.expanduser(os.environ['HANDOFF_PKG']), 'Media', 'Audio', 'Stems')
os.makedirs(OUT, exist_ok=True)
doc = open(f'{E}/work/index_full.html', encoding='utf-8').read()
DUR = float(re.search(r'id="root"[^>]*data-duration="([\d.]+)"', doc).group(1))
tags = [dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1))) for m in re.finditer(r'<audio ([^>]*)></audio>', doc)]
groups = {'Music_only': [t for t in tags if 'music' in t['src']],
          'SFX_only': [t for t in tags if t['id'] != 'vox' and 'music' not in t['src']]}
for name, g in groups.items():
    args, parts = [], []
    for i, t in enumerate(g):
        src = H.unescape(t['src']); src = src if os.path.isabs(src) else os.path.join(E, src)
        args += ['-i', src]
        ms, d, st, v = float(t.get('data-media-start', 0)), float(t['data-duration']), float(t['data-start']), float(t.get('data-volume', 1))
        dl = int(round(st * 1000))
        parts.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim={ms:.3f}:{ms + d:.3f},asetpts=PTS-STARTPTS,volume={v:.5f},adelay={dl}|{dl}[s{i}]")
    fc = ';'.join(parts) + ';' + ''.join(f'[s{i}]' for i in range(len(g))) + f'amix=inputs={len(g)}:normalize=0:dropout_transition=0,apad=whole_dur={DUR:.3f},atrim=0:{DUR:.3f}[o]'
    subprocess.run(['/opt/homebrew/bin/ffmpeg', '-loglevel', 'error', '-y', *args, '-filter_complex', fc, '-map', '[o]', '-c:a', 'pcm_s24le', f'{OUT}/{name}.wav'], check=True)
    print(name, len(g), 'clips ->', f'{OUT}/{name}.wav')
