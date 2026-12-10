---
name: magnifying-lens
description: "Video effect 03 of 20 - Circular lens glides over content and enlarges what is under it. Use when the user types /magnifying-lens or asks for this effect on a clip, Short, Reel or lecture moment."
---

# /magnifying-lens

- **Looks like:** Circular lens glides over content and enlarges what is under it
- **Best for:** Quiz answer, a number in a chart, small UI text
- **How it works:** Circle mask; inside draw the source crop scaled 1.6-2x; ring + shadow

## Render it

The code is in the `video-effects-20` skill, next to this folder:

```
python ../video-effects-20/scripts/effects.py magnifying-lens --a slide.png --focus .62,.48 --out magnifying-lens.mp4
```

Resolve `../video-effects-20` from this skill's own folder. Check one frame first with
`--still 0.5 --out check.png`. Use `--size 1080x1920` for Shorts and Reels, `--dur` to change the length.
All options: `python ../video-effects-20/scripts/effects.py --help`.

Apply it to the moment the user names. If no moment is given, suggest 1-3 places where it carries
meaning. The clip has no sound: lay it over the original audio at the word that causes it. Follow the
rules in `video-effects-20`.
