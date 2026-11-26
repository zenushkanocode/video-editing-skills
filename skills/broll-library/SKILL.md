---
name: broll-library
description: "A creator's media library system. Sorts new B-roll you upload into scene folders (cafe, laptop work, commute, gym, food, events...) with a searchable catalog of what is in every clip and its best moments; studies the creator/inspiration videos you collect; finds B-roll for a script line. Use for: 'I uploaded B-rolls', 'organise my B-roll', 'sort the inbox', 'find B-roll of me at a cafe', 'add these to inspiration', 'what B-roll do we have for X', or before any edit that needs B-roll or a reference look."
---

# /broll-library

`SK` = this skill folder. `PY` = `~/.claude/skills/video-edit/.venv/bin/python`. Config: `SK/config.json`
(`root` = the "Video Studio" folder; on a Mac with Google Drive for Desktop it lives under
`~/Library/CloudStorage/GoogleDrive-<account>/My Drive/Video Studio`). Run `PY SK/scripts/setup_library.py` once:
it creates the folders below if missing and writes config.json.

## Google Drive
Folders may carry a hint in brackets; scripts match by prefix. Category folders are created on first sort.
If the library lives in Google Drive, install Google Drive for Desktop so the folder syncs locally; config.json points at the synced folder. If `ls` times out, macOS is blocking access: ask the user to allow the app to access Google Drive (System Settings > Privacy & Security > Files and Folders). Without Drive Desktop, the connector can list the inbox (names, sizes, dates) but cannot
read video bytes: ask the user to install it (drive.google.com/drive/download), choose "Stream files", then run
`setup_library.py` (it finds My Drive/Video Studio automatically).

## Folder structure (Video Studio)
```
01_Inspiration/          creator reels + your own past reels to learn from
   <creator_handle>/   one folder per creator; your own: my_past_reels/
   _notes/                  analysis per video (cuts/sec, caption style, hook, music) + inspiration.md summary
02_B-Roll/
   _Inbox/                  DROP NEW B-ROLL HERE (any names, any format)
   Cafe/ Laptop_Work/ Office_Meetings/ Commute_Travel/ City_Outdoors/ Home/ Food_Drinks/ Gym_Fitness/
   Events_Talks/ Products_Devices/ Screen_Recordings/ People_Friends/ Talking_Head_Extras/ Misc/
   _contact_sheets/         one jpg per clip (12 frames, time-stamped)
   _catalog.csv             one row per clip (searchable)
03_Projects/
   <YYYY-MM-DD>_<brand_or_topic>/   Raw/  Brief/  Edit/  Exports/  Handoff/
```
Categories are a starting set: add a folder when 3+ clips share a scene that fits none (and add it to config.json).

## Sort the inbox (run whenever the user says they uploaded B-roll, or on the schedule)
1. `PY SK/scripts/broll_scan.py` : for every video in `_Inbox` (skips files still syncing / growing), reads
   duration, resolution, fps, orientation, recording date, makes `_contact_sheets/<file>.jpg` and writes
   `_Inbox/_pending.json`.
2. LOOK at every contact sheet yourself (Read the jpg). For each clip decide, from what is visible:
   `category`, `description` (one line: who, doing what, where), `shot` (wide/medium/close/detail/POV/screen),
   `best` (time ranges of the usable moments, from the sheet's timestamps), `tags` (objects, mood, light, brand
   visible?), `people` (the creator / others / none). Never guess a place or person you can't see; write "unclear".
3. `PY SK/scripts/broll_file.py <decisions.json>` : renames to
   `<Category>_<YYYYMMDD>_<short_slug>_<nn>.<ext>`, moves into the category folder, appends `_catalog.csv`.
   Nothing is deleted; a name clash gets the next number. Files that can't be read stay in `_Inbox/_problem/`.
4. Report to the user as a short table: clip -> folder, description, best moments. Ask only about clips marked unclear.

## Find B-roll for an edit
`PY SK/scripts/broll_find.py "<words>"` searches `_catalog.csv` (description, tags, category). Pick by `best`
ranges; prefer clips matching the reel's light/colour. Note which clips were used in the project's Edit/notes.md
so they aren't overused.

## Study inspiration
`PY SK/scripts/inspiration_scan.py <folder or file>` : per video: cut times (scene detection), cuts per second,
first-3-s change count, loudness, a 16-frame sheet. Then LOOK at the sheet and write `_notes/<video>.md`:
hook (first line + visual), caption style (font look, size vs frame, position, colour, animation), zoom/transition
habits, B-roll ratio, music genre/energy, SFX density, CTA. Fold patterns that repeat across videos into
`_notes/inspiration.md` and, when the user confirms a pattern is "their style", into the anushka-style skill
(`references/style-spec.md` / `sound.md`), with the source video named.

## Rules
- Never upload, share or delete. Moving/renaming inside Video Studio is the job; everything stays recoverable.
- Big files: work only on the synced local folder (Google Drive for Desktop). The Drive connector cannot move
  video bytes; use it only to look things up.
- Creators' videos are reference only: never reuse their footage, music or text in your edits.
