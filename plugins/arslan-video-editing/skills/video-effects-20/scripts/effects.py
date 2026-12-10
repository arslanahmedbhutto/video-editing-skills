"""20 video effects as code (PIL + numpy, frames piped to ffmpeg).

  python effects.py list
  python effects.py grid-dive --a slide1.png --b slide2.png --out dive.mp4
  python effects.py spotlight --a clip.mp4 --a-start 12.4 --box .1,.4,.5,.2 --out spot.mp4
  python effects.py head-pop-out --person talking.mp4 --out pop.mp4
  python effects.py shatter --still .5 --out shard.png

--a / --b   current and next scene: an image or a video (built-in demo art when left out)
--person    speaker: a transparent PNG/WebP, or any photo/video (cut out with the u2netp model)
--size      1920x1080 by default; use 1080x1920 for Shorts and Reels
The output clip has no sound. Put it on the timeline over the original audio.
"""
import argparse, math, os, random, shutil, subprocess
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

NAVY, GOLD, GOLD2, WHITE = (9, 14, 28), (246, 173, 60), (255, 205, 112), (255, 255, 255)
VIDEO = (".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi")

# ------------------------------------------------------------------ helpers
clamp = lambda x, a=0.0, b=1.0: max(a, min(b, x))
lerp = lambda a, b, k: a + (b - a) * k
def ease_out(x): return 1 - (1 - clamp(x)) ** 3
def ease_io(x):
    x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def back(x, s=1.6):
    x = clamp(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def seg(k, a, b): return clamp((k - a) / (b - a))          # part of the effect between a and b, as 0-1

FONTS = {
    "black": ["seguibl.ttf", "Arial Black.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"],
    "bold": ["segoeuib.ttf", "Arial Bold.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"],
    "regular": ["segoeui.ttf", "Arial.ttf", "arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf"],
}
_fonts = {}
def font(kind, size):
    """first font found on this machine; set FX_FONT=/path/to/font.ttf to force one"""
    size = max(4, int(size))
    if (kind, size) not in _fonts:
        for name in ([os.environ["FX_FONT"]] if os.environ.get("FX_FONT") else []) + FONTS[kind]:
            try: _fonts[kind, size] = ImageFont.truetype(name, size); break
            except OSError: pass
        else: _fonts[kind, size] = ImageFont.load_default(size)
    return _fonts[kind, size]

def fit_font(kind, text, size, maxw):
    while size > 12 and font(kind, size).getlength(text) > maxw: size = int(size * .94)
    return font(kind, size)

def cover(im, w, h, fy=.5):
    w, h = max(1, int(w)), max(1, int(h)); s = max(w / im.width, h / im.height); cw, ch = w / s, h / s
    x, y = max(0, im.width - cw) / 2, max(0, im.height - ch) * fy
    return im.resize((w, h), Image.BICUBIC, box=(x, y, min(im.width, x + cw), min(im.height, y + ch)), reducing_gap=2)

def rmask(w, h, r):
    m = Image.new("L", (int(w) * 2, int(h) * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width - 1, m.height - 1), r * 2, fill=255)
    return m.resize((int(w), int(h)), Image.BILINEAR)

def rounded(im, r, outline=None, width=0):
    im = im.convert("RGBA"); im.putalpha(ImageChops.multiply(im.getchannel("A"), rmask(im.width, im.height, r)))
    if outline: ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, outline=outline, width=width)
    return im

def fade(im, op):
    im = im.convert("RGBA")
    if op < .999: im.putalpha(im.getchannel("A").point(lambda v: int(v * clamp(op))))
    return im

def put(img, spr, x, y):
    """alpha-paste that accepts positions outside the frame"""
    spr = spr if spr.mode == "RGBA" else spr.convert("RGBA")
    img.paste(spr, (int(round(x)), int(round(y))), spr)

