"""Seasonal and holiday skins: two per month, in calendar order.

Each one is a normal palette plus an `emblem`: the picture drawn inside the
ring in the middle of the video area while nothing is playing.
"""
import math
from PIL import ImageDraw

# name, accent, accent 2, emblem, glow
SEASONAL_SPEC = [
    ("Winter Frost",      "#bfe9ff", "#7fb8ff", "snowflake", False),   # Jan
    ("New Year Midnight", "#ffd54f", "#b388ff", "burst",     True),
    ("Valentine",         "#ff4f7b", "#ff9ecb", "heart",     True),    # Feb
    ("Mardi Gras",        "#b04fff", "#ffd400", "star",      True),
    ("Shamrock",          "#22e06b", "#ffd54f", "shamrock",  True),    # Mar
    ("Spring Rain",       "#6fd3ff", "#9dffb0", "raindrop",  False),
    ("Easter Pastel",     "#c9a7ff", "#ffb3d9", "egg",       False),   # Apr
    ("Cherry Blossom",    "#ff9ecb", "#ffe3f1", "blossom",   False),
    ("May Garden",        "#8bea4f", "#ffe066", "flower",    True),    # May
    ("Spring Twilight",   "#7a8cff", "#ff9ecb", "moon",      False),
    ("Summer Solstice",   "#ffc400", "#ff7a00", "sun",       True),    # Jun
    ("Lightning Bug",     "#d4ff3a", "#4fc3ff", "firefly",   True),
    ("Independence Day",  "#ff3355", "#3d7bff", "burst",     True),    # Jul
    ("Tropical",          "#00e5c7", "#ff7a6b", "wave",      True),
    ("Beach Sunset",      "#ff8a3d", "#ff4fb8", "sunset",    True),    # Aug
    ("Perseid Night",     "#9fb4ff", "#e3d1ff", "star",      False),
    ("Harvest Moon",      "#ffb347", "#ffe08a", "moon",      True),    # Sep
    ("Early Autumn",      "#e0a030", "#c0582b", "leaf",      False),
    ("Halloween",         "#ff7a00", "#9b30ff", "pumpkin",   True),    # Oct
    ("Haunted Night",     "#7dff3a", "#9b30ff", "bat",       True),
    ("Autumn Leaves",     "#ff5a2b", "#ffb000", "leaf",      True),    # Nov
    ("Thanksgiving",      "#d9822b", "#ffd27a", "acorn",     False),
    ("Christmas",         "#ff3344", "#2ee66b", "tree",      True),    # Dec
    ("Hanukkah",          "#4f8bff", "#dfe8ff", "hexagram",  True),
]


