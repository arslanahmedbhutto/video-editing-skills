---
name: tile-tunnel
description: "Video effect 11 of 20 - Frames arranged as a tunnel the camera flies through. Use when the user types /tile-tunnel or asks for this effect on a clip, Short, Reel or lecture moment."
---

# /tile-tunnel

- **Looks like:** Frames arranged as a tunnel the camera flies through
- **Best for:** Montage, timeline/roadmap
- **How it works:** Concentric scaled copies with depth fade, scale over time

## Render it

The code is in the `video-effects-20` skill, next to this folder:

```
python ../video-effects-20/scripts/effects.py tile-tunnel --a first.png --b destination.png --out tile-tunnel.mp4
```

Resolve `../video-effects-20` from this skill's own folder. Check one frame first with
`--still 0.5 --out check.png`. Use `--size 1080x1920` for Shorts and Reels, `--dur` to change the length.
All options: `python ../video-effects-20/scripts/effects.py --help`.

Apply it to the moment the user names. If no moment is given, suggest 1-3 places where it carries
meaning. The clip has no sound: lay it over the original audio at the word that causes it. Follow the
rules in `video-effects-20`.
