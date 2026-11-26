---
name: cinematic-cuts
description: Cinematic masking edits for travel vlogs, montages and short films. Covers text behind the subject, silhouette fills, ghost trails, a person carried from one clip into the next, the world swapped behind someone, windows that open onto the next scene, panel slides, light leaks and a warm film grade, all rendered locally with AI subject mattes (no editing app needed). Also studies reference reels frame by frame and adds new techniques to the catalog. Use for "make a masking edit", "cinematic transitions", "edit this like <reference reel>", "travel montage", "vlog with masking", "study this reel", "/cinematic-cuts".
---

# Cinematic cuts

A skill for masking-transition montages and cinematic vlogs. It renders everything with
`scripts/cc.py`: numpy + Pillow compositing, ffmpeg for input and output, and video-edit's HyperFrames
background remover for subject mattes. You don't need DaVinci, CapCut or After Effects. If DaVinci Resolve is
installed, a `davinci-resolve` MCP server is an optional path if you want to hand-finish in Resolve, but it is never
required.

`PY = ~/.claude/skills/video-edit/.venv/bin/python` (has numpy and Pillow; video-edit setup must have run).
`CC = ~/.claude/skills/cinematic-cuts/scripts/cc.py`

Read before planning: `references/effects.md` (every effect, its params and taste rules) and
`references/studies.md` (references already studied: reuse their timing and choices).

## Mode A: study a reference reel
1. Download it into its own empty folder in the scratchpad: `yt-dlp -o "ref.%(ext)s" --write-info-json <url>`.
2. Probe it (duration, fps), extract frames at 4–8fps, find scene cuts (`select='gt(scene,0.25)'`), and tile
   contact sheets. Look at the sheets, then crop key moments at full res to read the technique.
3. Write a time-coded table mapping each moment to an engine effect name (or "gap"), plus the wrapper, rhythm,
   grade, type, hook and the footage it needs. Append it to `references/studies.md` as the next numbered entry.
4. If a technique is a gap and has shown up in two or more studies, implement it in `cc.py` (a new `fx` or
   transition type), add a row to `effects.md`, and test it on real footage before saying it exists.
Never reuse the reference's footage, music or exact sequence in an edit. Borrow the techniques and the format.

## Mode B: make an edit
1. **Footage.** Clips live in `~/Downloads`, the B-roll library (`broll-library` skill and its
   `_catalog.csv`), or a folder the user names. Look at every clip (frames or sheets) and note the person's size in
   frame, the motion, and any frames or vehicles (doors, windows, trains, screens) that can carry a mask.
2. **Plan on paper first.** Pick the music beat grid if there is a track (onsets with ffmpeg `ebur128` or by
   ear from the waveform). Write a shot list: clip, in point, duration, effect, and *why* that effect fits that cut
   (see the taste rules). Show it to the user when the edit is longer than ~15s or the choices aren't obvious.
3. **Prep** each used shot to a short vertical file: `PY CC prep <src> work/s03.mp4 --start 12.4 --dur 2.5
   [--focus 0.3]`. `focus` moves the 9:16 crop across landscape footage (0 left, 1 right). Keep the file only a
   little longer than you'll use, because matting time is proportional to length.
4. **Matte** only the shots whose effects need it (see the ✔ column in effects.md): `PY CC matte work/s03.mp4`.
   It runs at ~2.7 fps on an Apple Silicon Mac, so run several in the background, one after another, not in parallel.
5. **Write `plan.json`** next to the shots (format in `references/plan-format.md`) and render a half-res preview
   first: `PY CC render work/plan.json --preview`. Then make a sheet: `PY CC sheet work/preview_x.mp4 --fps 6`.
6. **Check every masking moment frame by frame** before full res. Look for: matte holes or halos on hair and
   hands, text readable and not covering the face, subject not cropped at the frame edge during slides,
   transitions landing on beats, nothing important in the Reels UI zones (top ~12%, bottom ~20%, right ~15%).
   Fix by changing in points, durations, the `focus` crop or the effect choice. Don't ship a visible matte error;
   swap that moment to `rect_reveal`/`shape_reveal`/`leak` instead.
7. **Final render** without `--preview`, then optionally `wrap` it onto a laptop or phone screen for the "POV"
   format. Save renders to `edits/<slug>/renders/`.
8. Pair with `anushka-style` for the creator's voice (hook caption, comment-keyword CTA) and with its SFX folder
   (`assets/sfx`: whoosh on whips and panels, shutter on the REC pip, impact on text-behind).

## Known limits (say so honestly)
- AI mattes struggle with motion blur, tiny or far-away people, several overlapping people, and hair against busy
  backgrounds. The laptop or phone wrapper hides small errors.
- `shape_reveal` boxes are static. A moving window (a car driving) needs a box that matches a calm stretch of the
  shot, or a hand-tracked mask in Resolve.
- Rendering is CPU numpy: ~2–3 frames per second at full res (a 7s reel takes ~100s) and ~12 fps in `--preview`.
  Fine for reels, slow for multi-minute films.
  For long films, render masking moments as short segments and assemble them with plain cuts in ffmpeg.
