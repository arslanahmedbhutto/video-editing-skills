"""Renders the README pictures with the same code the skills use: one animated preview per effect plus contact sheets.
  python tools/make_gallery.py            everything
  python tools/make_gallery.py stills     only the contact sheets"""
import os, sys
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "plugins", "arslan-video-editing", "skills", "video-effects-20", "scripts"))
import effects as fx
OUT = os.path.join(ROOT, "docs", "images"); os.makedirs(OUT, exist_ok=True)
ARGS = {
    "magnifying-lens": ["--focus", ".505,.39"], "spotlight": ["--box", ".055,.29,.89,.22"],
    "title-orbit": ["--text", "YOUR CHANNEL", "--kicker", "WELCOME TO"], "liquid-glass": ["--text", "Machine Learning", "--kicker", "KEY IDEA"],
    "frame-break": ["--text", "WOW!"], "ribbon-wrap": ["--text", "AI Series"], "zoom-through": ["--text", "START"],
}
def scene(name, size): return fx.make_scene(fx.parser().parse_args([name, "--size", size] + ARGS.get(name, [])))

def sheet(size, tile, cols, out, names=None):
    names = names or list(fx.EFFECTS); tw, th = tile; g = 14; bar = 46; rows = -(-len(names) // cols)
    S = Image.new("RGB", (cols * (tw + g) + g, rows * (th + bar + g) + g), fx.NAVY); d = ImageDraw.Draw(S)
    for i, n in enumerate(names):
        fn, dur, k = fx.EFFECTS[n]; im = fn(scene(n, size), k).convert("RGB").resize(tile, Image.LANCZOS)
        x, y = g + i % cols * (tw + g), g + i // cols * (th + bar + g); fx.put(S, fx.rounded(im, 10), x, y)
        d.text((x + 4, y + th + 8), f"{list(fx.EFFECTS).index(n) + 1:02d}", font=fx.font("black", 20), fill=fx.GOLD); d.text((x + 38, y + th + 8), f"/{n}", font=fx.font("bold", 20), fill=fx.WHITE)
    S.save(os.path.join(OUT, out), quality=88); print(out, S.size, flush=True)

sheet("1280x720", (448, 252), 4, "effects-overview.jpg")
sheet("720x1280", (270, 480), 5, "shorts-overview.jpg", ["grid-dive", "head-pop-out", "shatter", "portal", "phone-fan"])
if "stills" not in sys.argv:
    for n, (fn, dur, _) in fx.EFFECTS.items():
        s = scene(n, "960x540"); fps = 15; c = round(dur * fps)
        fr = [fn(s, i / (c - 1)).convert("RGB").resize((480, 270), Image.LANCZOS) for i in range(c)]
        ms = [round(1000 / fps)] * c; ms[0] = 350; ms[-1] = 900
        p = os.path.join(OUT, n + ".webp"); fr[0].save(p, save_all=True, append_images=fr[1:], duration=ms, loop=0, quality=68, method=5)
        print(n, os.path.getsize(p) // 1024, "KB", flush=True)
