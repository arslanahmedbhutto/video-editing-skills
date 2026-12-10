"""Shared settings for the lecture scripts. Every script reads <project>/project.json and works in <project>/lec.
The project is the current folder, or the folder in LEC_PROJECT."""
import glob, json, os, shutil
from PIL import ImageFont
PROJECT = os.path.abspath(os.environ.get("LEC_PROJECT", "."))
_f = os.path.join(PROJECT, "project.json")
if not os.path.exists(_f): raise SystemExit(f"{_f} not found. Run inside the lecture folder or set LEC_PROJECT (see project.example.json).")
CFG = json.load(open(_f, encoding="utf8"))
L = os.path.join(PROJECT, "lec"); os.makedirs(L, exist_ok=True)
D = os.path.join(PROJECT, CFG.get("clips_dir", "."))
OUT = os.path.join(PROJECT, CFG.get("output", "lecture_1080p.mp4"))
RNNN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "std.rnnn")
U2NETP = os.environ.get("U2NET_MODEL", os.path.expanduser("~/.u2net/u2netp.onnx"))

def ffmpeg():
    here = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin", "ffmpeg.exe")
    p = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or (here if os.path.exists(here) else None)
    if not p: raise SystemExit("ffmpeg not found: install it, or set FFMPEG=/path/to/ffmpeg")
    return p

def path_with_ffmpeg():
    """whisper calls plain `ffmpeg`, so make sure it is on PATH"""
    os.environ["PATH"] = os.path.dirname(ffmpeg()) + os.pathsep + os.environ["PATH"]

def clips():
    """clip file names in lecture order: project.json "clips", or every video in clips_dir by recording time"""
    if CFG.get("clips"): return CFG["clips"]
    skip = os.path.abspath(OUT)
    fs = [f for f in glob.glob(os.path.join(D, "*")) if f.lower().endswith((".mp4", ".mov", ".mkv", ".m4v")) and os.path.abspath(f) != skip]
    return [os.path.basename(f) for f in sorted(fs, key=os.path.getmtime)]

def order(): return json.load(open(os.path.join(L, "order.json"), encoding="utf8"))
def stem(f): return os.path.splitext(f)[0]

FONTS = {"black": ["seguibl.ttf", "Arial Black.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"],
         "bold": ["segoeuib.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"],
         "semi": ["seguisb.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"]}
_fc = {}
def F(kind, size):
    if (kind, size) not in _fc:
        for n in FONTS[kind]:
            try: _fc[kind, size] = ImageFont.truetype(n, size); break
            except OSError: pass
        else: _fc[kind, size] = ImageFont.load_default(size)
    return _fc[kind, size]
