---
name: vertigo
description: "Video effect 13 of 20 - Dolly-zoom: subject stays same size, background warps. Use when the user types /vertigo or asks for this effect on a clip, Short, Reel or lecture moment."
---

# /vertigo

- **Looks like:** Dolly-zoom: subject stays same size, background warps
- **Best for:** Dramatic realisation, "but this was wrong"
- **How it works:** Scale background up while scaling subject cut-out down (needs mask)

## Render it

The code is in the `video-effects-20` skill, next to this folder:

```
python ../video-effects-20/scripts/effects.py vertigo --person talking.mp4 --person-start 31 --out vertigo.mp4
```

Resolve `../video-effects-20` from this skill's own folder. Check one frame first with
`--still 0.5 --out check.png`. Use `--size 1080x1920` for Shorts and Reels, `--dur` to change the length.
All options: `python ../video-effects-20/scripts/effects.py --help`.

Apply it to the moment the user names. If no moment is given, suggest 1-3 places where it carries
meaning. The clip has no sound: lay it over the original audio at the word that causes it. Follow the
rules in `video-effects-20`.
