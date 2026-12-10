---
name: grid-dive
description: "Video effect 01 of 20 - Wall of tiles (slide thumbnails / frames), camera dives into one tile which becomes full screen. Use when the user types /grid-dive or asks for this effect on a clip, Short, Reel or lecture moment."
---

# /grid-dive

- **Looks like:** Wall of tiles (slide thumbnails / frames), camera dives into one tile which becomes full screen
- **Best for:** Chapter change, "let's go into part 2"
- **How it works:** Grid of thumbnails, animate scale + translate so the target tile fills the frame (ease in-out 0.9-1.2s)

## Render it

The code is in the `video-effects-20` skill, next to this folder:

```
python ../video-effects-20/scripts/effects.py grid-dive --a current.png --b next.png --out grid-dive.mp4
```

Resolve `../video-effects-20` from this skill's own folder. Check one frame first with
`--still 0.5 --out check.png`. Use `--size 1080x1920` for Shorts and Reels, `--dur` to change the length.
All options: `python ../video-effects-20/scripts/effects.py --help`.

Apply it to the moment the user names. If no moment is given, suggest 1-3 places where it carries
meaning. The clip has no sound: lay it over the original audio at the word that causes it. Follow the
rules in `video-effects-20`.
