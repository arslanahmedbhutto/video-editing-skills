import os, av
import numpy as np
from PIL import Image, ImageDraw
from lec_config import *
F_ = OUT
c = av.open(F_); v = c.streams.video[0]; a = c.streams.audio[0]
print("MB", round(os.path.getsize(F_) / 1e6), "dur", round(c.duration / 1e6, 2), v.width, v.height, float(v.average_rate), v.codec_context.name, v.pix_fmt, a.codec_context.name, a.rate)
dur = c.duration / 1e6; want = [round(dur * (i + .5) / 12, 1) for i in range(12)]
got = {}
for w in want:
    c.seek(int(w * 1e6), any_frame=False, backward=True, stream=v)
    for fr in c.decode(video=0):
        if fr.time >= w: got[w] = fr.to_image(); break
c = av.open(F_); e = []; ts = []
for fr in c.decode(audio=0):
    x = fr.to_ndarray(); e.append(float(np.sqrt((x ** 2).mean()))); ts.append(fr.time)
e = np.array(e); ts = np.array(ts)
db = 20 * np.log10(e + 1e-9)
print("audio rms dB median", round(float(np.median(db)), 1), "p95", round(float(np.percentile(db, 95)), 1), "max", round(float(db.max()), 1))
print("silent stretches >2s:", sum(1 for i in range(0, len(db) - 90, 90) if db[i:i + 90].max() < -45))
cols = 4; w, h = 480, 270
S = Image.new("RGB", (cols * w, 3 * h))
for n, k in enumerate(want):
    im = got[k].convert("RGB").resize((w, h)); ImageDraw.Draw(im).text((5, h - 14), str(k), fill="red")
    S.paste(im, (n % cols * w, n // cols * h))
S.save(os.path.join(L, "final_sheet.png"))
