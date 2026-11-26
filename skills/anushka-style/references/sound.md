# Sound: voice, music, SFX (measured)

Premiere volume levels are converted to dB relative to clip level (0 dB = unchanged clip).
HyperFrames `data-volume` is linear: -6 dB = 0.50, -10 = 0.32, -12 = 0.25, -15 = 0.18, -18 = 0.13,
-20 = 0.10, -25 = 0.056, -28 = 0.040 (`anushka_look.db()` converts).

## Voice
- Every voice track goes through **Adobe Podcast Enhance Speech v2 at 50% strength, background 10%, music 10%**
  (files named `*-esv2-50p-bg-10p-music-10p.wav`), then Premiere Essential Sound **Dialogue** (Repair at 7.1,
  Clarity preset 3, restoration 60).
- In this pipeline: if she has an Enhance Speech export, use it as the A-roll audio. Otherwise use a light chain:
  `highpass=f=80,afftdn=nr=10:nf=-30,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-14:TP=-1.5:LRA=7`.
- Voice is always the loudest thing. Peaks -2 to -5 dBFS on the final mix.

## Music
### What she picks
Instrumentals of recognisable, current songs with drive or swagger. One track per reel, sometimes a second for
the product/brand section:
- Kendrick Lamar - Not Like Us (Instrumental): POP campaign breakdown
- Eminem - Without Me (Instrumental): Antimattr (YC startup)
- Kanye West - Runaway (Instrumental): LIT School
- Tame Impala - Loser (Instrumental): Home Essentials essay, LIT School
- Tyler, The Creator - Gone, Gone / Thank You (Instrumental): Swiggy product section
- Rorschach Roy - Death of a Bluebird: Swiggy spend breakdown (first half)
- Girlfriends - New Computers: NeoSapien (tech wearable)
- The Weeknd - After Hours (Official Instrumental), Kool & The Gang - Get Down On It (instrumental),
  "In Motion" (The Social Network OST), STELLA LEFTY - Boston / Summer You Were Mine (instrumentals): on hand in
  her project folders.

Choosing: hip-hop/rap instrumental for business/startup/"this is genius" breakdowns; indie/psych (Tame Impala,
Girlfriends) for tech products and reflective essays; something lighter/feel-good for lifestyle and spend reels.
Ask her for the track if she has not given one; never invent a licensed track she does not have. For a posted
reel she may add the trending audio in Instagram instead: then keep the timeline music as a guide track only.

### Level curve (the same shape in every reel)
| Moment | Level |
|---|---|
| Hook, first 2-4 s | -10 dB (NeoSapien -14) |
| After the hook | step down to -15 / -16 / -18 dB over ~0.5-2.5 s |
| Middle of the reel | another step down to -20 / -22 / -25 dB (long reels end around -28 dB) |
| Punch line / reveal | **dropout**: music to silence for 1-3 s (Antimattr 19.2-20.0 s, Home Essentials 4.5-7.5 s), back in on the next line |
| Brand / product section | optional switch to a second track, crossfaded over ~1-5 s (Swiggy: new track fades in from 55.8 s to 63.8 s while the first fades out by 60.8 s) |
| End | fade to silence over 3-5 s, ending with or just after the last word |
| Mid-reel lift | can come back up 5 dB for a new section (POP: -21 → -16 dB at 41.7 s) |

`anushka_look.MUSIC_CURVE_DEFAULT(dur, drop=(t0, t1), switch=t)` builds this shape.

## SFX
### Density
| Reel | SFX per minute |
|---|---|
| Antimattr (37 s) | 190 |
| NeoSapien (36 s) | 120 |
| POP (62 s) | 91 |
| Swiggy (102 s) | 56 |
| Home Essentials (essay) | 31 |
| LIT School (long) | 21 |

Short reels: 90-190 per minute. Long or reflective pieces: 20-60. About 85% of hits start within 120 ms of a
visual event (word pop, cut, insert, flash). The hook is the densest part: a hit every 0.15-0.4 s in the first 3 s.

### Levels
SFX sit at -6 to -12 dB (median -7 in short reels, -10 to -15 in long ones), range -25 to -2 dB. Clicks are
often left at clip level because they are quiet files anyway. Never louder than the voice.

