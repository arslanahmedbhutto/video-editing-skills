---
name: liquid-glass
description: "Video effect 08 of 20 - Frosted glass panel with refraction over the video. Use when the user types /liquid-glass or asks for this effect on a clip, Short, Reel or lecture moment."
---

# /liquid-glass

- **Looks like:** Frosted glass panel with refraction over the video
- **Best for:** Lower thirds, captions, info cards
- **How it works:** Blur + brighten region behind a rounded panel, soft highlight edge

## Render it

The code is in the `video-effects-20` skill, next to this folder:

```
python ../video-effects-20/scripts/effects.py liquid-glass --a clip.mp4 --a-start 8 --text "Machine Learning" --kicker "KEY IDEA" --out liquid-glass.mp4
```

Resolve `../video-effects-20` from this skill's own folder. Check one frame first with
`--still 0.5 --out check.png`. Use `--size 1080x1920` for Shorts and Reels, `--dur` to change the length.
All options: `python ../video-effects-20/scripts/effects.py --help`.

Apply it to the moment the user names. If no moment is given, suggest 1-3 places where it carries
meaning. The clip has no sound: lay it over the original audio at the word that causes it. Follow the
rules in `video-effects-20`.
