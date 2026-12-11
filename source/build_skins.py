"""Builds the dark VLC skins (VLC 3 Skins2 .vlt files).

Every skin shares one layout that stays close to VLC's normal window:
title bar with the VLC menu, video in the main window, seek bar with
times, the usual control row, volume on the right, and a playlist window.
Only the palette and a few style switches change between skins.

    python build_skins.py            build all skins into the parent folder
    python build_skins.py "Neon Violet"   build just one
"""
import io, os, sys, shutil, tarfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
VLC_FONTS = r"C:\Program Files\VideoLAN\VLC\skins\fonts"
S = 4  # supersampling factor for drawing

# ---------------------------------------------------------------- palettes
# bg0 = video area, bg1/bg2 = panel gradient (top/bottom), line = borders,
# fg = icons/text, dim = secondary text, acc/acc2 = accent gradient.
SKINS = [
    dict(name="Neon Violet",  bg0="#07060c", bg1="#16121f", bg2="#0e0b15", line="#2a2340", fg="#d8d2ea", dim="#8a82a3", acc="#a970ff", acc2="#3dd6ff", glow=True),
    dict(name="Cyan Pulse",   bg0="#020608", bg1="#0b171c", bg2="#061014", line="#143039", fg="#cfeef4", dim="#6f9aa3", acc="#00e5ff", acc2="#00a2ff", glow=True),
    dict(name="Synthwave",    bg0="#09050f", bg1="#1d1033", bg2="#140b24", line="#3a1f66", fg="#f0dcff", dim="#9a7fc0", acc="#ff4fd8", acc2="#2bf0ff", glow=True),
    dict(name="Midnight",     bg0="#0a090e", bg1="#1b1922", bg2="#14121a", line="#2d2a38", fg="#e6e6ec", dim="#8a8a99", acc="#8fd3ff", acc2="#a970ff", glow=False),
    dict(name="Amethyst",     bg0="#0b0810", bg1="#20182a", bg2="#17111f", line="#3a2d4f", fg="#eadff2", dim="#9a88ad", acc="#ce93d8", acc2="#9b6bff", glow=False),
    dict(name="Deep Sea",     bg0="#02090d", bg1="#081c27", bg2="#04121a", line="#123848", fg="#d3f2ee", dim="#6d9c9a", acc="#64ffda", acc2="#00b3ff", glow=True),
    dict(name="Royal",        bg0="#05060f", bg1="#121632", bg2="#0b0e24", line="#272e66", fg="#dfe3ff", dim="#8890c4", acc="#8c9eff", acc2="#c55cff", glow=False),
    dict(name="Aurora",       bg0="#030a09", bg1="#0d1d1c", bg2="#081413", line="#1c3a37", fg="#e2f5f2", dim="#8fb5b5", acc="#2ee6a6", acc2="#c55cff", glow=True),
    dict(name="Neon Synth",   bg0="#06030a", bg1="#170b22", bg2="#0e0716", line="#3a1550", fg="#ffe3fa", dim="#b07aa8", acc="#ff2bd6", acc2="#2bf0ff", glow=True),
    dict(name="Vaporwave",    bg0="#07050f", bg1="#1a1430", bg2="#120d22", line="#342a5c", fg="#f3e6ff", dim="#a294c4", acc="#ff4fb8", acc2="#22d3ee", glow=True),
    dict(name="Pure Black",   bg0="#000000", bg1="#0c0c0e", bg2="#050506", line="#1f1f24", fg="#e4e4ea", dim="#7a7a85", acc="#8fd3ff", acc2="#8fd3ff", glow=False),
    dict(name="Matrix",       bg0="#000000", bg1="#04100a", bg2="#020703", line="#0e4a20", fg="#a9f5b9", dim="#55c46f", acc="#00ff41", acc2="#7dff3a", glow=True),
    dict(name="Neon Lime",    bg0="#050601", bg1="#12170a", bg2="#0a0d03", line="#2a3414", fg="#eef7d8", dim="#9aa77a", acc="#c6ff00", acc2="#2bf0ff", glow=True),
    dict(name="Toxic",        bg0="#030805", bg1="#0d1c11", bg2="#07120a", line="#1d4027", fg="#e3f7e6", dim="#7fa889", acc="#b388ff", acc2="#7dff3a", glow=True),
    dict(name="Ultraviolet",  bg0="#06030d", bg1="#140a26", bg2="#0c0618", line="#2e1857", fg="#ece0ff", dim="#9a85c7", acc="#7a3cff", acc2="#ff3cf0", glow=True),
    dict(name="Cyberpunk",    bg0="#030308", bg1="#10101a", bg2="#08080f", line="#262636", fg="#f4f4f8", dim="#8d8da3", acc="#fcee0a", acc2="#00f0ff", glow=True),
    dict(name="Graphite",     bg0="#080808", bg1="#181818", bg2="#101010", line="#2c2c2c", fg="#e6e6e6", dim="#8c8c8c", acc="#ffffff", acc2="#9a9a9a", glow=False),
    dict(name="Crimson",      bg0="#080305", bg1="#1c0b11", bg2="#12060a", line="#451927", fg="#ffe3e8", dim="#b07f8a", acc="#ff5370", acc2="#ff9d3a", glow=True),
    dict(name="Arctic",       bg0="#060c12", bg1="#12202e", bg2="#0b1620", line="#263d52", fg="#e3f1ff", dim="#8aa3bb", acc="#a5d8ff", acc2="#5ef2c2", glow=False),
    dict(name="Night Drive",  bg0="#06040b", bg1="#1a0f1f", bg2="#100915", line="#3d1f3a", fg="#ffe9e0", dim="#b8899a", acc="#ff6b3d", acc2="#ff2bd6", glow=True),
]


def tinted(name, acc, acc2, glow=True, sat=0.35):
    """A dark palette tinted towards the accent's hue."""
    import colorsys
    h = colorsys.rgb_to_hls(*[int(acc[i:i + 2], 16) / 255 for i in (1, 3, 5)])[0]
    c = lambda l, s: "#%02x%02x%02x" % tuple(round(v * 255) for v in colorsys.hls_to_rgb(h, l, s))
    return dict(name=name, bg0=c(0.025, sat), bg1=c(0.10, sat * 0.85), bg2=c(0.065, sat * 0.85), line=c(0.20, sat),
                fg=c(0.90, 0.45), dim=c(0.60, 0.18), acc=acc, acc2=acc2, glow=glow)


