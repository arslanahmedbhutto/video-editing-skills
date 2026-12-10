"""Modern lecture compositor (1920x1080, 30 fps).
Intro: presenter mode with kinetic typography, pull-back reveal, title orbit, myth shatter, bursts.
Lecture: slide card + camera card (blurred background), push-left slide changes, grid-dive chapter
stingers, head pop-out, spotlight on definitions, magnifying lens on answers, screen-in-screen demo,
depth-UI entry, keyword pops.  python lec_render.py stills 1,30,...  |  python lec_render.py video"""
import json, os, sys, math, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
from lec_config import *
P = json.load(open(os.path.join(L, "plan.json"), encoding="utf8")); E = P["events"]; PIECES = P["pieces"]
W, H, FPS = 1920, 1080, 30
DUR = E["duration"]; NF = int(math.ceil(DUR * FPS))
E["slides"][0]["start"] = 0.0; E["slides"][0]["seq"][0][0] = 0.0

# ---------------------------------------------------------------- time mapping (same rounding as lec_edl)
SPANS = []; _T = 0.0
for c, a, b in PIECES: SPANS.append((c, a, b, _T)); _T += max(1, round((b - a) * FPS)) / FPS
def to_out(clip, t):
    best = None
    for c, a, b, o in SPANS:
        if c != clip: continue
        if a - .001 <= t <= b + .001: return o + (t - a)
        if t < a and (best is None or a < best[0]): best = (a, o)
    return best[1] if best else None

# ---------------------------------------------------------------- look
NAVY0, NAVY1 = (9, 14, 28), (20, 28, 48)
GOLD = (246, 173, 60); GOLD2 = (255, 205, 112); WHITE = (255, 255, 255); MUTE = (150, 160, 182); RED = (235, 77, 61); GREEN = (46, 196, 120)
BLK, BLD, SB = "black", "bold", "semi"

ease_o = lambda x: 1 - (1 - max(0, min(1, x))) ** 3
ease_io = lambda x: (lambda x: 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2)(max(0, min(1, x)))
def back(x, s=1.6):
    x = max(0, min(1, x)) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
lerp = lambda a, b, k: a + (b - a) * k
def lerp_rect(r1, r2, k): return tuple(lerp(a, b, k) for a, b in zip(r1, r2))

def rmask(w, h, r):
    m = Image.new("L", (max(1, int(w)), max(1, int(h))), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, int(w) - 1, int(h) - 1), r, fill=255); return m

# background: navy gradient, gold glow, faint grid
g = np.zeros((H, W, 3), np.float32)
yy, xx = np.mgrid[0:H, 0:W]
k = (yy / H * .6 + xx / W * .4)[..., None]
g[:] = np.array(NAVY0) * (1 - k) + np.array(NAVY1) * k
glow = np.exp(-(((xx - 260) / 700) ** 2 + ((yy - 120) / 520) ** 2))[..., None]
g += glow * np.array([60, 38, 6]) * .55
glow2 = np.exp(-(((xx - 1700) / 800) ** 2 + ((yy - 1000) / 500) ** 2))[..., None]
g += glow2 * np.array([10, 30, 70]) * .6
g[::60, :, :] += 6; g[:, ::60, :] += 6
BG = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8))

# ---------------------------------------------------------------- layout
CAM_PRES = (1100, 64, 716, 956)          # presenter (intro)
CAM_LECT = (1556, 500, 330, 440)         # lecture, bottom right
SLIDE = (40, 107, 1488, 837)             # slide card in lecture mode
SLIDE_DEMO = (120, 122, 1328, 747)       # inside laptop (screen-in-screen)
PANEL = (1556, 107, 330, 372)            # glass panel top right

# ---------------------------------------------------------------- slides
_cache = {}
def deck(name, size):
    k = (name, size)
    if k not in _cache:
        if len(_cache) > 40: _cache.pop(next(iter(_cache)))
        _cache[k] = Image.open(os.path.join(L, "deck", name + ".png")).convert("RGB").resize(size, Image.LANCZOS)
    return _cache[k]
