---
name: anushka-style
description: "Edits talking-head Instagram reels in Anushka's own house style, reverse-engineered from her Premiere Pro projects (Swiggy, NeoSapien, Antimattr, POP, Home Essentials, LIT School): word-by-word Helvetica Bold kinetic captions with giant emphasis words, 1.5-2s jump-cut rhythm with punch-in zooms, white flash frames, dense UI-click sound design, popular hip-hop/indie instrumentals ducked in steps, and her founder-voice script structure (credential hook, case study, 'the lesson I'd take for my own startup', comment-keyword CTA). Use for: 'edit this in my style', 'make it look like my usual reels', '/anushka-style', writing or tightening a reel script in her voice, or as the look for /video-edit."
---

# /anushka-style

Anushka's editing style as rules with numbers, measured from 7 of her real Premiere projects (1,500+ caption
layers, 700+ sound effects, every music keyframe). Use it three ways:

1. **Full edit (default):** run the `/video-edit` pipeline (`~/.claude/skills/video-edit`) for intake, take
   picking, assembly, transcription, cutout and render, but build every section with THIS look instead of
   bold / cool girl / cool dude. `scripts/anushka_look.py` gives you drop-in caption, flash, zoom, grade and audio
   code for that template's `build.py`.
2. **Script help:** write or tighten a script in her voice with `references/writing.md`.
3. **Premiere hand-off:** when she wants to finish in Premiere herself, output an edit plan (EDL + caption sheet +
   SFX/music cue list) using the same numbers, so she can build it in Premiere.

Read before building: `references/style-spec.md` (all visual numbers), `references/sound.md` (music + SFX),
`references/writing.md` (script and flow). `references/evidence.md` has the per-project measurements in case
a rule needs checking.

`SK` = this skill's folder (`~/.claude/skills/anushka-style`). `VE` = `~/.claude/skills/video-edit`.
`PY` = the python in `VE/.platform.json` (`python` key). Run scripts with it.

**READ FIRST: `references/lessons-eimr.md`.** The EIMR edit took ~10 rounds; every failure there is now a check below.

## PRE-DELIVERY GATE (run ALL before saying anything is ready; report the numbers, not "looks good")
Rough cut / any cut:
- [ ] `piece_check.py` on the output segments: **0 repeats at joins**; every piece transcribed on its own.
- [ ] silencedetect -45 dB / 0.1 s: **0 gaps**. freezedetect n=0.0005 d=0.1: **0 freezes** (blink-covered holds included).
- [ ] Per segment **picture frames == sound frames**; video duration == audio duration (frame lock).
- [ ] `gaze` + `eye_sheet.py` on the OUTPUT frames: no look-down/sideways >= 5 frames; view the crops yourself.
- [ ] Brand names transcribed **unprompted**, letter order matches the script (flag mismatches to her before editing).
- [ ] Every in-point checked for a clipped first syllable (energy 0.2 s before the cut).
Full edit, additionally:
- [ ] Snapshots with `--safe` at every hero word + 10 moments: captions below the chin, inside the safe zone, no pill supers.
- [ ] First frame sharp. No boxed labels. Hero words readable (bottom ~25% behind the head only).
- [ ] Person layer never re-mapped from an older cutout; if the cut changed, re-run the cutout.
- [ ] Loudness about -12 to -14 LUFS, peak <= -1 dBTP; voice from 48 kHz source.
- [ ] Render: layers with `-g 30`, `NODE_OPTIONS=--max-old-space-size=8192`; verify the file exists and plays.
Only then: phone copy + full file + the hand-off package.

## Hand-off package (ship with every final, unasked)
`<Project>_COMPLETE.zip`: FCP7 XML (Premiere/Resolve/FCP) with V1 video (cuts+zooms+grade, no text), V2 graphics
ProRes 4444 alpha (`MODE=plate` / `MODE=overlay` in build.py), V3 camera cuts (off), V4 final (off); A1 voice,
A2 music (volume steps as clips), A3+ every SFX clip, camera audio (off), full mix (off); stems (voice/music/SFX);
.srt captions; Extras; Source_Project; READ_ME_FIRST. All media names `[A-Za-z0-9_]`, audio 48 kHz stereo WAV.
Verify: unzip -t, every XML path exists inside the zip. Generators: `SK/scripts/handoff_make_xml.py` + `handoff_make_stems.py` (templates; set paths first).
Files > 10 MB go to Drive via Google Drive for Desktop (tools cannot upload them).

