---
name: pull-back-reveal
description: "Video effect 17 of 20 - Starts tight on a detail (face/word), pulls back to reveal the full layout. Use when the user types /pull-back-reveal or asks for this effect on a clip, Short, Reel or lecture moment."
---

# /pull-back-reveal

- **Looks like:** Starts tight on a detail (face/word), pulls back to reveal the full layout
- **Best for:** Video opening, revealing the full picture
- **How it works:** Start scale 1.6-2.2 on the detail, ease out to 1.0 over 1.2-1.8s

## Render it

The code is in the `video-effects-20` skill, next to this folder:

```
python ../video-effects-20/scripts/effects.py pull-back-reveal --a slide.png --person talking.mp4 --out pull-back-reveal.mp4
```

Resolve `../video-effects-20` from this skill's own folder. Check one frame first with
`--still 0.5 --out check.png`. Use `--size 1080x1920` for Shorts and Reels, `--dur` to change the length.
All options: `python ../video-effects-20/scripts/effects.py --help`.

Apply it to the moment the user names. If no moment is given, suggest 1-3 places where it carries
meaning. The clip has no sound: lay it over the original audio at the word that causes it. Follow the
rules in `video-effects-20`.
