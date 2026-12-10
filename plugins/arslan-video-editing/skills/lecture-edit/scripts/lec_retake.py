"""Find small retakes inside the kept pieces: a phrase that is started, then restarted within a few seconds."""
import json, os, re
from lec_config import *
ORDER = order()
plan = json.load(open(os.path.join(L, "plan.json")))
norm = lambda w: re.sub(r"[^\w]", "", w.lower())
out = []
for clip in range(1, len(ORDER) + 1):
    ranges = [(a, b) for c, a, b in plan["pieces"] if c == clip]
    if not ranges: continue
    words = []
    for s in json.load(open(os.path.join(L, stem(ORDER[clip - 1]) + "_src.json"), encoding="utf8")):
        for w, a, b in s["w"]:
            if norm(w) and any(r[0] <= a < r[1] for r in ranges): words.append((norm(w), a, b, w.strip()))
    i = 0
    while i < len(words):
        found = None
        for n in (5, 4, 3, 2):                                 # longest repeated n-gram first
            if i + n > len(words): continue
            g = [x[0] for x in words[i:i + n]]
            for j in range(i + 1, min(len(words) - n + 1, i + 25)):
                if words[j][1] - words[i][1] > 9: break
                if [x[0] for x in words[j:j + n]] == g:
                    found = (n, j); break
            if found: break
        if found:
            n, j = found
            if n >= 3 or (n == 2 and j - i <= 4):
                out.append({"clip": clip, "cut_a": round(words[i][1], 2), "cut_b": round(words[j][1], 2),
                            "first": " ".join(x[3] for x in words[i:j]), "again": " ".join(x[3] for x in words[j:j + n + 3])})
                i = j; continue
        i += 1
json.dump(out, open(os.path.join(L, "retakes.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
for k, r in enumerate(out):
    print(f"#{k} C{r['clip']} {r['cut_a']}-{r['cut_b']} ({r['cut_b'] - r['cut_a']:.1f}s) | {r['first'][:90]} || {r['again'][:60]}")
