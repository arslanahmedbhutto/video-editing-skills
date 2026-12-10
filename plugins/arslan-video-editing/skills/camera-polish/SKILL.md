---
name: camera-polish
description: "Make a talking-head camera look professional - blur/darken the room behind the speaker with a person mask, brighten and warm the face, crop to a clean card. Use for /camera-polish, 'blur my background', 'enhance my face', 'my face looks dim'."
---

# /camera-polish

1. **Crop**: 3:4 card -> `crop='min(iw,ih*3/4)':'min(ih,iw*4/3)',scale=740:988`. For 9:16 use
   the full height and center on the face.
2. **Face light** (per frame, numpy LUT): `((x/255)**(1/1.06)*1.08 - .04 + .035)*255`, then
   saturation x1.12. ffmpeg alternative: `eq=gamma=1.06:contrast=1.08:brightness=0.035:saturation=1.12,hqdn3d=1.5:1.5:6:6,unsharp=5:5:0.6`.
3. **Background blur**: person mask with `~/.u2net/u2netp.onnx` (onnxruntime, 320x320 input,
   ImageNet mean/std), one mask every 10 frames, linear blend between them
   (the lecture-edit skill's `scripts/lec_seg.py`). Background = downscale x8 -> upscale (fast blur), darken 25%.
   Composite person over it with the mask feathered 2 px.
4. **Head pop-out** (optional): draw the card with background only, then the person cut-out
   lifted 40-60 px, clipped to the card's sides and bottom so the head breaks the top border.

Rules: keep the face and mouth clear of overlays. Rebuild the masks whenever the cut list changes.
Check 4 stills (start, two middle, end) before a long render.
