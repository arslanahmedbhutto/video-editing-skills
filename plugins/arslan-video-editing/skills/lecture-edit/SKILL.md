---
name: lecture-edit
description: "Build a long-form lecture video (1920x1080) from raw camera clips plus the HTML slide deck - clean voice, blurred camera background, face enhance, slides synced to the spoken words, modern motion effects. Use when the user says /lecture-edit, 'make the lecture', 'edit Lecture N', or drops raw lecture clips in a folder."
---

# /lecture-edit - modern lecture from raw clips + slides

All scripts read one file, `project.json`, in the lecture folder. Start from `project.example.json`;
it belongs to the working sample in the repo's `examples/mini-lecture`.

Needs: Python with `av numpy pillow onnxruntime openai-whisper`, `ffmpeg`, Node with `puppeteer-core`
(`npm i puppeteer-core` in the lecture folder), Edge or Chrome, and `~/.u2net/u2netp.onnx` (person mask).
`assets/std.rnnn` (RNNoise) is included. Run every script from the lecture folder, or set `LEC_PROJECT`.

```
cd <lecture folder>                              # project.json is here; S = this skill's scripts folder
node S/lec_deck.js shots && node S/lec_extra.js  # slides -> images
python S/lec_transcribe.py && python S/lec_source_lang.py && python S/lec_vad.py && python S/lec_dump.py
#   read lec/transcript.txt, then write blocks, beats and pops in project.json
python S/lec_edl.py plan && python S/lec_retake.py   # show the list; confirmed numbers go in "cut_retakes"
python S/lec_edl.py && python S/lec_seg.py 10
python S/lec_render.py stills 1,30,90            # check these before the long render
python S/lec_render.py video && python S/lec_verify.py
```

## project.json
- Clips are numbered from 1; times are seconds inside the clip. Slide images are `sNN_tMM` (slide, step).
- `blocks`: per slide, `parts` [clip, in, out], `steps` [clip, time] for each slide step, or `seq`
  [clip, time, image] to name images; optional `notes` and `count` (quiz countdown).
- `beats` (intro words: hero, burst, myth, orbit), `pops` (side panel), `spotlight`, `lens`, `demo_slides`,
  `clicks` (interactive slide states), `lecture_from_slide` (presenter view before it), `language`,
  `face_focus` [x, y] (where the face is, for the opening close-up).
- Slide deck: `.slide` elements with `.step` elements inside, ArrowRight = next step, Home = first slide.

## Before you start
- Ask which folder. Expect: slide deck (.html), raw clips (.MP4/.MOV), maybe a `clean` subfolder.
- If the user trimmed the clips already (`clean` folder), trust every word in them: do NOT auto-cut
  retakes, only compress long pauses.
- Tell the user the render time up front: about 10-11 min of render per 1 min of video on a 4-core PC
  (20 min lecture ~ 3.5 h). Offer the parallel-chunk render (below) for anything over 10 min.

## Pipeline
1. **Order + transcribe** - `lec_transcribe.py` (whisper small, translate, word timestamps) and
   `lec_source_lang.py` (a pass in the spoken language; the translate pass drops speech). Skip files already done.
2. **Silence map** - `lec_vad.py`: 20 ms dB frames per clip -> `vad.json`.
3. **Slides** - `lec_deck.js` captures every slide step at 1920x1080 (`#rec` mode, ArrowRight per
   step); `lec_extra.js` captures clicked/interactive states.
4. **Edit list** - `lec_edl.py`: blocks of (slide, parts=(clip,in,out), steps=(clip,time)).
   - Cut points snap to the quietest 20 ms frame within 0.6 s.
   - Pauses > 1.0 s become 0.5 s.
   - Retakes: `lec_retake.py` lists repeated phrases. **Show the list to the user and let the user
     confirm** before cutting. Never auto-cut in the intro. Check each candidate against the
     English pass - in one lecture a "retake" was a real sentence and 8 s of intro was lost.
   - Each piece = exactly N = round(len*30) video frames; audio is padded/trimmed to N*1600
     samples. Output timeline uses the same rounded lengths. This keeps lips in sync.
   - If the first step lands > 3 s after a slide starts, show it at start + 1.2 s.
5. **Camera + voice** - one ffmpeg pass (in `lec_edl.py`): 3:4 centre crop (or `camera_crop`) -> 740x988, fps 30,
   `-fps_mode cfr`. Voice chain: see `/voice-clean`.
6. **Person masks** - `lec_seg.py 10`: u2netp mask every 10 frames (0.5 s/mask). Rerun whenever the
   camera track is rebuilt.
7. **Compose** - `lec_render.py`: PIL frames piped to ffmpeg (libx264 CRF 18, bt709, AAC 192k).
   `python lec_render.py stills 1,30,90` for test stills first; `python lec_render.py video` for the full render.
   - Camera frame is chosen by its timestamp (`f.time*30`), never by counting frames.
   - Layout: presenter mode (big camera right) for intro; lecture mode slide 40,107 1488x837,
     camera card 330x440 bottom-right, glass side panel top-right; navy gradient; no big logo
     (the user can add a watermark later).
   - Effects from `/video-effects-20` (5-8 moments in a 20 min lecture): pull-back-reveal open,
     kinetic words in intro on the spoken word, title-orbit on the channel name, shatter on a myth,
     depth-ui slide entries, push-left seams, grid-dive at chapter changes, head-pop-out,
     spotlight on definitions, magnifying-lens on quiz answers, screen-in-screen laptop for demos.
8. **Verify** - frames with `ffmpeg -ss T -i file -frames:v 1` (not PyAV seek) on a contact sheet
   (`sheet.py`), ebur128 loudness (target -16 LUFS), count of FRAME ERROR lines, and check that
   camera frame count = audio samples / 1600.

## Parallel render (faster)
Split NF frames into 3 ranges, run 3 processes each writing its own mp4 (video only), concat with
`ffmpeg -f concat -c copy`, then mux the audio from the camera track. About 35-40% faster on 4 cores.

## Deliver
- `lecture_1080p.mp4` (the `output` name in project.json), plus chapter list (from `plan.json`).
- Report: duration, chapters, what was cut, which effects where. Ask the user to watch once with headphones.
