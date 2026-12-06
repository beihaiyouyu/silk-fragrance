from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, math, random
BASE = os.path.dirname(os.path.abspath(__file__))
FD = "/usr/share/fonts/opentype/noto"
def serif(sz): return ImageFont.truetype(os.path.join(FD, "NotoSerifCJK-Bold.ttc"), sz)
def serif_r(sz): return ImageFont.truetype(os.path.join(FD, "NotoSerifCJK-Regular.ttc"), sz)
W, H = 1920, 1080
random.seed(9)

# ---- backdrop ----
bg = Image.new("RGBA", (W, H), (30, 25, 20, 255))
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse([W * 0.2, H * 0.0, W * 0.8, H * 0.96], fill=(158, 124, 76, 110))
bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(170)))
wm = Image.new("RGBA", (W, H), (0, 0, 0, 0))
wd = ImageDraw.Draw(wm)
for j, ch in enumerate("丝绸香"):
    bb = wd.textbbox((0, 0), ch, font=serif(400))
    wd.text((290 + j * 450 - bb[0], 96 - bb[1]), ch, font=serif(400), fill=(232, 210, 168, 255))
wm.putalpha(wm.getchannel("A").point(lambda v: int(v * 0.05)))
bg.alpha_composite(wm.filter(ImageFilter.GaussianBlur(3)))
d = ImageDraw.Draw(bg)

CX = 905                      # scroll centre x
SW = 176                      # scroll width
X0, X1 = CX - SW // 2, CX + SW // 2
Y0, Y1 = 118, 872             # silk body top/bottom

# ---- shadow ----
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(sh).rounded_rectangle([X0 - 60, Y1 + 66, X1 + 130, Y1 + 118], 30, fill=(0, 0, 0, 150))
bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
d = ImageDraw.Draw(bg)

# ---- hanging cord loop at the top ----
d.arc([CX - 58, 26, CX + 58, 150], 180, 360, fill=(150, 116, 62, 255), width=7)
d.arc([CX - 44, 40, CX + 44, 150], 180, 360, fill=(120, 90, 46, 255), width=4)

# ---- silk body (vertical cylinder shading across x) ----
body = Image.new("RGBA", (SW, Y1 - Y0), (0, 0, 0, 0))
bd = ImageDraw.Draw(body)
for xx in range(SW):
    p = xx / SW
    light = math.sin(p * math.pi)
    bd.line([(xx, 0), (xx, Y1 - Y0)], fill=(int(204 + 46 * light), int(184 + 42 * light), int(150 + 34 * light), 255))
for yy in range(0, Y1 - Y0, 5):
    bd.line([(0, yy), (SW, yy)], fill=(255, 250, 235, 13))
for xx in range(0, SW, 5):
    bd.line([(xx, 0), (xx, Y1 - Y0)], fill=(120, 100, 70, 9))
sheen = Image.new("RGBA", body.size, (0, 0, 0, 0))
ImageDraw.Draw(sheen).polygon([(52, 0), (96, 0), (66, Y1 - Y0), (22, Y1 - Y0)], fill=(255, 252, 240, 60))
body.alpha_composite(sheen.filter(ImageFilter.GaussianBlur(16)))
bd = ImageDraw.Draw(body)
# brocade bands top & bottom (teal damask, gold diamonds)
for by in (0, Y1 - Y0 - 108):
    bd.rectangle([0, by, SW, by + 108], fill=(38, 62, 62, 255))
    for ry in range(by + 16, by + 100, 30):
        for rx in range(16, SW - 6, 30):
            bd.polygon([(rx, ry - 7), (rx + 7, ry), (rx, ry + 7), (rx - 7, ry)], outline=(198, 158, 84, 255))
    edge = by + 108 if by == 0 else by
    bd.line([(0, edge), (SW, edge)], fill=(198, 158, 84, 255), width=3)
# ghost ink down the silk: the painting breathes inside, unseen
for j, ch in enumerate("西湖"):
    bb = bd.textbbox((0, 0), ch, font=serif(52))
    bd.text((SW / 2 - (bb[2] - bb[0]) / 2 - bb[0], 300 + j * 74 - bb[1]), ch, font=serif(52), fill=(88, 94, 86, 32))
