---
name: portal
description: "Video effect 04 of 20 - Glowing ring opens and the next scene is seen through it. Use when the user types /portal or asks for this effect on a clip, Short, Reel or lecture moment."
---

# /portal

- **Looks like:** Glowing ring opens and the next scene is seen through it
- **Best for:** Moving from intro to a new world/topic
- **How it works:** Circle mask radius grows from 0 to cover frame; glow ring on edge

## Render it

The code is in the `video-effects-20` skill, next to this folder:

```
python ../video-effects-20/scripts/effects.py portal --a current.png --b next.png --out portal.mp4
```

Resolve `../video-effects-20` from this skill's own folder. Check one frame first with
`--still 0.5 --out check.png`. Use `--size 1080x1920` for Shorts and Reels, `--dur` to change the length.
All options: `python ../video-effects-20/scripts/effects.py --help`.

Apply it to the moment the user names. If no moment is given, suggest 1-3 places where it carries
meaning. The clip has no sound: lay it over the original audio at the word that causes it. Follow the
rules in `video-effects-20`.