SKINS += [
    tinted("Ember",          "#ff7961", "#ffb74d"),
    tinted("Sunset",         "#ffb74d", "#ff4fd8"),
    tinted("Gold",           "#ffd54f", "#ffb000", glow=False),
    tinted("Amber Terminal", "#ffb000", "#ffd54f", sat=0.6),
    tinted("Copper",         "#e8a27a", "#ff7961", glow=False, sat=0.25),
    tinted("Rose",           "#f8a5c2", "#ce93d8", glow=False),
    tinted("Bubblegum",      "#ff8ad8", "#8fd3ff"),
    tinted("Hot Magenta",    "#ff00aa", "#ff6bd6"),
    tinted("Plasma",         "#e040fb", "#00e5ff"),
    tinted("Orchid",         "#da70d6", "#a970ff", glow=False),
    tinted("Lavender Haze",  "#b9a7ff", "#f0c6ff", glow=False),
    tinted("Indigo",         "#5c6bff", "#a970ff"),
    tinted("Electric Blue",  "#2979ff", "#00e5ff"),
    tinted("Cobalt",         "#3d8bff", "#8c9eff", glow=False),
    tinted("Azure",          "#4fc3ff", "#a5d8ff"),
    tinted("Ice",            "#d6f2ff", "#8fd3ff", glow=False, sat=0.3),
    tinted("Turquoise",      "#1de9b6", "#00b3ff"),
    tinted("Teal Noir",      "#26c6da", "#64ffda", glow=False),
    tinted("Lagoon",         "#00bfa5", "#c6ff00"),
    tinted("Emerald",        "#00e676", "#64ffda"),
    tinted("Mint",           "#98ffcc", "#a5d8ff", glow=False),
    tinted("Acid",           "#b6ff00", "#ff2bd6"),
    tinted("Radioactive",    "#76ff03", "#fcee0a"),
    tinted("Tangerine",      "#ff9100", "#ff2bd6"),
    tinted("Lava",           "#ff3d00", "#ffb000"),
    tinted("Blood Moon",     "#d50032", "#7a3cff"),
    tinted("Cherry Neon",    "#ff1744", "#ff4fd8"),
    tinted("Pink Lemonade",  "#ff80ab", "#fcee0a"),
    tinted("Deep Purple",    "#9c27ff", "#3dd6ff"),
    tinted("Steel",          "#b0bec5", "#eceff1", glow=False, sat=0.12),
]

