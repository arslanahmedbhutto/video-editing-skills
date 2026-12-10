---
name: video-effects-20
description: "20 named video effects (grid-dive, title-orbit, magnifying-lens, portal, clone-room, infinite-zoom, cube-spin, liquid-glass, screen-in-screen, frame-break, tile-tunnel, depth-ui, vertigo, phone-fan, shatter, spotlight, pull-back-reveal, ribbon-wrap, zoom-through, head-pop-out). Use when the user types one of these names or slash commands, or asks for 'effects', 'modern lecture look', 'motion effects on my clip'. Gives what each effect is, when to use it, and the script that renders it."
---

# 20 video effects

Every effect is real code in `scripts/effects.py` (Python, PIL, numpy, ffmpeg):

```
python scripts/effects.py list
python scripts/effects.py portal --a scene1.png --b scene2.png --out portal.mp4
python scripts/effects.py portal --still .5 --out check.png
```

- `--a`, `--b`: current and next scene, an image or a video (`--a-start 12.4` picks the second).
- `--person`: the speaker, a transparent PNG or a normal photo/video (cut out with u2netp).
- `--text`, `--kicker`, `--focus x,y`, `--box x,y,w,h`, `--size 1080x1920`, `--fps`, `--dur`.
- The output has no sound. Overlay it on the timeline: `ffmpeg -i main.mp4 -itsoffset T -i fx.mp4
  -filter_complex "[0][1]overlay=enable='between(t,T,T+D)':eof_action=pass" -c:a copy out.mp4`.
- Blurred backgrounds and the tiles in tile-tunnel, depth-ui and phone-fan stay still even when the source is a video.

When chaining effects, keep one main direction (left), cut mid-motion, avoid idle wobble, and start
each effect on the word that causes it.

Use an effect only where it carries meaning. A 20-minute lecture needs 5-8 effect moments,
not all 20. A 30s Short can carry 3-4.

| # | Command | What it looks like | Best use | How to build |
|---|---|---|---|---|
| 01 | /grid-dive | Wall of tiles (slide thumbnails / frames), camera dives into one tile which becomes full screen | Chapter change, "let's go into part 2" | Grid of thumbnails, animate scale + translate so the target tile fills the frame (ease in-out 0.9-1.2s) |
| 02 | /title-orbit | Title text with rings / dots orbiting around it | Channel name, episode title | Ellipse paths, dots positioned by angle(t); text punch-in with back-out ease |
| 03 | /magnifying-lens | Circular lens glides over content and enlarges what is under it | Quiz answer, a number in a chart, small UI text | Circle mask; inside draw the source crop scaled 1.6-2x; ring + shadow |
| 04 | /portal | Glowing ring opens and the next scene is seen through it | Moving from intro to a new world/topic | Circle mask radius grows from 0 to cover frame; glow ring on edge |
| 05 | /clone-room | Several copies of the speaker side by side | "Everyone is using AI", many roles | Person cut-out (segmentation mask) duplicated with offsets + tints |
| 06 | /infinite-zoom | Frame keeps zooming into a smaller copy of itself | Hook, "from zero" loops | Recursive nesting of the frame at 0.5 scale, zoom loop |
| 07 | /cube-spin | Current scene rotates away on a 3D cube face to reveal the next | Before/after, switching topics | Two faces with perspective transform, rotateY 0-90 deg |
| 08 | /liquid-glass | Frosted glass panel with refraction over the video | Lower thirds, captions, info cards | Blur + brighten region behind a rounded panel, soft highlight edge |
| 09 | /screen-in-screen | Content shown inside a device (laptop/phone/monitor) frame | Demos, screen recordings, "live demo" | Draw device bezel; place content scaled inside; slight push-in |
| 10 | /frame-break | Element bursts out of its card border | Key reveal, a word or object leaping out | Draw the element above the card's clip box for a few frames |
| 11 | /tile-tunnel | Frames arranged as a tunnel the camera flies through | Montage, timeline/roadmap | Concentric scaled copies with depth fade, scale over time |
| 12 | /depth-ui | UI cards tilted in 3D with depth and parallax | Agenda, lists, roadmap cards | Perspective transform per card; stagger; shadows by depth |
| 13 | /vertigo | Dolly-zoom: subject stays same size, background warps | Dramatic realisation, "but this was wrong" | Scale background up while scaling subject cut-out down (needs mask) |
| 14 | /phone-fan | Several phone screens fan out like cards | Apps, social examples, multiple results | Rotated phone frames around a pivot, stagger |
| 15 | /shatter | Screen breaks into shards that fly away | Myth-busting ("AI is magic"), hard transition | Voronoi/triangle shards with random velocity + rotation |
| 16 | /spotlight | Everything dims except a highlighted area | Definitions, the one line that matters | Dark overlay with a feathered hole; hole eases to target |
| 17 | /pull-back-reveal | Starts tight on a detail (face/word), pulls back to reveal the full layout | Video opening, revealing the full picture | Start scale 1.6-2.2 on the detail, ease out to 1.0 over 1.2-1.8s |
| 18 | /ribbon-wrap | A ribbon/band of text wraps across the screen | Series name, repeated keyword | Long text strip with skew/rotation, translateX loop once |
| 19 | /zoom-through | Camera zooms through an element (a letter, a hole) into the next scene | Hook to content, chapter transition | Scale an element until its interior fills the frame, cut inside |
| 20 | /head-pop-out | Speaker's head pops out above the camera card border | Emphasis moments, chapter starts | Person mask; draw the cut-out above the card clip, card border below it |

## Rules
- Keep the face visible and unblocked; effects sit on content, not on the speaker's mouth.
- Never use an effect to fake a real result (no fake numbers, no fake app UI presented as real).
- Each effect ≤ 2.5s unless it is a full scene. Repeat a small set (2-3 transitions) through a film.
- Check frames before the full render (stills at each effect's start/peak/end).
