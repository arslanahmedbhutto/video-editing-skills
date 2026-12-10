---
name: spotlight
description: "Video effect 16 of 20 - Everything dims except a highlighted area. Use when the user types /spotlight or asks for this effect on a clip, Short, Reel or lecture moment."
---

# /spotlight

- **Looks like:** Everything dims except a highlighted area
- **Best for:** Definitions, the one line that matters
- **How it works:** Dark overlay with a feathered hole; hole eases to target

## Render it

The code is in the `video-effects-20` skill, next to this folder:

```
python ../video-effects-20/scripts/effects.py spotlight --a slide.png --box .06,.29,.88,.22 --out spotlight.mp4
```

Resolve `../video-effects-20` from this skill's own folder. Check one frame first with
`--still 0.5 --out check.png`. Use `--size 1080x1920` for Shorts and Reels, `--dur` to change the length.
All options: `python ../video-effects-20/scripts/effects.py --help`.

Apply it to the moment the user names. If no moment is given, suggest 1-3 places where it carries
meaning. The clip has no sound: lay it over the original audio at the word that causes it. Follow the
rules in `video-effects-20`.
