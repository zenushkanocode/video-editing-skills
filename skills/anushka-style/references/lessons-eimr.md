# Lessons from the EIMR edit (Nov 2026): never repeat these

The EIMR collab reel took ~10 delivery rounds. Every item below reached Anushka or her client before it was caught.
Each one now has a check in the PRE-DELIVERY GATE (SKILL.md). Do not skip a check because "it passed last time".

## Rough cut
| # | What went wrong | Root cause | Rule now |
|---|---|---|---|
| 1 | Repeated words left in ("ideas to, to build", "and a dream... and a dream") 3 rounds in a row | Whisper merges fast restarts; whole-file / whole-cut transcripts hide repeats | Transcribe per voiced island (split at every 70 ms silence); split any island whose word is stretched > 0.6 s; check every output piece separately (`piece_check.py`). Never trust a whole-cut transcript to prove "no repeats". |
| 2 | She was looking at the laptop in kept shots | Tracker only measured left/right pupils; her laptop looks are DOWNWARD (lids drop) | `gaze` measures eye openness; < 0.70 x local level for 5+ frames = look-down. Always verify on enlarged, time-stamped eye crops (`eye_sheet.py`) of the OUTPUT frames, never thumbnails. |
| 3 | Clips started on a false start ("at the end / at the end of which", "Plus their international expo-") | Picked takes from merged transcripts | Hand-pick islands of the LAST clean take per line from the island list; read it against the script. |
| 4 | "exposure" lost its "ex-" | Cut placed on the silence of a stop consonant | Look at energy 0.2 s before each in-point; a burst before a gap belongs to the word. |
| 5 | Breaths / 100-160 ms gaps left in | Threshold too loose | `--max-pause 0.05`, silencedetect -45 dB / 0.1 s must report 0 on the output. |

## Glitches (client: "pls fix the glitch" at 0:43, 0:49, 0:50, 0:54)
| # | What went wrong | Root cause | Rule now |
|---|---|---|---|
| 6 | Frozen frames | HOLD (tpad clone) fallback used to hide glances | Never freeze to hide a glance. Use another take in sync, or a word-edge join. `freezedetect` must report 0. |
| 7 | Lips out of sync | J/L-cuts of 0.2-0.37 s across glances | J/L-cut max 2 frames. Lock patched spans with `"nofix": true`. |
| 8 | Picture drifted up to 2 frames behind the voice by the end | Audio cut to the ms, video to whole frames: rounding accumulated over 31 cuts | `tight_cut.py` frame-locks every piece. Check per segment: picture frames == sound frames; video duration == audio duration. |
| 9 | Face 1 frame off the voice in 16 cuts | Cutout re-sequenced from the previous cut to save 10 minutes | Never reuse/re-map a cutout after a re-cut. Re-run `cutout.py` (or don't draw the person from the cutout; use the 4K video as the person layer). |

## Look / graphics
| # | What went wrong | Rule now |
|---|---|---|
| 10 | Boxed "pill" supers ("Link in bio") | No boxed supers or labels. Only her Helvetica captions + hero words. |
| 11 | Blur on the first frame | First frame starts sharp. |
| 12 | Captions on her mouth | Track the face every frame; caption top >= chin + 45 px with the zoom applied; bottom <= 1470. |
| 13 | Hero words hidden too deep behind hair / clipped off-frame / duplicate IDs made "UNICORN" appear at 0.85 s | Only bottom ~25% of letters behind the head; fit width; unique id prefix per caption layer; snapshot every hero word. |

## Audio
| # | What went wrong | Rule now |
|---|---|---|
| 14 | Brand name mispronounced ("EMIR" for "EIMR") caught by the client | Before cutting: transcribe every take of each brand name UNPROMPTED (no spelling hints) and compare letter order to the script. Flag it to her immediately with the takes that are right / wrong. Ask for a pickup recording early. |
| 15 | Voice built from a 16 kHz analysis copy | Voice is always processed from the 48 kHz source. 16 kHz copies are for analysis only. |

## Delivery / process
| # | What went wrong | Rule now |
|---|---|---|
| 16 | Renders crashed (out of memory) | All video layers encoded with `-g 30 -keyint_min 30`; render with `NODE_OPTIONS=--max-old-space-size=8192`. |
| 17 | Renders died when the session closed / were stopped mid-way | Chain long jobs in one background command; tell her to keep the session open; give honest ETAs. |
| 18 | "Project file" requested late; first package had no editable layers, audio "missing" (filenames with spaces/trailing space, mixed formats) | Every delivery ships a hand-off package by default (see SKILL.md "Hand-off package"). All media names `[A-Za-z0-9_]`, audio 48 kHz stereo WAV. Verify by unzipping and checking every XML path. |
| 19 | Drive uploads > 10 MB impossible through tools | Use Google Drive for Desktop (synced folder) for anything big; never promise an upload the tools can't do. |
| 20 | Rounds wasted reporting "done" before checking | Run the full PRE-DELIVERY GATE before saying a file is ready. Send the phone copy only after it passes. |
