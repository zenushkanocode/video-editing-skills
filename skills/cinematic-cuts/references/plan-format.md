# plan.json

Paths are relative to the plan's folder. Output is 1080x1920 @ 30fps (`--preview` renders at half size).

```json
{
  "out": "switzerland_v1.mp4",
  "grade": "warm_film",
  "caption": {"text": "POV: you mastered masking", "font": "serif", "size": 46, "y": 0.13},
  "music": {"src": "track.mp3", "in": 31.2, "volume": 0.9},
  "shots": [
    {"src": "s01.mp4", "in": 0.0, "dur": 1.2, "fx": [{"type": "punch", "from": 1, "to": 1.08}]},
    {"src": "s02.mp4", "in": 0.3, "dur": 1.0, "matte": true, "focus": 0.5,
     "fx": [{"type": "text_behind", "text": "SWITZERLAND", "font": "wide", "stretch": 1.3,
             "size": 140, "y": 0.55, "color": "#e8202a", "anim": "type", "in": 0.4}]}
  ],
  "transitions": {"0": {"type": "rect_reveal", "dur": 0.45}},
  "leaks": [{"at": 5.2, "dur": 0.4}]
}
```

- `shots[i].dur` includes the overlap. If transition `"i"` has `dur` 0.45, shot i+1 starts 0.45s before shot i ends.
- `in` = seconds into the source file. `matte` defaults to `<src>.matte.webm` if that file exists.
- fx times (`t0`, `t1`) are seconds from the start of that shot.
- Text `y` is the vertical centre as a fraction of height. Keep titles between 0.15 and 0.75 (Reels safe zone).
- `examples/all_effects_plan.json`: a tested plan that uses every effect once (rendered 2026-11-24 to edits/cinematic-cuts-test/effects_test_v1.mp4).
