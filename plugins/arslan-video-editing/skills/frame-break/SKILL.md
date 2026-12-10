---
name: frame-break
description: "Video effect 10 of 20 - Element bursts out of its card border. Use when the user types /frame-break or asks for this effect on a clip, Short, Reel or lecture moment."
---

# /frame-break

- **Looks like:** Element bursts out of its card border
- **Best for:** Key reveal, a word or object leaping out
- **How it works:** Draw the element above the card's clip box for a few frames

## Render it

The code is in the `video-effects-20` skill, next to this folder:

```
python ../video-effects-20/scripts/effects.py frame-break --a background.png --b card.png --text "WOW!" --out frame-break.mp4
```

Resolve `../video-effects-20` from this skill's own folder. Check one frame first with
`--still 0.5 --out check.png`. Use `--size 1080x1920` for Shorts and Reels, `--dur` to change the length.
All options: `python ../video-effects-20/scripts/effects.py --help`.

Apply it to the moment the user names. If no moment is given, suggest 1-3 places where it carries
meaning. The clip has no sound: lay it over the original audio at the word that causes it. Follow the
rules in `video-effects-20`.
