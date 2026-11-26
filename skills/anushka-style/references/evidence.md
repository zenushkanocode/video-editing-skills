# Evidence: per-project measurements

Source: Premiere Pro `.prproj` files from her Drive archive, analysed on 2026-11-20 (main sequence of each project;
auto-saves ignored). "Visual change" = any cut, insert or overlay start on any video track, merged within 0.1 s.

| Project | Topic | Seq | Length | A-roll clips (median) | Visual change every (median) | Caption layers | Words/phrase = 1 | Emphasis words | Caption font / size (seq px) | SFX / min | Music (levels) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Swiggy | monthly spend + Swiggy multi-restaurant ordering | 1728×3072 | 101.6 s | 19 + stacked takes (1.63 s) | 1.99 s (1.57) | 233 | 81% | 16%, scales 120-299% | Helvetica-Bold 176, accent VictoryStriker | 56 | Death of a Bluebird -10→-15→-20, crossfade to Tyler "Gone, Gone" -15→-20 |
| NeoSapien | wearable + AI assistant (sponsored) | 1728×3072 | 35.6 s | 9 (2.04 s) | 1.62 s (1.35) | 101 | 76% | 31%, up to 500% | Helvetica-Bold 160, accent VictoryStriker | 120 | Girlfriends "New Computers" -14→-18→-22→-25→-28 |
| Antimattr | YC + WTF-backed wearable startup | 3840×2160* | 36.7 s | 7 + 4 nested inserts (2.90 s) | 1.84 s (1.71) | 94 | 66% | 26%, up to 390% | Helvetica-Bold 200 | 190 | Eminem "Without Me" -10→-18→-12→-24, dropout 19.2-20.0 s |
| POP | fintech campaign breakdown | 3840×2160* | 62.1 s | 8 + 4 nested inserts (3.75 s) | 2.82 s (3.02) | 117 | 93% | 7%, 120-130% | Helvetica-Bold 210 | 91 | Kendrick "Not Like Us" -10→-16→-21→-16→-18 |
| Home Essentials | crowded markets essay (v1 of 2 on timeline) | 1728×3072 | ~101 s | 40 (2.62 s) | 3.06 s (1.87) | 360 | 99% | two-tier 184 / 100 | Helvetica-Bold 184 + 100, accent VictoryStriker | 31 | Tame Impala "Loser" -28, dropout 4.5-7.5 s |
| LIT School | long-form (v1 of 3 on timeline) | 2160×3840 | ~143 s | 43 (2.97 s) | 3.18 s (0.76) | 216 | 84% | two-tier 180 / 100 | Helvetica-Bold 180, NeuePlak Cond once | 21 | Kanye "Runaway" -15→-25, STELLA LEFTY, Tame Impala layered |
| grok | animation reference only | 2160×3840 | 20.6 s | n/a | n/a | 0 | n/a | n/a | n/a | n/a | n/a |

\* Sequence settings read 3840×2160 for Antimattr and POP although they post as 9:16; captions are sized relative
to a 2160-wide frame.

Shared across all projects:
- 0 video transitions (2 audio crossfades in total).
- Drop shadow on captions: black, 75%, direction 150°, distance 30, softness 80 ("Soft Drop Shadow" preset).
- Essential Sound tags: dialogue 266 clips, SFX 568 clips, music 24 clips.
- Lumetri preset shared by NeoSapien and Antimattr (values in style-spec.md); DJI D-Log → Rec.709 LUT in the folder.
- White flashes made from Black Video + Levels (white input 255 → 0 → 0 → 255 over 0.13-0.33 s).
- SFX libraries on disk: "Krishna ka UI SFX pack" (clicks, selection, glitch, shutter, data loading, trailer
  impact, slide change, switch), cinematic packs (clock, fire, book flips, wind, rain, risers, sub downer), plus
  sounds ripped from Instagram reels (SaveInta) and one screen recording reused as her signature pop.

Hook examples measured (first 3 s):
- NeoSapien: "I'm [Anushka]" + hero word at 500% + "BUILDING" (accent, 250%) + "tech MARKETING (accent 242%)
  STARTUP" + "as FOUNDER", bone-crack impact at 0.0 s, money-counting + clicks every 0.2-0.4 s, blur reveal 18 → 0.
- Antimattr: nested "boom" insert zoom-punched 135 → 100% at 0.0 s, "AND ALSO BACKED BY … Kamath's WTF (390%) FUND",
  YC logo with sticker border, click 0.5/0.67/0.77 s, swoosh 1.03 s, backspace 2.0 s.
- POP: nested "Hook" insert, 8 stacked words at 210 px fading out in reverse stagger, swooshes at 0, 0.27, 1.17,
  1.57 s, bone-crack at 0.
- Swiggy: "Here's how / SPEND (283%) in / as 21 YEAR OLD (155%) / building / Tech MARKETING (accent 220%, blur-in)
  STARTUP (130%)" all inside 3.4 s, white flash at 3.04 s.