def shadow(img, x, y, w, h, r, blur, a=130, dy=.6):
    p = int(blur * 3); s = Image.new("L", (int(w) + 2 * p, int(h) + 2 * p), 0)
    ImageDraw.Draw(s).rounded_rectangle((p, p, p + w, p + h), r, fill=a)
    f = 4; s = s.resize((max(1, s.width // f), max(1, s.height // f))).filter(ImageFilter.GaussianBlur(blur / f)).resize(s.size, Image.BILINEAR)
    img.paste((0, 0, 0), (int(x - p), int(y - p + blur * dy)), s)

def blur_dark(im, r, b):
    f = 8; s = im.resize((max(1, im.width // f), max(1, im.height // f)), Image.BILINEAR).filter(ImageFilter.GaussianBlur(r / f))
    return ImageEnhance.Brightness(s.resize(im.size, Image.BICUBIC)).enhance(b)

def quad(img, spr, pts):
    """draw a sprite into four screen points (top-left, top-right, bottom-right, bottom-left)"""
    W, H = img.size
    x0, y0 = int(max(0, min(p[0] for p in pts))), int(max(0, min(p[1] for p in pts)))
    x1, y1 = int(min(W, max(p[0] for p in pts) + 1)), int(min(H, max(p[1] for p in pts) + 1))
    if x1 - x0 < 2 or y1 - y0 < 2: return
    w, h = spr.size; A, B = [], []
    for (xd, yd), (xs, ys) in zip(pts, [(0, 0), (w, 0), (w, h), (0, h)]):
        xd -= x0; yd -= y0
        A += [[xd, yd, 1, 0, 0, 0, -xs * xd, -xs * yd], [0, 0, 0, xd, yd, 1, -ys * xd, -ys * yd]]; B += [xs, ys]
    try: co = np.linalg.solve(np.array(A, float), np.array(B, float))
    except np.linalg.LinAlgError: return
    put(img, spr.convert("RGBA").transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, tuple(co), Image.BICUBIC), x0, y0)

def glow_ring(img, cx, cy, r, width, color=GOLD):
    """bright ring with a soft halo"""
    W, H = img.size; f = 4; s = Image.new("L", (W // f, H // f), 0)
    ImageDraw.Draw(s).ellipse(((cx - r) / f, (cy - r) / f, (cx + r) / f, (cy + r) / f), outline=255, width=max(2, int(width * 2.4 / f)))
    img.paste(color, (0, 0), s.filter(ImageFilter.GaussianBlur(width * 1.3 / f)).resize((W, H), Image.BILINEAR))
    ImageDraw.Draw(img).ellipse((cx - r, cy - r, cx + r, cy + r), outline=GOLD2, width=max(2, int(width * .5)))

# ------------------------------------------------------------------ sources
class Source:
    """an image, or a video read forward frame by frame"""
    def __init__(self, path, start=0.0):
        self.path, self.start, self.im, self.it, self.nxt = path, start, None, None, None
        if path.lower().endswith(VIDEO):
            import av
            self.c = av.open(path); self.c.streams.video[0].thread_type = "AUTO"
            self.c.seek(int(max(0, start - 1) * 1e6)); self.it = self.c.decode(video=0)
        else: self.im = Image.open(path); self.im.load()
    def at(self, t):
        while self.it is not None:
            if self.nxt is None: self.nxt = next(self.it, None)
            if self.nxt is None or (self.im is not None and self.nxt.time > self.start + t): break
            self.im = self.nxt.to_image(); self.nxt = None
        if self.im is None: raise SystemExit(f"no video frame at {self.start + t:.2f}s in {self.path}")
        return self.im

_sess = None
def cut_out(im):
    """remove the background with u2netp (see README for the download)"""
    global _sess
    if _sess is None:
        p = os.environ.get("U2NET_MODEL", os.path.expanduser("~/.u2net/u2netp.onnx"))
        if not os.path.exists(p): raise SystemExit(f"person model not found: {p}\nDownload u2netp.onnx (see README) or pass --person as a transparent PNG.")
        import onnxruntime as ort
        _sess = ort.InferenceSession(p, providers=["CPUExecutionProvider"])
    im = im.convert("RGB")
    x = (np.asarray(im.resize((320, 320), Image.BILINEAR), np.float32) / 255 - np.array([.485, .456, .406], np.float32)) / np.array([.229, .224, .225], np.float32)
    o = _sess.run(None, {_sess.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0][0, 0]
    o = np.clip((o - o.min()) / (o.max() - o.min() + 1e-6) * 1.15, 0, 1)
    im.putalpha(Image.fromarray((o * 255).astype(np.uint8)).resize(im.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.5)))
    return im

class Scene:
    """everything an effect can draw from"""
    def __init__(s, W, H, a, b, person, room, text, kicker, focus, box):
        s.W, s.H, s.U = W, H, min(W, H) / 1080       # U scales sizes written for 1080p
        s._a, s._b, s._p, s._room = a, b, person, room
        s.text, s.kicker, s.focus, s.box = text, kicker, focus, box
        s.t = 0.0; s.live = {}; s.keep = {}
    def _get(s, key, src, fit):
        """current frame of a source, fitted once per point in time"""
        t = s.t if src.it is not None else 0
        if key not in s.live or s.live[key][0] != t: s.live[key] = (t, fit(src.at(s.t)))
        return s.live[key][1]
    @property
    def a(s): return s._get("a", s._a, lambda i: cover(i.convert("RGB"), s.W, s.H))
    @property
    def b(s): return s._get("b", s._b, lambda i: cover(i.convert("RGB"), s.W, s.H))
    @property
    def room(s):
        """what stands behind the speaker: --room, or the speaker's own footage"""
        return s._get("room", s._room or s._p, lambda i: cover(i.convert("RGB"), s.W, s.H))
    @property
    def person(s):
        def fit(i):
            if i.mode in ("LA", "PA", "P"): i = i.convert("RGBA")
            return i if i.mode == "RGBA" and i.getchannel("A").getextrema()[0] < 250 else cut_out(i)
        return s._get("person", s._p, fit)
    def body(s, h):
        """speaker cut-out, cropped to the person and scaled to height h"""
        p = s.person; p = p.crop(p.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox() or (0, 0, *p.size))
        return p.resize((max(1, int(p.width * h / p.height)), int(h)), Image.LANCZOS)
    def once(s, key, make):
        """work that does not change during the effect"""
        if key not in s.keep: s.keep[key] = make()
        return s.keep[key]

# ------------------------------------------------------------------ the 20 effects: f(scene, k 0-1) -> image
def grid_dive(s, k):
    W, H = s.W, s.H; n = 5; gap = 14 * s.U; img = Image.new("RGB", (W, H), NAVY)
    z = lerp(1, n + .12, ease_io(seg(k, .12, .9))); p = (z - 1) / (n + .12 - 1)
    tw, th = (W - gap * (n + 1)) / n, (H - gap * (n + 1)) / n; mid = n // 2
    tints = [1, .62, .8, .7, .9]
    for j in range(n):
        for i in range(n):
            X, Y = gap + i * (tw + gap), gap + j * (th + gap)
            x0, y0 = W / 2 + (X - W / 2) * z, H / 2 + (Y - H / 2) * z; w, h = tw * z, th * z
            if x0 > W or y0 > H or x0 + w < 0 or y0 + h < 0: continue
            hit = i == j == mid; src = s.b if hit or (i + j) % 2 else s.a
            t = src.resize((int(w) + 1, int(h) + 1), Image.BILINEAR, reducing_gap=2)
            if not hit: t = ImageEnhance.Brightness(t).enhance(tints[(i * 2 + j) % 5] * lerp(1, .45, p))
            put(img, rounded(t, 10 * s.U * z * (1 - p), GOLD if hit and p < .9 else None, max(2, int(5 * s.U))), x0, y0)
    return Image.blend(img, s.b, seg(k, .84, .95))

def title_orbit(s, k):
    W, H, U = s.W, s.H, s.U; img = s.once("orbit_bg", lambda: blur_dark(s.a, 40 * U, .42)).copy()
    f = fit_font("black", s.text, 170 * U, W * .56); cx, cy = W / 2, H / 2
    tw = f.getlength(s.text); pop = back(seg(k, 0, .28)); a0 = k * 4.6
    rings = [(tw / 2 + 120 * U, 190 * U, 5, 0), (tw / 2 + 215 * U, 290 * U, 7, 1.2)]
    def dots(front):
        d = ImageDraw.Draw(img, "RGBA")
        for rx, ry, n, off in rings:
            for i in range(n):
                a = a0 * (1 if off else -1) + off + i * 2 * math.pi / n; z = math.sin(a)
                if (z > 0) != front: continue
                r = (9 + 6 * z) * U * (1.4 if i % 3 == 0 else 1) * clamp(k * 5)
                x, y = cx + math.cos(a) * rx * pop, cy + z * ry * pop
                d.ellipse((x - r, y - r, x + r, y + r), fill=(GOLD if i % 2 else WHITE) + (int(160 + 95 * z),))
    d = ImageDraw.Draw(img, "RGBA")
    if pop > .02:
        for rx, ry, *_ in rings: d.ellipse((cx - rx * pop, cy - ry * pop, cx + rx * pop, cy + ry * pop), outline=GOLD + (110,), width=max(2, int(3 * U)))
    dots(False); d.text((cx, cy), s.text, font=font("black", f.size * max(.05, pop)), fill=WHITE, anchor="mm")
    if s.kicker: d.text((cx, cy - f.size * .78), s.kicker, font=font("bold", 40 * U * max(.1, pop)), fill=GOLD2, anchor="mm")
    dots(True); return img

def magnifying_lens(s, k):
    W, H, U = s.W, s.H, s.U; img = s.a.copy(); fx, fy = s.focus[0] * W, s.focus[1] * H; R = int(210 * U)
    mv = ease_out(seg(k, 0, .45)); x = fx + (1 - mv) * W * .55; y = fy - math.sin(mv * math.pi) * 90 * U; r2 = R / 1.9
    src = s.a.crop((int(x - r2), int(y - r2), int(x + r2), int(y + r2))).resize((2 * R, 2 * R), Image.LANCZOS)
    shadow(img, x - R, y - R, 2 * R, 2 * R, R, 30 * U, 170)
    put(img, rounded(src, R), x - R, y - R); d = ImageDraw.Draw(img, "RGBA")
    d.ellipse((x - R, y - R, x + R, y + R), outline=GOLD + (255,), width=int(11 * U))
    d.arc((x - R * .82, y - R * .82, x + R * .82, y + R * .82), 200, 250, fill=(255, 255, 255, 150), width=int(8 * U))
    c = math.cos(math.pi / 4); d.line((x + R * c, y + R * c, x + (R + 130 * U) * c, y + (R + 130 * U) * c), fill=GOLD + (255,), width=int(30 * U))
    return img

def portal(s, k):
    W, H, U = s.W, s.H, s.U; img = ImageEnhance.Brightness(s.a).enhance(lerp(1, .55, seg(k, 0, .4)))
    r = ease_io(seg(k, .05, .95)) * math.hypot(W, H) * .56; cx, cy = W / 2, H / 2
    if r < 2: return img
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    z = 1 + .35 * (1 - ease_out(k)); cw, ch = W / z, H / z
    img.paste(s.b.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2)), (0, 0), m)
    glow_ring(img, cx, cy, r, 26 * U); d = ImageDraw.Draw(img, "RGBA")
    for i in range(22):                                     # sparks travel around the rim
        a = i * 2.4 + k * 5; q = r + math.sin(i * 7.1) * 34 * U; e = (3 + i % 4) * U
        x, y = cx + math.cos(a) * q, cy + math.sin(a) * q; d.ellipse((x - e, y - e, x + e, y + e), fill=GOLD2 + (210,))
    return img

def clone_room(s, k):
    W, H, U = s.W, s.H, s.U; img = blur_dark(s.room, 26 * U, .5)
    tints = [(96, 165, 250), (52, 211, 153), None, (244, 114, 182), (167, 139, 250)]
    for n, i in enumerate((0, 4, 1, 3, 2)):                 # outside first, the real speaker in front
        off = i - 2; p = s.body(min(H * (.82 - .085 * abs(off)), W * .95)); t0 = .06 * (4 - n); e = 1
        if tints[i]:
            g = Image.merge("RGB", [p.convert("L")] * 3); t = Image.blend(p.convert("RGB"), ImageChops.multiply(g, Image.new("RGB", p.size, tints[i])), .62)
            t.putalpha(p.getchannel("A")); p = fade(t, seg(k, t0, t0 + .1)); e = back(seg(k, t0, t0 + .34), .9)
        put(img, p, W / 2 + off * W * .185 * e - p.width / 2, H - p.height)
    return img

def infinite_zoom(s, k):
    W, H, U = s.W, s.H, s.U; q = .5; z = (1 / q) ** ((k * 2) % 1); img = Image.new("RGB", (W, H), NAVY)
    for i in range(7):
        f = z * q ** i; w, h = W * f, H * f
        if f >= 1: img.paste(s.a.resize((W, H), Image.BICUBIC, box=((W - W / f) / 2, (H - H / f) / 2, (W + W / f) / 2, (H + H / f) / 2))); continue
        x, y, r = (W - w) / 2, (H - h) / 2, 40 * U * f
        shadow(img, x, y, w, h, r, max(4, 50 * U * f), 190)
        put(img, rounded(s.a.resize((int(w), int(h)), Image.BICUBIC), r, GOLD, max(1, int(10 * U * f))), x, y)
    return img

def cube_spin(s, k):
    W, H, U = s.W, s.H, s.U; th = math.radians(90 * ease_io(k)); img = s.once("cube_bg", lambda: blur_dark(s.a, 60 * U, .25)).copy()
    d = 1.9 * W; push = .42 * W * math.sin(2 * th); faces = []
    for im, off in ((s.a, 0), (s.b, math.pi / 2)):
        ang = off - th; nz = math.cos(ang)                  # new face arrives from the right, old one leaves left
        if nz <= .01: continue
        pts = []
        for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            X, Z = x * W / 2, -W / 2; xr = X * math.cos(ang) - Z * math.sin(ang); zr = X * math.sin(ang) + Z * math.cos(ang)
            q = d / (d + zr + W / 2 + push); pts.append((W / 2 + xr * q, H / 2 + y * H / 2 * q))
        faces.append((nz, im, pts))
    for nz, im, pts in sorted(faces, key=lambda f: f[0]): quad(img, ImageEnhance.Brightness(im).enhance(.35 + .65 * nz), pts)
    return img

def liquid_glass(s, k):
    W, H, U = s.W, s.H, s.U; img = s.a.copy(); e = back(seg(k, 0, .4), 1.1)
    w, h = int(min(W * .86, 1060 * U)), int(250 * U); x, y = int((W - w) / 2), int(lerp(H + 20, H * .86 - h, e)); r = 70 * U
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    qx, qy = np.abs(xx - w / 2) - (w / 2 - r), np.abs(yy - h / 2) - (h / 2 - r)   # distance to the rounded edge
    dist = -(np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r)
    bend = np.clip(1 - dist / (60 * U), 0, 1) ** 2 * 70 * U                      # light bends most at the rim
    nx, ny = (xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)
    src = np.asarray(img.filter(ImageFilter.GaussianBlur(9 * U)), np.float32)
    sx = np.clip(x + xx - nx * bend, 0, W - 1).astype(int); sy = np.clip(y + yy - ny * bend, 0, H - 1).astype(int)
    g = src[sy, sx] * .8 + 34; g += (np.clip(1 - dist / (5 * U), 0, 1) * (90 - 50 * ny))[..., None]
    shadow(img, x, y, w, h, r, 34 * U, 120); img.paste(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)), (x, y), rmask(w, h, r))
    op = seg(k, .28, .5); lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); sl = (1 - ease_out(op)) * 60 * U
    d.rounded_rectangle((50 * U, 62 * U, 60 * U, h - 62 * U), 5 * U, fill=GOLD)
    if s.kicker: d.text((92 * U + sl, 88 * U), s.kicker, font=font("bold", 34 * U), fill=GOLD2, anchor="lm")
    d.text((90 * U + sl, (152 if s.kicker else 125) * U), s.text, font=fit_font("black", s.text, 78 * U, w - 170 * U), fill=WHITE, anchor="lm")
    put(img, fade(lay, op), x, y); return img

def laptop(img, content, cx, cy, w, U):
    h = w * content.height / content.width; x, y = cx - w / 2, cy - h / 2; b = 24 * U
    shadow(img, x - b, y - b, w + 2 * b, h + 2 * b, 30 * U, 60 * U, 190); d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle((x - b, y - b, x + w + b, y + h + b), 30 * U, fill=(16, 18, 24), outline=(84, 92, 110), width=max(2, int(3 * U)))
    put(img, rounded(content.resize((int(w), int(h)), Image.LANCZOS), 8 * U), x, y)
    d.ellipse((cx - 5 * U, y - b / 2 - 5 * U, cx + 5 * U, y - b / 2 + 5 * U), fill=(70, 76, 92))
    by = y + h + b; d.polygon([(x - 10 * U, by), (x + w + 10 * U, by), (x + w + 120 * U, by + 34 * U), (x - 120 * U, by + 34 * U)], fill=(146, 153, 170))
    d.rounded_rectangle((x - 120 * U, by + 30 * U, x + w + 120 * U, by + 50 * U), 9 * U, fill=(104, 111, 128))

def screen_in_screen(s, k):
    W, H, U = s.W, s.H, s.U; img = s.once("sis_bg", lambda: blur_dark(s.a, 50 * U, .5)).copy()
    e = ease_out(seg(k, 0, .45)); laptop(img, s.b, W / 2, H * .47 + (1 - e) * H * .5, W * (.58 + .07 * k), U); return img

def frame_break(s, k):
    W, H, U = s.W, s.H, s.U; img = s.once("fb_bg", lambda: blur_dark(s.a, 50 * U, .34)).copy()
    w, h = W * .56, H * .52; x, y = (W - w) / 2, (H - h) / 2; hit = seg(k, .28, .5); kick = math.sin(hit * math.pi) * 12 * U
    shadow(img, x, y, w, h, 34 * U, 50 * U, 170)
    put(img, rounded(ImageEnhance.Brightness(cover(s.b, w, h)).enhance(.5), 34 * U, GOLD, int(7 * U)), x + kick, y - kick)
    word = s.text.split()[-1]; big = fit_font("black", word, 480 * U, W * .84).size; f = font("black", big * lerp(.42, 1, back(hit, 2.2)))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(int(22 * U * hit), 0, -2): d.text((W / 2 + i, H / 2 + i), word, font=f, fill=(150, 92, 14), anchor="mm")
    d.text((W / 2, H / 2), word, font=f, fill=GOLD, anchor="mm")
    if hit < .25:                                           # still trapped inside the card
        c = Image.new("L", (W, H), 0); ImageDraw.Draw(c).rounded_rectangle((x, y, x + w, y + h), 34 * U, fill=255)
        lay.putalpha(ImageChops.multiply(lay.getchannel("A"), c))
    put(img, lay.rotate(5 * hit, Image.BICUBIC), 0, 0); rnd = random.Random(4); d = ImageDraw.Draw(img, "RGBA"); q = seg(k, .32, .8)
    if 0 < q < 1:
        for i in range(34):
            a = rnd.uniform(0, 6.28); v = rnd.uniform(.25, .6) * W * ease_out(q); r = rnd.uniform(4, 13) * U
            px, py = W / 2 + math.cos(a) * v, H / 2 + math.sin(a) * v * .7; d.ellipse((px - r, py - r, px + r, py + r), fill=(GOLD if i % 3 else WHITE) + (int(255 * (1 - q)),))
    return img

def tile_tunnel(s, k):
    W, H, U = s.W, s.H, s.U; img = Image.new("RGB", (W, H), (4, 7, 16)); fly = ease_io(k) * 5.2; depth = 8
    P = lambda X, Y, z: (W / 2 + X * W / 2 / z, H / 2 + Y * H / 2 / z)
    tiles = s.once("tunnel", lambda: [im.resize((int(480 * U), int(270 * U)), Image.LANCZOS) for im in (s.a, s.b)])
    tm = s.once("tunnel_mask", lambda: rmask(*tiles[0].size, 16 * U))
    ez = max(1, depth + 1.2 - ease_io(k) * (depth + .25)); ew, eh = W / ez, H / ez      # the exit: next scene
    for i in range(int(fly) + depth, int(fly) - 2, -1):
        z0, z1 = max(.22, .61 + i - fly), min(ez, 1.49 + i - fly)
        if z1 - z0 < .05: continue
        lum = clamp(1.15 - (z0 - .5) / depth) ** 1.5; g = .93
        for wall, pts in enumerate(([P(-1, -g, z0), P(-1, -g, z1), P(-1, g, z1), P(-1, g, z0)], [P(1, -g, z1), P(1, -g, z0), P(1, g, z0), P(1, g, z1)],
                                    [P(-g, -1, z0), P(g, -1, z0), P(g, -1, z1), P(-g, -1, z1)], [P(-g, 1, z1), P(g, 1, z1), P(g, 1, z0), P(-g, 1, z0)])):
            t = ImageEnhance.Brightness(tiles[(i + wall) % 2]).enhance(lum).convert("RGBA"); t.putalpha(tm); quad(img, t, pts)
    put(img, rounded(s.b.resize((math.ceil(ew), math.ceil(eh)), Image.BICUBIC), 18 * U * (1 - seg(k, .6, 1)), GOLD if ez > 1.02 else None, max(2, int(6 * U / ez))), (W - ew) / 2, (H - eh) / 2)
    return img

def depth_ui(s, k):
    W, H, U = s.W, s.H, s.U; img = s.once("dui_bg", lambda: blur_dark(s.b, 60 * U, .32)).copy()
    cw = W * (.46 if W > H else .8); ch = cw * 9 / 16; D = 2.4 * W; sway = (k - .5) * 8
    for i, (im, cx, cy, z) in enumerate([(s.b, .68, .33, 420), (s.a, .32, .42, 180), (s.b, .6, .68, -60)]):
        e = ease_out(seg(k, i * .12, i * .12 + .45)); a = math.radians(-24 + sway - (1 - e) * 40); tilt = math.radians(9); pts = []
        for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            X, Y = x * cw / 2, y * ch / 2; xr, zr = X * math.cos(a), X * math.sin(a); yr, zr = Y * math.cos(tilt) - zr * math.sin(tilt) * .4, zr + Y * math.sin(tilt)
            q = D / (D + zr + z * U); pts.append((cx * W + (1 - e) * W * .6 + sway * (3 - i) * -4 * U + xr * q, cy * H + yr * q))
        sh = Image.new("L", (W // 4, H // 4), 0); ImageDraw.Draw(sh).polygon([((px + 30 * U) / 4, (py + (50 + 20 * i) * U) / 4) for px, py in pts], fill=int(190 * e))
        img.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur((10 + 4 * i) * U)).resize((W, H)))
        card = s.once(("card", i), lambda: rounded(ImageEnhance.Brightness(im.resize((int(cw), int(ch)), Image.LANCZOS)).enhance([.6, .85, 1][i]), 26 * U, (190, 198, 214), max(2, int(3 * U))))
        quad(img, fade(card, e), pts)
    return img

def vertigo(s, k):
    W, H, U = s.W, s.H, s.U; e = ease_io(k); z = lerp(1, 1.9, e); cw, ch = W / z, H / z; y = (H - ch) * .42
    img = s.room.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, y, (W + cw) / 2, y + ch))
    if e > .02: img = img.filter(ImageFilter.GaussianBlur(7 * U * e))
    v = s.once("vignette", lambda: Image.fromarray((np.clip(np.hypot(*np.meshgrid(np.linspace(-1, 1, W), np.linspace(-1, 1, H))) - .45, 0, 1) * 235).astype(np.uint8)))
    img.paste((4, 6, 14), (0, 0), v.point(lambda p: int(p * e))); p = s.body(min(H * .86, W * 1.05)); put(img, p, (W - p.width) / 2, H - p.height); return img

