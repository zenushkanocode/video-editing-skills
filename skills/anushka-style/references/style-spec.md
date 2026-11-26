# Visual style spec (measured)

All numbers come from her Premiere projects. Her sequences are 9:16 at 29.97 fps, built at 1728×3072 (DJI) or
2160×3840 (iPhone). Every px value below is converted to a **1080×1920** render (×0.625 from 1728, ×0.5 from 2160).

## Format
- 1080×1920, 30 fps CFR (her timelines are 29.97). Shoot 4K so punch-ins up to ~155% stay sharp.
- DJI Osmo Pocket footage is D-Log: apply `DJI OSMO Pocket 4 D-Log to Rec.709 V1.0.cube` first, then the grade.
- Typical lengths: 35-37 s (product/sponsor reels), 60-62 s (campaign breakdowns), 100 s (spend breakdown / essays).

## Cutting
| What | Value |
|---|---|
| Transitions | none (0 in 7 projects): hard cuts only |
| A-roll clip length | median 1.6-3.0 s (Swiggy 1.63, NeoSapien 2.04, Home Essentials 2.62, Antimattr 2.90), min ~0.4 s, max ~7 s |
| Any visual change (cut, insert, overlay) | every 1.6-2.0 s on talk reels (median 1.35-1.7 s); ~3 s on calmer case studies |
| Hook (first 5 s) | 3-7 visual changes |
| Dead air | none; cut 0.05 s before the first word |
| Take handling | alternate takes stacked on V1/V2/V3 (checkerboard), each line from its best take |

### Framing and zooms
- Static punch-ins between consecutive takes: 105, 112, 120, 133, 142-157% (Swiggy uses 148-157% a lot).
  Rule: alternate 100% ↔ 125-150% so no two neighbouring cuts share framing.
- Animated push-in on emphasis: 100 → 110 / 112 / 115 / 120 / 122% over 0.33-0.6 s (ease-out), one every 3-6 s.
- Zoom-and-return: 100 → 122% (0.4-0.5 s), hold ~0.5-1.5 s, back to 100% (0.4 s).
- Zoom-out punch at a cut: start at 120-141% and fall to 100-105% over ~0.5-0.7 s.
- Reframe pans: x 0.50 → 0.65 (or 0.40) together with a scale-up, to make room for a graphic beside her.
- Occasional speed ramps on B-roll only (2×, 3×).

## Captions (the signature)
### Type
- Font: **Helvetica Bold** (`'Helvetica Neue', Helvetica, Arial`, weight 700), white `#FFFFFF`, sentence case
  (as spoken; numbers as digits: "35k", "4.5L", "18K").
- Size: base **100-115 px** (her 160-210 on 1728-2160 wide frames). Swiggy 110, NeoSapien 100, Antimattr/POP 100-105.
  Some reels add a small tier at ~55-62 px for linking words.
- Tracking: tight, -0.085 em (Premiere -85). Accent font tracking -0.04 em.
- Shadow: Premiere "Soft Drop Shadow", black, opacity 75%, direction 150°, distance 30, softness 80 →
  CSS `text-shadow: 10px 16px 50px rgba(0,0,0,.75)` (at 1080). No stroke, no box (except the rare colour-matte label).
- Accent display font: **VictoryStrikerSansDemo-Reg** on 1-3 words per section (e.g. "marketing", "income",
  "building", "saved", "tech"), always also an emphasis word. LIT School used NeuePlak Condensed Bold once.

### Timing
- Each word appears on its spoken start frame and stays until the phrase ends; phrases clear together.
- Phrase size: 1 word most of the time (Swiggy 81%, POP 93%, NeoSapien 76%, Antimattr 66%), else 2-3 words, max 5.
- Word on screen: median 0.27 s (0.27-0.43). Phrase on screen: median 0.27-0.43 s. Text changes ~3-4 times a second.
- No gaps: the next caption replaces the previous one; captions run from the first word to the last.

### Placement
- Base line: centred horizontally, vertical centre at **~55-60% of frame height** (y ≈ 1050-1150 at 1920), i.e.
  over the chest, under the chin. Multi-word builds sit on one line, words added left to right.
