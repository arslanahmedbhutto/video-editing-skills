---
name: zoom-through
description: "Video effect 19 of 20 - Camera zooms through an element (a letter, a hole) into the next scene. Use when the user types /zoom-through or asks for this effect on a clip, Short, Reel or lecture moment."
---

# /zoom-through

- **Looks like:** Camera zooms through an element (a letter, a hole) into the next scene
- **Best for:** Hook to content, chapter transition
- **How it works:** Scale an element until its interior fills the frame, cut inside

## Render it

The code is in the `video-effects-20` skill, next to this folder:

```
python ../video-effects-20/scripts/effects.py zoom-through --a current.png --b next.png --text "START" --out zoom-through.mp4
```

Resolve `../video-effects-20` from this skill's own folder. Check one frame first with
`--still 0.5 --out check.png`. Use `--size 1080x1920` for Shorts and Reels, `--dur` to change the length.
All options: `python ../video-effects-20/scripts/effects.py --help`.

Apply it to the moment the user names. If no moment is given, suggest 1-3 places where it carries
meaning. The clip has no sound: lay it over the original audio at the word that causes it. Follow the
rules in `video-effects-20`.