def phone_fan(s, k):
    W, H, U = s.W, s.H, s.U; img = s.once("pf_bg", lambda: blur_dark(s.a, 60 * U, .4)).copy(); ph = min(H * .68, W * .95); pw = ph * .49
    def phone(i):
        im = cover([s.a, s.b][i % 2], pw - 20 * U, ph - 20 * U); p = Image.new("RGBA", (int(pw), int(ph)), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
        d.rounded_rectangle((0, 0, pw - 1, ph - 1), 46 * U, fill=(14, 16, 22), outline=(120, 128, 146), width=max(2, int(3 * U)))
        put(p, rounded(im, 38 * U), 10 * U, 10 * U); d.rounded_rectangle((pw / 2 - 42 * U, 24 * U, pw / 2 + 42 * U, 46 * U), 11 * U, fill=(8, 9, 12))
        c = Image.new("RGBA", (p.width + 80, p.height + 80), (0, 0, 0, 0)); c.paste(p, (40, 40)); return c
    R = ph * 1.5; e = back(seg(k, .08, .6), 1.2); rise = 1 - ease_out(seg(k, 0, .3)); gap = min(17, 17 * W / H)
    for i in (0, 4, 1, 3, 2):
        ang = (i - 2) * gap * e; a = math.radians(ang); r = s.once(("phone", i), lambda: phone(i)).rotate(-ang, Image.BICUBIC, expand=True)
        cx, cy = W / 2 + math.sin(a) * R - r.width / 2, H * .5 + R - math.cos(a) * R + rise * H - r.height / 2
        sh = Image.new("RGBA", r.size, (0, 0, 0, 0)); sh.putalpha(r.getchannel("A").point(lambda v: v // 2).filter(ImageFilter.GaussianBlur(18 * U)))
        put(img, sh, cx + 10 * U, cy + 22 * U); put(img, r, cx, cy)
    return img

def shatter(s, k):
    W, H, U = s.W, s.H, s.U; q = seg(k, .18, 1)
    def cracks():
        rnd = random.Random(11); nx, ny = (9, 6) if W > H else (6, 9); g = {}; out = []
        for j in range(ny + 1):
            for i in range(nx + 1):
                jx = 0 if i in (0, nx) else rnd.uniform(-.36, .36); jy = 0 if j in (0, ny) else rnd.uniform(-.36, .36); g[i, j] = ((i + jx) * W / nx, (j + jy) * H / ny)
        for j in range(ny):
            for i in range(nx):
                A, B, C, D = g[i, j], g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]
                for tri in (((A, B, C), (A, C, D)) if rnd.random() < .5 else ((A, B, D), (B, C, D))): out.append((tri, rnd.uniform(-1, 1), rnd.uniform(-1, .4), rnd.uniform(-160, 160), rnd.uniform(0, .18)))
        return out
    shards = s.once("cracks", cracks)
    if q <= 0:                                              # cracks race out from the centre first
        img = s.a.copy(); d = ImageDraw.Draw(img, "RGBA"); g = seg(k, 0, .14) * math.hypot(W, H) * .62
        for tri, *_ in shards:
            if math.hypot(sum(p[0] for p in tri) / 3 - W / 2, sum(p[1] for p in tri) / 3 - H / 2) < g: d.line(tri + (tri[0],), fill=(255, 255, 255, 170), width=max(1, int(3 * U)))
        return img
    img = ImageEnhance.Brightness(s.b).enhance(lerp(.5, 1, q))
    for tri, vx, vy, rot, dl in shards:
        t = clamp((q - dl) / (1 - dl)); x0, y0 = int(min(p[0] for p in tri)), int(min(p[1] for p in tri)); x1, y1 = int(max(p[0] for p in tri)) + 1, int(max(p[1] for p in tri)) + 1
        if t >= 1: continue
        p = s.a.crop((x0, y0, x1, y1)).convert("RGBA"); m = Image.new("L", p.size, 0); loc = [(a - x0, b - y0) for a, b in tri]; ImageDraw.Draw(m).polygon(loc, fill=255); p.putalpha(m)
        ImageDraw.Draw(p).line(loc + [loc[0]], fill=(255, 255, 255, 150), width=max(1, int(2 * U))); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; sc = 1 + .5 * t
        if t > 0: p = p.resize((max(1, int(p.width * sc)), max(1, int(p.height * sc))), Image.BILINEAR).rotate(rot * t, Image.BICUBIC, expand=True)
        dx = (cx - W / 2) * .9 * t + vx * W * .12 * t; dy = (cy - H / 2) * .6 * t + vy * H * .25 * t + H * 1.1 * t * t
        put(img, fade(p, 1 - seg(t, .75, 1)), cx + dx - p.width / 2, cy + dy - p.height / 2)
    return img

def spotlight(s, k):
    W, H, U = s.W, s.H, s.U; e = ease_io(seg(k, .05, .45)); op = e * (1 - seg(k, .92, 1))
    x, y, w, h = [lerp(a, b, e) for a, b in zip((0, 0, 1, 1), s.box)]; m = Image.new("L", (W // 4, H // 4), int(205 * op)); img = s.a.copy()
    ImageDraw.Draw(m).rounded_rectangle((x * W / 4, y * H / 4, (x + w) * W / 4, (y + h) * H / 4), 26 * U / 4, fill=0)
    img.paste((4, 7, 16), (0, 0), m.filter(ImageFilter.GaussianBlur(5 * U)).resize((W, H), Image.BILINEAR))
    if e > .9: ImageDraw.Draw(img, "RGBA").rounded_rectangle((x * W, y * H, (x + w) * W, (y + h) * H), 26 * U, outline=GOLD + (int(255 * seg(e, .9, 1) * op),), width=int(6 * U))
    return img

def pull_back_reveal(s, k):
    W, H, U = s.W, s.H, s.U; wide = W > H
    def layout():
        img = s.once("pb_bg", lambda: blur_dark(s.b, 60 * U, .34)).copy()
        sx, sy, sw = (W * .035, H * .19, W * .62) if wide else (W * .05, H * .08, W * .9); sh = sw * 9 / 16
        cx, cy, cw, ch = (W * .69, H * .19, W * .275, H * .62) if wide else (W * .14, H * .42, W * .72, H * .5)
        shadow(img, sx, sy, sw, sh, 24 * U, 40 * U); put(img, rounded(cover(s.a, sw, sh), 24 * U), sx, sy); shadow(img, cx, cy, cw, ch, 30 * U, 40 * U)
        card = blur_dark(cover(s.room, cw, ch), 16 * U, .7).convert("RGBA"); p = s.body(min(ch * .92, cw * 1.2)); put(card, p, (card.width - p.width) / 2, card.height - p.height)
        put(img, rounded(card, 30 * U, GOLD, int(6 * U)), cx, cy); return img, (cx + cw / 2, cy + ch - p.height * .68)
    img, (fx, fy) = layout() if s._a.it or s._p.it else s.once("layout", layout)
    z = lerp(3.4, 1, ease_io(seg(k, .1, .85))); cw, ch = W / z, H / z; x, y = clamp(fx - cw / 2, 0, W - cw), clamp(fy - ch / 2, 0, H - ch)
    return img.resize((W, H), Image.BICUBIC, box=(x, y, x + cw, y + ch))

def ribbon_wrap(s, k):
    W, H, U = s.W, s.H, s.U; img = ImageEnhance.Brightness(s.a).enhance(lerp(1, .5, seg(k, 0, .3))); diag = int(math.hypot(W, H) * 1.15); h = int(150 * U); f = font("black", 92 * U)
    def strip(bg, fg):
        unit = s.text.upper() + "   ●   "; uw = f.getlength(unit); im = Image.new("RGBA", (int(diag + uw * 2), h), bg + (255,)); d = ImageDraw.Draw(im); x = 0
        while x < im.width: d.text((x, h / 2), unit, font=f, fill=fg, anchor="lm"); x += uw
        for y in (10 * U, h - 11 * U): d.line((0, y, im.width, y), fill=fg, width=max(1, int(3 * U)))
        return im, uw
    for i, (bg, fg, ang, dy, left) in enumerate([((24, 34, 62), WHITE, -11, .12, True), (GOLD, NAVY, 9, -.06, False)]):
        im, uw = s.once(("ribbon", i), lambda: strip(bg, fg)); sh = int(uw * 1.1 * (k if left else 1 - k)); r = im.crop((sh, 0, sh + diag, h))
        w = max(1, int(diag * ease_out(seg(k, i * .12, i * .12 + .4)))); lay = Image.new("RGBA", (diag, h), (0, 0, 0, 0)); x0 = diag - w if left else 0
        lay.paste(r.crop((x0, 0, x0 + w, h)), (x0, 0)); rr = lay.rotate(ang, Image.BICUBIC, expand=True)
        blk = Image.new("RGBA", rr.size, (0, 0, 0, 0)); blk.putalpha(rr.getchannel("A").point(lambda v: int(v * .45)).filter(ImageFilter.GaussianBlur(14 * U)))
        x, y = (W - rr.width) / 2, (H - rr.height) / 2 + dy * H; put(img, blk, x, y + 22 * U); put(img, rr, x, y)
    return img

def zoom_through(s, k):
    W, H, U = s.W, s.H, s.U
    def word():
        w = s.text.split()[-1].upper(); f = fit_font("black", w, 420 * U, W * .8); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).text((W / 2, H / 2), w, font=f, fill=255, anchor="mm")
        e = m.resize((W // 4, H // 4)).point(lambda v: 255 if v > 200 else 0); last = e           # thickest point of the letters = the door
        while e.getbbox(): last = e; e = e.filter(ImageFilter.MinFilter(3))
        ys, xs = np.nonzero(np.asarray(last)); i = int(np.argmin(np.hypot(xs - W / 8, ys - H / 8)))
        big = Image.new("L", (W * 3, H * 3), 0); ImageDraw.Draw(big).text((W * 1.5, H * 1.5), w, font=font("black", f.size * 3), fill=255, anchor="mm"); return big, xs[i] * 4 + 2, ys[i] * 4 + 2
    big, fx, fy = s.once("word", word); z = math.exp(ease_io(seg(k, .12, .95)) * math.log(60)); z1 = lerp(1.25, 1, seg(k, .12, .95))
    cw, ch, p = W / z, H / z, 1 - 1 / z; x, y = clamp(lerp(W / 2, fx, p) - cw / 2, 0, W - cw), clamp(lerp(H / 2, fy, p) - ch / 2, 0, H - ch)
    m = big.resize((W, H), Image.BILINEAR, box=(x * 3, y * 3, (x + cw) * 3, (y + ch) * 3)); bw, bh = W / z1, H / z1
    inner = s.b.resize((W, H), Image.BILINEAR, box=((W - bw) / 2, (H - bh) / 2, (W + bw) / 2, (H + bh) / 2)); lit = Image.blend(Image.new("RGB", (W, H), GOLD), inner, seg(k, .1, .4))
    img = ImageEnhance.Brightness(s.a).enhance(.32); img.paste(lit, (0, 0), m); return Image.blend(img, inner, seg(k, .9, .96))

def head_pop_out(s, k):
    W, H, U = s.W, s.H, s.U; img = s.once("hp_bg", lambda: blur_dark(s.a, 50 * U, .4)).copy(); w, h = (min(W * .34, 660 * U) if W > H else W * .74), H * .6; x, y = (W - w) / 2, H * .3
    box = (x, y, x + w, y + h); e = back(seg(k, .12, .4), 1.8) * (1 - ease_io(seg(k, .88, 1))); shadow(img, x, y, w, h, 40 * U, 50 * U, 170)
    put(img, rounded(blur_dark(cover(s.room, w, h), 22 * U, .75), 40 * U), x, y); ImageDraw.Draw(img).rounded_rectangle(box, 40 * U, outline=GOLD, width=int(8 * U))
    p = s.body(h * (.94 + .23 * e)); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); put(lay, p, W / 2 - p.width / 2, y + h - p.height)
    c = Image.new("L", (W, H), 0); d = ImageDraw.Draw(c); d.rounded_rectangle(box, 40 * U, fill=255)
    if e > .02: d.rectangle((x, 0, x + w, y + h * .5), fill=255)                  # only the top edge may be broken
    lay.putalpha(ImageChops.multiply(lay.getchannel("A"), c)); put(img, lay, 0, 0)
    front = Image.new("L", (W, H), 0); d = ImageDraw.Draw(front); d.rounded_rectangle(box, 40 * U, outline=255, width=int(8 * U)); d.rectangle((0, 0, W, y + h * .55), fill=0)
    img.paste(GOLD, (0, 0), front); return img

#        name               function           seconds  best still
EFFECTS = {
    "grid-dive": (grid_dive, 1.8, .42), "title-orbit": (title_orbit, 2.5, .6), "magnifying-lens": (magnifying_lens, 2.2, .75), "portal": (portal, 1.8, .5),
    "clone-room": (clone_room, 2.2, .9), "infinite-zoom": (infinite_zoom, 2.4, .2), "cube-spin": (cube_spin, 1.4, .46), "liquid-glass": (liquid_glass, 2.2, .8),
    "screen-in-screen": (screen_in_screen, 2.4, .8), "frame-break": (frame_break, 2.0, .5), "tile-tunnel": (tile_tunnel, 2.4, .42), "depth-ui": (depth_ui, 2.4, .8),
    "vertigo": (vertigo, 2.2, .85), "phone-fan": (phone_fan, 2.2, .85), "shatter": (shatter, 1.8, .55), "spotlight": (spotlight, 2.4, .7),
    "pull-back-reveal": (pull_back_reveal, 2.0, .95), "ribbon-wrap": (ribbon_wrap, 2.4, .7), "zoom-through": (zoom_through, 1.8, .42), "head-pop-out": (head_pop_out, 2.4, .6),
}

# ------------------------------------------------------------------ command line
ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), "demo_art")
def ffmpeg():
    p = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
    if not p: raise SystemExit("ffmpeg not found: install it, or set FFMPEG=/path/to/ffmpeg")
    return p

def parser():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("effect", choices=["list"] + list(EFFECTS), metavar="effect")
    ap.add_argument("--a"); ap.add_argument("--b"); ap.add_argument("--person")
    ap.add_argument("--room", help="background behind the speaker (default: the --person footage)")
    for n in ("a", "b", "person"): ap.add_argument(f"--{n}-start", type=float, default=0.0, help=f"start second when --{n} is a video")
    ap.add_argument("--text", default="Start from ZERO"); ap.add_argument("--kicker", default="", help="small line above the text")
    ap.add_argument("--focus", default=".5,.5", help="x,y (0-1) the magnifying lens lands on")
    ap.add_argument("--box", default=".1,.3,.8,.2", help="x,y,w,h (0-1) kept bright by spotlight")
    ap.add_argument("--size", default="1920x1080"); ap.add_argument("--fps", type=int, default=30); ap.add_argument("--dur", type=float)
    ap.add_argument("--still", type=float, help="write one frame at this point (0-1) instead of a video"); ap.add_argument("--out")
    return ap

def make_scene(o):
    art = lambda n: os.path.join(ART, n)
    nums = lambda v, n: tuple(float(x) for x in v.split(","))[:n]
    W, H = (int(v) // 2 * 2 for v in o.size.lower().split("x"))
    person = Source(o.person, o.person_start) if o.person else Source(art("presenter.webp"))
    transparent = person.it is None and person.im.mode in ("RGBA", "LA", "PA")
    room = Source(o.room) if o.room else (Source(art("room.webp")) if transparent else None)
    return Scene(W, H, Source(o.a or art("scene_a.webp"), o.a_start), Source(o.b or art("scene_b.webp"), o.b_start), person, room, o.text, o.kicker, nums(o.focus, 2), nums(o.box, 4))

def main():
    o = parser().parse_args()
    if o.effect == "list":
        for n, (f, d, _) in EFFECTS.items(): print(f"{n:18} {d}s")
        return
    fn, dur, _ = EFFECTS[o.effect]; dur = o.dur or dur; s = make_scene(o)
    if o.still is not None:
        s.t = o.still * dur; out = o.out or f"{o.effect}.png"; fn(s, clamp(o.still)).convert("RGB").save(out); print(out); return
    out = o.out or f"{o.effect}.mp4"; n = max(2, round(dur * o.fps))
    p = subprocess.Popen([ffmpeg(), "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{s.W}x{s.H}", "-r", str(o.fps), "-i", "-",
        "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(n): s.t = i / o.fps; p.stdin.write(fn(s, i / (n - 1)).convert("RGB").tobytes())
    p.stdin.close()
    if p.wait(): raise SystemExit("ffmpeg failed")
    print(f"{out}  {n} frames, {n / o.fps:.2f}s")

if __name__ == "__main__": main()