SEQ = [(t, img) for s in E["slides"] for t, img in s["seq"]]
SLIDE_START = {s["slide"]: s["start"] for s in E["slides"]}
INTRO_END = SLIDE_START[CFG.get("lecture_from_slide", 2)]      # presenter mode before this slide
def state_at(t):
    cur, prev, since = SEQ[0][1], None, 0
    for st, k in SEQ:
        if st <= t: prev, cur, since = cur, k, st
        else: break
    return cur, prev, since

# ---------------------------------------------------------------- camera (enhance + blurred background)
class Cam:
    def __init__(self):
        self.c = av_open(os.path.join(L, "cam_edit2.mov")); self.it = self.c.decode(video=0); self.i = -1; self.img = None
        mp = os.path.join(L, "masks.npy")
        self.masks = np.load(mp) if os.path.exists(mp) else None
        self.step = json.load(open(os.path.join(L, "masks.json")))["step"] if self.masks is not None else 1
        lut = np.clip(((np.arange(256) / 255) ** (1 / 1.06) * 1.08 - .04 + .035) * 255, 0, 255).astype(np.uint8)
        self.lut = lut
    def frame(self, n):
        """pick the camera frame by its timestamp, never by counting, so face and voice stay in sync"""
        if n - self.i > 90 or n < self.i:
            self.c.seek(int(max(0, n / 30 - 2) * 1e6)); self.it = self.c.decode(video=0); self.nxt = None; self.i = -1
        while True:
            if getattr(self, "nxt", None) is None:
                try: self.nxt = next(self.it)
                except StopIteration: break
            k = int(round(self.nxt.time * 30))
            if k > n: break
            self.img = self.nxt.to_ndarray(format="rgb24"); self.i = k; self.nxt = None
        self.i = max(self.i, n)
        return self.img
    def mask(self, n):
        if self.masks is None: return None
        a = n / self.step; i0 = min(int(a), len(self.masks) - 1); i1 = min(i0 + 1, len(self.masks) - 1); f = a - int(a)
        return (self.masks[i0] * (1 - f) + self.masks[i1] * f).astype(np.uint8)
    def render(self, n, w, h, zoom=1.0, focus=tuple(CFG.get("face_focus", (.5, .32)))):
        src = self.frame(n)
        im = Image.fromarray(self.lut[src])
        im = ImageEnhance.Color(im).enhance(1.12)
        sw, sh = im.size
        # cover-crop to w:h, with optional zoom around focus point
        scale = max(w / sw, h / sh) * zoom
        cw, ch = w / scale, h / scale
        cx = min(max(focus[0] * sw, cw / 2), sw - cw / 2); cy = min(max(focus[1] * sh, ch / 2), sh - ch / 2)
        box = (max(0, cx - cw / 2), max(0, cy - ch / 2), min(sw, cx + cw / 2), min(sh, cy + ch / 2))
        fg = im.resize((int(w), int(h)), Image.BILINEAR, box=box)
        m = self.mask(n)
        if m is None: return fg, None, fg
        mi = Image.fromarray(m).resize((sw, sh), Image.BILINEAR).resize((int(w), int(h)), Image.BILINEAR, box=box)
        mi = mi.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3))
        small = fg.resize((max(2, int(w) // 14), max(2, int(h) // 14)), Image.BILINEAR)
        bg = small.filter(ImageFilter.GaussianBlur(2)).resize((int(w), int(h)), Image.BICUBIC)
        bg = ImageEnhance.Brightness(bg).enhance(.72)
        return Image.composite(fg, bg, mi), mi, bg

def av_open(p):
    import av; return av.open(p)

import utils.transport
import utils.session
# ---------------------------------------------------------------- intro beats (kinetic typography)
# project.json "beats": [clip, time, small line, big line, style]; style = hero | burst | myth | orbit
BEATS = CFG.get("beats", [])
BEATS = sorted([(to_out(c, t), k, m, s) for c, t, k, m, s in BEATS if to_out(c, t) is not None])

def text_sprite(kicker, main, maxw=900):
    fk = F(BLD, 40); size = 132
    while size > 60 and ImageDraw.Draw(Image.new("L", (1, 1))).textlength(main, font=F(BLK, size)) > maxw: size -= 6
    fm = F(BLK, size)
    d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    w = int(max(d0.textlength(kicker, font=fk), d0.textlength(main, font=fm))) + 40
    h = 60 + size + 50
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((4, 0), kicker, font=fk, fill=GOLD2)
    d.text((0, 52), main, font=fm, fill=WHITE)
    return im, (0, 52 + size * .62, int(d0.textlength(main, font=fm)))

_spr = {}
def sprite(b):
    k = b[1] + b[2]
    if k not in _spr: _spr[k] = text_sprite(b[1], b[2])
    return _spr[k]

def burst(img, cx, cy, t, n=26, seed=3):
    if not 0 <= t < .9: return
    rnd = random.Random(seed); d = ImageDraw.Draw(img, "RGBA")
    for i in range(n):
        ang = rnd.uniform(0, 2 * math.pi); sp = rnd.uniform(180, 420); r = rnd.uniform(5, 13)
        k = ease_o(t / .9); x = cx + math.cos(ang) * sp * k; y = cy + math.sin(ang) * sp * k
        a = int(255 * (1 - t / .9)); col = GOLD if i % 3 else WHITE
        d.ellipse((x - r, y - r, x + r, y + r), fill=col + (a,))

def draw_intro_text(img, t):
    TX, TY = 110, 400
    cur = None
    for i, b in enumerate(BEATS):
        if b[0] <= t: cur = i
    if cur is None: return
    gb = BEATS[cur]; gs = t - gb[0]
    gw = gb[2].split()[-1].strip('?"').upper()
    gf = F(BLK, 300); gl = Image.new("RGBA", (int(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(gw, font=gf)) + 40, 360), (0, 0, 0, 0))
    ImageDraw.Draw(gl).text((0, 0), gw, font=gf, fill=(255, 255, 255, int(16 * min(1, gs / .4))))
    img.paste(gl, (int(60 - gs * 22), 610), gl)
    for i in (cur - 1, cur):
        if i < 0: continue
        b = BEATS[i]; spr, (ux, uy, uw) = sprite(b); since = t - b[0]
        nxt = BEATS[i + 1][0] if i + 1 < len(BEATS) else INTRO_END
        if i == cur - 1:                       # previous beat leaves to the LEFT (the current)
            k = (t - nxt) / .3
            if k >= 1: continue
            x = TX - 700 * ease_o(k); op = max(0, 1 - k * 1.8)
            _s = fade(spr, op); img.paste(_s, (int(x), TY), _s); continue
        kin = since / .45                      # enter mid-motion from the right
        x = TX + 260 * (1 - ease_o(kin)); op = min(1, kin * 2.5)
        s = b[3]
        if s == "myth" and since > 1.3:        # strike, then shatter into slices
            sk = (since - 1.3) / .3
            spr2 = spr.copy(); d = ImageDraw.Draw(spr2)
            d.line((ux - 10, uy, ux - 10 + (uw + 20) * min(1, sk), uy), fill=RED, width=14)
            if since > 1.75:
                shatter(img, spr2, (TX, TY), since - 1.75); continue
            img.paste(spr2, (int(x), TY), spr2); continue
        if s in ("hero", "burst", "orbit"):
            sc = 1 + .08 * (1 - ease_o(since / .5))
            spr_s = spr.resize((int(spr.width * sc), int(spr.height * sc)), Image.BICUBIC) if sc > 1.001 else spr
            _s = fade(spr_s, op); img.paste(_s, (int(x - (spr_s.width - spr.width) / 2), int(TY - (spr_s.height - spr.height) / 2)), _s)
        # gold underline grows under the main line
        uk = ease_o((since - .25) / .4)
        if uk > 0 and s != "myth":
            ImageDraw.Draw(img, "RGBA").rounded_rectangle((TX + 4, TY + spr.height + 6, TX + 4 + int(min(uw, 520) * uk), TY + spr.height + 18), 6, fill=GOLD)
        if s == "burst": burst(img, TX + uw * .55, TY + 140, since - .15, seed=int(b[0]))
        if s == "orbit": orbit(img, TX + uw / 2, TY + 120, uw / 2 + 70, 120, since)

def fade(im, op):
    if op >= .999: return im
    im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * max(0, op)))); return im

