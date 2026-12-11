"""Rebuilds 'Skins Cheat Sheet.png' and the skins table in README.md from previews/."""
import os, re, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from build_skins import ordered, seasonal, COLS

skins = ordered()
font = lambda size: ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", size)
tw, th, gap, lab = 384, 245, 14, 34
rows = -(-len(skins) // COLS)
sheet = Image.new("RGB", (COLS * (tw + gap) + gap, rows * (th + lab + gap) + 70), (10, 10, 14))
d = ImageDraw.Draw(sheet)
d.text((gap, 18), "VLC Dark Skins  -  %d skins in colour order  -  Ctrl+Shift+S in VLC to switch" % len(skins), font=font(26), fill="#e6e6ec")
for i, p in enumerate(skins):
    im = Image.open(os.path.join(ROOT, "previews", p["file"] + ".png")).convert("RGB").resize((tw, th), Image.LANCZOS)
    x = gap + (i % COLS) * (tw + gap); y = 70 + (i // COLS) * (th + lab + gap)
    sheet.paste(im, (x, y + lab)); d.text((x, y + 4), p["file"] + ".vlt", font=font(19), fill=p["acc"])
sheet.save(os.path.join(ROOT, "Skins Cheat Sheet.png"), optimize=True)

rows_md = "\n".join("| %d | `%s.vlt` | `%s` → `%s` |" % (p["num"], p["file"], p["acc"], p["acc2"]) for p in skins)
table = "| # | File | Accent colours |\n|---|------|----------------|\n" + rows_md
rd = os.path.join(ROOT, "README.md")
s = open(rd, encoding="utf-8").read()
s = re.sub(r"\| # \| File \| Accent colours \|.*?(?=\n\n)", table, s, count=1, flags=re.S)
open(rd, "w", encoding="utf-8").write(s)
print("cheat sheet and README table updated:", len(skins), "skins")

# ---- seasonal sheet: four columns, one row per two months, calendar order
sea = seasonal(); SC = 4
srows = -(-len(sea) // SC)
sheet = Image.new("RGB", (SC * (tw + gap) + gap, srows * (th + lab + gap) + 70), (10, 10, 14))
d = ImageDraw.Draw(sheet)
d.text((gap, 18), "VLC Dark Skins  -  %d seasonal skins, January to December" % len(sea), font=font(26), fill="#e6e6ec")
for i, p in enumerate(sea):
    im = Image.open(os.path.join(ROOT, "previews", p["file"] + ".png")).convert("RGB").resize((tw, th), Image.LANCZOS)
    x = gap + (i % SC) * (tw + gap); y = 70 + (i // SC) * (th + lab + gap)
    sheet.paste(im, (x, y + lab)); d.text((x, y + 4), "%s.vlt  (%s)" % (p["file"], p["month"]), font=font(19), fill=p["acc"])
sheet.save(os.path.join(ROOT, "Seasonal Cheat Sheet.png"), optimize=True)
stable = "| # | File | Month | Emblem |\n|---|------|-------|--------|\n" + "\n".join(
    "| %s | `%s.vlt` | %s | %s |" % (p["num"], p["file"], p["month"], p["emblem"]) for p in sea)
s2 = open(rd, encoding="utf-8").read()
s2 = re.sub(r"\| # \| File \| Month \|.*?(?=\n\n)", stable, s2, flags=re.S)
open(rd, "w", encoding="utf-8").write(s2)
print("seasonal sheet:", len(sea))