## The style in 12 lines (memorise; details in the references)
1. **Hard cuts only.** Across 7 projects there are zero transitions. Energy comes from cuts, zooms, flashes and sound.
2. **Rhythm:** something changes on screen every ~1.6-2.0 s (median A-roll clip 1.6-2.6 s). Case-study/explainer
   pieces can relax to ~3 s; the hook never does.
3. **Jump cuts alternate framing:** consecutive takes alternate 100% and a 4K punch-in (105-157%, typically 120-150%).
4. **Push-ins on emphasis:** 100 → 110/112/120/122% over 0.4-0.6 s; sometimes zoom-in, hold, back out (100→122→122→100).
5. **Captions = one word at a time,** in sync with speech (78-93% of caption moments are a single word; 2-3 word
   builds for tight chunks like "mutual funds", "35K a month"). Average word on screen 0.27-0.43 s, no gaps.
6. **Type:** Helvetica Bold, white, tight tracking, soft black drop shadow, centred around 55-60% of frame height.
   Base size ≈ 100-115 px at 1080×1920.
7. **Emphasis words** (numbers, money, brand names, the key noun of the sentence) scale to 120-160%, hook hero words to
   200-300%+, move up into the head/upper zone, and blur-in. 15-30% of words get emphasis. One display accent font
   (VictoryStriker) on 1-3 words per section.
8. **White flash frames** (3-6 frames) at section changes and reveals, always paired with a camera-shutter/flash SFX.
9. **Nested inserts:** short punched-in shot + stacked 3-8 word build, zoom-punched as a unit (130-135% → 100% in ~0.45 s,
   motion blur). Logos/app icons/screenshots pop in staggered by ~0.3 s; cutout PNGs of people/logos get a white sticker border.
10. **Grade:** clean, slightly cool, muted (saturation 70%), deeper blacks, softened whites, light vignette.
11. **Sound:** dense UI sound design (30-190 SFX/min, ~85% land within 120 ms of a visual event): clicks on word pops,
    whooshes on zooms/inserts, shutter on flashes, impact/bone-crack on the hook, glitch for tech, cash for money.
12. **Music:** one popular instrumental (Kendrick, Kanye, Tame Impala, Eminem, Tyler, The Weeknd, Girlfriends...),
    hook at -10 dB then stepped down under the voice (-15/-18 → -20/-28 dB), a 1-3 s dropout on a punch line,
    a song switch when the brand/product section starts, fade out at the end.

## Workflow (full edit)

### 0. Setup check
- `VE/config.json` and `VE/.platform.json` exist and setup is READY (else run /video-edit Step 0 first).
- Fonts: Helvetica Bold renders from macOS system fonts in HyperFrames (Chrome). If `SK/assets/fonts/VictoryStriker*.otf|ttf`
  is missing, the accent words fall back to Inter Tight 900 italic-ish caps; tell her once that dropping the font file
  there restores the real accent.
- SFX: `SK/assets/sfx/` holds her own sound palette if she has added it (see `references/sound.md` for the names to
  map). Otherwise use the template's six sounds (`VE/assets/template/assets/sfx`) with the mapping in sound.md.

### 1. Script and structure
Read the transcript. Identify: hook (first sentence), credential line, section markers ("Starting with",
"Then comes", "Next comes", "And now comes"), the brand/product moment, the lesson line, the CTA keyword.
If she asks for script help, apply `references/writing.md`. Post a one-screen outline (section → time → treatment).

### 2. Cut (via /video-edit steps 1-4)
- Last clean take of every line; trim to 0.05 s before the first word and kill dead air (she leaves none).
- Fill `zoom` in the EDL so consecutive segments alternate 1.0 and 1.25-1.5 (from 4K). Hook segments: punch harder.
- Section changes get their own cut even mid-take.
- Aim for the rhythm in line 2 above; count changes per second in the hook (first 5 s: 3-7 visual changes).

### Rough cut only (her hard rules)
- **Zero dead space.** Not even a fraction of a second of silence between or inside lines; a slight overlap into
  the next sentence is fine, a gap never is. Verify: `ffmpeg -i cut.mp4 -af silencedetect=noise=-45dB:d=0.1 -f null -`
  must report nothing.