def shatter(img, spr, pos, t, n=9):
    if t > .7: return
    w = spr.width // n; rnd = random.Random(7)
    for i in range(n):
        piece = spr.crop((i * w, 0, (i + 1) * w, spr.height))
        vx = rnd.uniform(-160, 160); vy = rnd.uniform(-260, 120); rot = rnd.uniform(-50, 50)
        k = ease_o(t / .7)
        p = fade(piece.rotate(rot * k, expand=True, resample=Image.BICUBIC), 1 - t / .7)
        img.paste(p, (int(pos[0] + i * w + vx * k), int(pos[1] + vy * k + 300 * k * k)), p)

def orbit(img, cx, cy, rx, ry, t):
    d = ImageDraw.Draw(img, "RGBA"); a0 = t * 1.8; op = min(1, t / .4) * (1 if t < 3.2 else max(0, 1 - (t - 3.2) / .4))
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=GOLD + (int(90 * op),), width=3)
    for i in range(5):
        a = a0 + i * 2 * math.pi / 5; x = cx + math.cos(a) * rx; y = cy + math.sin(a) * ry; r = 9 if i % 2 else 6
        d.ellipse((x - r, y - r, x + r, y + r), fill=(GOLD if i % 2 else WHITE) + (int(255 * op),))

# ---------------------------------------------------------------- lecture overlays
# project.json "pops": [clip, time, label, text]
POPS = CFG.get("pops", [])
POPS = [(to_out(c, t), a, b) for c, t, a, b in POPS if to_out(c, t) is not None]
POPS += [(n["t"], "REMEMBER", n["text"]) for n in E["notes"] if n["t"] >= INTRO_END]
POPS.sort()
CHAPS = [c for c in E["chapters"] if c["t"] > 1]
SPOT = CFG.get("spotlight", {})                 # slide image -> [x, y, w, h] as 0-1 of the slide
LENS = CFG.get("lens", {})                      # slide image -> [x, y] as 0-1 of the slide
DEMO_SLIDES = CFG.get("demo_slides", [])        # shown inside a laptop
IMG_TIME = {}
for t, img in SEQ: IMG_TIME.setdefault(img, t)

