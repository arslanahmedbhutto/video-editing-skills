---
name: shorts-edit
description: "Make a 9:16 YouTube Short / Instagram Reel (1080x1920, 15-45 s) - either a silent animated explainer with music and SFX, or a talking-head cut with captions - plus SRT and caption pack. Use for /shorts-edit, 'make a short', 'make a reel from this', 'Part N short'."
---

# /shorts-edit

Format: 1080x1920, 30 fps, H.264 CRF 18, AAC; loudness -14 LUFS. Keep text inside the safe area
(top 220 px and bottom 380 px stay clear of key text; right 140 px clear of buttons).

## Silent animated Short
- Structure: payoff first (the finished result, 2-3 s) -> equation/hook -> numbered steps,
  each animated (1 idea per 3-5 s) -> result again -> logo + "FOLLOW FOR PART N+1".
- Build as an HTML page with `seek(t)` captured by puppeteer, or the Python compositor, then ffmpeg.
- Realistic UI mockups must be clearly a demo; never fake real numbers or present a fake app as real.
- Music bed (your own, licensed, or the lecture-edit skill's `scripts/music.py`) at -20 dB; soft SFX (pop/tick/soft swoosh). Avoid harsh whooshes.

## Talking-head Short
- Run `/voice-clean`, `/camera-polish` (crop 9:16 on the face), `/retake-cut`.
- Hook in the first 1.5 s, on-screen words on the spoken keyword, captions placed inside the safe area.

## Deliver to one folder per post
- `<slug>_1080x1920.mp4`, `<slug>.srt`, `captions.txt` (title, YouTube description, IG caption,
  hashtags, pinned comment). Send a preview frame sheet before the final export.
- Then offer an upload plan: post time, title A/B, first comment, Shorts -> long video link.
