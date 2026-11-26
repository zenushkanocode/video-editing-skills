# Video Editing Skills

A set of agent skills that edit short-form video for you: talking-head reels, B-roll management and cinematic
masking montages. You drop in your footage, run a slash command, and get a finished, phone-ready vertical video
rendered on your own computer. No editing app needed.

| Skill | Command | What it does |
|---|---|---|
| **anushka-style** | `/anushka-style` | Edits talking-head Instagram reels in a measured house style: word-by-word kinetic captions with giant emphasis words, 1.5-2 s jump-cut rhythm with punch-in zooms, white flash frames, dense UI sound design and stepped music ducking. Also writes or tightens reel scripts and exports a Premiere/Resolve hand-off package (FCP7 XML, stems, SRT). |
| **broll-library** | `/broll-library` | Sorts the B-roll you drop into an inbox folder into scene folders, builds a searchable catalog (what is in each clip and its best moments), studies inspiration reels, and finds B-roll for a script line. Works with a local folder or Google Drive for Desktop. |
| **cinematic-cuts** | `/cinematic-cuts` | Masking edits for travel vlogs and montages: text behind the subject, silhouette fills, ghost trails, a person carried from one clip into the next, the world swapped behind someone, window reveals, panel slides, light leaks and a warm film grade, all with AI subject mattes. Can also study a reference reel frame by frame and add its techniques to the catalog. |

## Requirements

- An AI coding agent that supports skills (folders with a `SKILL.md`), such as Claude Code
- macOS (Apple Silicon recommended), Windows 10/11 or Linux
- [ffmpeg](https://ffmpeg.org), [Node.js 22+](https://nodejs.org), Python 3.10+
- The **video-edit** skill by [@tenfoldmarc](https://github.com/tenfoldmarc/video-edit-skill). It provides the
  Python environment, transcription, background cutout and render pipeline these skills build on. Install it
  first and run `/video-edit` once so its setup completes.
- Optional: [yt-dlp](https://github.com/yt-dlp/yt-dlp) for studying reference reels in `cinematic-cuts`
- Optional (macOS): Xcode command line tools, for the gaze checker used in rough cuts (`swiftc`)

## Install

```bash
git clone https://github.com/zenushkanocode/video-editing-skills.git
cd video-editing-skills
./install.sh
```

This copies each skill into `~/.claude/skills/`. Pass another folder if your agent loads skills from elsewhere:
`./install.sh /path/to/skills`. Restart your agent afterwards so it picks up the new skills.

To update later: `git pull && ./install.sh`.

## Usage

- **Edit a reel:** put your clips in a folder (or `~/Downloads`) and say "edit these clips in anushka-style" or run
  `/anushka-style`.
- **Organise B-roll:** run `/broll-library` once to create the library (`Video Studio/` with `01_Inspiration`,
  `02_B-Roll/_Inbox`, `03_Projects`). Drop new clips into `02_B-Roll/_Inbox` and say "sort the inbox".
- **Masking montage:** "make a cinematic masking edit from these clips" or `/cinematic-cuts`. To learn a new look,
  "study this reel: <link>".

## Optional assets (not included)

Sound effects and the accent font are not redistributed here because of their licenses.

- `skills/anushka-style/assets/sfx/`: add your own sounds using the names in `references/sound.md`. Without them
  the look falls back to the sounds bundled with video-edit.
- `skills/anushka-style/assets/fonts/`: add `VictoryStriker*.otf` for the accent words. Without it they use
  Inter Tight 900.

## License

MIT. See [LICENSE](LICENSE). The video-edit skill is a separate project with its own terms.
