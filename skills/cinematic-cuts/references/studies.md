# Reference studies

One entry per reference reel studied frame by frame. Each entry records the timing, the techniques used (mapped to
this skill's effect names), and what makes it work. Add new studies at the bottom. When a new reference uses a
technique the engine can't do yet, add it under "Gaps", and build it into `cc.py` once it has appeared twice.

---

## 01 · "POV: you mastered masking in davinci resolve" (cal1star, Nov 2026)
Source: instagram.com/reel/DeLt90AhGHx · 8.7s · 1080x1920 · 30fps · solo-girl travel montage, Switzerland

**Wrapper:** a phone on a tripod films a laptop on a desk, with a bright window behind it. It opens on DaVinci
Resolve's Edit page (timeline visible). A hand presses play at about 1.2s, and the edit plays fullscreen on the
laptop. A static two-line serif caption sits above the laptop for the whole reel. Because the masking only
appears on a small screen, AI-matte edge errors don't show. The wrapper hides imperfections.

| t (s) | Shot | Technique → engine name |
|---|---|---|
| 0.0–1.2 | Resolve UI, hand presses play | wrapper (`wrap`, or film it for real) |
| 1.2–1.8 | selfie on a ridge, pointing | `pip` inset with REC viewfinder (top left) |
| 1.8–2.3 | rectangles of the next clip pop over the frame | `rect_reveal` |
| 2.3–2.8 | yellow "BE…" types on, then red wide **SWITZERLAND** behind her head | `text_behind`, anim `type`, wide font stretched |
| 2.8–3.0 | orange/yellow burn with the title fading out | `leak` |
| 3.0–3.6 | two hikers on a ridge | cut |
| 3.6–4.3 | cow field: the person is a solid cream silhouette, then fills in; ghost copies trail her | `silhouette` + `echo` |
| 4.3–5.0 | window wipe into a camera-to-face shot | `rect_reveal` / `shape_reveal` |
| 5.0–5.6 | a red train pushes in *beside/through* her | `bg_swap` (she stays, the world becomes the train) |
| 5.6–6.4 | train shot, then a girl from the next clip lands in front of the train | `matte_cut` |
| 6.4–7.0 | car interior, the car window shows the next scene | `shape_reveal` (box = the window) |
| 7.0–7.6 | three vertical panels of different clips slide in | `panels` |
| 7.6–7.9 | light-leak flash | `leak` |
| 7.9–8.6 | hiker at a rocky river, end | cut, no outro |

**Rhythm:** ~14 shots in 7.5s (≈0.5s each). A transition lands on almost every cut, each one on a beat.
**Grade:** warm teal-orange, lifted blacks, halation on highlights → `warm_film`.
**Type:** one ultra-wide heavy sans (Druk Wide / Monument Extended feel) in a saturated red/yellow. It always sits
behind the subject.
**Hook mechanics:** the "POV: you mastered X" caption plus a comment keyword ("MASKFX") for the tutorial.
**Footage it needs:** a person clearly separated from the background in most shots; vehicles or frames (train,
car window) to mask through; wide landscapes for the hand-offs.

**Gaps:** none at the time of writing. Every technique has an engine equivalent.
