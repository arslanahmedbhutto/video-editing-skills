import json, os
from lec_config import *
path_with_ffmpeg()
import whisper
m = whisper.load_model(CFG.get("whisper_model", "small"))
for f in order():
    dst = os.path.join(L, stem(f) + "_src.json")
    if os.path.exists(dst): continue
    r = m.transcribe(os.path.join(D, f), language=CFG.get("language"), word_timestamps=True, fp16=False, condition_on_previous_text=False)
    json.dump([{"s": s["start"], "e": s["end"], "t": s["text"], "w": [[w["word"], w["start"], w["end"]] for w in s.get("words", [])]} for s in r["segments"]],
              open(dst, "w", encoding="utf8"), ensure_ascii=False, default=float)
    print(f, len(r["segments"]), flush=True)
print("ALL DONE")
