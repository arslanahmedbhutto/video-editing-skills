---
name: depth-ui
description: "Video effect 12 of 20 - UI cards tilted in 3D with depth and parallax. Use when the user types /depth-ui or asks for this effect on a clip, Short, Reel or lecture moment."
---

# /depth-ui

- **Looks like:** UI cards tilted in 3D with depth and parallax
- **Best for:** Agenda, lists, roadmap cards
- **How it works:** Perspective transform per card; stagger; shadows by depth

## Render it

The code is in the `video-effects-20` skill, next to this folder:

```
python ../video-effects-20/scripts/effects.py depth-ui --a card1.png --b card2.png --out depth-ui.mp4
```

Resolve `../video-effects-20` from this skill's own folder. Check one frame first with
`--still 0.5 --out check.png`. Use `--size 1080x1920` for Shorts and Reels, `--dur` to change the length.
All options: `python ../video-effects-20/scripts/effects.py --help`.

Apply it to the moment the user names. If no moment is given, suggest 1-3 places where it carries
meaning. The clip has no sound: lay it over the original audio at the word that causes it. Follow the
rules in `video-effects-20`.
