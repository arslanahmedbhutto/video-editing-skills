---
name: screen-in-screen
description: "Video effect 09 of 20 - Content shown inside a device (laptop/phone/monitor) frame. Use when the user types /screen-in-screen or asks for this effect on a clip, Short, Reel or lecture moment."
---

# /screen-in-screen

- **Looks like:** Content shown inside a device (laptop/phone/monitor) frame
- **Best for:** Demos, screen recordings, "live demo"
- **How it works:** Draw device bezel; place content scaled inside; slight push-in

## Render it

The code is in the `video-effects-20` skill, next to this folder:

```
python ../video-effects-20/scripts/effects.py screen-in-screen --a background.png --b screen-recording.mp4 --b-start 20 --dur 5 --out screen-in-screen.mp4
```

Resolve `../video-effects-20` from this skill's own folder. Check one frame first with
`--still 0.5 --out check.png`. Use `--size 1080x1920` for Shorts and Reels, `--dur` to change the length.
All options: `python ../video-effects-20/scripts/effects.py --help`.

Apply it to the moment the user names. If no moment is given, suggest 1-3 places where it carries
meaning. The clip has no sound: lay it over the original audio at the word that causes it. Follow the
rules in `video-effects-20`.
