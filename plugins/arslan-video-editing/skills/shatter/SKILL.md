---
name: shatter
description: "Video effect 15 of 20 - Screen breaks into shards that fly away. Use when the user types /shatter or asks for this effect on a clip, Short, Reel or lecture moment."
---

# /shatter

- **Looks like:** Screen breaks into shards that fly away
- **Best for:** Myth-busting ("AI is magic"), hard transition
- **How it works:** Voronoi/triangle shards with random velocity + rotation

## Render it

The code is in the `video-effects-20` skill, next to this folder:

```
python ../video-effects-20/scripts/effects.py shatter --a myth.png --b truth.png --out shatter.mp4
```

Resolve `../video-effects-20` from this skill's own folder. Check one frame first with
`--still 0.5 --out check.png`. Use `--size 1080x1920` for Shorts and Reels, `--dur` to change the length.
All options: `python ../video-effects-20/scripts/effects.py --help`.

Apply it to the moment the user names. If no moment is given, suggest 1-3 places where it carries
meaning. The clip has no sound: lay it over the original audio at the word that causes it. Follow the
rules in `video-effects-20`.