- **Last take wins** for every retaken word, phrase or sentence, across the whole script.
- **Eyes on the lens, always.** Any frame where she looks at the laptop or sideways is cut at that frame.
- **What went wrong on EIMR (do not repeat):** whole-file and sentence-window transcripts silently merge her fast
  restarts ("ideas to | to build", "And a | a dream", "And this is what me… And this is what makes"), Whisper word
  times drift ~150 ms, and a single whole-cut transcript of the finished video hides repeats too. Her laptop looks
  are mostly DOWNWARD (eyelids drop), which pupil left/right never sees. Three rounds were rejected for this.
- Pipeline (all in `SK/scripts`, run in the project's `work/` folder):
  1. Audio: `ffmpeg -i <src> -vn -ac 1 -ar 16000 audio.wav`. Frames: `ffmpeg -i <src> -vf scale=540:-2 -q:v 4 frames/f%06d.jpg`.
  2. Gaze: build once `swiftc -O gaze.swift -o gaze` (Apple Vision, no installs), `./gaze frames > gaze.csv`
     (yaw, pupils, face box, eye OPENNESS). Off-camera = no face / yaw -90 / pupil_x < 0.41 or > 0.61 (3+ frames)
     OR openness < 0.70 x its own 70th percentile over +-2 s for 5+ frames (= looking down; 3-4 frames = a blink,
     keep). For join decisions use the stricter edge map (3+ frames). Verify with `eye_sheet.py` (enlarged,
     time-stamped eye crops): never trust thumbnails or the numbers alone.
  3. `PY islands.py audio.wav islands.json`: split at EVERY silence >= 70 ms, transcribe each island alone
     (silence-padded, no prompt), word edges snapped to energy dips. This is the only transcript that shows every
     restart. Ignore one-word garbage on tiny islands ("Fuck." was "for").
  4. Read the island list against the script and HAND-PICK the islands of the last clean take of each line (skip
     restart islands). If a pick has a mid-line glance, use the previous complete take, or combine at a word edge
     (e.g. "And if you think that" + "everything is fine…"). Prefer the brief's exact wording when a take has it.
     Write `spans.json` with tight `lo`/`hi` bounds at the neighbouring word edges so nothing leaks in.
     (`word_assemble.py` can draft this automatically from `islands.json`, but always review it by hand.)
  5. `PY tight_cut.py <src> audio.wav spans.json <out.mp4> --max-pause 0.05 --offcam edgeoff.npy [--preview]`:
     snaps to speech, removes every pause, covers glances at joins with J/L-cuts, else holds the nearest
     on-camera frame (tpad clone) over a glance at a clip edge; never cuts a spoken word.
     A restart can hide inside one island when she barely breathes (EIMR "…making it, and a dream of making it
     big" had a 60 ms dip): any island whose Whisper times stretch one word > 0.6 s, or that is longer than its
     words need, gets split at dips >= 40 ms and re-transcribed. When every take of a phrase has a glance, keep
     the audio and give that span `"vfrom": <src time>` so its PICTURE comes from a moment of the same setup where
     she looks at the lens (a jump-cut read; ~1 s of lip mismatch at most). Tell her when you do this.
  6. Verify on the OUTPUT: `piece_check.py audio.wav <out>.segments.json` (each piece transcribed alone, 0 repeats
     at joins), silencedetect (0 gaps), and run `gaze` + `eye_sheet.py` on the output's own frames. Report any
     glance that could not be removed with its output time and why (e.g. no clean take; covered by a planned overlay).
- Brand briefs often mark a section as removable (e.g. a scholarship line): export a version with and without it.

### 3. Captions
```bash
PY SK/scripts/caption_plan.py <project> [--hero "word1,word2"] [--accent "word"] [--emph "brand,keyword"]
```
Reads `<project>/words.json` (from video-edit's transcribe_cut.py), writes `<project>/captions.json`: phrases,
per-word size tier (base / emph / hero), y position, accent flag. Auto-rules: numbers, ₹/K/L/lakh amounts,
capitalised brand words and anything passed in `--emph` become emphasis. The first 3 s get 1-2 hero words.
Review the JSON quickly (fix Whisper mishearings: brand names, "lakh"), then build.

### 4. Build
Copy `VE/assets/template/` into the project as /video-edit does, then in `build.py`:
```python
import sys; sys.path.insert(0, '<SK>/scripts')
import anushka_look as AL
cap_html, cap_tw = AL.captions('captions.json', DUR)
fx_html, fx_tw = AL.flashes(FLASH_TIMES)          # section changes / reveals
z_tw = AL.zooms(PUSH_INS)                          # [(t, to_scale, dur)] and AL.zoom_hold(...)
grade_css, grade_tw = AL.grade()                   # her Lumetri preset as CSS
sfx_tags = AL.sfx(SFX_CUES, sfx_dir='assets/sfx') # [(name, t, level_db)]
music_tags = AL.music('assets/music/track.mp3', AL.MUSIC_CURVE_DEFAULT(DUR, drop=(t0, t1), switch=None))
```
Replace the template's look functions (dude_words/girl/core/grades/audio) with these; keep its machinery
(segments.json cut times, cards(), overlay windows, SAFE_GUIDE). Flash times = section starts + reveal moments.
Push-ins = emphasis lines (one every 3-6 s), never on two consecutive cuts.

### 5. Inserts
Use /video-edit's sub-agent overlay flow for app screens / profile / file scroll. Her own insert vocabulary:
logo stacks popping in (staggered 0.3 s, `back.out` overshoot), screenshots, the brand's own ad/reel playing in a
card (credit the brand), cutout PNGs with a white sticker border, a word-stack insert zoom-punched as a unit.

### 6. QA (all must pass)
- `HF lint` 0 errors, `PY build.py --safe` + snapshots: captions and hero words inside the Reels safe zone
  (top 220, bottom 450, nothing below y 1470, right 100 from y 1155), never over eyes-to-chin.
- Caption sync: word appears on its spoken frame (±1 frame), each phrase clears when the next starts.
- Rhythm check: list visual-change times; no gap > 3.5 s outside of a deliberate insert.
- Audio: voice peaks -2 to -5 dBFS; music never competes with words (≥15 dB under after the hook); SFX never louder
  than the voice; the music dropout lands exactly on its punch line.
- Render, then `VE/scripts/check_cuts.py` on the render. Deliver the phone copy + full render.

## Her direct feedback on the first full edit (EIMR, 2026-11-21): always apply
- **No boxed / pill supers or labels** ("Link in bio", brief supers in a dark box): only her Helvetica word captions.
  If a brief asks for supers, say them in the captions/hero words, or ask her first.
- **No blur on the first frame.** The opener starts sharp (skip `blur_reveal`).
- **Captions never on her face, especially the mouth.** Track her face box on every frame (`gaze` on the A-roll),
  apply the stage zoom at that moment, and put each caption's top at least 45 px below the chin (bottom <= 1470).
  Emphasis words follow the same rule (no lifting them into the face). Hero words go above/behind the head only.

- **No freeze frames, no out-of-sync picture (EIMR client feedback "pls fix the glitch" x4).** `tight_cut.py`'s
  HOLD fallback (tpad clone) and J/L-cuts longer than ~2 frames show as glitches. Fix a glance by taking the words
  from another take in sync (word-edge join at an energy dip), not by holding or shifting the picture. Mark fixed
  spans `"nofix": true` so the tool keeps picture and sound locked and never shifts a neighbour into them. Check
  that a join after a word never starts on a stop consonant's silence ("ex|posure": the "ex" is 0.1 s earlier).

- **Audio/video sync (root cause of the EIMR "glitches" at 0:43-0:54).** Cutting audio to the millisecond but video
  to whole frames drifted the picture up to 2 frames behind the voice by the end. `tight_cut.py` now frame-locks every
  piece (same frame boundaries for picture and sound, video trimmed by frame number). Verify after every cut:
  per-segment picture frames == sound frames, and video duration == audio duration. Layers for the edit must be
  re-encoded with `-g 30 -keyint_min 30` (sparse keyframes made the renderer run out of memory).

## Defaults she will expect (do not re-litigate)
- No transitions, no film grain, no orange captions, no lowercase-only captions (she uses sentence case + caps for
  emphasis), no em dashes on screen.
- Captions stay on for the whole talk; a word is never on screen alone longer than ~1.3 s unless it is a hero word.
- Brand integrations look like her own story first, product second (see writing.md), with the brand's real UI or ad.
- End on the lesson or the comment-keyword CTA, never on a generic outro.