mask = Image.new("L", body.size, 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, SW, Y1 - Y0], 30, fill=255)
bg.paste(body, (X0, Y0), mask)
d = ImageDraw.Draw(bg)

# ---- bottom roller rod with gold finials ----
RY = Y1 + 26
d.rounded_rectangle([X0 - 52, RY - 17, X1 + 52, RY + 17], 16, fill=(96, 62, 34, 255))
d.line([(X0 - 40, RY - 6), (X1 + 40, RY - 6)], fill=(140, 100, 58, 255), width=4)
for fx in (X0 - 66, X1 + 66):
    d.ellipse([fx - 17, RY - 17, fx + 17, RY + 17], fill=(206, 158, 64, 255))
    d.ellipse([fx - 8, RY - 8, fx + 8, RY + 8], fill=(164, 120, 44, 255))

# ---- crimson cord tied at the upper third + tassels ----
TY = 356
for yy in (TY, TY + 15, TY + 30):
    d.line([(X0 - 5, yy), (X1 + 5, yy)], fill=(156, 32, 34, 255), width=7)
d.ellipse([CX - 24, TY - 12, CX + 24, TY + 42], fill=(170, 38, 40, 255))
d.ellipse([CX - 11, TY + 2, CX + 11, TY + 28], fill=(198, 60, 60, 255))
for tx in (CX - 12, CX + 12):
    d.rectangle([tx - 7, TY + 40, tx + 7, TY + 54], fill=(206, 158, 64, 255))
    for s in range(6):
        d.line([(tx - 5 + s * 2, TY + 54), (tx - 7 + s * 2, TY + 118)], fill=(156, 32, 34, 255), width=2)

# ---- gift tag carrying the signature ----
tag = Image.new("RGBA", (330, 168), (246, 240, 224, 255))
td = ImageDraw.Draw(tag)
td.rectangle([8, 8, 322, 160], outline=(186, 44, 38), width=3)
td.ellipse([18, 66, 42, 90], outline=(120, 100, 70), width=4)
cf = ImageFont.truetype(os.path.join(BASE, "fonts", "GreatVibes-Regular.ttf"), 74)
bb = td.textbbox((0, 0), "Adrian", font=cf)
td.text((178 - (bb[2] - bb[0]) / 2 - bb[0], 84 - (bb[3] - bb[1]) / 2 - bb[1]), "Adrian", font=cf, fill=(52, 48, 42))
tag = tag.rotate(-5, expand=True, resample=Image.BILINEAR)
bg.alpha_composite(tag, (1096, 402))
d = ImageDraw.Draw(bg)
d.line([(CX + 20, TY + 16), (1124, 452)], fill=(156, 32, 34, 255), width=4)
d.line([(CX + 8, TY + 30), (1120, 470)], fill=(156, 32, 34, 255), width=3)

# ---- small red seal with the title, low left of the scroll ----
seal = Image.new("RGBA", (70, 190), (186, 44, 38, 255))
sd = ImageDraw.Draw(seal)
for j, ch in enumerate("丝绸香"):
    bb = sd.textbbox((0, 0), ch, font=serif(36))
    sd.text((35 - (bb[2] - bb[0]) / 2 - bb[0], 14 + j * 56), ch, font=serif(36), fill=(252, 248, 240))
bg.alpha_composite(seal.rotate(5, expand=True, resample=Image.BILINEAR), (618, 690))
d = ImageDraw.Draw(bg)

# ---- gold dust + vignette ----
for _ in range(42):
    x, y = random.uniform(240, 1700), random.uniform(100, 940)
    r = random.uniform(1, 3); a = random.randint(28, 110)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(234, 198, 122, a))
vig = Image.new("L", (W, H), 0)
ImageDraw.Draw(vig).ellipse([-W * 0.22, -H * 0.4, W * 1.22, H * 1.4], fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(130))
dark = Image.new("RGBA", (W, H), (8, 6, 4, 255))
dark.putalpha(vig.point(lambda v: int((255 - v) * 0.55)))
bg.alpha_composite(dark)
bg.convert("RGB").save(os.path.join(BASE, "cover_silk_v.png"))
print("saved")
