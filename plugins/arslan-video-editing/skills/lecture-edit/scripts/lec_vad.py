"""Speech/silence map per clip (20 ms frames), saved for snapping cuts to pauses."""
import json, os, av
import numpy as np
from lec_config import *
order = order()
out = {}
for f in order:
    c = av.open(os.path.join(D, f)); res = av.AudioResampler(format="flt", layout="mono", rate=16000)
    x = np.concatenate([r.to_ndarray().ravel() for fr in c.decode(audio=0) for r in res.resample(fr)])
    hop = 320; n = len(x) // hop
    db = 20 * np.log10(np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    floor = np.percentile(db, 10); th = floor + 12
    sp = (db > th).astype(int)
    out[f] = {"db": [round(float(v), 1) for v in db], "th": float(th), "floor": float(floor)}
    gaps = []; s = None
    for i, v in enumerate(sp):
        if not v and s is None: s = i
        if v and s is not None:
            if (i - s) * .02 >= 1.5: gaps.append((round(s * .02, 1), round(i * .02, 1)))
            s = None
    if s is not None and (n - s) * .02 >= 1.5: gaps.append((round(s * .02, 1), round(n * .02, 1)))
    print(f, "floor", round(floor), "th", round(th), "gaps>=1.5s:", gaps)
json.dump(out, open(os.path.join(L, "vad.json"), "w"))
