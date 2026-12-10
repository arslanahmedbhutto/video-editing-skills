"""Edit decision list from project.json: keeps the final take of each line, maps speech to slide steps,
compresses long pauses, then builds the edited camera + cleaned audio track."""
import json, os, subprocess
import numpy as np
from lec_config import *
ORDER = order()
VAD = json.load(open(os.path.join(L, "vad.json")))

# chapters: [first slide, label]
CHAPTERS = CFG["chapters"]
# slide blocks: parts = [clip, in, out]; steps = [clip, time] in order; seq/extra = [clip, time, slide image]; notes/count = [clip, time, text]
B = CFG["blocks"]
for b in B: b.setdefault("steps", [])

def speech(clip):
    v = VAD[ORDER[clip - 1]]; return np.array(v["db"]) > v["th"]

def snap(clip, t, rng=.6):
    """move a cut point to the quietest nearby 20 ms frame so no word is clipped"""
    db = np.array(VAD[ORDER[clip - 1]]["db"]); i = int(t / .02)
    lo, hi = max(0, i - int(rng / .02)), min(len(db) - 1, i + int(rng / .02))
    return (lo + int(np.argmin(db[lo:hi + 1]))) * .02

# 1) final kept pieces, with long pauses squeezed (pauses > 1.0 s become 0.5 s)
pieces = []  # (clip, a, b)
for blk in B:
    for clip, a, b in blk["parts"]:
        a, b = snap(clip, a), snap(clip, b)
        sp = speech(clip); i0, i1 = int(a / .02), int(b / .02)
        cur = a; j = i0; s = None
        while j < i1:
            if not sp[j] and s is None: s = j
            if sp[j] and s is not None:
                if (j - s) * .02 > 1.0:
                    cut_a, cut_b = s * .02 + .25, j * .02 - .25
                    if cut_a > cur: pieces.append((clip, cur, cut_a))
                    cur = cut_b
                s = None
            j += 1
        if b - cur > .05: pieces.append((clip, cur, b))

# 1b) remove small in-line retakes (restarted phrase / stutter): cut from first attempt to the restart
RT = []
if CFG.get("cut_retakes"): RT = json.load(open(os.path.join(L, "retakes.json"), encoding="utf8"))   # numbers the user confirmed
cuts = [(RT[k]["clip"], RT[k]["cut_a"] - .04, RT[k]["cut_b"] - .06) for k in CFG.get("cut_retakes", [])]
cuts += [tuple(c) for c in CFG.get("extra_cuts", [])]                                               # [clip, from, to]
for c, a, b in cuts:
    nxt = []
    for pc, pa, pb in pieces:
        if pc != c or b <= pa or a >= pb: nxt.append((pc, pa, pb)); continue
        if a - pa > .05: nxt.append((pc, pa, a))
        if pb - b > .05: nxt.append((pc, b, pb))
    pieces = nxt
print("retake cuts", len(cuts))

# 2) clip time -> output time
out_t = []; T = 0.0
for clip, a, b in pieces: out_t.append((clip, a, b, T)); T += max(1, round((b - a) * 30)) / 30
def to_out(clip, t):
    best = None
    for c, a, b, o in out_t:
        if c != clip: continue
        if a - .001 <= t <= b + .001: return o + (t - a)
        if t < a and (best is None or a < best[0]): best = (a, o)
    return best[1] if best else None

