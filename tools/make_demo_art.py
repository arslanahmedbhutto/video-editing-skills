"""Draws the neutral demo art the effects use when you pass no files: two slides, a room and an illustrated presenter.
  python tools/make_demo_art.py"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FX = os.path.join(ROOT, "plugins", "arslan-video-editing", "skills", "video-effects-20", "scripts")
sys.path.insert(0, FX)
from effects import font, GOLD, GOLD2, WHITE
OUT = os.path.join(FX, "demo_art"); os.makedirs(OUT, exist_ok=True)
W, H, S = 1920, 1080, 2

def gradient(c0, c1, glows=()):
    yy, xx = np.mgrid[0:H, 0:W]; k = (yy / H * .6 + xx / W * .4)[..., None]
    g = np.array(c0) * (1 - k) + np.array(c1) * k
    for x, y, r, c in glows: g = g + np.exp(-(((xx - x) / r) ** 2 + ((yy - y) / r) ** 2))[..., None] * np.array(c)
    return Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).resize((W * S, H * S), Image.BICUBIC)

class Pen:
    """draws in 1920x1080 units at 2x size, for smooth edges"""
    def __init__(p, im): p.im = im; p.d = ImageDraw.Draw(im, "RGBA")
    def box(p, x, y, w, h, r, fill=None, line=None, width=0): p.d.rounded_rectangle([v * S for v in (x, y, x + w, y + h)], r * S, fill=fill, outline=line, width=width * S)
    def dot(p, x, y, rx, fill, ry=None): ry = ry or rx; p.d.ellipse([v * S for v in (x - rx, y - ry, x + rx, y + ry)], fill=fill)
    def text(p, x, y, t, kind, size, fill, anchor="la"): p.d.text((x * S, y * S), t, font=font(kind, size * S), fill=fill, anchor=anchor)
    def line(p, pts, fill, width): p.d.line([(x * S, y * S) for x, y in pts], fill=fill, width=int(width * S), joint="curve")
    def poly(p, pts, fill): p.d.polygon([(x * S, y * S) for x, y in pts], fill=fill)
    def arc(p, x, y, rx, ry, a, b, fill, width): p.d.arc([v * S for v in (x - rx, y - ry, x + rx, y + ry)], a, b, fill=fill, width=int(width * S))
    def save(p, name): p.im.resize((p.im.width // S, p.im.height // S), Image.LANCZOS).save(os.path.join(OUT, name), quality=90, method=6)

# scene A: dark definition slide
p = Pen(gradient((9, 14, 28), (22, 32, 60), [(240, 120, 620, (46, 28, 4)), (1700, 980, 700, (6, 26, 64))]))
p.text(120, 96, "LESSON 1", "bold", 34, GOLD2); p.text(116, 146, "What is machine learning?", "black", 96, WHITE)
p.box(120, 324, 1680, 216, 30, (255, 255, 255, 20), (255, 255, 255, 60), 2); p.box(120, 356, 12, 152, 6, GOLD)
p.text(176, 362, "Machine learning finds patterns in examples,", "bold", 54, WHITE); p.text(176, 434, "then uses them to make a prediction.", "bold", 54, GOLD2)
for i, (n, t, c) in enumerate([("1", "Collect data", (96, 165, 250)), ("2", "Train a model", GOLD), ("3", "Make predictions", (52, 211, 153))]):
    x = 120 + i * 576; p.box(x, 620, 528, 300, 30, (255, 255, 255, 16), c + (190,), 3)
    p.dot(x + 78, 700, 42, c); p.text(x + 78, 700, n, "black", 46, (9, 14, 28), "mm"); p.text(x + 36, 772, t, "black", 46, WHITE);
    for j, q in enumerate((.86, .62)): p.box(x + 38, 848 + j * 26, 450 * q, 10, 5, (255, 255, 255, 60))
p.save("scene_a.webp")

# scene B: light chart slide
p = Pen(gradient((250, 247, 240), (236, 240, 250), [(1700, 100, 600, (0, -10, -40))]))
INK = (20, 28, 52); p.text(120, 96, "LESSON 2", "bold", 34, (196, 118, 10)); p.text(116, 146, "Practice beats theory", "black", 96, INK)
p.box(120, 330, 1080, 620, 34, (255, 255, 255, 255), (214, 219, 232), 2); p.text(170, 366, "Hours of practice and skill (illustration)", "bold", 34, (90, 100, 124))
for y in range(4): p.line([(180, 850 - y * 120), (1140, 850 - y * 120)], (226, 230, 240), 2)
for i, v in enumerate((90, 130, 190, 270, 350, 410)):
    x = 210 + i * 156; p.box(x, 850 - v, 100, v, 16, GOLD if i == 5 else (74, 111, 220)); p.text(x + 50, 888, f"W{i + 1}", "bold", 28, (90, 100, 124), "mm")
for i, (t, c) in enumerate([("Watch one lesson", (74, 111, 220)), ("Build something", GOLD), ("Share your work", (28, 168, 118))]):
    y = 330 + i * 212; p.box(1250, y, 550, 180, 30, (255, 255, 255, 255), (214, 219, 232), 2); p.dot(1340, y + 90, 44, c)
    p.line([(1320, y + 91), (1335, y + 106), (1362, y + 76)], WHITE, 10); p.text(1410, y + 90, t, "black", 40, INK, "lm")
p.save("scene_b.webp")

# room: wall, window, shelf, lamp, plant
p = Pen(gradient((58, 72, 108), (34, 42, 72), [(1500, 260, 520, (96, 62, 20))]))
p.box(150, 130, 430, 520, 14, (126, 176, 222)); p.box(150, 430, 430, 220, 14, (92, 146, 196))
for x, h in ((170, 180), (250, 250), (340, 150), (420, 300), (500, 210)): p.box(x, 650 - h, 64, h, 2, (58, 92, 136))
p.box(150, 130, 430, 520, 14, None, (232, 236, 244), 16); p.box(358, 130, 14, 520, 2, (232, 236, 244)); p.box(150, 380, 430, 14, 2, (232, 236, 244))
for k, y in enumerate((330, 590)):
    p.box(1230, y, 560, 22, 6, (150, 104, 62)); x = 1250
    for i, (bw, bh) in enumerate([(34, 150), (46, 120), (30, 168), (52, 136), (38, 156), (30, 112), (44, 146)]):
        p.box(x, y - bh, bw, bh, 5, [(214, 92, 76), (236, 180, 74), (74, 150, 176), (232, 226, 210), (112, 98, 176), (70, 160, 122)][(i + k * 2) % 6]); x += bw + 8
    p.dot(1690, y - 52, 52, [(246, 173, 60), (90, 170, 200)][k])
p.box(0, 900, 1920, 180, 0, (44, 38, 52)); p.box(0, 892, 1920, 12, 0, (84, 76, 96))
p.box(700, 820, 110, 110, 16, (206, 116, 72))
for a in range(-70, 71, 20): q = math.radians(a); p.line([(755, 825), (755 + math.sin(q) * 90, 760 - math.cos(q) * 60), (755 + math.sin(q) * 190, 700 - math.cos(q) * 110)], (60, 146, 98), 17)
p.save("room.webp")

# presenter: simple illustrated bust on a transparent background
p = Pen(Image.new("RGBA", (1000 * S, 1060 * S), (0, 0, 0, 0)))
SKIN, SKD, HAIR, TEE, TED = (226, 172, 132), (202, 144, 106), (38, 30, 36), (34, 122, 130), (24, 94, 104)
def curve(pts, n=24):                                       # smooth closed outline through the points
    out = []; m = len(pts)
    for i in range(m):
        a, b, c, d = [np.array(pts[(i + j) % m], float) for j in (-1, 0, 1, 2)]
        for t in np.linspace(0, 1, n, endpoint=False): out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out
p.poly(curve([(500, 690), (690, 716), (850, 780), (925, 900), (950, 1062), (500, 1064), (50, 1062), (75, 900), (150, 780), (310, 716)]), TEE)
p.line([(232, 1060), (216, 900)], TED, 9); p.line([(768, 1060), (784, 900)], TED, 9)
p.poly([(402, 560), (598, 560), (610, 716), (500, 800), (390, 716)], SKD); p.arc(500, 706, 112, 104, 8, 172, TED, 18)
p.dot(500, 730, 96, SKIN, 62); p.poly([(402, 600), (598, 600), (598, 730), (402, 730)], SKD)
p.dot(292, 424, 36, SKD, 52); p.dot(708, 424, 36, SKD, 52)
p.poly(curve([(500, 130), (668, 190), (714, 360), (690, 500), (604, 622), (500, 662), (396, 622), (310, 500), (286, 360), (332, 190)]), SKIN)
p.poly(curve([(290, 392), (262, 260), (330, 120), (480, 56), (640, 76), (742, 190), (722, 392), (694, 300), (610, 236), (470, 262), (340, 262), (308, 310)]), HAIR)
for x in (408, 592):
    p.dot(x, 408, 42, (252, 250, 246), 29); p.dot(x + 2, 409, 21, (58, 38, 30)); p.dot(x + 9, 401, 7, WHITE); p.arc(x, 406, 43, 30, 190, 350, HAIR, 7)
p.arc(408, 372, 58, 34, 205, 325, HAIR, 15); p.arc(592, 372, 58, 34, 215, 335, HAIR, 15)
p.arc(500, 470, 27, 22, 25, 155, SKD, 9)
p.d.chord([v * S for v in (426, 478, 574, 594)], 12, 168, fill=(122, 40, 44)); p.d.chord([v * S for v in (440, 486, 560, 572)], 18, 162, fill=(250, 248, 244)); p.arc(500, 536, 78, 60, 12, 168, (150, 74, 66), 6)
p.dot(626, 1000, 15, (16, 18, 24)); p.line([(626, 1000), (640, 1060)], (16, 18, 24), 6)
p.save("presenter.webp")
print("demo art ->", OUT, [f"{f} {os.path.getsize(os.path.join(OUT, f)) // 1024} KB" for f in os.listdir(OUT)])