### Palette: her files → what they are for → stand-in from the /video-edit template
| Her sound (folder) | Used for | Template stand-in |
|---|---|---|
| `Click 1 / Click 2 / Click 3.mp3` (Krishna ka UI SFX pack) | Word pops, emphasis words, rapid hook builds, list items (3-5 clicks 0.13-0.4 s apart) | `click.mp3`, `click-soft.mp3` |
| `2026-06-30 19.39.49.mp4` (her most-used, ~0.6 s, from 4.07 s in) | Signature pop/swoosh on emphasis words and zooms; she reuses it 25-35 times a reel at -5 to -12 dB | `pop.mp3` |
| `SaveInta.com_AQOWXD…mp4` / `SaveInta.com_AQOPA…mp4` (sounds pulled from IG reels) | Second signature tick/whoosh, often doubled with the one above | `whoosh-short.mp3` |
| `whoosh-take-flight`, `whoosh-end`, `whoosh-large-sub`, `swoosh-5`, `swoosh-010`, `Long Cinematic Whoosh`, `Deep Mini Whoosh` | Zoom punches, nested-insert entries, section changes, pans | `whoosh-short.mp3` |
| `cam flash.mp3`, `Camera Shutter 2.wav`, `Old Camera shutter.wav` | White flash frames, photos/screenshots appearing | `click.mp3` (+ `impact-bass-1` under a big reveal) |
| `Alberto Sueri - Disgusting Gore - Bones Cracking.wav` | Hook impact on the first hero word (frame 0) | `impact-bass-1.mp3` |
| `Movie trailer impact`, `universfield-cinematic-impact-hit`, `submority-boom`, `dragon-studio-suspenseful-boom`, `audioknap cinematic boom` | Big claim / reveal / logo wall | `impact-bass-1.mp3` |
| `riser-7`, `Tension Riser`, `This Is Cinema` risers | 1-2 s build into a reveal | (none: use a whoosh) |
| `Glitch.wav`, `Glitch3.wav`, `Glitch, Flicker, Text` | Tech/AI words, UI changes, "increasing/decreasing" | `click-soft.mp3` |
| `Digital Futuristic UI`, `Large data loading` | App/UI on screen, AI tools list | `sparkle.mp3` |
| `iphone type.mp3`, `BackSpace.wav` | Typing / search bars / text being written | `click-soft.mp3` |
| `u_oepgi4ep3v-som_matricula` (~1.4 s) , `Cash Money SFX`, `Money counting` | Money amounts (₹, K, lakh) | `sparkle.mp3` |
| `concrete-footsteps`, `door-slam`, `step on wood`, `Urban City train horn`, fire/wind/rain (Cinematic packs) | Literal sound for what is described (LIT School, Swiggy travel) | none |

### Installed in `SK/assets/sfx/` (pulled from her Drive archive, 2026-11-20)
- Full "Krishna ka UI SFX pack" (Click 1-4, Aesthetic click, selections, Glitch, Error, Digital Futuristic UI,
  Large data loading, Movie trailer impact, Old Camera shutter, Slide change, Double switch, Switch, Tup, Multiple clicks).
- `signature-pop.mp3` / `signature-pop-2.mp3`: her most-used sound, cut from "2026-06-30 19.39.49.mp4" at 4.07 s
  (0.6 s) and 5.44 s (0.5 s), exactly where her timelines use it.
- `insta-tick.mp3` (SaveInta AQOWXD @ 5.97 s) and `insta-whoosh.mp3` (SaveInta AQOPA @ 0.03 s): her two IG-ripped hits.
- Cash Money SFX, iphone type, concrete footsteps, universfield impact, submority boom, dragon-studio boom, Tension Riser.

Not in the archive (she has them elsewhere): cam flash, Camera Shutter 2, whoosh-take-flight / whoosh-end /
whoosh-large-sub / swoosh-5, Glitch3, BackSpace, bone crack (Alberto Sueri), Money counting, "som matricula".
Drop them into `SK/assets/sfx/` with those names and `anushka_look.py` uses them first. Roles in
`anushka_look.SFX_ROLES`; the template's stand-ins are used only for roles with none of her files.

### Placement rules
1. Frame 0: an impact (or a whoosh + click pair) on the first hero word.
2. Every emphasis word: a click or her signature pop on its first frame.
3. Every zoom punch / nested insert / pan: a whoosh starting ~0.05-0.1 s before the move.
4. Every white flash: a shutter/flash sound.
5. Lists and logo walls: one click per item, 0.13-0.4 s apart.
6. Money: a cash sound on the amount. Tech/AI: glitch or UI sound.
7. Leave 1-2 s of no SFX around the music dropout so the silence lands.
