---
name: retake-cut
description: "Find and remove retakes, false starts, stutters and long gaps from raw recordings without losing real sentences. Use for /retake-cut, 'remove retakes', 'remove gaps', 'make it smooth', 'cut the mistakes'."
---

# /retake-cut

1. Transcribe twice with whisper (small): once in the spoken language and once translated to English,
   both with word timestamps. The first catches repeats; the second shows what was actually said.
2. Silence map: 20 ms frames in dB; speech = above the per-clip threshold.
3. Candidates: repeated 2-4 word n-grams within 8 s (the lecture-edit skill's `scripts/lec_retake.py`).
   Cut from the start of the first attempt to the start of the restart.
4. **Confirm with the user**: show a table - clip, time, what is cut (English), length. Default
   OFF for any cut longer than 3 s and anything in the first 60 s. Never cut a candidate whose
   English shows a complete new sentence.
5. Pauses > 1.0 s -> 0.5 s. Snap every cut to the quietest frame within 0.6 s. 20 ms audio fades.
6. Make every piece an exact number of frames (round(len*30)); pad/trim audio to match so
   the face never drifts from the voice.
7. If the user already trimmed the clips, skip steps 3-4 and only do 5-6.

Report the final list of cuts with times so the user can check them by ear.
