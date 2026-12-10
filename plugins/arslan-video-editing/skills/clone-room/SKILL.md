---
name: clone-room
description: "Video effect 05 of 20 - Several copies of the speaker side by side. Use when the user types /clone-room or asks for this effect on a clip, Short, Reel or lecture moment."
---

# /clone-room

- **Looks like:** Several copies of the speaker side by side
- **Best for:** "Everyone is using AI", many roles
- **How it works:** Person cut-out (segmentation mask) duplicated with offsets + tints

## Render it

The code is in the `video-effects-20` skill, next to this folder:

```
python ../video-effects-20/scripts/effects.py clone-room --person talking.mp4 --person-start 12 --out clone-room.mp4
```

Resolve `../video-effects-20` from this skill's own folder. Check one frame first with
`--still 0.5 --out check.png`. Use `--size 1080x1920` for Shorts and Reels, `--dur` to change the length.
All options: `python ../video-effects-20/scripts/effects.py --help`.

Apply it to the moment the user names. If no moment is given, suggest 1-3 places where it carries
meaning. The clip has no sound: lay it over the original audio at the word that causes it. Follow the
rules in `video-effects-20`.
