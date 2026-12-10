import json, os
from lec_config import *
order = order()
out = []
for n, f in enumerate(order, 1):
    p = os.path.join(L, stem(f) + ".json")
    if not os.path.exists(p): out.append(f"## C{n} {f} (missing)"); continue
    d = json.load(open(p, encoding="utf8"))
    out.append(f"## C{n} {f}")
    for s in d["segments"]:
        out.append(f"{s['s']:6.1f}-{s['e']:6.1f} {s['t'].strip()}")
open(os.path.join(L, "transcript.txt"), "w", encoding="utf8").write("\n".join(out))
print(len(out))