events = {"duration": T, "slides": [], "notes": [], "count": [], "chapters": []}
for blk in B:
    st = to_out(*blk["parts"][0][:2]) if to_out(*blk["parts"][0][:2]) is not None else to_out(blk["parts"][0][0], snap(*blk["parts"][0][:2]))
    n = blk["slide"]
    if "seq" in blk: seq = [[max(st, to_out(c, t)), img] for c, t, img in blk["seq"]]
    else:
        seq = [[max(st, to_out(c, t)), f"s{n:02d}_t{i:02d}"] for i, (c, t) in enumerate(blk["steps"], 1)]
        seq += [[to_out(c, t), img] for c, t, img in blk.get("extra", [])]
    if seq and seq[0][0] > st + 3: seq[0][0] = st + 1.2   # never leave a slide empty
    events["slides"].append({"slide": n, "start": st, "seq": [[st, f"s{n:02d}_t00"]] + seq})
    for c, t, txt in blk.get("notes", []): events["notes"].append({"t": to_out(c, t), "text": txt})
    for c, t, txt in blk.get("count", []): events["count"].append({"t": to_out(c, t), "text": txt})
for s, label in CHAPTERS:
    events["chapters"].append({"t": next(x["start"] for x in events["slides"] if x["slide"] == s), "label": label})
json.dump({"pieces": pieces, "events": events}, open(os.path.join(L, "plan.json"), "w"), indent=1)
print("pieces", len(pieces), "duration", round(T / 60, 2), "min")
for x in events["chapters"]: print(f"{int(x['t'] // 60)}:{int(x['t'] % 60):02d} {x['label']}")

import sys
if 'plan' in sys.argv: sys.exit(0)
# 3) edited camera (cropped 3:4) + cleaned audio, one ffmpeg pass
inputs = []; fc = []
CROP = CFG.get("camera_crop") or "crop='min(iw,ih*3/4)':'min(ih,iw*4/3)'"   # 3:4 around the centre
for k, (clip, a, b) in enumerate(pieces):
    inputs += ["-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", os.path.join(D, ORDER[clip - 1])]
    N = max(1, round((b - a) * 30)); d = N / 30; fade = min(.02, d / 3)   # exact frame count, audio cut to match
    fc.append(f"[{k}:v]{CROP},scale=740:988,setsar=1,fps=30,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=0.5,trim=end_frame={N},setpts=PTS-STARTPTS[v{k}];"
              f"[{k}:a]aresample=48000,asetpts=PTS-STARTPTS,apad=whole_len={N * 1600},atrim=end_sample={N * 1600},asetpts=PTS-STARTPTS,afade=t=in:d={fade:.3f},afade=t=out:st={d - fade:.3f}:d={fade:.3f}[a{k}];")
cat = "".join(f"[v{k}][a{k}]" for k in range(len(pieces)))
fc.append(f"{cat}concat=n={len(pieces)}:v=1:a=1[vc][ac];"
          "[ac]highpass=f=75,arnndn=m='" + RNNN.replace("\\", "/").replace(":", "\\:") + "':mix=0.92,afftdn=nf=-30:tn=1,"
          "equalizer=f=180:t=q:w=1:g=2,equalizer=f=350:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1.4:g=3,equalizer=f=7000:t=q:w=2:g=-2,"
          "agate=threshold=0.01:ratio=2.5:attack=4:release=200,acompressor=threshold=-22dB:ratio=3.2:attack=6:release=180:makeup=2,"
          "alimiter=limit=0.9,loudnorm=I=-16:TP=-1.5:LRA=8[ao]")
open(os.path.join(L, "fc.txt"), "w", encoding="utf8").write("".join(fc))
# ffmpeg 8+ dropped -filter_complex_script for the generic "-/option file" form
old = "filter_complex_script" in subprocess.run([ffmpeg(), "-hide_banner", "-h", "full"], capture_output=True, text=True, errors="ignore").stdout
cmd = [ffmpeg(), "-y", "-hide_banner", "-loglevel", "error"] + inputs + [
    "-filter_complex_script" if old else "-/filter_complex", os.path.join(L, "fc.txt"), "-map", "[vc]", "-map", "[ao]",
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-fps_mode", "cfr", "-r", "30", "-c:a", "pcm_s16le", "-ar", "48000",
    os.path.join(L, "cam_edit2.mov")]
subprocess.run(cmd, check=True)
print("cam_edit done")
