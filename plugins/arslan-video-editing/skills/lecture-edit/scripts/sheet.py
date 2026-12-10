"""Contact sheet from images: python sheet.py out.png still1.png still2.png ..."""
import os, sys
from PIL import Image, ImageDraw
out, fs = sys.argv[1], sys.argv[2:]
w = 480; h = round(w * Image.open(fs[0]).height / Image.open(fs[0]).width); cols = min(4, len(fs)) if h < w else min(7, len(fs))
S = Image.new("RGB", (cols * (w + 6), -(-len(fs) // cols) * (h + 6)), "#444")
for n, f in enumerate(fs):
    im = Image.open(f).convert("RGB").resize((w, h)); ImageDraw.Draw(im).text((5, h - 14), os.path.basename(f), fill="red")
    S.paste(im, (n % cols * (w + 6), n // cols * (h + 6)))
S.save(out); print(out, S.size)
