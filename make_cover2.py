from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, math, random
BASE = os.path.dirname(os.path.abspath(__file__))
FD = "/usr/share/fonts/opentype/noto"
def serif(sz): return ImageFont.truetype(os.path.join(FD, "NotoSerifCJK-Bold.ttc"), sz)
def serif_r(sz): return ImageFont.truetype(os.path.join(FD, "NotoSerifCJK-Regular.ttc"), sz)
W, H = 1920, 1080
random.seed(4)

# ---- dark gift-table backdrop with a warm pool of light ----
bg = Image.new("RGBA", (W, H), (34, 28, 22, 255))
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([W * 0.16, H * 0.02, W * 0.84, H * 0.92], fill=(150, 118, 74, 120))
bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(160)))
d = ImageDraw.Draw(bg)
# giant ghost title, barely there (mystery)
for j, ch in enumerate("丝绸香"):
    bb = d.textbbox((0, 0), ch, font=serif(430))
    d.text((250 + j * 470 - bb[0], 120 - bb[1]), ch, font=serif(430), fill=(226, 205, 165, 16))
d = ImageDraw.Draw(bg)

# ---- shadow under the scroll ----
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(sh).rounded_rectangle([400, 560, 1540, 640], 40, fill=(0, 0, 0, 150))
bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26)))
d = ImageDraw.Draw(bg)

# ---- the closed scroll (a gift, unopened) ----
Y0, Y1 = 428, 572          # roll body
X0, X1 = 452, 1488
# rolled paper body with cylindrical shading
for yy in range(Y0, Y1):
    p = (yy - Y0) / (Y1 - Y0)
    light = math.sin(p * math.pi)          # 0 at edges, 1 mid
    r = int(196 + 42 * light); g = int(178 + 38 * light); b = int(146 + 30 * light)
    d.line([(X0, yy), (X1, yy)], fill=(r, g, b, 255))
d.rounded_rectangle([X0, Y0, X1, Y1], 70, outline=(120, 100, 70, 255), width=2)
# faint ink ghost on the paper: the painting is inside, unseen
bb = d.textbbox((0, 0), "西湖", font=serif(64))
d.text((700 - bb[0], 468 - bb[1]), "西湖", font=serif(64), fill=(90, 96, 88, 36))
# spiral end grain (right side = the rolled edge)
for k in range(6, 0, -1):
    d.ellipse([X1 - 16 - k * 3, 500 - k * 9, X1 - 16 + k * 3, 500 + k * 9], outline=(140, 118, 84, 255), width=2)
# wooden finials both ends
for fx in (X0 - 34, X1 + 34):
    d.rounded_rectangle([min(fx, fx + 6) - 14, Y0 - 26, max(fx, fx + 6) + 14, Y1 + 26], 16, fill=(92, 58, 32, 255))
    d.line([(fx - 4, Y0 - 14), (fx - 4, Y1 + 14)], fill=(128, 88, 50, 255), width=4)
    d.ellipse([fx - 12, Y0 - 38, fx + 12, Y0 - 14], fill=(196, 150, 60, 255))
    d.ellipse([fx - 12, Y1 + 14, fx + 12, Y1 + 38], fill=(196, 150, 60, 255))

# a corner of the painting peeking out from under the roll
mp = Image.open(os.path.join(BASE, "map.png")).convert("RGB")
peek = mp.crop((620, 640, 1060, 1000)).resize((300, 245)).rotate(-7, expand=True, resample=Image.BILINEAR)
mask = Image.new("L", peek.size, 0)
ImageDraw.Draw(mask).polygon([(0, 150), (300, 96), (300, 245), (0, 245)], fill=255)
bg.paste(peek, (1128, 512), mask)
d = ImageDraw.Draw(bg)
d.line([(1128, 586), (1420, 540)], fill=(110, 92, 62, 255), width=3)

# ---- crimson gift cord + knot + tassels ----
for cx in (928, 946, 964):
    d.line([(cx, Y0 - 4), (cx, Y1 + 4)], fill=(158, 34, 36, 255), width=7)
d.ellipse([922, 452, 972, 502], fill=(172, 40, 42, 255))
d.ellipse([936, 466, 958, 488], fill=(196, 58, 58, 255))
for tx in (938, 956):  # tassels
    for s in range(7):
        d.line([(tx + s * 2 - 6, 500), (tx + s * 2 - 9, 588)], fill=(158, 34, 36, 255), width=2)
    d.rectangle([tx - 8, 492, tx + 8, 506], fill=(196, 150, 60, 255))

# ---- hanging gift tag with the title ----
tag = Image.new("RGBA", (96, 236), (244, 238, 222, 255))
td = ImageDraw.Draw(tag)
td.rectangle([7, 7, 89, 229], outline=(186, 44, 38), width=3)
td.ellipse([40, 16, 56, 32], outline=(120, 100, 70), width=3)
for j, ch in enumerate("丝绸香"):
    bb = td.textbbox((0, 0), ch, font=serif(38))
    td.text((48 - (bb[2] - bb[0]) / 2 - bb[0], 52 + j * 52), ch, font=serif(38), fill=(43, 44, 40))
tag = tag.rotate(6, expand=True, resample=Image.BILINEAR)
bg.alpha_composite(tag, (1030, 512))
d = ImageDraw.Draw(bg)
d.line([(972, 486), (1062, 528)], fill=(158, 34, 36, 255), width=4)

# ---- 'unopened' seal ----
seal = Image.new("RGBA", (86, 86), (186, 44, 38, 255))
sd = ImageDraw.Draw(seal)
for j, ch in enumerate("未展"):
    bb = sd.textbbox((0, 0), ch, font=serif(30))
    sd.text((43 - (bb[2] - bb[0]) / 2 - bb[0], 8 + j * 36), ch, font=serif(30), fill=(252, 248, 240))
bg.alpha_composite(seal.rotate(-8, expand=True, resample=Image.BILINEAR), (1150, 700))
d = ImageDraw.Draw(bg)

# ---- gold dust in the light ----
for _ in range(46):
    x, y = random.uniform(300, 1650), random.uniform(120, 900)
    r = random.uniform(1, 3.2); a = random.randint(30, 120)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(232, 196, 120, a))
# signature in gold script
cf = ImageFont.truetype(os.path.join(BASE, "fonts", "GreatVibes-Regular.ttf"), 66)
bb = d.textbbox((0, 0), "Adrian", font=cf)
d.text((W - 72 - (bb[2] - bb[0]), H - 122), "Adrian", font=cf, fill=(216, 178, 106))
# vignette
vig = Image.new("L", (W, H), 0)
ImageDraw.Draw(vig).ellipse([-W * 0.22, -H * 0.4, W * 1.22, H * 1.4], fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(130))
dark = Image.new("RGBA", (W, H), (8, 6, 4, 255))
dark.putalpha(vig.point(lambda v: int((255 - v) * 0.55)))
bg.alpha_composite(dark)
bg.convert("RGB").save(os.path.join(BASE, "cover_scroll.png"))
print("saved")