def glass_panel(img, rect, label, text, k):
    x, y, w, h = map(int, rect)
    region = img.crop((x, y, x + w, y + h)).filter(ImageFilter.GaussianBlur(14))
    region = ImageEnhance.Brightness(region).enhance(1.35)
    m = rmask(w, h, 26); img.paste(region, (x, y), m)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle((x, y, x + w - 1, y + h - 1), 26, outline=(255, 255, 255, 60), width=2)
    d.rounded_rectangle((x, y, x + w - 1, y + h - 1), 26, fill=(255, 255, 255, 18))
    if text:
        off = int((1 - ease_o(k)) * 90); op = min(1, k * 2)
        col = GREEN if text.startswith("✓") else RED if text.startswith("✗") else WHITE   # the mark only picks the colour; many fonts lack it
        text = text.lstrip("✓✗ "); f = F(BLK, 40); lines = wrap(d, text, f, w - 56)
        while len(lines) > 3: f = F(BLK, int(f.size) - 4); lines = wrap(d, text, f, w - 56)
        yy0 = y + h // 2 - (len(lines) * (f.size + 8)) // 2 + 20
        d.text((x + 28 + off, y + 28), label, font=F(BLD, 22), fill=GOLD2 + (int(255 * op),))
        d.rounded_rectangle((x + 28 + off, y + 64, x + 28 + off + 60, y + 70), 3, fill=GOLD + (int(255 * op),))
        for ln in lines:
            d.text((x + 28 + off, yy0), ln, font=f, fill=col + (int(255 * op),)); yy0 += f.size + 8

