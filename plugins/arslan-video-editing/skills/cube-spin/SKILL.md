---
name: cube-spin
description: "Video effect 07 of 20 - Current scene rotates away on a 3D cube face to reveal the next. Use when the user types /cube-spin or asks for this effect on a clip, Short, Reel or lecture moment."
---

# /cube-spin

- **Looks like:** Current scene rotates away on a 3D cube face to reveal the next
- **Best for:** Before/after, switching topics
- **How it works:** Two faces with perspective transform, rotateY 0-90 deg

## Render it

The code is in the `video-effects-20` skill, next to this folder:

```
python ../video-effects-20/scripts/effects.py cube-spin --a before.png --b after.png --out cube-spin.mp4
```

Resolve `../video-effects-20` from this skill's own folder. Check one frame first with
`--still 0.5 --out check.png`. Use `--size 1080x1920` for Shorts and Reels, `--dur` to change the length.
All options: `python ../video-effects-20/scripts/effects.py --help`.

Apply it to the moment the user names. If no moment is given, suggest 1-3 places where it carries
meaning. The clip has no sound: lay it over the original audio at the word that causes it. Follow the
rules in `video-effects-20`.
