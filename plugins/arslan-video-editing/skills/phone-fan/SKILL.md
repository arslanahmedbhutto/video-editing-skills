---
name: phone-fan
description: "Video effect 14 of 20 - Several phone screens fan out like cards. Use when the user types /phone-fan or asks for this effect on a clip, Short, Reel or lecture moment."
---

# /phone-fan

- **Looks like:** Several phone screens fan out like cards
- **Best for:** Apps, social examples, multiple results
- **How it works:** Rotated phone frames around a pivot, stagger

## Render it

The code is in the `video-effects-20` skill, next to this folder:

```
python ../video-effects-20/scripts/effects.py phone-fan --a app1.png --b app2.png --size 1080x1920 --out phone-fan.mp4
```

Resolve `../video-effects-20` from this skill's own folder. Check one frame first with
`--still 0.5 --out check.png`. Use `--size 1080x1920` for Shorts and Reels, `--dur` to change the length.
All options: `python ../video-effects-20/scripts/effects.py --help`.

Apply it to the moment the user names. If no moment is given, suggest 1-3 places where it carries
meaning. The clip has no sound: lay it over the original audio at the word that causes it. Follow the
rules in `video-effects-20`.
