---
name: title-orbit
description: "Video effect 02 of 20 - Title text with rings / dots orbiting around it. Use when the user types /title-orbit or asks for this effect on a clip, Short, Reel or lecture moment."
---

# /title-orbit

- **Looks like:** Title text with rings / dots orbiting around it
- **Best for:** Channel name, episode title
- **How it works:** Ellipse paths, dots positioned by angle(t); text punch-in with back-out ease

## Render it

The code is in the `video-effects-20` skill, next to this folder:

```
python ../video-effects-20/scripts/effects.py title-orbit --a clip.mp4 --a-start 3 --text "YOUR CHANNEL" --kicker "WELCOME TO" --out title-orbit.mp4
```

Resolve `../video-effects-20` from this skill's own folder. Check one frame first with
`--still 0.5 --out check.png`. Use `--size 1080x1920` for Shorts and Reels, `--dur` to change the length.
All options: `python ../video-effects-20/scripts/effects.py --help`.

Apply it to the moment the user names. If no moment is given, suggest 1-3 places where it carries
meaning. The clip has no sound: lay it over the original audio at the word that causes it. Follow the
rules in `video-effects-20`.
