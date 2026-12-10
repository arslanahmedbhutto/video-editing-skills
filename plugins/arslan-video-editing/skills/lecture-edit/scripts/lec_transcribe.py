import json, os
from lec_config import *
path_with_ffmpeg()
import whisper
m = whisper.load_model(CFG.get("whisper_model", "small"))
files = clips()
json.dump(files, open(os.path.join(L, "order.json"), "w", encoding="utf8"))
for f in files:
    name = stem(f)
    dst = os.path.join(L, name + ".json")
    if os.path.exists(dst): continue
    r = m.transcribe(os.path.join(D, f), task="translate", word_timestamps=True, fp16=False, condition_on_previous_text=False)
    json.dump({"lang": r.get("language"), "segments": [{"s": s["start"], "e": s["end"], "t": s["text"], "w": [[w["word"], w["start"], w["end"]] for w in s.get("words", [])]} for s in r["segments"]]},
              open(dst, "w", encoding="utf8"), ensure_ascii=False, default=float)
    print(name, r.get("language"), len(r["segments"]), flush=True)
print("ALL DONE")