- Emphasis words: scale 120-164% of base (≈ 130-180 px) and lift slightly (y ≈ 40-47% of height).
- Hero words (hook, big claims): 200-300%+ of base (≈ 220-330 px; Antimattr's "WTF" 390%, "ANTIMATTR" 364%),
  in the upper zone beside/behind the head (respect the 220 px top safe band), often stacked with a small lead-in
  word. Use 1-2 in the first 3 s, then ~1 every 10 s for the biggest claims.
- Emphasis share: 15-30% of words (Swiggy 16%, NeoSapien 31%, Antimattr 26%, POP 7% for a calmer piece).
- What gets emphasis: money and numbers ("35K", "18K", "4.5L", "3 EMIs", "0%"), brands/products ("NEO",
  "POP", "SIPs"), the claim word ("best", "viral", "saved", "technical"), contrast pairs ("increasing / decreasing").
  Emphasis words are often typed in CAPS.

### Motion
- Regular words: hard cut on, no animation (it is the speed that feels kinetic).
- Emphasis/hero words: blur-in (Impact Blur) + Transform "caption smooth" fade 0 → 100% over 0.16-0.4 s with a
  small slide and 360° shutter motion blur. CSS: `from {opacity:0, filter:blur(18px), scale:1.15, y:+20} → to`
  over 0.18-0.3 s, `power3.out`.
- Hook word stacks: each word on its own layer, staggered 0.13-0.35 s apart, then they fade out in reverse stagger
  (opacity 100 → 0 in 0.1 s, 0.13 s apart).

## Flashes and effects
- **White flash**: Black Video + Levels white-input keyframes 255 → 0 → 0 → 255 = full white for 3-6 frames:
  ramp up ~0.06-0.1 s, hold ~0.03 s, decay ~0.07-0.2 s. Used at section starts, reveals, logo walls. Pair with
  "cam flash" / camera-shutter SFX. 2-3 per minute.
- **Blur reveal** on the very first frame: Gaussian blur 18 → 0 in 0.1 s.
- **Impact Blur** (Premiere Impact pack) on emphasis text, amount 0.5-1.0.
- Masks (AE Mask) occasionally for text behind her or shaped B-roll.
- Opacity 85% on screen-recording B-roll laid over her.

## Inserts and overlays
- **Word-stack inserts** (nested sequences "physical product", "ring", "comment", "Hook", "upper"): a 1.3-7.8 s
  punched-in shot (105-130%) with a 2-8 word stacked build at 200 px-equivalent; the whole nest zoom-punches
  (Transform scale 135 → 100% in 0.47 s, or 100 → 130% in 0.47 s and hold, with motion blur).
- **Logo walls**: 5-7 logos/app icons on separate tracks popping in ~0.3-0.5 s apart, each with Motion + Transform
  (scale/opacity) animation, closed with a white flash.
- **Screenshots / brand ads / X posts**: the brand's real ad or the viral post, on screen while she describes it
  (credit on screen).
- **Cutout PNGs** (founders, investor heads, logos): Roughen Edges with a white border = sticker look (border 78-300).
- **Colour-matte label**: solid box behind a word for UI-like callouts (rare).
- **Comment CTA insert**: "comment" + 'KEYWORD' in quotes, its own nested insert, zoom-punched, with clicks.

## Grade (her Lumetri preset, NeoSapien/Antimattr)
| Lumetri | Value |
|---|---|
| Temperature / Tint | -3.5 / -1.1 (slightly cool) |
| Exposure | +0.40 |
| Contrast | +2.9 |
| Highlights / Shadows | -6.4 / -15.6 |
| Whites / Blacks | -10.3 / -13.2 |
| Saturation | 70 |
| Vignette | amount -1.8, midpoint 53, roundness 47, feather 86 (barely there) |

CSS approximation (HyperFrames `.g` layer): `filter: brightness(1.05) contrast(1.06) saturate(.72)` plus a
1-3% cool soft-light tint and a very light radial vignette (`anushka_look.grade()`).
ffmpeg approximation: `eq=brightness=0.025:contrast=1.06:saturation=0.72,colortemperature=temperature=7000:mix=0.25,curves=all='0/0.03 0.25/0.22 0.75/0.73 1/0.95',vignette=angle=PI/7`.
iPhone footage (LIT School): matched per clip with exposure +0.1 to +0.6, contrast lowered, whites pulled down.
POP: HSL-secondary skin softening (denoise 66, blur 29) on the face.