def seasonal():
    """Seasonal skins in calendar order, numbered S01, S02, ..."""
    from seasonal import SEASONAL_SPEC
    out = []
    for n, (name, acc, acc2, emblem, glow) in enumerate(SEASONAL_SPEC, 1):
        p = tinted(name, acc, acc2, glow=glow); p["emblem"] = emblem
        p["num"] = "S%02d" % n; p["file"] = "S%02d %s" % (n, name)
        p["month"] = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[(n - 1) // 2]
        out.append(p)
    return out


COLS = 5   # cheat sheet columns

MENU = [                                   # only actions VLC 3's skin engine supports
    ("Open Media...", "dialogs.file()"),
    ("-", ""),
    ("Change Skin...", "dialogs.changeSkin()"),
    ("Preferences...", "dialogs.prefs()"),
    ("Playlist", "plwin.show()"),
    ("-", ""),
    ("Play", "vlc.play()"),
    ("Pause", "vlc.pause()"),
    ("Stop", "vlc.stop()"),
    ("Previous", "playlist.previous()"),
    ("Next", "playlist.next()"),
    ("Fullscreen", "vlc.fullscreen()"),
    ("-", ""),
    ("Full VLC Menu (Help, Audio, Video...)", "dialogs.popup()"),
    ("Quit", "vlc.quit()"),
]


def ordered():
    """Skins in cheat-sheet reading order, numbered.

    Colour runs red -> orange -> yellow -> green -> cyan -> blue -> violet -> pink
    along the grid's top-left to bottom-right diagonals, so similar colours sit
    on the same bottom-left to top-right diagonal. The light neutrals start at
    the top left and Pure Black ends at the bottom right.
    """
    import colorsys
    def key(p):
        r, g, b = [int(p["acc"][i:i + 2], 16) / 255 for i in (1, 3, 5)]
        h, l, sat = colorsys.rgb_to_hls(r, g, b)
        if p["name"] == "Pure Black":
            return (2, 0, 0)
        if sat < 0.25:                       # neutrals first, lightest first
            return (0, -l, 0)
        return (1, round(((h * 360 + 20) % 360) / 6), -l)   # hue (from red), lighter first on ties
    seq = sorted(SKINS, key=key)
    rows = -(-len(seq) // COLS)
    cells = sorted(((r, c) for r in range(rows) for c in range(COLS)), key=lambda rc: (rc[0] + rc[1], rc[0]))[:len(seq)]
    grid = {cell: p for cell, p in zip(cells, seq)}
    out = []
    for n, cell in enumerate(sorted(grid), 1):
        p = dict(grid[cell]); p["num"] = n; p["file"] = "%02d %s" % (n, p["name"]); out.append(p)
    return out


EDGE = 5                                    # width of the grab-to-resize edges
W, H, TB, CP = 720, 460, 30, 78           # main window size, title bar, control panel
SW = W - 140                                # seek bar width
FW = 700; FSW = FW - 140                    # fullscreen controller width, its seek width
VW = 88                                     # volume bar width
NF = 100                                    # frames in the fill strips
PW, PH = 440, 420                           # playlist window


def rgb(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def mix(c1, c2, t):
    a, b = rgb(c1), rgb(c2)
    return "#%02x%02x%02x" % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(w, h, top, bot):
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        d.line([(0, y), (w, y)], fill=rgb(mix(top, bot, y / max(1, h - 1))))
    return im


def hgrad(w, h, left, right):
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    for x in range(w):
        d.line([(x, 0), (x, h)], fill=rgb(mix(left, right, x / max(1, w - 1))))
    return im


def colorize(mask, color, alpha=255):
    im = Image.new("RGBA", mask.size, rgb(color, 0))
    solid = Image.new("RGBA", mask.size, rgb(color))
    a = mask.point(lambda v: v * alpha // 255)
    im.paste(solid, (0, 0), a)
    im.putalpha(a)
    return im


def glow_of(mask, color, radius, strength):
    m = mask.filter(ImageFilter.GaussianBlur(radius))
    m = m.point(lambda v: min(255, int(v * strength)))
    return colorize(m, color)


# ---------------------------------------------------------------- glyphs
def glyph(name, size=16):
    """White-on-black mask of an icon, size x size, antialiased."""
    n = size * S
    m = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(m)
    u = n / 16.0
    P = lambda pts: [(x * u, y * u) for x, y in pts]

    def line(pts, w=1.7):
        pts = P(pts)
        d.line(pts, fill=255, width=int(w * u), joint="curve")
        r = w * u / 2
        for x, y in (pts[0], pts[-1]):
            d.ellipse([x - r, y - r, x + r, y + r], fill=255)

    def rrect(x0, y0, x1, y1, r, fill=True, w=1.6):
        if fill:
            d.rounded_rectangle(P([(x0, y0), (x1, y1)]), radius=r * u, fill=255)
        else:
            d.rounded_rectangle(P([(x0, y0), (x1, y1)]), radius=r * u, outline=255, width=int(w * u))

    if name == "play":
        d.polygon(P([(4.5, 2.5), (14, 8), (4.5, 13.5)]), fill=255)
    elif name == "pause":
        rrect(3.5, 2.5, 6.8, 13.5, 0.8); rrect(9.2, 2.5, 12.5, 13.5, 0.8)
    elif name == "stop":
        rrect(3, 3, 13, 13, 1.6)
    elif name == "prev":
        rrect(2.5, 3, 4.6, 13, 0.6); d.polygon(P([(13.5, 3), (5.4, 8), (13.5, 13)]), fill=255)
    elif name == "next":
        rrect(11.4, 3, 13.5, 13, 0.6); d.polygon(P([(2.5, 3), (10.6, 8), (2.5, 13)]), fill=255)
    elif name == "fullscreen":
        for a in ([(2, 6), (2, 2), (6, 2)], [(10, 2), (14, 2), (14, 6)], [(14, 10), (14, 14), (10, 14)], [(6, 14), (2, 14), (2, 10)]):
            line(a)
    elif name == "unfullscreen":
        for a in ([(2, 6), (6, 6), (6, 2)], [(10, 2), (10, 6), (14, 6)], [(14, 10), (10, 10), (10, 14)], [(6, 14), (6, 10), (2, 10)]):
            line(a)
    elif name == "playlist":
        line([(2, 4), (11, 4)]); line([(2, 8), (8, 8)]); line([(2, 12), (8, 12)])
        d.polygon(P([(10.5, 8), (15, 10.5), (10.5, 13)]), fill=255)
    elif name == "extended":
        for x, k in ((3.5, 10), (8, 5), (12.5, 9)):
            line([(x, 2), (x, 14)], 1.3)
            d.ellipse(P([(x - 2, k - 2), (x + 2, k + 2)]), fill=255)
    elif name in ("loop", "loopone"):
        rrect(2, 4, 14, 12.5, 3.2, fill=False)
        d.rectangle(P([(6.5, 2.5), (9.5, 5.8)]), fill=0)            # gap top
        d.polygon(P([(9.3, 1.6), (12.2, 4.25), (9.3, 6.9)]), fill=255)  # arrow top (pointing right)
        if name == "loopone":
            d.rectangle(P([(5.5, 6.2), (10.5, 11)]), fill=0)
            line([(7, 7.6), (8.4, 6.6), (8.4, 10.6)], 1.4)
    elif name == "random":
        line([(2, 4.5), (5, 4.5), (10, 11.5), (12, 11.5)])
        line([(2, 11.5), (5, 11.5), (10, 4.5), (12, 4.5)])
        d.polygon(P([(11.5, 2), (15, 4.5), (11.5, 7)]), fill=255)
        d.polygon(P([(11.5, 9), (15, 11.5), (11.5, 14)]), fill=255)
    elif name in ("volume", "mute"):
        d.polygon(P([(1.5, 6), (4.5, 6), (8.5, 2.5), (8.5, 13.5), (4.5, 10), (1.5, 10)]), fill=255)
        if name == "volume":
            w = int(1.5 * u)
            d.arc(P([(6, 5), (12, 11)]), -50, 50, fill=255, width=w)
            d.arc(P([(5.5, 2.5), (15, 13.5)]), -50, 50, fill=255, width=w)
        else:
            line([(10.5, 5.5), (15, 10.5)], 1.5); line([(15, 5.5), (10.5, 10.5)], 1.5)
    elif name == "menu":
        line([(3, 4.5), (13, 4.5)], 1.5); line([(3, 8), (13, 8)], 1.5); line([(3, 11.5), (13, 11.5)], 1.5)
    elif name == "min":
        line([(4, 8.5), (12, 8.5)], 1.4)
    elif name == "max":
        rrect(4, 4, 12, 12, 1.2, fill=False, w=1.3)
    elif name == "unmax":
        rrect(3.5, 6, 10, 12.5, 1.0, fill=False, w=1.3)
        line([(6, 4), (11, 4), (12.5, 5.5), (12.5, 10)], 1.3)
    elif name == "pin":
        d.polygon(P([(5.5, 2.5), (10.5, 2.5), (9.6, 4), (9.6, 8), (12, 10), (4, 10), (6.4, 8), (6.4, 4)]), fill=255)
        line([(8, 10), (8, 14)], 1.3)
    elif name == "close":
        line([(4.5, 4.5), (11.5, 11.5)], 1.4); line([(11.5, 4.5), (4.5, 11.5)], 1.4)
    elif name == "add":
        line([(8, 3), (8, 13)]); line([(3, 8), (13, 8)])
    elif name == "remove":
        line([(3, 8), (13, 8)])
    elif name == "sort":
        line([(2.5, 4), (12, 4)]); line([(2.5, 8), (9, 8)]); line([(2.5, 12), (6, 12)])
    elif name == "open":
        d.polygon(P([(8, 2.5), (13.5, 8.5), (2.5, 8.5)]), fill=255); rrect(2.5, 10.5, 13.5, 13, 0.6)
    else:
        raise ValueError(name)
    return m


def place(mask, w, h, isz):
    """Resize the hi-res mask to isz px and centre it on a w x h canvas."""
    g = mask.resize((isz, isz), Image.LANCZOS)
    c = Image.new("L", (w, h), 0)
    c.paste(g, ((w - isz) // 2, (h - isz) // 2))
    return c


# ---------------------------------------------------------------- builder
class Skin:
    def __init__(self, p):
        self.p = p
        self.files = {}      # arc path -> PNG bytes
        self.bmps = []       # xml lines for <Bitmap>
        self.imgs = []       # (id, image) waiting to be packed
        self.ids = set()

    def add(self, bid, im, frames=None):
        self.ids.add(bid); self.imgs.append((bid, im.convert("RGBA")))
        return bid

    def pack(self):
        """Packs every image into a few atlas PNGs (<Bitmap> + <SubBitmap>).

        VLC opens each skin image through its full media-input chain (it even
        tries every Lua playlist script on it), so ~100 separate PNGs cost
        ~1.5 s at startup. A handful of atlases loads almost instantly."""
        MAXW = 1600
        imgs = sorted(self.imgs, key=lambda t: (-t[1].height, -t[1].width))
        sheets = []                      # [list of (bid, im, x, y)], width, height
        cur, x, y, row_h = [], 0, 0, 0
        for bid, im in imgs:
            w, h = im.size
            if x + w > MAXW:
                x, y, row_h = 0, y + row_h + 2, 0
            if y + h > 1600 and cur:
                sheets.append(cur); cur, x, y, row_h = [], 0, 0, 0
            cur.append((bid, im, x, y)); x += w + 2; row_h = max(row_h, h)
        if cur:
            sheets.append(cur)
        for n, sh in enumerate(sheets):
            W_ = max(x + im.width for _, im, x, _ in sh); H_ = max(y + im.height for _, im, _, y in sh)
            atlas = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
            for bid, im, x, y in sh:
                atlas.paste(im, (x, y))
            buf = io.BytesIO(); atlas.save(buf, "PNG", optimize=True)
            path = "img/atlas%d.png" % n
            self.files[path] = buf.getvalue()
            self.bmps.append('  <Bitmap id="atlas%d" file="%s" alphacolor="#FF00FF">' % (n, path))
            for bid, im, x, y in sh:
                self.bmps.append('    <SubBitmap id="%s" x="%d" y="%d" width="%d" height="%d"/>' % (bid, x, y, im.width, im.height))
            self.bmps.append('  </Bitmap>')

    # ---- buttons
    def btn(self, bid, icon, w=34, h=30, isz=16, active=False):
        """Adds bid.up/.over/.down. active=True draws the 'switched on' look."""
        p = self.p
        mask = place(glyph(icon), w, h, isz)
        for state in ("up", "over", "down"):
            im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            bgA = {"up": 0, "over": 34, "down": 64}[state] + (26 if active else 0)
            if bgA:
                d = ImageDraw.Draw(im)
                d.rounded_rectangle([2, 2, w - 3, h - 3], radius=7, fill=rgb(p["acc"], bgA))
            col = p["fg"] if (state == "up" and not active) else (mix(p["acc"], "#ffffff", 0.25) if state == "down" else p["acc"])
            if p["glow"] and (active or state != "up"):
                im.alpha_composite(glow_of(mask, p["acc"], 2.2, 1.6))
            im.alpha_composite(colorize(mask, col))
            self.add("%s.%s" % (bid, state), im)

    def sysbtn(self, bid, icon, danger=False, active=False):
        p = self.p; w, h = 30, 22
        mask = place(glyph(icon), w, h, 14)
        for state in ("up", "over", "down"):
            im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            if state != "up":
                c = "#e5484d" if danger else p["acc"]
                ImageDraw.Draw(im).rounded_rectangle([1, 1, w - 2, h - 2], radius=5, fill=rgb(c, 210 if danger else (40 if state == "over" else 70)))
            col = "#ffffff" if (danger and state != "up") else (p["dim"] if (state == "up" and not active) else p["acc"])
            im.alpha_composite(colorize(mask, col))
            self.add("%s.%s" % (bid, state), im)

    def playbtn(self, bid, icon, d=40):
        p = self.p
        for state in ("up", "over", "down"):
            n = d * S
            disc = Image.new("L", (n, n), 0)
            ImageDraw.Draw(disc).ellipse([3 * S, 3 * S, n - 3 * S, n - 3 * S], fill=255)
            disc = disc.resize((d, d), Image.LANCZOS)
            a, b = p["acc"], p["acc2"]
            if state == "over": a, b = mix(a, "#ffffff", 0.18), mix(b, "#ffffff", 0.18)
            if state == "down": a, b = mix(a, "#000000", 0.18), mix(b, "#000000", 0.18)
            grad = hgrad(d, d, a, b)
            im = Image.new("RGBA", (d, d), (0, 0, 0, 0))
            if p["glow"] or state == "over":
                im.alpha_composite(glow_of(disc, p["acc"], 2.5, 0.9 if state == "up" else 1.3))
            im.paste(grad, (0, 0), disc)
            im.putalpha(Image.composite(disc, im.getchannel("A"), disc))
            ic = place(glyph(icon), d, d, 17)
            if icon == "play":   # optical centring of the triangle
                ic = ic.transform(ic.size, Image.AFFINE, (1, 0, -1, 0, 1, 0))
            im.alpha_composite(colorize(ic, p["bg0"]))
            self.add("%s.%s" % (bid, state), im)

    # ---- sliders
    # Skins2 draws Images and slider knobs with on/off transparency only, so
    # anything soft is pre-blended onto the exact panel pixels underneath.
    def under(self, panel_h, y0, w, h):
        return vgrad(w, panel_h, self.p["bg1"], self.p["bg2"]).crop((0, y0, w, y0 + h))

    def fillstrip(self, bid, w, bg, h=14, track=4):
        """NF frames stacked vertically: track with fill growing 0 -> 100%."""
        p = self.p
        strip = Image.new("RGBA", (w, h * NF))
        y0 = (h - track) // 2
        tr = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        ImageDraw.Draw(tr).rounded_rectangle([6 * S, y0 * S, (w - 6) * S, (y0 + track) * S], radius=track * S // 2, fill=rgb(p["line"]))
        tr = tr.resize((w, h), Image.LANCZOS)
        base = bg.copy(); base.alpha_composite(tr)
        full = hgrad(w, h, p["acc"], p["acc2"])
        for i in range(NF):
            fr = base.copy()
            end = 6 + (w - 12) * i / (NF - 1)
            if end > 7:
                m = Image.new("L", (w * S, h * S), 0)
                ImageDraw.Draw(m).rounded_rectangle([6 * S, y0 * S, end * S, (y0 + track) * S], radius=track * S // 2, fill=255)
                m = m.resize((w, h), Image.LANCZOS)
                if p["glow"]:
                    fr.alpha_composite(glow_of(m, p["acc"], 1.6, 0.7))
                fr.paste(full, (0, 0), m)
                fr.putalpha(255)
            strip.paste(fr, (0, i * h))
        self.add(bid, strip)
        self.add(bid + ".track", base)

    def knob(self, bid, d=14):
        p = self.p
        for state in ("up", "over"):
            n = d * S
            im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
            r = (5.0 if state == "up" else 6.0) * S
            c = n / 2
            dr.ellipse([c - r, c - r, c + r, c + r], fill=rgb(p["acc"]))
            r2 = r - 1.6 * S
            dr.ellipse([c - r2, c - r2, c + r2, c + r2], fill=rgb(mix(p["acc"], "#ffffff", 0.6)))
            im = im.resize((d, d), Image.LANCZOS)
            im.putalpha(im.getchannel("A").point(lambda v: 255 if v >= 110 else 0))
            self.add("%s.%s" % (bid, state), im)

    # ---- backgrounds
    def backgrounds(self):
        p = self.p
        tb = vgrad(W, TB, mix(p["bg1"], "#ffffff", 0.02), p["bg2"])
        ImageDraw.Draw(tb).line([(0, TB - 1), (W, TB - 1)], fill=rgb(p["line"]))
        if p.get("emblem"):                     # seasonal: the scene, plus a strip of it in the title bar
            from scenes import scene
            sc = scene(p["name"])
            self.add("scene", sc.resize((W, H - TB - CP), Image.LANCZOS))
            strip = sc.crop((0, sc.height - 64, sc.width, sc.height - 4)).resize((W, TB), Image.LANCZOS)
            tb = Image.blend(tb.convert("RGB"), strip.convert("RGB").point(lambda v: int(v * 0.42)), 0.7).convert("RGBA")
            ImageDraw.Draw(tb).line([(0, TB - 1), (W, TB - 1)], fill=rgb(p["line"]))
        self.add("titlebar", tb)
        self.add("videobg", Image.new("RGBA", (W, H - TB - CP), rgb(p["bg0"])))
        pn = vgrad(W, CP, p["bg1"], p["bg2"])
        d = ImageDraw.Draw(pn)
        d.line([(0, 0), (W, 0)], fill=rgb(p["line"]))  # same hairline as under the title bar
        self.add("panel", pn)
        # resize edges: opaque copies of what is underneath (Skins2 can only
        # resize from the right and bottom edges)
        self.add("edgetb", tb.crop((W - EDGE, 0, W, TB)))
        self.add("edgev", Image.new("RGBA", (EDGE, 16), rgb(p["bg0"])))
        self.add("edgecp", pn.crop((W - EDGE, 0, W, CP)))
        self.add("edges", pn.crop((0, CP - EDGE, W, CP)))
        self.add("edgefs", pn.crop((0, 44 - EDGE, W, 44)))   # playlist footer is 44 px tall
        self.add("sep", Image.new("RGBA", (1, 20), rgb(p["line"])))
        # resize grip: three dotted diagonals
        g = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        for i in range(3):
            for j in range(i + 1):
                x, y = 12 - (i - j) * 4, 12 - j * 4
                gd.ellipse([x - 1, y - 1, x + 1, y + 1], fill=rgb(p["dim"], 170))
        gb = self.under(CP, CP - 16, 16, 16); gb.alpha_composite(g)
        self.add("grip", gb)
        self.add("clear", Image.new("RGBA", (34, 30), (0, 0, 0, 0)))
        # idle logo in the video area: ring + play triangle in the accent, faint
        n = 120 * S
        m = Image.new("L", (n, n), 0); md = ImageDraw.Draw(m)
        md.ellipse([8 * S, 8 * S, n - 8 * S, n - 8 * S], outline=255, width=4 * S)
        if p.get("emblem"):                     # seasonal skins: their emblem inside the ring
            from seasonal import draw_emblem
            draw_emblem(md, p["emblem"], n / 2, n / 2, 30 * S)
        else:
            md.polygon([(48 * S, 38 * S), (86 * S, 60 * S), (48 * S, 82 * S)], fill=255)
        m = m.resize((120, 120), Image.LANCZOS)
        logo = Image.new("RGBA", (120, 120), rgb(p["bg0"]))
        if p["glow"]:
            logo.alpha_composite(glow_of(m, p["acc"], 5, 0.5))
        col = hgrad(120, 120, p["acc"], p["acc2"])
        col.putalpha(m.point(lambda v: v * (200 if p.get("emblem") else 150) // 255))
        logo.alpha_composite(col)
        self.add("logo", logo)
        # fullscreen controller plate
        fh = 86
        fm = Image.new("L", (FW * S, fh * S), 0)
        ImageDraw.Draw(fm).rounded_rectangle([0, 0, FW * S - 1, fh * S - 1], radius=14 * S, fill=255)
        fm = fm.resize((FW, fh), Image.LANCZOS)
        plate = vgrad(FW, fh, p["bg1"], p["bg2"])
        plate.putalpha(fm.point(lambda v: v * 242 // 255))
        ol = Image.new("L", (FW * S, fh * S), 0)
        ImageDraw.Draw(ol).rounded_rectangle([0, 0, FW * S - 1, fh * S - 1], radius=14 * S, outline=255, width=S + 2)
        ol = ol.resize((FW, fh), Image.LANCZOS)
        plate.alpha_composite(colorize(ol, mix(p["line"], p["acc"], 0.45)))
        plate.putalpha(plate.getchannel("A").point(lambda v: 255 if v >= 128 else 0))
        self.add("fscplate", plate)
        # playlist scroll knob
        sk = Image.new("RGBA", (8, 30), (0, 0, 0, 0))
        ImageDraw.Draw(sk).rounded_rectangle([1, 0, 6, 29], radius=3, fill=rgb(mix(p["line"], p["acc"], 0.5)))
        sb = Image.new("RGBA", (8, 30), rgb(p["bg0"])); sb.alpha_composite(sk)
        sb.putalpha(sk.getchannel("A").point(lambda v: 255 if v >= 100 else 0))
        self.add("scroll", sb)

    def assets(self):
        self.backgrounds()
        self.playbtn("play", "play"); self.playbtn("pause", "pause")
        for b in ("prev", "next", "stop", "fullscreen", "unfullscreen", "loop", "random", "volume", "add", "remove", "sort", "open"):
            self.btn(b, b)
        self.btn("playlist0", "playlist"); self.btn("playlist1", "playlist", active=True)
        self.btn("loop1", "loop", active=True); self.btn("loopone", "loopone", active=True)
        self.btn("random1", "random", active=True); self.btn("mute1", "mute", active=True)
        for b in ("menu", "min", "max", "unmax", "pin"):
            self.sysbtn("sys" + b, b)
        self.sysbtn("syspin1", "pin", active=True)
        self.sysbtn("sysclose", "close", danger=True)
        self.fillstrip("seek", SW, self.under(CP, 8, SW, 14))
        self.fillstrip("fseek", FSW, self.under(86, 14, FSW, 14))
        self.fillstrip("vol", VW, self.under(CP, 49, VW, 14))
        self.fillstrip("fvol", VW, self.under(86, 55, VW, 14))
        self.knob("knob")

    # ---- xml
    def controls(self, pre, width, seekimg, seekw, fullscreen=False):
        """Seek row + control row, positioned for a panel `width` wide (lines of xml)."""
        p = self.p; R = 'lefttop="righttop" rightbottom="righttop"'
        L = []
        a = L.append
        stretch = '' if fullscreen else 'rightbottom="righttop"'
        a('<Text id="%s.time" x="12" y="8" width="54" text="$T" font="small" color="%s" alignment="left" scrolling="none"/>' % (pre, p["fg"]))
        a('<Text id="%s.dur" x="%d" y="8" width="54" text="$D" font="small" color="%s" alignment="right" scrolling="none" %s/>' % (pre, width - 66, p["dim"], '' if fullscreen else R))
        a('<Image id="%s.track" x="70" y="8" image="%s.track" resize="scale" %s/>' % (pre, seekimg, stretch))
        a('<Slider id="%s.seek" x="70" y="8" points="(6,7),(%d,7)" thickness="14" value="time" up="knob.up" over="knob.over" down="knob.over" tooltiptext="$T / $D" visible="not vlc.isStopped" %s>' % (pre, seekw - 7, stretch))
        a('  <SliderBackground id="%s.seekbg" image="%s" nbvert="%d"/>' % (pre, seekimg, NF))
        a('</Slider>')
        y = 36
        a('<Checkbox id="%s.play" x="12" y="%d" state="vlc.isPlaying" up1="play.up" over1="play.over" down1="play.down" up2="pause.up" over2="pause.over" down2="pause.down" action1="vlc.play()" action2="vlc.pause()" tooltiptext1="Play" tooltiptext2="Pause"/>' % (pre, y - 1))
        y = 41
        def b(bid, x, img, action, tip):
            a('<Button id="%s.%s" x="%d" y="%d" up="%s.up" over="%s.over" down="%s.down" action="%s" tooltiptext="%s"/>' % (pre, bid, x, y, img, img, img, action, tip))
        b("prev", 60, "prev", "playlist.previous()", "Previous")
        b("stop", 94, "stop", "vlc.stop()", "Stop")
        b("next", 128, "next", "playlist.next()", "Next")
        a('<Image id="%s.sep1" x="167" y="%d" image="sep"/>' % (pre, y + 5))
        # middle group: loop, shuffle, playlist, open; then fullscreen on its own
        xs = iter(range(174, 400, 34))
        x = next(xs)
        a('<Checkbox id="%s.loop" x="%d" y="%d" state="playlist.isLoop" up1="loop.up" over1="loop.over" down1="loop.down" up2="loop1.up" over2="loop1.over" down2="loop1.down" action1="playlist.setLoop(true)" action2="playlist.setLoop(false);playlist.setRepeat(true)" tooltiptext1="Loop All" tooltiptext2="Loop One"/>' % (pre, x, y))
        a('<Checkbox id="%s.repeat" x="%d" y="%d" state="playlist.isRepeat" up1="clear" up2="loopone.up" over2="loopone.over" down2="loopone.down" action1="none" action2="playlist.setRepeat(false);playlist.setLoop(false)" tooltiptext1="" tooltiptext2="Loop Off"/>' % (pre, x, y))
        a('<Checkbox id="%s.random" x="%d" y="%d" state="playlist.isRandom" up1="random.up" over1="random.over" down1="random.down" up2="random1.up" over2="random1.over" down2="random1.down" action1="playlist.setRandom(true)" action2="playlist.setRandom(false)" tooltiptext1="Shuffle" tooltiptext2="Shuffle Off"/>' % (pre, next(xs), y))
        if not fullscreen:
            a('<Checkbox id="%s.pl" x="%d" y="%d" state="plwin.isVisible" up1="playlist0.up" over1="playlist0.over" down1="playlist0.down" up2="playlist1.up" over2="playlist1.over" down2="playlist1.down" action1="plwin.show()" action2="plwin.hide()" tooltiptext1="Show Playlist" tooltiptext2="Hide Playlist"/>' % (pre, next(xs), y))
        x = next(xs)
        b("open", x, "open", "dialogs.file()", "Open Media")
        a('<Image id="%s.sep2" x="%d" y="%d" image="sep"/>' % (pre, x + 39, y + 5))
        if fullscreen:
            b("fs", x + 46, "unfullscreen", "vlc.fullscreen()", "Leave Fullscreen")
        else:
            b("fs", x + 46, "fullscreen", "vlc.fullscreen()", "Fullscreen")
        rr = '' if fullscreen else R
        a('<Checkbox id="%s.mute" x="%d" y="%d" state="vlc.isMute" up1="volume.up" over1="volume.over" down1="volume.down" up2="mute1.up" over2="mute1.over" down2="mute1.down" action1="vlc.mute()" action2="vlc.mute()" tooltiptext1="Mute" tooltiptext2="Unmute" %s/>' % (pre, width - 140, y, rr))
        vol = "fvol" if fullscreen else "vol"
        a('<Image id="%s.voltrack" x="%d" y="%d" image="%s.track" %s/>' % (pre, width - 104, y + 8, vol, rr))
        a('<Slider id="%s.vol" x="%d" y="%d" points="(6,7),(%d,7)" thickness="14" value="volume" up="knob.up" over="knob.over" down="knob.over" tooltiptext="Volume: $V%%" %s>' % (pre, width - 104, y + 8, VW - 7, rr))
        a('  <SliderBackground id="%s.volbg" image="%s" nbvert="%d"/>' % (pre, vol, NF))
        a('</Slider>')
        return L

    def theme_xml(self):
        p = self.p; R = 'lefttop="righttop" rightbottom="righttop"'
        X = []
        a = X.append
        a('<?xml version="1.0" encoding="utf-8"?>')
        a('<!DOCTYPE Theme PUBLIC "-//VideoLAN//DTD VLC Skins V2.0//EN" "skin.dtd">')
        a('<Theme version="2.0" tooltipfont="defaultfont" magnet="12" alpha="255" movealpha="255">')
        a('<ThemeInfo name="%s" author="CWSven" email="" webpage=""/>' % p["name"])
        a('<Font id="title" file="fonts/FreeSansBold.ttf" size="10"/>')
        a('<Font id="small" file="fonts/FreeSans.ttf" size="9"/>')
        X.extend(self.bmps)

        def titlebar(pre, w, win, title, main):
            a('<Panel id="%s.tb" x="0" y="0" width="%d" height="%d" rightbottom="righttop">' % (pre, w, TB))
            if main:
                a('<Image id="%s.tbbg" image="titlebar" resize="scale" action="move" action2="%s.maximize()" rightbottom="righttop" visible="not %s.isMaximized()"/>' % (pre, win, win))
                a('<Image id="%s.tbbgm" image="titlebar" resize="scale" action="move" action2="%s.unmaximize()" rightbottom="righttop" visible="%s.isMaximized()"/>' % (pre, win, win))
            else:
                a('<Image id="%s.tbbg" image="titlebar" resize="scale" action="move" rightbottom="righttop"/>' % pre)
            a('<Button id="%s.menu" x="6" y="4" up="sysmenu.up" over="sysmenu.over" down="sysmenu.down" action="mainmenu.show()" tooltiptext="Menu"/>' % pre)
            # a narrow, centred title: skin text swallows mouse clicks, so a full-width
            # title left almost nothing of the title bar to drag the window by
            tw = 240
            a('<Panel id="%s.titlep" x="%d" y="8" width="%d" height="16" xkeepratio="true">' % (pre, (w - tw) // 2, tw))
            a('<Text id="%s.title" x="0" y="0" width="%d" text="%s" font="title" color="%s" alignment="center" scrolling="none"/>' % (pre, tw, title, p["dim"]))
            a('</Panel>')
            if main:
                a('<Checkbox id="%s.ontop" x="%d" y="4" state="vlc.isOnTop" up1="syspin.up" over1="syspin.over" down1="syspin.down" up2="syspin1.up" over2="syspin1.over" down2="syspin1.down" action1="vlc.onTop()" action2="vlc.onTop()" tooltiptext1="Keep on Top" tooltiptext2="Stop Keeping on Top" %s/>' % (pre, w - 129, R))
                a('<Button id="%s.min" x="%d" y="4" up="sysmin.up" over="sysmin.over" down="sysmin.down" action="vlc.minimize()" tooltiptext="Minimize" %s/>' % (pre, w - 98, R))
                a('<Button id="%s.max" x="%d" y="4" up="sysmax.up" over="sysmax.over" down="sysmax.down" action="%s.maximize()" tooltiptext="Maximize" visible="not %s.isMaximized()" %s/>' % (pre, w - 67, win, win, R))
                a('<Button id="%s.unmax" x="%d" y="4" up="sysunmax.up" over="sysunmax.over" down="sysunmax.down" action="%s.unmaximize()" tooltiptext="Restore" visible="%s.isMaximized()" %s/>' % (pre, w - 67, win, win, R))
                a('<Button id="%s.close" x="%d" y="4" up="sysclose.up" over="sysclose.over" down="sysclose.down" action="vlc.quit()" tooltiptext="Quit VLC" %s/>' % (pre, w - 36, R))
            else:
                a('<Button id="%s.close" x="%d" y="4" up="sysclose.up" over="sysclose.over" down="sysclose.down" action="%s.hide()" tooltiptext="Close" %s/>' % (pre, w - 36, win, R))
            a('<Image id="%s.tbE" x="%d" y="0" image="edgetb" action="resizeE" %s/>' % (pre, w - EDGE, R))
            a('</Panel>')

        # ---- main window
        # the ≡ menu: our own order instead of VLC's fixed one
        a('<PopupMenu id="mainmenu">')
        for label, act in MENU:
            a('  <MenuSeparator/>' if label == "-" else '  <MenuItem label="%s" action="%s"/>' % (label, act))
        a('</PopupMenu>')
        a('<Window id="main" position="Center">')
        a('<Layout id="mainlayout" width="%d" height="%d" minwidth="520" maxwidth="99999" minheight="%d" maxheight="99999">' % (W, H, TB + CP + 60))
        titlebar("m", W, "main", "$N", True)
        vh = H - TB - CP
        a('<Panel id="m.body" x="0" y="%d" width="%d" height="%d" rightbottom="rightbottom">' % (TB, W, vh))
        a('<Image id="m.vbg" image="videobg" resize="scale" action="move" action2="vlc.fullscreen()" rightbottom="rightbottom"/>')
        if self.p.get("emblem"):
            a('<Image id="m.scene" image="scene" resize="scale" action="move" action2="vlc.fullscreen()" rightbottom="rightbottom" visible="not vlc.hasVout"/>')
        else:
            a('<Panel id="m.logo" x="%d" y="%d" width="120" height="120" xkeepratio="true" ykeepratio="true">' % ((W - 120) // 2, (vh - 120) // 2))
            a('<Image id="m.logoimg" image="logo" action="move" visible="not vlc.hasVout"/>')
            a('</Panel>')
        a('<Video id="m.video" x="0" y="0" width="%d" height="%d" autoresize="false" rightbottom="rightbottom" visible="vlc.hasVout"/>' % (W - EDGE, vh))
        a('<Image id="m.bodyE" x="%d" y="0" height="%d" image="edgev" resize="scale" action="resizeE" lefttop="righttop" rightbottom="rightbottom"/>' % (W - EDGE, vh))
        a('</Panel>')
        a('<Panel id="m.ctl" x="0" y="%d" width="%d" height="%d" lefttop="leftbottom" rightbottom="rightbottom">' % (H - CP, W, CP))
        a('<Image id="m.ctlbg" image="panel" resize="scale" action="move" rightbottom="righttop"/>')
        X.extend(self.controls("m", W, "seek", SW))
        a('<Image id="m.ctlE" x="%d" y="0" image="edgecp" action="resizeE" %s/>' % (W - EDGE, R))
        a('<Image id="m.ctlS" x="0" y="%d" image="edges" resize="scale" action="resizeS" rightbottom="righttop"/>' % (CP - EDGE))
        a('<Image id="m.grip" x="%d" y="%d" image="grip" action="resizeSE" lefttop="righttop" rightbottom="righttop"/>' % (W - 16, CP - 16))
        a('</Panel>')
        a('</Layout>')
        a('</Window>')

        # ---- playlist window
        a('<Window id="plwin" position="Center" xoffset="40" yoffset="40" visible="false">')
        a('<Layout id="pllayout" width="%d" height="%d" minwidth="260" maxwidth="99999" minheight="200" maxheight="99999">' % (PW, PH))
        titlebar("p", PW, "plwin", "Playlist", False)
        bh = PH - TB - 44
        a('<Panel id="p.body" x="0" y="%d" width="%d" height="%d" rightbottom="rightbottom">' % (TB, PW, bh))
        a('<Image id="p.bg" image="videobg" resize="scale" rightbottom="rightbottom"/>')
        sel = mix(p["bg0"], p["acc"], 0.28)
        a('<Playtree id="p.tree" x="8" y="6" width="%d" height="%d" font="small" fgcolor="%s" playcolor="%s" selcolor="%s" bgcolor1="%s" bgcolor2="%s" flat="true" rightbottom="rightbottom">' % (PW - 30, bh - 12, p["fg"], p["acc"], sel, p["bg0"], mix(p["bg0"], p["bg1"], 0.6)))
        a('<Slider id="p.scroll" x="%d" y="6" points="(4,%d),(4,15)" thickness="8" up="scroll" lefttop="righttop" rightbottom="rightbottom"/>' % (PW - 18, bh - 27))
        a('</Playtree>')
        a('<Image id="p.bodyE" x="%d" y="0" height="%d" image="edgev" resize="scale" action="resizeE" lefttop="righttop" rightbottom="rightbottom"/>' % (PW - EDGE, bh))
        a('</Panel>')
        a('<Panel id="p.foot" x="0" y="%d" width="%d" height="44" lefttop="leftbottom" rightbottom="rightbottom">' % (PH - 44, PW))
        a('<Image id="p.footbg" image="panel" resize="scale" action="move" rightbottom="righttop"/>')
        for i, (bid, act, tip) in enumerate((("add", "playlist.add()", "Add Files"), ("remove", "playlist.del()", "Remove Selected"), ("sort", "playlist.sort()", "Sort"))):
            a('<Button id="p.%s" x="%d" y="7" up="%s.up" over="%s.over" down="%s.down" action="%s" tooltiptext="%s"/>' % (bid, 8 + i * 34, bid, bid, bid, act, tip))
        a('<Image id="p.footE" x="%d" y="0" image="edgecp" action="resizeE" %s/>' % (PW - EDGE, R))
        a('<Image id="p.footS" x="0" y="%d" image="edgefs" resize="scale" action="resizeS" rightbottom="righttop"/>' % (44 - EDGE))
        a('<Image id="p.grip" x="%d" y="28" image="grip" action="resizeSE" lefttop="righttop" rightbottom="righttop"/>' % (PW - 16))
        a('</Panel>')
        a('</Layout>')
        a('</Window>')

        # ---- fullscreen controller
        a('<Window id="fullscreenController" position="South" ymargin="40" visible="false">')
        a('<Layout id="fsclayout" width="%d" height="86">' % FW)
        a('<Image id="f.bg" image="fscplate" action="move"/>')
        a('<Group id="f.g" x="0" y="6">')
        X.extend(self.controls("f", FW, "fseek", FSW, fullscreen=True))
        a('</Group>')
        a('</Layout>')
        a('</Window>')
        a('</Theme>')
        return "\n".join(X) + "\n"

    def build(self, out_dir):
        self.assets()
        self.pack()
        xml = self.theme_xml()
        fname = os.path.join(out_dir, "%s.vlt" % self.p.get("file", self.p["name"]))
        with tarfile.open(fname, "w:gz") as t:
            def put(arc, data):
                ti = tarfile.TarInfo(arc); ti.size = len(data); ti.mtime = 0
                t.addfile(ti, io.BytesIO(data))
            put("theme.xml", xml.encode("utf-8"))
            for f in ("FreeSans.ttf", "FreeSansBold.ttf"):
                with open(os.path.join(VLC_FONTS, f), "rb") as fh:
                    put("fonts/" + f, fh.read())
            for arc, data in self.files.items():
                put(arc, data)
        return fname


if __name__ == "__main__":
    want = sys.argv[1:]
    for p in ordered() + seasonal():
        if want and p["name"] not in want and p["file"] not in want:
            continue
        print(Skin(p).build(OUT))