def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w_
    return [l for l in lines + [cur] if l]

def card_shadow(img, rect, r=26, a=120):
    x, y, w, h = map(int, rect)
    sh = Image.new("RGBA", (w + 120, h + 120), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((60, 75, 60 + w, 75 + h), r, fill=(0, 0, 0, a))
    _b = sh.filter(ImageFilter.GaussianBlur(26)); img.paste(_b, (x - 60, y - 60), _b)

def persp(im, ang):
    """depth-ui: rotate a flat card around its vertical axis (ang degrees)"""
    w, h = im.size; a = math.radians(ang); d = 2.2 * w
    def proj(x, y):
        X = (x - w / 2) * math.cos(a); Z = (x - w / 2) * math.sin(a); s = d / (d + Z)
        return w / 2 + X * s, h / 2 + (y - h / 2) * s
    dst = [proj(0, 0), proj(w, 0), proj(w, h), proj(0, h)]; src = [(0, 0), (w, 0), (w, h), (0, h)]
    A = []; B = []
    for (xd, yd), (xs, ys) in zip(dst, src):
        A += [[xd, yd, 1, 0, 0, 0, -xs * xd, -xs * yd], [0, 0, 0, xd, yd, 1, -ys * xd, -ys * yd]]; B += [xs, ys]
    coef = np.linalg.solve(np.array(A, float), np.array(B, float))
    return im.convert("RGBA").transform((w, h), Image.PERSPECTIVE, tuple(coef), Image.BICUBIC)

def laptop(img, r):
    x, y, w, h = map(int, r); d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle((x - 22, y - 22, x + w + 22, y + h + 26), 28, fill=(16, 18, 24, 255), outline=(70, 76, 92, 255), width=3)
    d.ellipse((x + w // 2 - 5, y - 15, x + w // 2 + 5, y - 5), fill=(60, 64, 76, 255))
    d.polygon([(x - 90, y + h + 40), (x + w + 90, y + h + 40), (x + w + 40, y + h + 26), (x - 40, y + h + 26)], fill=(120, 126, 142, 255))
    d.rounded_rectangle((x - 90, y + h + 38, x + w + 90, y + h + 54), 8, fill=(150, 156, 172, 255))

GRID = None
def grid_img():
    global GRID
    if GRID is None:
        GRID = Image.new("RGB", (W, H), NAVY0)
        names = [s["seq"][-1][1] for s in E["slides"]]
        for i in range(24):
            n = names[i % len(names)]; t = deck(n, (304, 171)); gx, gy = i % 6, i // 6
            GRID.paste(t, (8 + gx * 318, 48 + gy * 258))
    return GRID

def chapter_card(label):
    im = Image.new("RGB", (W, H), NAVY0); d = ImageDraw.Draw(im)
    parts = label.split(" · ")
    if len(parts) == 2:
        d.text((W // 2 - d.textlength(parts[0].upper(), font=F(BLD, 54)) / 2, 400), parts[0].upper(), font=F(BLD, 54), fill=GOLD2)
        t2 = parts[1].upper(); fm = F(BLK, 120)
        d.text((W // 2 - d.textlength(t2, font=fm) / 2, 470), t2, font=fm, fill=WHITE)
    else:
        fm = F(BLK, 130); d.text((W // 2 - d.textlength(label.upper(), font=fm) / 2, 440), label.upper(), font=fm, fill=WHITE)
    d.rounded_rectangle((W // 2 - 90, 640, W // 2 + 90, 652), 6, fill=GOLD)
    return im
_ccache = {}

def stinger(t):
    """grid-dive: wall of slides -> dive into centre tile -> chapter title -> zoom-through to lecture"""
    for c in CHAPS:
        s = t - c["t"]
        if 0 <= s < 1.5:
            if c["label"] not in _ccache: _ccache[c["label"]] = chapter_card(c["label"])
            card = _ccache[c["label"]]; G = grid_img().copy()
            tx, ty, tw, th = 8 + 2 * 318, 48 + 1 * 258, 304, 171
            G.paste(card.resize((tw, th), Image.LANCZOS), (tx, ty))
            if s < .7:
                k = ease_io(s / .7); sc = 1 + (W / tw - 1) * k
                cx = lerp(W / 2, tx + tw / 2, k); cy = lerp(H / 2, ty + th / 2, k)
                cw, ch = W / sc, H / sc
                fr = G.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize((W, H), Image.BILINEAR)
                return fr, 1.0
            if s < 1.15: return card, 1.0
            k = (s - 1.15) / .35; sc = 1 + 1.2 * ease_o(k)
            cw, ch = W / sc, H / sc
            fr = card.crop((int(W / 2 - cw / 2), int(H / 2 - ch / 2), int(W / 2 + cw / 2), int(H / 2 + ch / 2))).resize((W, H), Image.BILINEAR)
            return fr, 1 - ease_o(k)
    return None, 0

def popout_k(t):
    for c in CHAPS:
        s = t - (c["t"] + 1.4)
        if 0 <= s < 3.0: return min(1, s / .35) * min(1, (3.0 - s) / .4)
    s = t - BEATS[-1][0] if BEATS else -1
    if 0 <= s < 2.4: return min(1, s / .35) * min(1, (2.4 - s) / .4)
    return 0

# ---------------------------------------------------------------- frame
CAM = None
def draw_cam(img, n, rect, zoom=1.0, pop=0.0, border=True):
    x, y, w, h = rect; w, h = int(w), int(h)
    im, m, bgi = CAM.render(n, w, h, zoom)
    if pop > 0 and m is not None: im = bgi
    card_shadow(img, (x, y, w, h))
    img.paste(im, (int(x), int(y)), rmask(w, h, 28))
    if border: ImageDraw.Draw(img, "RGBA").rounded_rectangle((int(x), int(y), int(x) + w - 1, int(y) + h - 1), 28, outline=GOLD + (255,), width=4)
    if pop > 0 and m is not None:          # head-pop-out: person breaks above the card's top edge
        lift = int(70 * ease_o(pop)); sc = 1 + .1 * ease_o(pop)
        W2, H2 = int(w * sc), int(h * sc)
        im2, m2, _ = CAM.render(n, W2, H2, zoom)
        px0, py0 = int(x - (W2 - w) / 2), int(y - lift)
        clip = Image.new("L", (W2, H2), 0)   # keep inside the card's sides and bottom; only the top may break out
        ImageDraw.Draw(clip).rectangle((int(x) - px0 + 4, 0, int(x) - px0 + w - 5, int(y) + h - py0 - 5), fill=255)
        alpha = ImageChops.multiply(m2.point(lambda v: 255 if v > 150 else int(v * 1.5)), clip)
        img.paste(im2, (px0, py0), alpha)

def frame(t, n):
    img = BG.copy()
    intro = t < INTRO_END + .9
    k_mode = ease_io((t - INTRO_END) / .9) if t >= INTRO_END else 0      # presenter -> lecture
    cur, prev, since = state_at(t)
    slide_no = int(cur[1:3])
    if intro and k_mode == 0:
        # pull-back reveal: full-frame close-up on the face pulls back to the presenter card
        pk = ease_io(t / 1.6)
        rect = lerp_rect((0, 0, W, H), CAM_PRES, pk)
        draw_intro_text(img, t)
        draw_cam(img, n, rect, zoom=lerp(1.45, 1.0, pk), pop=popout_k(t), border=pk > .6)
        hdr(img, t, intro=True)
    else:
        # slide card (depth-UI entry from the right when the lecture starts)
        rect = SLIDE_DEMO if slide_no in DEMO_SLIDES else SLIDE
        if slide_no in DEMO_SLIDES: laptop(img, rect)
        else: card_shadow(img, rect)
        sw, sh = int(rect[2]), int(rect[3])
        a = min(1, (t - since) / .28) if prev else 1
        s_img = deck(cur, (sw, sh))
        if prev and a < 1:
            p_no = int(prev[1:3])
            if p_no != slide_no:          # push-left seam: old exits left, new enters mid-motion from right
                k = ease_io(min(1, (t - since) / .5))
                card = Image.new("RGB", (sw, sh)); old = deck(prev, (sw, sh))
                card.paste(old, (int(-sw * k), 0)); card.paste(s_img, (int(sw * (1 - k)), 0)); s_img = card
                a = 1
            else:
                s_img = Image.blend(deck(prev, (sw, sh)), s_img, a)
        sl = s_img.convert("RGBA")
        if k_mode < 1:
            sl = persp(sl, 28 * (1 - k_mode)); sl = fade(sl, k_mode)
            ox = int((1 - k_mode) * 420)
        else: ox = 0
        img.paste(sl, (int(rect[0]) + ox, int(rect[1])), rmask(sw, sh, 22) if k_mode >= 1 else ImageChops.multiply(sl.getchannel("A"), rmask(sw, sh, 22)))
        # spotlight on definitions
        sp = SPOT.get(cur)
        if sp and 0 <= t - IMG_TIME[cur] < 3.2:
            q = t - IMG_TIME[cur]; op = min(1, q / .35) * min(1, (3.2 - q) / .4)
            dim = Image.new("L", (sw, sh), int(170 * op)); hole = ImageDraw.Draw(dim)
            hole.rounded_rectangle((sw * sp[0], sh * sp[1], sw * (sp[0] + sp[2]), sh * (sp[1] + sp[3])), 18, fill=0)
            dim = dim.filter(ImageFilter.GaussianBlur(10))
            img.paste(Image.new("RGBA", (sw, sh), (5, 8, 16, 255)), (int(rect[0]), int(rect[1])), ImageChops.multiply(dim, rmask(sw, sh, 22)))
        # magnifying lens
        ln = LENS.get(cur)
        if ln and 0 <= t - IMG_TIME[cur] < 3.4:
            q = t - IMG_TIME[cur]; mv = ease_o(q / .55); op = min(1, (3.4 - q) / .35)
            R = 118; px = rect[0] + sw * ln[0] + (1 - mv) * 260; py = rect[1] + sh * ln[1]
            src = deck(cur, (sw, sh)); sx, sy = px - rect[0], py - rect[1]; r2 = R / 1.75
            crop = src.crop((int(sx - r2), int(sy - r2), int(sx + r2), int(sy + r2))).resize((2 * R, 2 * R), Image.BICUBIC)
            cm = Image.new("L", (2 * R, 2 * R), 0); ImageDraw.Draw(cm).ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=int(255 * op))
            card_shadow(img, (px - R, py - R, 2 * R, 2 * R), r=R, a=int(140 * op))
            img.paste(crop, (int(px - R), int(py - R)), cm)
            ImageDraw.Draw(img, "RGBA").ellipse((px - R, py - R, px + R, py + R), outline=GOLD + (int(255 * op),), width=7)
        # quiz countdown
        for c in E["count"]:
            q = t - c["t"]
            if 0 <= q < .7:
                sc = .6 + .4 * ease_o(q / .25); al = min(1, (.7 - q) / .2); sz = int(250 * sc)
                b = Image.new("RGBA", (sz, sz), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
                bd.ellipse((0, 0, sz - 1, sz - 1), fill=(9, 14, 28, int(235 * al)), outline=GOLD + (int(255 * al),), width=6)
                fnt = F(BLK, int(160 * sc)); tw = bd.textlength(c["text"], font=fnt)
                bd.text(((sz - tw) / 2, sz * .06), c["text"], font=fnt, fill=GOLD + (int(255 * al),))
                img.paste(b, (int(rect[0] + sw * .72 - sz / 2), int(rect[1] + sh * .5 - sz / 2)), b)
        # glass panel with the latest keyword pop
        pop = None
        for p in POPS:
            if p[0] <= t < p[0] + 9: pop = p
        if k_mode > 0:
            if pop: glass_panel(img, PANEL, pop[1], pop[2], (t - pop[0]) / .45)
            else:
                ch = [c for c in E["chapters"] if c["t"] <= t][-1]["label"]
                glass_panel(img, PANEL, "NOW", ch, 1)
        # camera: presenter card moves into the lecture corner (the carrier across the seam)
        crect = lerp_rect(CAM_PRES, CAM_LECT, k_mode)
        draw_cam(img, n, crect, pop=popout_k(t))
        hdr(img, t, intro=False)
    fr, op = stinger(t)
    if fr is not None:
        img = Image.blend(img, fr, op) if op < 1 else fr.copy()
    bar(img, t)
    return np.array(img.convert("RGB"))

def hdr(img, t, intro):
    d = ImageDraw.Draw(img, "RGBA")
    chap = E["chapters"][0]["label"]
    for c in E["chapters"]:
        if c["t"] <= t: chap = c["label"]
    if intro:
        d.text((110, 70), CFG.get("intro_header", ""), font=F(BLD, 28), fill=GOLD2)
        return
    d.text((44, 36), CFG.get("header", ""), font=F(BLD, 26), fill=MUTE)
    tw = d.textlength(chap.upper(), font=F(BLD, 24))
    d.rounded_rectangle((1528 - tw - 40, 30, 1528, 80), 25, fill=GOLD)
    d.text((1528 - tw - 20, 38), chap.upper(), font=F(BLD, 24), fill=NAVY0)

def bar(img, t):
    d = ImageDraw.Draw(img, "RGBA"); x0, x1, y = 44, W - 34, 1000
    for i, c in enumerate(E["chapters"]):
        a = x0 + (x1 - x0) * c["t"] / DUR; b = x0 + (x1 - x0) * (E["chapters"][i + 1]["t"] / DUR if i + 1 < len(E["chapters"]) else 1)
        d.rounded_rectangle((a + 3, y, b - 3, y + 8), 4, fill=(48, 58, 82, 255))
        fill_to = min(b - 3, x0 + (x1 - x0) * t / DUR)
        if fill_to > a + 3: d.rounded_rectangle((a + 3, y, fill_to, y + 8), 4, fill=GOLD)
        f = F(SB, 19); lab = c["label"]
        while d.textlength(lab, font=f) > b - a - 8 and len(lab) > 4: lab = lab[:-2]
        d.text((a + 4, y + 18), lab, font=f, fill=WHITE if c["t"] <= t else MUTE)

if __name__ == "__main__":
    CAM = Cam()
    if sys.argv[1] == "stills":
        for t in map(float, sys.argv[2].split(",")):
            CAM = Cam(); Image.fromarray(frame(t, int(t * FPS))).save(os.path.join(L, f"still_{t:07.1f}.png"))
        print("stills ->", L)
    else:
        cam = os.path.join(L, "cam_edit2.mov"); out = OUT
        ff = subprocess.Popen([ffmpeg(), "-y", "-hide_banner", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", cam,
            "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        last = None; errs = 0
        for i in range(NF):
            try: last = frame(i / FPS, i)
            except Exception as ex:
                errs += 1; print("FRAME ERROR", i, round(i / FPS, 2), repr(ex), flush=True)
                if last is None: raise
            ff.stdin.write(last.tobytes())
            if i % 1500 == 0: print("frame", i, "/", NF, flush=True)
        ff.stdin.close(); ff.wait(); print("video done", out)
