"""Illustrated scenes for the seasonal skins.

Each scene is a small picture drawn with PIL shapes: it fills the middle of the
player while nothing is playing, and a strip of it decorates the title bar.
Coordinates are in a 640 x 340 picture; everything is drawn 3x larger and
scaled down for smooth edges.
"""
import math, random
from PIL import Image, ImageDraw, ImageFilter

SW, SH, K = 640, 340, 3


def hexrgb(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def lerp(c1, c2, t):
    a, b = hexrgb(c1), hexrgb(c2)
    return "#%02x%02x%02x" % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Canvas:
    def __init__(self, w=SW, h=SH):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 255))
        self.d = ImageDraw.Draw(self.im)

    # ---- low level, logical coordinates
    def P(self, pts):
        return [(x * K, y * K) for x, y in pts]

    def poly(self, pts, c):
        self.d.polygon(self.P(pts), fill=hexrgb(c) if isinstance(c, str) else c)

    def ell(self, x0, y0, x1, y1, c, outline=None, width=1):
        x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1)
        self.d.ellipse(self.P([(x0, y0), (x1, y1)]), fill=(hexrgb(c) if isinstance(c, str) else c) if c else None,
                       outline=hexrgb(outline) if outline else None, width=int(width * K))

    def circ(self, x, y, r, c, **kw):
        self.ell(x - r, y - r, x + r, y + r, c, **kw)

    def rect(self, x0, y0, x1, y1, c):
        self.d.rectangle(self.P([(x0, y0), (x1, y1)]), fill=hexrgb(c) if isinstance(c, str) else c)

    def line(self, pts, c, w=1.5):
        self.d.line(self.P(pts), fill=hexrgb(c) if isinstance(c, str) else c, width=max(1, int(w * K)), joint="curve")

    def glow(self, x, y, r, c, strength=0.6):
        g = Image.new("L", self.im.size, 0)
        ImageDraw.Draw(g).ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=int(255 * strength))
        g = g.filter(ImageFilter.GaussianBlur(r * K * 0.45))
        layer = Image.new("RGBA", self.im.size, hexrgb(c))
        layer.putalpha(g)
        self.im.alpha_composite(layer)

    # ---- backgrounds
    def sky(self, top, bottom, horizon=None):
        for y in range(self.h * K):
            t = y / (self.h * K - 1)
            self.d.line([(0, y), (self.w * K, y)], fill=hexrgb(lerp(top, bottom, t)))

    def stars(self, n, seed=1, c="#ffffff", ymax=0.6):
        r = random.Random(seed)
        for _ in range(n):
            x, y = r.uniform(0, self.w), r.uniform(0, self.h * ymax)
            s = r.choice((0.6, 0.8, 1.0, 1.4))
            self.circ(x, y, s, lerp(c, "#000000", r.uniform(0, 0.5)))

    def hills(self, y, c, amp=18, seed=1, waves=2.0):
        r = random.Random(seed); ph = r.uniform(0, 6.28); ph2 = r.uniform(0, 6.28)
        pts = [(x, y + amp * math.sin(x / self.w * math.pi * waves + ph) + amp * 0.4 * math.sin(x / self.w * math.pi * 5 + ph2))
               for x in range(0, self.w + 8, 8)]
        self.poly(pts + [(self.w, self.h), (0, self.h)], c)

    def ground(self, y, c):
        self.rect(0, y, self.w, self.h, c)

    def snowfall(self, n, seed=3, c="#ffffff"):
        r = random.Random(seed)
        for _ in range(n):
            self.circ(r.uniform(0, self.w), r.uniform(0, self.h), r.choice((0.8, 1.1, 1.5, 2.0)), lerp(c, "#000000", r.uniform(0, 0.35)))

    def moon(self, x, y, r, c="#fff4d6", glow=True, crescent=False, bg=None):
        if glow:
            self.glow(x, y, r * 2.6, c, 0.35)
        self.circ(x, y, r, c)
        if crescent and bg:
            self.circ(x + r * 0.45, y - r * 0.25, r * 0.9, bg)

    def clouds(self, items, c):
        for x, y, s in items:
            for dx, dy, rr in ((-1.0, 0.2, 0.55), (-0.35, -0.25, 0.75), (0.4, -0.1, 0.65), (1.0, 0.25, 0.5)):
                self.circ(x + dx * 22 * s, y + dy * 22 * s, rr * 22 * s, c)
            self.rect(x - 22 * s, y + 4 * s, x + 22 * s, y + 14 * s, c)

    def vignette(self, c, strength=0.85):
        m = Image.new("L", self.im.size, 0)
        ImageDraw.Draw(m).rounded_rectangle([self.w * K * 0.06, self.h * K * 0.08, self.w * K * 0.94, self.h * K * 0.92],
                                            radius=self.h * K * 0.2, fill=255)
        m = m.filter(ImageFilter.GaussianBlur(self.h * K * 0.09))
        edge = Image.new("RGBA", self.im.size, hexrgb(c))
        inv = m.point(lambda v: int((255 - v) * strength))
        edge.putalpha(inv)
        self.im.alpha_composite(edge)

    # ---- trees and plants
    def pine(self, x, base, h, c, snow=None, lights=None, star=None, seed=0):
        w = h * 0.42
        for i in range(4):
            t0 = i / 4.0
            y0 = base - h * (0.12 + t0 * 0.8)
            ww = w * (1 - t0 * 0.7)
            tip = y0 - h * 0.32
            self.poly([(x, tip), (x + ww, y0), (x - ww, y0)], c)
            if snow:
                self.poly([(x, tip), (x + ww * 0.35, tip + h * 0.12), (x, tip + h * 0.08), (x - ww * 0.35, tip + h * 0.12)], snow)
        self.rect(x - h * 0.04, base - h * 0.12, x + h * 0.04, base, lerp(c, "#000000", 0.5))
        if lights:
            r = random.Random(seed)
            for i in range(int(h / 5)):
                t = r.uniform(0.15, 0.9)
                yy = base - h * t
                half = w * (1 - (t - 0.12) / 0.8 * 0.7) * 0.85
                xx = x + r.uniform(-half, half) * (1 - (t % 0.2))
                col = r.choice(lights)
                self.glow(xx, yy, 3.2, col, 0.5); self.circ(xx, yy, 1.3, col)
        if star:
            self.glow(x, base - h * 1.12, 9, star, 0.6)
            self.star(x, base - h * 1.12, 6, star)

    def bare_tree(self, x, base, h, c, seed=2, depth=6):
        r = random.Random(seed)
        def br(x0, y0, ang, ln, wd, d):
            x1, y1 = x0 + math.cos(ang) * ln, y0 - math.sin(ang) * ln
            self.line([(x0, y0), (x1, y1)], c, wd)
            if d > 0:
                for s in (-1, 1):
                    br(x1, y1, ang + s * r.uniform(0.3, 0.7), ln * r.uniform(0.6, 0.78), wd * 0.68, d - 1)
        br(x, base, math.pi / 2 + r.uniform(-0.08, 0.08), h * 0.32, h * 0.06, depth)

    def round_tree(self, x, base, h, trunk, colors, seed=4):
        r = random.Random(seed)
        self.poly([(x - h * 0.05, base), (x - h * 0.03, base - h * 0.5), (x + h * 0.03, base - h * 0.5), (x + h * 0.05, base)], trunk)
        cy = base - h * 0.62
        for _ in range(26):
            a = r.uniform(0, 6.28); d = r.uniform(0, h * 0.28)
            self.circ(x + math.cos(a) * d * 1.15, cy + math.sin(a) * d * 0.85, r.uniform(h * 0.1, h * 0.17), r.choice(colors))

    def leaves_fall(self, n, colors, seed=5):
        r = random.Random(seed)
        for _ in range(n):
            x, y, s = r.uniform(0, self.w), r.uniform(0, self.h), r.uniform(3, 6)
            a = r.uniform(0, 6.28)
            pts = [(x + math.cos(a + k * 1.5708) * s * (1 if k % 2 == 0 else 0.45), y + math.sin(a + k * 1.5708) * s * (1 if k % 2 == 0 else 0.45)) for k in range(4)]
            self.poly(pts, r.choice(colors))

    def tulip(self, x, base, h, c, stem="#3f8f3a"):
        self.line([(x, base), (x, base - h)], stem, 1.6)
        self.poly([(x - 4, base - h * 0.45), (x - 9, base - h * 0.75), (x - 1, base - h * 0.55)], stem)
        self.poly([(x - 5, base - h), (x - 5, base - h - 9), (x - 2, base - h - 5), (x, base - h - 10), (x + 2, base - h - 5),
                   (x + 5, base - h - 9), (x + 5, base - h), (x, base - h + 3)], c)

    def daisy(self, x, y, r, petal="#ffffff", center="#ffcf33"):
        for k in range(8):
            a = k * math.pi / 4
            self.circ(x + math.cos(a) * r * 0.65, y + math.sin(a) * r * 0.65, r * 0.4, petal)
        self.circ(x, y, r * 0.38, center)

    def sunflower(self, x, base, h, stem="#3f8f3a"):
        self.line([(x, base), (x, base - h)], stem, 2.2)
        self.poly([(x, base - h * 0.4), (x + 14, base - h * 0.55), (x + 2, base - h * 0.48)], stem)
        y = base - h
        for k in range(14):
            a = k * math.pi / 7
            self.poly([(x + math.cos(a) * 6, y + math.sin(a) * 6), (x + math.cos(a + 0.2) * 15, y + math.sin(a + 0.2) * 15),
                       (x + math.cos(a - 0.2) * 15, y + math.sin(a - 0.2) * 15)], "#ffc61a")
        self.circ(x, y, 7, "#5a3412")

    def grass(self, y, c, seed=6, h=10):
        r = random.Random(seed)
        for x in range(0, self.w, 3):
            hh = r.uniform(h * 0.4, h)
            self.poly([(x, y + 2), (x + 1.5 + r.uniform(-2, 2), y - hh), (x + 3, y + 2)], c)

    def palm(self, x, base, h, c, lean=0.25):
        pts = [(x + lean * h * (t ** 1.6), base - h * t) for t in [i / 10 for i in range(11)]]
        self.line(pts, c, h * 0.05)
        tx, ty = pts[-1]
        for a in (-150, -120, -80, -40, -10, 20, -170):
            ar = math.radians(a)
            ex, ey = tx + math.cos(ar) * h * 0.42, ty + math.sin(ar) * h * 0.3 + h * 0.12
            mx, my = tx + math.cos(ar) * h * 0.22, ty + math.sin(ar) * h * 0.22 - h * 0.04
            self.poly([(tx, ty - 2), (mx, my - 8), (ex, ey), (mx, my + 6), (tx, ty + 3)], c)

    # ---- characters and objects
    def star(self, x, y, r, c, points=5, inner=0.42, rot=-90):
        pts = []
        for k in range(points * 2):
            a = math.radians(rot + k * 180 / points)
            rr = r if k % 2 == 0 else r * inner
            pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
        self.poly(pts, c)

    def reindeer(self, x, y, s, c, flip=False):
        f = -1 if flip else 1
        X = lambda dx: x + dx * s * f
        Y = lambda dy: y + dy * s
        body = [(-14, -4), (8, -5), (12, -2), (11, 4), (-12, 5), (-16, 1)]
        self.poly([(X(a), Y(b)) for a, b in body], c)
        self.poly([(X(9), Y(-3)), (X(14), Y(-13)), (X(17), Y(-14)), (X(16), Y(-9)), (X(13), Y(-1))], c)      # neck
        self.poly([(X(14), Y(-15)), (X(22), Y(-14)), (X(23), Y(-12)), (X(15), Y(-10))], c)                     # head
        for a, b in (((15, -15), (13, -22)), ((13, -22), (10, -27)), ((13, -22), (17, -27)), ((15, -15), (19, -21)), ((19, -21), (22, -25))):
            self.line([(X(a[0]), Y(a[1])), (X(b[0]), Y(b[1]))], c, 1.1 * s)
        for lx, dx in ((-12, -6), (-9, -2), (7, 5), (10, 9)):                                                  # legs, galloping
            self.line([(X(lx), Y(3)), (X(lx + dx * 0.6), Y(10)), (X(lx + dx), Y(14))], c, 1.6 * s)
        self.poly([(X(-15), Y(-3)), (X(-19), Y(-6)), (X(-17), Y(-1))], c)

    def sleigh(self, x, y, s, c, accent=None):
        X = lambda dx: x + dx * s; Y = lambda dy: y + dy * s
        self.poly([(X(-16), Y(-10)), (X(-12), Y(-12)), (X(-10), Y(-4)), (X(10), Y(-4)), (X(14), Y(-9)), (X(15), Y(2)), (X(-14), Y(2))], accent or c)
        self.line([(X(-18), Y(6)), (X(16), Y(6)), (X(20), Y(2))], c, 1.4 * s)
        self.line([(X(-10), Y(2)), (X(-10), Y(6))], c, 1.2 * s); self.line([(X(8), Y(2)), (X(8), Y(6))], c, 1.2 * s)
        self.circ(X(-4), Y(-10), 5 * s, c)                                              # santa
        self.circ(X(-4), Y(-17), 3 * s, c)
        self.poly([(X(-7), Y(-18)), (X(-1), Y(-18)), (X(-6), Y(-25))], c)
        self.ell(X(2), Y(-16), X(12), Y(-4), c)                                         # sack

    def snowman(self, x, base, s, c="#f2f8ff", accent="#ff4d4d"):
        self.circ(x, base - 14 * s, 14 * s, c); self.circ(x, base - 36 * s, 10 * s, c); self.circ(x, base - 52 * s, 7 * s, c)
        self.rect(x - 7 * s, base - 62 * s, x + 7 * s, base - 59 * s, "#1a1a22"); self.rect(x - 4.5 * s, base - 72 * s, x + 4.5 * s, base - 60 * s, "#1a1a22")
        self.poly([(x, base - 52 * s), (x + 9 * s, base - 50 * s), (x, base - 49.5 * s)], "#ff8c1a")
        self.rect(x - 8 * s, base - 46 * s, x + 8 * s, base - 43 * s, accent)
        self.line([(x - 9 * s, base - 37 * s), (x - 22 * s, base - 46 * s)], "#5a3a22", 1.3 * s)
        self.line([(x + 9 * s, base - 37 * s), (x + 22 * s, base - 46 * s)], "#5a3a22", 1.3 * s)
        for dy in (30, 37, 44):
            self.circ(x, base - dy * s + 4 * s, 1.1 * s, "#1a1a22")

    def turkey(self, x, base, s):
        tail = ["#b5442a", "#e07b24", "#f2b632", "#8a3a1e", "#e07b24", "#b5442a", "#f2b632"]
        for i, c in enumerate(tail):
            a = math.radians(200 + i * 23)
            self.ell(x - 8 * s + math.cos(a) * 18 * s - 9 * s, base - 30 * s + math.sin(a) * 18 * s - 14 * s,
                     x - 8 * s + math.cos(a) * 18 * s + 9 * s, base - 30 * s + math.sin(a) * 18 * s + 14 * s, c)
        self.ell(x - 22 * s, base - 34 * s, x + 6 * s, base - 8 * s, "#6b3a1f")               # body
        self.ell(x - 2 * s, base - 46 * s, x + 10 * s, base - 34 * s, "#7a4526")             # head
        self.poly([(x + 9 * s, base - 41 * s), (x + 15 * s, base - 39 * s), (x + 9 * s, base - 38 * s)], "#f2b632")
        self.ell(x + 7 * s, base - 39 * s, x + 11 * s, base - 30 * s, "#d23a2a")             # wattle
        self.circ(x + 5 * s, base - 42 * s, 1.2 * s, "#ffffff"); self.circ(x + 5.3 * s, base - 42 * s, 0.6 * s, "#000000")
        for lx in (-12, -4):
            self.line([(x + lx * s, base - 10 * s), (x + lx * s, base)], "#e8a33a", 1.4 * s)

    def pumpkin(self, x, base, s, c="#ff7a1a", face=False, glowc="#ffcf4a"):
        for dx in (-9, 9, 0):
            self.ell(x + dx * s - 11 * s, base - 22 * s, x + dx * s + 11 * s, base, c if dx else lerp(c, "#ffffff", 0.08))
        self.poly([(x - 2 * s, base - 21 * s), (x + 1 * s, base - 29 * s), (x + 4 * s, base - 28 * s), (x + 2 * s, base - 20 * s)], "#4f7a2a")
        if face:
            self.glow(x, base - 11 * s, 22 * s, glowc, 0.35)
            self.poly([(x - 9 * s, base - 12 * s), (x - 3 * s, base - 12 * s), (x - 6 * s, base - 18 * s)], glowc)
            self.poly([(x + 3 * s, base - 12 * s), (x + 9 * s, base - 12 * s), (x + 6 * s, base - 18 * s)], glowc)
            self.poly([(x - 10 * s, base - 8 * s), (x + 10 * s, base - 8 * s), (x + 6 * s, base - 3 * s), (x + 3 * s, base - 6 * s),
                       (x, base - 3 * s), (x - 3 * s, base - 6 * s), (x - 6 * s, base - 3 * s)], glowc)

    def bat(self, x, y, s, c):
        pts = [(0, -2), (1.5, -4.5), (2, -2), (5, -4), (10, -3.5), (8.5, 0), (6, -0.5), (5, 2), (3, 0.5), (1.2, 3.5), (0, 2),
               (-1.2, 3.5), (-3, 0.5), (-5, 2), (-6, -0.5), (-8.5, 0), (-10, -3.5), (-5, -4), (-2, -2), (-1.5, -4.5)]
        self.poly([(x + a * s, y + b * s) for a, b in pts], c)

    def ghost(self, x, y, s, c="#e9f2ff", eye="#1a1a28"):
        self.glow(x, y, 26 * s, c, 0.25)
        self.ell(x - 12 * s, y - 16 * s, x + 12 * s, y + 8 * s, c)
        pts = [(x - 12 * s, y - 4 * s), (x + 12 * s, y - 4 * s), (x + 12 * s, y + 16 * s)]
        for k in range(6):
            pts.append((x + 12 * s - (k + 0.5) * 4 * s, y + (12 if k % 2 == 0 else 17) * s))
        pts.append((x - 12 * s, y + 16 * s))
        self.poly(pts, c)
        self.ell(x - 6 * s, y - 7 * s, x - 2 * s, y - 1 * s, eye); self.ell(x + 2 * s, y - 7 * s, x + 6 * s, y - 1 * s, eye)
        self.ell(x - 2 * s, y + 1 * s, x + 2 * s, y + 6 * s, eye)

    def house(self, x, base, s, c, window="#ffcf4a"):
        self.rect(x - 30 * s, base - 40 * s, x + 30 * s, base, c)
        self.poly([(x - 36 * s, base - 38 * s), (x, base - 70 * s), (x + 36 * s, base - 38 * s)], c)
        self.rect(x + 14 * s, base - 75 * s, x + 22 * s, base - 52 * s, c)
        self.rect(x - 34 * s, base - 62 * s, x - 22 * s, base - 30 * s, c)
        self.poly([(x - 38 * s, base - 60 * s), (x - 28 * s, base - 82 * s), (x - 18 * s, base - 60 * s)], c)
        for wx, wy in ((-18, -30), (10, -30), (-4, -52)):
            self.glow(x + wx * s + 4 * s, base + wy * s + 5 * s, 10 * s, window, 0.35)
            self.rect(x + wx * s, base + wy * s, x + wx * s + 8 * s, base + wy * s + 10 * s, window)
        self.rect(x - 4 * s, base - 16 * s, x + 4 * s, base, lerp(window, "#000000", 0.5))

    def tombstone(self, x, base, s, c):
        self.rect(x - 9 * s, base - 18 * s, x + 9 * s, base, c)
        self.ell(x - 9 * s, base - 27 * s, x + 9 * s, base - 9 * s, c)
        self.rect(x - 1 * s, base - 22 * s, x + 1 * s, base - 10 * s, lerp(c, "#000000", 0.35))
        self.rect(x - 5 * s, base - 18 * s, x + 5 * s, base - 16 * s, lerp(c, "#000000", 0.35))

    def heart(self, x, y, s, c):
        self.circ(x - 5 * s, y - 3 * s, 5.4 * s, c); self.circ(x + 5 * s, y - 3 * s, 5.4 * s, c)
        self.poly([(x - 10.2 * s, y - 1.5 * s), (x + 10.2 * s, y - 1.5 * s), (x, y + 11 * s)], c)

    def shamrock(self, x, y, s, c):
        for ox, oy in ((0, -6), (-5.5, 0), (5.5, 0)):
            self.circ(x + ox * s, y + oy * s, 5 * s, c)
        self.line([(x, y + 1 * s), (x + 3 * s, y + 13 * s)], c, 1.6 * s)

    def rainbow(self, x, y, r, width=7):
        for i, c in enumerate(("#ff4d4d", "#ff9a2e", "#ffe14d", "#4fd66b", "#3da4ff", "#7a5cff")):
            rr = r - i * width
            self.d.arc(self.P([(x - rr, y - rr), (x + rr, y + rr)]), 180, 360, fill=hexrgb(c), width=int(width * K))

    def pot_of_gold(self, x, base, s):
        for k in range(9):
            self.circ(x - 10 * s + (k % 5) * 5 * s, base - 22 * s - (k // 5) * 4 * s, 3 * s, "#ffd34d")
        self.ell(x - 15 * s, base - 22 * s, x + 15 * s, base, "#1c1c22")
        self.rect(x - 16 * s, base - 23 * s, x + 16 * s, base - 19 * s, "#2a2a33")

    def egg(self, x, base, s, c, stripe, dots=None):
        self.ell(x - 10 * s, base - 28 * s, x + 10 * s, base, c)
        self.d.arc(self.P([(x - 10 * s, base - 22 * s), (x + 10 * s, base - 8 * s)]), 0, 180, fill=hexrgb(stripe), width=int(2.5 * s * K))
        self.line([(x - 9.5 * s, base - 16 * s), (x - 5 * s, base - 19 * s), (x, base - 16 * s), (x + 5 * s, base - 19 * s), (x + 9.5 * s, base - 16 * s)], stripe, 1.6 * s)
        if dots:
            for dx, dy in ((-4, -6), (4, -6), (0, -24)):
                self.circ(x + dx * s, base + dy * s, 1.4 * s, dots)

    def bunny(self, x, base, s, c):
        self.ell(x - 14 * s, base - 22 * s, x + 10 * s, base, c)
        self.circ(x + 10 * s, base - 24 * s, 8 * s, c)
        self.ell(x + 6 * s, base - 50 * s, x + 11 * s, base - 26 * s, c); self.ell(x + 11 * s, base - 48 * s, x + 16 * s, base - 26 * s, c)
        self.circ(x - 15 * s, base - 10 * s, 4.5 * s, lerp(c, "#ffffff", 0.5))
        self.circ(x + 13 * s, base - 26 * s, 1.2 * s, "#1a1a22")

    def butterfly(self, x, y, s, c1, c2):
        self.ell(x - 9 * s, y - 8 * s, x, y + 1 * s, c1); self.ell(x, y - 8 * s, x + 9 * s, y + 1 * s, c1)
        self.ell(x - 7 * s, y, x, y + 7 * s, c2); self.ell(x, y, x + 7 * s, y + 7 * s, c2)
        self.line([(x, y - 7 * s), (x, y + 7 * s)], "#1a1a22", 1.2 * s)

    def birds(self, items, c):
        for x, y, s in items:
            self.line([(x - 6 * s, y - 2 * s), (x - 2 * s, y), (x, y + 1 * s), (x + 2 * s, y), (x + 6 * s, y - 2 * s)], c, 1.2 * s)

    def sun(self, x, y, r, c, rays=None):
        self.glow(x, y, r * 2.4, c, 0.5)
        if rays:
            for k in range(16):
                a = k * math.pi / 8
                self.line([(x + math.cos(a) * r * 1.25, y + math.sin(a) * r * 1.25), (x + math.cos(a) * r * 1.6, y + math.sin(a) * r * 1.6)], rays, 2)
        self.circ(x, y, r, c)

    def waves(self, y0, colors, amp=3, seed=7):
        r = random.Random(seed)
        for i, c in enumerate(colors):
            y = y0 + i * 10
            ph = r.uniform(0, 6.28)
            pts = [(x, y + amp * math.sin(x / 22.0 + ph)) for x in range(0, self.w + 6, 6)]
            self.poly(pts + [(self.w, self.h), (0, self.h)], c)

    def firework(self, x, y, r, c, seed=8):
        rnd = random.Random(seed)
        self.glow(x, y, r * 1.3, c, 0.3)
        for k in range(22):
            a = k * 2 * math.pi / 22 + rnd.uniform(-0.05, 0.05)
            l = r * rnd.uniform(0.7, 1.0)
            self.line([(x + math.cos(a) * l * 0.25, y + math.sin(a) * l * 0.25), (x + math.cos(a) * l, y + math.sin(a) * l)], c, 1.2)
            self.circ(x + math.cos(a) * l, y + math.sin(a) * l, 1.4, lerp(c, "#ffffff", 0.5))

    def skyline(self, base, c, seed=9, window="#ffd27a", hmin=40, hmax=120):
        r = random.Random(seed); x = 0
        while x < self.w:
            w = r.uniform(26, 52); h = r.uniform(hmin, hmax)
            self.rect(x, base - h, x + w, base, c)
            for wy in range(int(base - h + 8), int(base - 6), 9):
                for wx in range(int(x + 5), int(x + w - 5), 8):
                    if r.random() < 0.35:
                        self.rect(wx, wy, wx + 3, wy + 4, window)
            x += w + r.uniform(0, 4)
        self.rect(0, base, self.w, self.h, c)

    def confetti(self, n, colors, seed=10):
        r = random.Random(seed)
        for _ in range(n):
            x, y = r.uniform(0, self.w), r.uniform(0, self.h * 0.8)
            a = r.uniform(0, 3.14); l = r.uniform(2, 4)
            self.line([(x, y), (x + math.cos(a) * l, y + math.sin(a) * l)], r.choice(colors), 1.6)

    def rain(self, n, c, seed=11):
        r = random.Random(seed)
        for _ in range(n):
            x, y = r.uniform(0, self.w), r.uniform(0, self.h)
            self.line([(x, y), (x - 2, y + 7)], c, 0.9)

    def umbrella(self, x, y, s, c, handle="#3a3a44"):
        self.d.pieslice(self.P([(x - 34 * s, y - 26 * s), (x + 34 * s, y + 26 * s)]), 180, 360, fill=hexrgb(c))
        for k in range(4):
            cx = x - 25.5 * s + k * 17 * s
            self.ell(cx - 8.5 * s, y - 4 * s, cx + 8.5 * s, y + 4 * s, "#000000" if False else None)
        self.line([(x, y), (x, y + 34 * s), (x - 6 * s, y + 38 * s), (x - 9 * s, y + 34 * s)], handle, 2 * s)

    def mask(self, x, y, s, c, trim):
        pts = [(-26, -6), (-18, -12), (-6, -9), (0, -4), (6, -9), (18, -12), (26, -6), (22, 6), (10, 9), (0, 4), (-10, 9), (-22, 6)]
        self.poly([(x + a * s, y + b * s) for a, b in pts], c)
        self.ell(x - 17 * s, y - 6 * s, x - 6 * s, y + 3 * s, "#0c0612"); self.ell(x + 6 * s, y - 6 * s, x + 17 * s, y + 3 * s, "#0c0612")
        for k in range(5):
            self.ell(x + 18 * s + k * 3 * s, y - 32 * s + k * 4 * s, x + 26 * s + k * 3 * s, y - 14 * s + k * 4 * s, trim)

    def beads(self, y0, colors, sag=30, seed=12):
        r = random.Random(seed)
        for j, c in enumerate(colors):
            for i in range(0, self.w, 7):
                t = i / self.w
                y = y0 + j * 7 + sag * math.sin(t * math.pi * 2 + j) ** 2
                self.circ(i, y, 2.6, c)

    def menorah(self, x, base, s, c, flame="#ffcf4a"):
        self.rect(x - 22 * s, base - 4 * s, x + 22 * s, base, c)
        self.rect(x - 2 * s, base - 30 * s, x + 2 * s, base, c)
        for k in range(-4, 5):
            if k == 0:
                continue
            xx = x + k * 11 * s
            self.d.arc(self.P([(x - abs(k) * 11 * s, base - 30 * s - abs(k) * 11 * s), (x + abs(k) * 11 * s, base - 30 * s + abs(k) * 11 * s)]), 0, 180, fill=hexrgb(c), width=int(2.4 * s * K))
        for k in range(-4, 5):
            xx = x + k * 11 * s
            top = base - 30 * s - (8 * s if k == 0 else 0)
            self.rect(xx - 2.2 * s, top - 14 * s, xx + 2.2 * s, top, "#e8eefc")
            self.glow(xx, top - 18 * s, 7 * s, flame, 0.6)
            self.ell(xx - 2 * s, top - 22 * s, xx + 2 * s, top - 15 * s, flame)

    def dreidel(self, x, base, s, c):
        self.poly([(x - 10 * s, base - 26 * s), (x + 10 * s, base - 26 * s), (x + 10 * s, base - 10 * s), (x, base), (x - 10 * s, base - 10 * s)], c)
        self.rect(x - 2 * s, base - 33 * s, x + 2 * s, base - 26 * s, c)

    def mountains(self, base, c, peaks, snow=None):
        for px, ph, pw in peaks:
            self.poly([(px - pw, base), (px, base - ph), (px + pw, base)], c)
            if snow:
                self.poly([(px - pw * 0.25, base - ph * 0.75), (px, base - ph), (px + pw * 0.25, base - ph * 0.75), (px + pw * 0.08, base - ph * 0.7), (px - pw * 0.1, base - ph * 0.72)], snow)

    def branch(self, x0, y0, x1, y1, c, blossoms, seed=13):
        r = random.Random(seed)
        self.line([(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2 + 12), (x1, y1)], c, 5)
        for t in (0.3, 0.55, 0.8):
            bx, by = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + 10
            self.line([(bx, by), (bx + r.uniform(-30, 30), by + r.uniform(20, 45))], c, 2.5)
        for _ in range(40):
            t = r.uniform(0.05, 1.0)
            bx, by = x0 + (x1 - x0) * t + r.uniform(-25, 25), y0 + (y1 - y0) * t + r.uniform(0, 45)
            self.blossom(bx, by, r.uniform(3.5, 6), r.choice(blossoms))

    def blossom(self, x, y, r, c):
        for k in range(5):
            a = k * 2 * math.pi / 5 - math.pi / 2
            self.circ(x + math.cos(a) * r * 0.6, y + math.sin(a) * r * 0.6, r * 0.5, c)
        self.circ(x, y, r * 0.25, "#fff2a8")

    def petals(self, n, c, seed=14):
        r = random.Random(seed)
        for _ in range(n):
            x, y = r.uniform(0, self.w), r.uniform(0, self.h)
            self.ell(x - 2.4, y - 1.4, x + 2.4, y + 1.4, c)

    def fireflies(self, n, c, seed=15, ymin=0.3):
        r = random.Random(seed)
        for _ in range(n):
            x, y = r.uniform(0, self.w), r.uniform(self.h * ymin, self.h * 0.9)
            self.glow(x, y, r.uniform(5, 9), c, 0.7); self.circ(x, y, 1.3, lerp(c, "#ffffff", 0.6))

    def meteor(self, x, y, l, c):
        for i in range(12):
            t = i / 12
            self.line([(x - l * t, y - l * t * 0.45), (x - l * (t + 0.09), y - l * (t + 0.09) * 0.45)], lerp(c, "#000000", t), 2.2 * (1 - t) + 0.4)
        self.glow(x, y, 6, c, 0.7); self.circ(x, y, 1.8, "#ffffff")

    def barn(self, x, base, s, c, trim="#e9e2d0"):
        self.rect(x - 26 * s, base - 30 * s, x + 26 * s, base, c)
        self.poly([(x - 30 * s, base - 28 * s), (x - 18 * s, base - 46 * s), (x + 18 * s, base - 46 * s), (x + 30 * s, base - 28 * s)], lerp(c, "#000000", 0.25))
        self.rect(x - 9 * s, base - 20 * s, x + 9 * s, base, trim)
        self.line([(x - 9 * s, base - 20 * s), (x + 9 * s, base)], c, 1.4 * s); self.line([(x + 9 * s, base - 20 * s), (x - 9 * s, base)], c, 1.4 * s)

    def wheat(self, base, c, seed=16, n=60):
        r = random.Random(seed)
        for _ in range(n):
            x = r.uniform(0, self.w); h = r.uniform(18, 34)
            self.line([(x, base), (x + 2, base - h)], c, 1)
            for k in range(4):
                self.ell(x + 2 - 1.6, base - h + k * 3 - 2.2, x + 2 + 1.6, base - h + k * 3 + 2.2, c)

    def corn(self, x, base, s):
        self.ell(x - 6 * s, base - 30 * s, x + 6 * s, base, "#f2c230")
        for k in range(5):
            self.line([(x - 5 * s, base - 26 * s + k * 5 * s), (x + 5 * s, base - 26 * s + k * 5 * s)], "#c9961e", 0.8 * s)
        self.poly([(x, base), (x - 12 * s, base - 22 * s), (x - 3 * s, base - 6 * s)], "#c8b26a")
        self.poly([(x, base), (x + 12 * s, base - 22 * s), (x + 3 * s, base - 6 * s)], "#b89f55")

    def flag_stripes(self, y, h, seed=0):
        for i in range(7):
            self.rect(0, y + i * h * 2, self.w, y + i * h * 2 + h, "#a3132e")

    def done(self, w=None, h=None):
        out = self.im.resize((w or self.w, h or self.h), Image.LANCZOS)
        out.putalpha(255)
        return out


# ------------------------------------------------------------------ scenes
def scene(name):
    c = Canvas()
    if name == "Winter Frost":
        c.sky("#04101f", "#1b3a5c"); c.stars(60, 1, "#d8ecff"); c.moon(520, 70, 26, "#eaf6ff", bg="#071629")
        c.hills(250, "#9fc4e4", 14, 1); c.hills(275, "#dceeff", 10, 2)
        for x, h in ((70, 130), (130, 95), (560, 120), (610, 85)):
            c.pine(x, 285 if x < 300 else 280, h, "#143a3a", snow="#eaf6ff")
        c.snowman(330, 292, 1.35); c.snowfall(140, 3, "#ffffff")
    elif name == "New Year Midnight":
        c.sky("#05030f", "#1d1038"); c.stars(70, 2, "#fff3c4")
        c.firework(170, 90, 55, "#ffd54f", 1); c.firework(330, 60, 45, "#b388ff", 2); c.firework(480, 105, 60, "#ff6bd6", 3); c.firework(590, 55, 30, "#6fe3ff", 4)
        c.skyline(300, "#0c0818", 9, "#ffd27a", 50, 140); c.confetti(160, ["#ffd54f", "#b388ff", "#ff6bd6", "#6fe3ff", "#ffffff"], 5)
    elif name == "Valentine":
        c.sky("#1a0410", "#4a0d2a")
        import random as _r; r = _r.Random(3)
        for _ in range(28):
            c.heart(r.uniform(0, 640), r.uniform(0, 340), r.uniform(0.6, 1.6), r.choice(["#ff4f7b", "#ff9ecb", "#c2185b", "#ff6f91"]))
        c.glow(320, 170, 120, "#ff4f7b", 0.35); c.heart(320, 165, 7.5, "#ff3366"); c.heart(320, 163, 5.5, "#ff5c85")
        c.line([(180, 240), (460, 120)], "#ffd6e5", 2.4); c.poly([(460, 120), (446, 121), (452, 132)], "#ffd6e5")
        c.poly([(180, 240), (168, 238), (174, 250), (186, 250)], "#ff9ecb")
    elif name == "Mardi Gras":
        c.sky("#100520", "#2a0f40"); c.confetti(200, ["#b04fff", "#ffd400", "#25c46b"], 6)
        c.beads(20, ["#b04fff", "#ffd400", "#25c46b"], 40, 1)
        c.mask(320, 190, 4.2, "#b04fff", "#ffd400"); c.star(130, 250, 22, "#ffd400"); c.star(520, 240, 26, "#25c46b"); c.star(450, 300, 12, "#ffd400")
    elif name == "Shamrock":
        c.sky("#04140a", "#0f3a22"); c.rainbow(250, 260, 150, 9); c.hills(230, "#1d7a3a", 16, 3); c.hills(262, "#2aa14d", 10, 4)
        c.pot_of_gold(400, 270, 2.0)
        import random as _r; r = _r.Random(4)
        for _ in range(24):
            c.shamrock(r.uniform(10, 630), r.uniform(270, 335), r.uniform(0.8, 1.5), r.choice(["#2ee66b", "#22c45a", "#7dff9a"]))
        c.shamrock(110, 120, 4, "#2ee66b"); c.shamrock(560, 140, 3, "#22c45a")
    elif name == "Spring Rain":
        c.sky("#06121c", "#16323f"); c.clouds([(140, 50, 1.6), (330, 35, 2.0), (520, 55, 1.5)], "#2b4556"); c.rain(220, "#6fd3ff", 2)
        c.ground(285, "#173a2a"); c.grass(287, "#2f7a45", 3, 12)
        c.umbrella(320, 175, 1.6, "#ffcf3f")
        for x, col in ((120, "#ff6f91"), (160, "#ffcf3f"), (480, "#b388ff"), (520, "#ff6f91"), (560, "#ffcf3f")):
            c.tulip(x, 300, 32, col)
        c.ell(250, 300, 400, 312, "#2a5a6a")
    elif name == "Easter Pastel":
        c.sky("#140f24", "#2c2448"); c.sun(520, 70, 24, "#ffe9a8")
        c.hills(250, "#4f8a4a", 12, 5); c.ground(275, "#5aa152"); c.grass(275, "#79c26a", 5, 14)
        c.bunny(200, 285, 2.2, "#e9e2f5")
        for x, cl, st in ((300, "#ffb3d9", "#c9a7ff"), (350, "#a8e6ff", "#ffcf3f"), (400, "#c9a7ff", "#9dffb0"), (450, "#fff2a8", "#ff9ecb"), (500, "#9dffb0", "#a8e6ff")):
            c.egg(x, 300, 1.4, cl, st, "#ffffff")
        c.butterfly(100, 120, 2.0, "#ffb3d9", "#c9a7ff"); c.butterfly(420, 150, 1.6, "#a8e6ff", "#fff2a8")
    elif name == "Cherry Blossom":
        c.sky("#140a18", "#3a1c34"); c.moon(470, 110, 46, "#ffe3ec", glow=True)
        c.mountains(300, "#24142a", [(470, 150, 150), (300, 90, 120)], snow="#f6e9f2")
        c.ground(300, "#1a0e1e"); c.branch(-10, 20, 420, 60, "#3a2020", ["#ff9ecb", "#ffc2dc", "#ffe3f1"], 3)
        c.petals(80, "#ffc2dc", 2)
    elif name == "May Garden":
        c.sky("#0b1a10", "#1f3a1c"); c.sun(540, 60, 26, "#ffe066")
        c.ground(250, "#2f6a2a"); c.grass(250, "#4f9a3f", 7, 14)
        import random as _r; r = _r.Random(6)
        for _ in range(26):
            x = r.uniform(10, 630)
            if r.random() < 0.5:
                c.tulip(x, r.uniform(290, 335), r.uniform(25, 40), r.choice(["#ff6f91", "#ffcf3f", "#b388ff", "#ff8a3d"]))
            else:
                c.daisy(x, r.uniform(260, 330), r.uniform(5, 8))
        c.butterfly(180, 140, 2.2, "#ffcf3f", "#ff8a3d"); c.butterfly(400, 110, 1.8, "#8bea4f", "#6fd3ff"); c.butterfly(300, 190, 1.4, "#ff6f91", "#ffcf3f")
    elif name == "Spring Twilight":
        c.sky("#0b0d2a", "#5a2a5a"); c.stars(50, 7, "#e3e8ff"); c.moon(500, 80, 22, "#fff4e0", crescent=True, bg="#14143a")
        c.hills(260, "#1a1630", 14, 6)
        c.round_tree(150, 285, 130, "#1a1020", ["#ff9ecb", "#ffb8d6", "#e57ab0"], 3); c.round_tree(260, 280, 90, "#1a1020", ["#ff9ecb", "#ffb8d6"], 4)
        c.birds([(380, 120, 1.6), (410, 105, 1.2), (440, 130, 1.4)], "#c8c4ff"); c.petals(40, "#ffb8d6", 8)
    elif name == "Summer Solstice":
        c.sky("#2a1200", "#5a2a05"); c.sun(320, 120, 60, "#ffc400", "#ffd86a")
        c.hills(250, "#5a4a10", 12, 7); c.ground(270, "#6a5a14")
        for x in range(40, 640, 70):
            c.sunflower(x, 335, 60 + (x * 7) % 30)
    elif name == "Lightning Bug":
        c.sky("#050d14", "#10251a"); c.stars(40, 8, "#d4ffd0", 0.4); c.moon(110, 60, 18, "#f2ffd8", crescent=True, bg="#081316")
        c.hills(230, "#0e2414", 12, 8); c.ground(260, "#0c1e10")
        c.round_tree(530, 260, 150, "#0a140c", ["#0f2a14", "#133318"], 5); c.grass(262, "#1a3f1f", 9, 24)
        c.fireflies(55, "#d4ff3a", 3)
        c.rect(290, 240, 340, 300, "#1e3540"); c.rect(292, 232, 338, 240, "#4a5a66"); c.fireflies(6, "#d4ff3a", 9)
    elif name == "Independence Day":
        c.sky("#04081a", "#0f1d4a"); c.stars(40, 9)
        c.firework(150, 100, 60, "#ff3355", 1); c.firework(320, 70, 55, "#ffffff", 2); c.firework(490, 110, 65, "#3d7bff", 3); c.firework(600, 60, 30, "#ff3355", 4)
        c.skyline(310, "#070a18", 3, "#ffd27a", 30, 90)
        for i in range(5):
            c.star(60 + i * 130, 320, 6, "#ffffff")
    elif name == "Tropical":
        c.sky("#03201f", "#0a5a5a"); c.sun(470, 120, 40, "#ffcf6a")
        c.waves(240, ["#0d6f78", "#0b5f68", "#094e56"], 3, 2)
        c.ell(80, 250, 330, 300, "#e8c98a"); c.palm(150, 270, 170, "#06201c", 0.3); c.palm(230, 272, 130, "#06201c", -0.35)
        c.birds([(400, 70, 1.4), (430, 90, 1.0)], "#e3fff8")
    elif name == "Beach Sunset":
        c.sky("#2a0a2a", "#ff7a3d"); c.sun(320, 225, 55, "#ffd36a")
        c.waves(230, ["#3a1240", "#2c0e33", "#200a26"], 2.5, 5)
        c.palm(80, 340, 220, "#14050f", 0.3); c.palm(590, 340, 180, "#14050f", -0.3)
        c.birds([(200, 90, 1.8), (240, 70, 1.4), (420, 100, 1.6)], "#1a0814")
    elif name == "Perseid Night":
        c.sky("#02030c", "#121a3a"); c.stars(220, 10, "#e3e8ff", 0.85)
        for x, y, l in ((200, 80, 120), (430, 60, 90), (560, 140, 140), (330, 150, 70), (120, 170, 60)):
            c.meteor(x, y, l, "#c8d6ff")
        c.mountains(330, "#070a18", [(120, 110, 140), (330, 70, 120), (520, 130, 150)])
        c.poly([(300, 330), (330, 290), (360, 330)], "#ffcf6a"); c.glow(330, 320, 30, "#ffcf6a", 0.3)
    elif name == "Harvest Moon":
        c.sky("#0e0904", "#2c1a08"); c.moon(400, 120, 70, "#ffb347")
        c.ground(270, "#3a2a10"); c.wheat(330, "#d9a83a", 2, 90); c.barn(150, 290, 2.0, "#7a2318")
        c.birds([(300, 80, 1.4), (330, 95, 1.1)], "#1a0f05")
    elif name == "Early Autumn":
        c.sky("#0b1410", "#2a2a14"); c.sun(560, 70, 22, "#ffd08a")
        c.ground(270, "#2a2410"); c.grass(272, "#4a4a1a", 10, 10)
        for x, h, cols in ((100, 190, ["#4f8a2a", "#e0a030", "#7a9a2a"]), (280, 150, ["#e0a030", "#c0582b", "#d9b23a"]), (460, 200, ["#5a8a2a", "#e0a030", "#c0582b"]), (600, 140, ["#d9b23a", "#e0a030"])):
            c.round_tree(x, 285, h, "#2a1a0c", cols, int(x))
        c.leaves_fall(40, ["#e0a030", "#c0582b", "#d9b23a"], 3)
    elif name == "Halloween":
        c.sky("#0a0410", "#2a0f30"); c.moon(470, 100, 55, "#ffe9a8")
        c.house(470, 280, 1.4, "#0c060e", "#ffb000"); c.bare_tree(110, 300, 240, "#0c060e", 5)
        c.ground(285, "#0c060e")
        for x, s in ((230, 1.8), (300, 1.3), (360, 2.2)):
            c.pumpkin(x, 312, s, "#ff7a00", True)
        for x, y, s in ((300, 70, 2.0), (360, 50, 1.4), (560, 40, 1.6), (230, 120, 1.2)):
            c.bat(x, y, s, "#000000")
    elif name == "Haunted Night":
        c.sky("#030a05", "#14082a"); c.moon(130, 80, 40, "#d6ffc0")
        c.bare_tree(560, 300, 230, "#05030a", 6); c.ground(280, "#07040c")
        for x, s in ((150, 1.6), (240, 1.3), (330, 1.8), (420, 1.2)):
            c.tombstone(x, 290, s, "#3a3a4a")
        c.ghost(270, 170, 2.6, "#e9fff0"); c.ghost(430, 130, 1.6, "#e9fff0")
        for x, y, s in ((380, 60, 1.6), (440, 80, 1.2), (500, 50, 1.4)):
            c.bat(x, y, s, "#9b30ff")
        c.fireflies(18, "#7dff3a", 4, 0.6)
    elif name == "Autumn Leaves":
        c.sky("#1a0804", "#4a1c08")
        for x, h, cols in ((70, 210, ["#ff5a2b", "#ffb000", "#c0331a"]), (220, 170, ["#ffb000", "#ff7a1a", "#e0a030"]), (380, 230, ["#c0331a", "#ff5a2b", "#ff7a1a"]), (550, 190, ["#ffb000", "#ff5a2b", "#e07b24"])):
            c.round_tree(x, 300, h, "#2a1208", cols, int(x) + 1)
        c.ground(295, "#3a1a0a")
        import random as _r; r = _r.Random(9)
        for _ in range(60):
            x = r.uniform(0, 640); c.ell(x - 8, 292 + r.uniform(0, 20), x + 8, 300 + r.uniform(0, 30), r.choice(["#ff5a2b", "#ffb000", "#c0331a", "#e07b24"]))
        c.leaves_fall(70, ["#ff5a2b", "#ffb000", "#c0331a", "#e07b24"], 6)
    elif name == "Thanksgiving":
        c.sky("#120a04", "#3a2208"); c.sun(520, 90, 30, "#ffd27a")
        c.round_tree(90, 280, 180, "#2a1208", ["#d9822b", "#b5442a", "#f2b632"], 7); c.round_tree(580, 270, 150, "#2a1208", ["#e0a030", "#c0582b"], 8)
        c.ground(268, "#4a3010"); c.wheat(300, "#d9b25a", 4, 40)
        c.turkey(320, 300, 2.6)
        c.pumpkin(190, 318, 1.6, "#e07b24"); c.pumpkin(450, 318, 1.3, "#f2a030"); c.corn(500, 320, 1.4); c.corn(520, 322, 1.2)
        c.leaves_fall(25, ["#d9822b", "#b5442a", "#f2b632"], 10)
    elif name == "Christmas":
        c.sky("#030a18", "#13284a"); c.stars(80, 11, "#e8f0ff", 0.55); c.moon(460, 80, 40, "#fff7e0", bg="#071430")
        for i, x in enumerate((300, 360, 420)):
            c.reindeer(x, 95 - i * 8, 2.0, "#0a0f1e")
        c.sleigh(225, 112, 2.1, "#0a0f1e", "#a01226")
        c.line([(262, 100), (290, 92)], "#0a0f1e", 1.0)
        c.glow(442, 66, 6, "#ff2a2a", 0.9); c.circ(442, 66, 2.2, "#ff3b3b")
        c.hills(255, "#cfe2f2", 12, 11); c.hills(285, "#eef6ff", 8, 12)
        lights = ["#ff3344", "#ffd54f", "#2ee66b", "#4fb4ff"]
        for x, h, st in ((90, 150, True), (170, 100, False), (540, 140, True), (610, 90, False)):
            c.pine(x, 290, h, "#0f4a2a", snow="#eef6ff", lights=lights, star="#ffd54f" if st else None, seed=x)
        c.house(330, 292, 0.9, "#3a1a14", "#ffcf6a"); c.snowfall(120, 13)
    elif name == "Hanukkah":
        c.sky("#030820", "#10245a"); c.stars(70, 12, "#dfe8ff", 0.6); c.snowfall(60, 7, "#dfe8ff")
        c.star(110, 90, 30, "#4f8bff", 6, 0.58, -90); c.star(110, 90, 22, "#030820", 6, 0.58, -90)
        c.ground(270, "#0a1438")
        c.menorah(320, 262, 2.6, "#d9c27a")
        c.dreidel(500, 300, 1.6, "#4f8bff"); c.dreidel(545, 302, 1.2, "#dfe8ff")
        for x in (440, 470, 590):
            c.circ(x, 296, 6, "#d9c27a"); c.circ(x, 296, 4, "#b99f50")
    else:
        raise ValueError(name)
    c.vignette("#000000", 0.55)
    return c.done()


if __name__ == "__main__":
    import sys
    from seasonal import SEASONAL_SPEC
    names = [s[0] for s in SEASONAL_SPEC]
    tw, th = 320, 170
    sheet = Image.new("RGB", (4 * tw, 6 * th))
    for i, n in enumerate(names):
        sheet.paste(scene(n).convert("RGB").resize((tw, th), Image.LANCZOS), ((i % 4) * tw, (i // 4) * th))
    sheet.save(sys.argv[1])