def draw_emblem(d, name, cx, cy, r, fill=255):
    """Draws a filled emblem of radius r centred on (cx, cy) on ImageDraw d."""
    P = lambda pts: [(cx + x * r, cy + y * r) for x, y in pts]
    if name == "snowflake":
        w = max(2, int(r * 0.13))
        for k in range(6):
            a = math.radians(k * 60 - 90); ca, sa = math.cos(a), math.sin(a)
            d.line([(cx, cy), (cx + ca * r, cy + sa * r)], fill=fill, width=w)
            for t in (0.5, 0.75):
                bx, by = cx + ca * r * t, cy + sa * r * t
                for s in (-1, 1):
                    b = a + s * math.radians(45)
                    d.line([(bx, by), (bx + math.cos(b) * r * 0.28, by + math.sin(b) * r * 0.28)], fill=fill, width=w)
    elif name == "burst":
        pts = []
        for k in range(24):
            a = math.radians(k * 15 - 90); rr = 1.0 if k % 2 == 0 else 0.42
            pts.append((math.cos(a) * rr, math.sin(a) * rr))
        d.polygon(P(pts), fill=fill)
    elif name in ("star", "hexagram"):
        if name == "star":
            pts = [(math.cos(math.radians(k * 36 - 90)) * (1 if k % 2 == 0 else 0.42),
                    math.sin(math.radians(k * 36 - 90)) * (1 if k % 2 == 0 else 0.42)) for k in range(10)]
            d.polygon(P(pts), fill=fill)
        else:
            for off in (-90, 90):
                d.polygon(P([(math.cos(math.radians(off + k * 120)), math.sin(math.radians(off + k * 120))) for k in range(3)]), outline=fill, width=max(2, int(r * 0.13)))
    elif name == "heart":
        d.ellipse(P([(-0.95, -0.75), (0.05, 0.25)]), fill=fill)
        d.ellipse(P([(-0.05, -0.75), (0.95, 0.25)]), fill=fill)
        d.polygon(P([(-0.92, -0.12), (0.92, -0.12), (0, 0.95)]), fill=fill)
    elif name == "shamrock":
        for ox, oy in ((0, -0.48), (-0.46, 0.0), (0.46, 0.0)):
            d.ellipse(P([(ox - 0.42, oy - 0.42), (ox + 0.42, oy + 0.42)]), fill=fill)
        d.line(P([(0, 0.1), (0.25, 1.0)]), fill=fill, width=max(2, int(r * 0.14)))
    elif name == "raindrop":
        d.ellipse(P([(-0.6, -0.1), (0.6, 1.0)]), fill=fill)
        d.polygon(P([(0, -1.0), (-0.56, 0.3), (0.56, 0.3)]), fill=fill)
    elif name == "egg":
        d.ellipse(P([(-0.68, -0.95), (0.68, 0.95)]), fill=fill)
    elif name in ("blossom", "flower"):
        n = 5 if name == "blossom" else 8
        pr = 0.4 if name == "blossom" else 0.3
        for k in range(n):
            a = math.radians(k * 360 / n - 90)
            ox, oy = math.cos(a) * 0.55, math.sin(a) * 0.55
            d.ellipse(P([(ox - pr, oy - pr), (ox + pr, oy + pr)]), fill=fill)
        d.ellipse(P([(-0.3, -0.3), (0.3, 0.3)]), fill=0)
        d.ellipse(P([(-0.2, -0.2), (0.2, 0.2)]), fill=fill)
    elif name == "moon":
        d.ellipse(P([(-0.9, -0.9), (0.9, 0.9)]), fill=fill)
        d.ellipse(P([(-0.45, -1.05), (1.15, 0.55)]), fill=0)
    elif name == "sun":
        d.ellipse(P([(-0.5, -0.5), (0.5, 0.5)]), fill=fill)
        for k in range(12):
            a = math.radians(k * 30)
            d.line([(cx + math.cos(a) * r * 0.66, cy + math.sin(a) * r * 0.66), (cx + math.cos(a) * r, cy + math.sin(a) * r)], fill=fill, width=max(2, int(r * 0.12)))
    elif name == "firefly":
        d.ellipse(P([(-0.35, -0.2), (0.35, 0.9)]), fill=fill)
        d.ellipse(P([(-0.25, -0.55), (0.25, -0.1)]), fill=fill)
        d.ellipse(P([(-1.0, -0.6), (-0.15, 0.2)]), outline=fill, width=max(2, int(r * 0.08)))
        d.ellipse(P([(0.15, -0.6), (1.0, 0.2)]), outline=fill, width=max(2, int(r * 0.08)))
    elif name in ("wave", "sunset"):
        if name == "sunset":
            d.pieslice(P([(-0.75, -0.65), (0.75, 0.85)]), 180, 360, fill=fill)
            d.rectangle(P([(-1, 0.1), (1, 0.12)]), fill=fill)
        w = max(2, int(r * 0.12))
        for row, y0 in enumerate((0.35, 0.65) if name == "sunset" else (-0.35, 0.05, 0.45)):
            pts = [(cx + (x / 20.0 * 2 - 1) * r * 0.95, cy + (y0 + 0.12 * math.sin(x / 20.0 * 2 * math.pi * 1.5)) * r) for x in range(21)]
            d.line(pts, fill=fill, width=w, joint="curve")
    elif name == "leaf":
        d.polygon(P([(0, -1.0), (0.25, -0.45), (0.85, -0.6), (0.6, -0.1), (0.95, 0.15), (0.35, 0.3),
                     (0.45, 0.65), (0.05, 0.5), (0, 1.0), (-0.05, 0.5), (-0.45, 0.65), (-0.35, 0.3),
                     (-0.95, 0.15), (-0.6, -0.1), (-0.85, -0.6), (-0.25, -0.45)]), fill=fill)
    elif name == "pumpkin":
        for ox in (-0.42, 0, 0.42):
            d.ellipse(P([(ox - 0.5, -0.55), (ox + 0.5, 0.8)]), fill=fill)
        d.rectangle(P([(-0.08, -0.85), (0.1, -0.5)]), fill=fill)
        d.polygon(P([(-0.45, -0.05), (-0.2, -0.05), (-0.32, -0.3)]), fill=0)
        d.polygon(P([(0.2, -0.05), (0.45, -0.05), (0.32, -0.3)]), fill=0)
        d.polygon(P([(-0.45, 0.25), (0.45, 0.25), (0.3, 0.45), (0.15, 0.35), (0, 0.48), (-0.15, 0.35), (-0.3, 0.45)]), fill=0)
    elif name == "bat":
        d.polygon(P([(0, -0.25), (0.15, -0.45), (0.2, -0.2), (0.5, -0.4), (1.0, -0.35), (0.85, 0.0),
                     (0.6, -0.05), (0.5, 0.2), (0.3, 0.05), (0.12, 0.35), (0, 0.2), (-0.12, 0.35),
                     (-0.3, 0.05), (-0.5, 0.2), (-0.6, -0.05), (-0.85, 0.0), (-1.0, -0.35), (-0.5, -0.4),
                     (-0.2, -0.2), (-0.15, -0.45)]), fill=fill)
    elif name == "acorn":
        d.ellipse(P([(-0.55, -0.35), (0.55, 0.95)]), fill=fill)
        d.chord(P([(-0.75, -0.75), (0.75, 0.25)]), 180, 360, fill=fill)
        d.rectangle(P([(-0.75, -0.27), (0.75, -0.18)]), fill=0)
        d.rectangle(P([(-0.06, -0.95), (0.06, -0.72)]), fill=fill)
    elif name == "tree":
        d.polygon(P([(0, -1.0), (0.45, -0.35), (0.25, -0.35), (0.7, 0.25), (0.45, 0.25), (0.9, 0.75),
                     (-0.9, 0.75), (-0.45, 0.25), (-0.7, 0.25), (-0.25, -0.35), (-0.45, -0.35)]), fill=fill)
        d.rectangle(P([(-0.15, 0.75), (0.15, 1.0)]), fill=fill)
    else:
        raise ValueError(name)
