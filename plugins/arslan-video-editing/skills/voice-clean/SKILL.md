---
name: voice-clean
description: "Remove background noise and make a recorded voice clear and even (RNNoise + EQ + compression + loudness to -16 LUFS). Use for /voice-clean, 'reduce noise', 'enhance my voice', 'audio is noisy' on any clip, Reel or lecture."
---

# /voice-clean

Needs `ffmpeg` on PATH. Noise model: `../lecture-edit/assets/std.rnnn`, resolved from this skill's folder
(in the filter, write the path with forward slashes and escape the drive colon: `C\:/Users/...`).

```
highpass=f=75,
arnndn=m='<std.rnnn>':mix=0.92,
afftdn=nf=-30:tn=1,
equalizer=f=180:t=q:w=1:g=2,equalizer=f=350:t=q:w=1.2:g=-2,
equalizer=f=3200:t=q:w=1.4:g=3,equalizer=f=7000:t=q:w=2:g=-2,
agate=threshold=0.01:ratio=2.5:attack=4:release=200,
acompressor=threshold=-22dB:ratio=3.2:attack=6:release=180:makeup=2,
alimiter=limit=0.9,
loudnorm=I=-16:TP=-1.5:LRA=8
```

- Resample to 48 kHz first. For Shorts/Reels with music, set loudnorm I=-14 and duck music
  to about -20 dB under the voice.
- If the voice sounds robotic, lower `mix` to 0.8. If hiss remains, set afftdn nf to -25.
- Check: `ffmpeg -i out -af ebur128=framelog=quiet -f null -` -> I close to the target, and
  listen to 10 s at the start, middle and end before delivering.
