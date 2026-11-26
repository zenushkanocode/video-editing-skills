# Effect catalog

Every effect the engine (`scripts/cc.py`) can do. **Matte** means the shot needs a subject cutout first
(`cc.py matte shot.mp4` → `shot.matte.webm`, found automatically next to the shot).

## Choosing effects (taste rules)
- **One idea per cut.** Each transition should *mean* something: the text lives behind the person because the
  place is *their* backdrop; the train comes *through* them because they're about to board it. If you can't say
  why, use a cut or a leak.
- **Masking is the seasoning, not the meal.** In a 10–15s montage, use 4–6 masking moments. The rest are
  plain cuts on the beat, plus 1–2 leaks.
- **Match the motion.** If the outgoing shot moves left, the incoming subject or whip enters from the right. Panels
  and rects work best when the cut lands on a hard beat or a snare.
- **The subject has to separate.** Cutout effects need a person who is clearly in front of the background, with
  no heavy motion blur, the head not cropped, and the person filling more than ~15% of the frame. A small person
  in a wide shot gets a weak matte, so use rect/shape reveals there instead.
- **Durations:** shots 0.4–0.8s for a travel montage, 1–2s for a slower vlog. Transitions 0.3–0.6s. Silhouette
  hold 0.3–0.45s. Text-behind needs ≥0.8s on screen to read.

## In-shot effects (`shots[i].fx`)
| type | what it does | matte | key params |
|---|---|---|---|
| `punch` | slow zoom in/out across the shot | – | `from` 1.0, `to` 1.1, `t0`, `t1`, `ease` |
| `shake` | handheld micro-shake | – | `amp` px |
| `text_behind` | big title placed behind the person | ✔ | `text`, `font` (wide/impact/din/futura/serif/didot/helvetica), `size`, `stretch` (1.2–1.4 for the ultra-wide look), `y` 0–1 or `"auto"` (default: finds the band where the background shows and the person still overlaps; prints the chosen y), titles auto-shrink to fit the width, `color`, `gradient`, `anim` pop/type/fade/rise, `t0`,`t1`,`in`,`out`, `tracking` |
| `text` | title on top of everything | – | same as above |
| `silhouette` | the person appears as a solid colour cutout, then dissolves into the real footage | ✔ | `t0`, `hold` .35, `fade` .25, `color` (cream `#f4e6d4`, white, brand colour) |
| `echo` | ghost trail: delayed see-through copies of the person behind them | ✔ | `lags` [5,10,15] frames, `opacity` .45, `t0`,`t1` |
| `subject_glow` | halo outline around the person | ✔ | `size`, `color`, `opacity` |
| `pip` | inset window of another clip, with a camcorder REC overlay | – | `src`, `in`, `x`,`y`,`w` (fractions), `aspect`, `rec` true/false, `t0`,`t1` |
| `flash` | quick white (or colour) flash inside the shot | – | `t0`, `dur`, `color`, `opacity` |

## Transitions (`transitions["i"]` = between shot i and i+1; `dur` overlaps the two shots)
| type | what it does | matte | key params |
|---|---|---|---|
| `cut` | hard cut | – | – |
| `dissolve` | crossfade | – | – |
| `flash` | white flash at the cut | – | – |
| `leak` | warm light-leak burn, swaps at the peak | – | `seed` (changes the blob layout) |
| `rect_reveal` | windows of the next clip pop open, then it takes the frame | – | `rects` [[x,y,w,h]...] fractions, `full_at` .8, `border` |
| `shape_reveal` | the next clip shows inside a box or ellipse (a car window, a door, a phone screen), then the shape grows to full frame | – | `box` [x,y,w,h], `shape` rect/ellipse, `hold` .35 |
| `panels` | N vertical strips of the next clip slide in, alternating up and down | – | `n` 3 |
| `matte_cut` | the next shot's person arrives first, on top of the current shot, then their world fills in | ✔ incoming | `from` right/left/top/bottom, `enter` .55 |
| `bg_swap` | the current person stays while the world behind them becomes the next shot, then they slide out | ✔ outgoing | `swap` .35, `leave` .6, `exit` left/right |
| `through_subject` | the next shot shows *inside* the person's silhouette, then spreads everywhere | ✔ outgoing | `hold` .45 |
| `whip` | whip-pan push with motion smear | – | `dir` left/right |

## Global (plan level)
- `grade`: `warm_film` (reference look), `teal_orange`, `faded_kodak`, `clean`, or an object
  `{"look":"warm_film","hal":0.3,"grain":0.03,"sat":1.1}`.
- `leaks`: free-floating light leaks `[{"at": 7.6, "dur": 0.5, "opacity": 0.7, "seed": 2}]`.
- `caption`: static text for the whole video (the "POV:" line), using text params.
- `music`: `"track.mp3"` or `{"src":..., "in": 12.3, "volume": 0.9}` (fades out at the end).
- Wrapper: `cc.py wrap edit.mp4 laptop.jpg out.mp4 --quad TLx,TLy,TRx,TRy,BRx,BRy,BLx,BLy` places the edit
  on a screen in a still or video. Filming a real laptop is better; use `wrap` when that isn't possible.
