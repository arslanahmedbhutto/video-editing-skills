---
name: head-pop-out
description: "Video effect 20 of 20 - Speaker's head pops out above the camera card border. Use when the user types /head-pop-out or asks for this effect on a clip, Short, Reel or lecture moment."
---

# /head-pop-out

- **Looks like:** Speaker's head pops out above the camera card border
- **Best for:** Emphasis moments, chapter starts
- **How it works:** Person mask; draw the cut-out above the card clip, card border below it

## Render it

The code is in the `video-effects-20` skill, next to this folder:

```
python ../video-effects-20/scripts/effects.py head-pop-out --a background.png --person talking.mp4 --person-start 15 --out head-pop-out.mp4
```

Resolve `../video-effects-20` from this skill's own folder. Check one frame first with
`--still 0.5 --out check.png`. Use `--size 1080x1920` for Shorts and Reels, `--dur` to change the length.
All options: `python ../video-effects-20/scripts/effects.py --help`.

Apply it to the moment the user names. If no moment is given, suggest 1-3 places where it carries
meaning. The clip has no sound: lay it over the original audio at the word that causes it. Follow the
rules in `video-effects-20`.
