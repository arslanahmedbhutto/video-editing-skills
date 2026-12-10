---
name: infinite-zoom
description: "Video effect 06 of 20 - Frame keeps zooming into a smaller copy of itself. Use when the user types /infinite-zoom or asks for this effect on a clip, Short, Reel or lecture moment."
---

# /infinite-zoom

- **Looks like:** Frame keeps zooming into a smaller copy of itself
- **Best for:** Hook, "from zero" loops
- **How it works:** Recursive nesting of the frame at 0.5 scale, zoom loop

## Render it

The code is in the `video-effects-20` skill, next to this folder:

```
python ../video-effects-20/scripts/effects.py infinite-zoom --a hook.png --out infinite-zoom.mp4
```

Resolve `../video-effects-20` from this skill's own folder. Check one frame first with
`--still 0.5 --out check.png`. Use `--size 1080x1920` for Shorts and Reels, `--dur` to change the length.
All options: `python ../video-effects-20/scripts/effects.py --help`.

Apply it to the moment the user names. If no moment is given, suggest 1-3 places where it carries
meaning. The clip has no sound: lay it over the original audio at the word that causes it. Follow the
rules in `video-effects-20`.
