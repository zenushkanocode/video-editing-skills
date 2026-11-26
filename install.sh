#!/usr/bin/env bash
# Copies the skills in this repo into your skills folder (default ~/.claude/skills).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
DEST="${1:-$HOME/.claude/skills}"
mkdir -p "$DEST"
for s in "$HERE"/skills/*/; do
  name="$(basename "$s")"
  mkdir -p "$DEST/$name"
  cp -R "$s". "$DEST/$name/"
  echo "installed $name -> $DEST/$name"
done
if [ ! -d "$DEST/video-edit" ]; then
  echo
  echo "Note: these skills run on top of the video-edit skill, which is not installed yet."
  echo "Install it from https://github.com/tenfoldmarc/video-edit-skill and run /video-edit once to finish its setup."
fi
