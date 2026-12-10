---
name: ribbon-wrap
description: "Video effect 18 of 20 - A ribbon/band of text wraps across the screen. Use when the user types /ribbon-wrap or asks for this effect on a clip, Short, Reel or lecture moment."
---

# /ribbon-wrap

- **Looks like:** A ribbon/band of text wraps across the screen
- **Best for:** Series name, repeated keyword
- **How it works:** Long text strip with skew/rotation, translateX loop once

## Render it

The code is in the `video-effects-20` skill, next to this folder:

```
python ../video-effects-20/scripts/effects.py ribbon-wrap --a clip.mp4 --a-start 40 --text "AI Series" --out ribbon-wrap.mp4
```

Resolve `../video-effects-20` from this skill's own folder. Check one frame first with
`--still 0.5 --out check.png`. Use `--size 1080x1920` for Shorts and Reels, `--dur` to change the length.
All options: `python ../video-effects-20/scripts/effects.py --help`.

Apply it to the moment the user names. If no moment is given, suggest 1-3 places where it carries
meaning. The clip has no sound: lay it over the original audio at the word that causes it. Follow the
rules in `video-effects-20`.
