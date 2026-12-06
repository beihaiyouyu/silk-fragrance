from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, math, random
BASE = os.path.dirname(os.path.abspath(__file__))
FD = "/usr/share/fonts/opentype/noto"
def serif(sz): return ImageFont.truetype(os.path.join(FD, "NotoSerifCJK-Bold.ttc"), sz)
def serif_r(sz): return ImageFont.truetype(os.path.join(FD, "NotoSerifCJK-Regular.ttc"), sz)
W, H = 1920, 1080
random.seed(9)

# ---- backdrop: deep warm darkness, one pool of light, ghost watermark ----
bg = Image.new("RGBA", (W, H), (30, 25, 20, 255))
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse([W * 0.14, H * 0.0, W * 0.86, H * 0.94], fill=(158, 124, 76, 115))
bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(170)))
wm = Image.new("RGBA", (W, H), (0, 0, 0, 0))
wd = ImageDraw.Draw(wm)
for j, ch in enumerate("丝绸香"):
    bb = wd.textbbox((0, 0), ch, font=serif(400))
    wd.text((290 + j * 450 - bb[0], 96 - bb[1]), ch, font=serif(400), fill=(232, 210, 168, 255))
wm.putalpha(wm.getchannel("A").point(lambda v: int(v * 0.055)))
bg.alpha_composite(wm.filter(ImageFilter.GaussianBlur(3)))
d = ImageDraw.Draw(bg)

# ---- shadow ----
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(sh).rounded_rectangle([420, 566, 1520, 646], 40, fill=(0, 0, 0, 160))
bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24)))
d = ImageDraw.Draw(bg)

# ---- silk scroll body ----
Y0, Y1, X0, X1 = 430, 570, 452, 1488
body = Image.new("RGBA", (X1 - X0, Y1 - Y0), (0, 0, 0, 0))
bd = ImageDraw.Draw(body)
for yy in range(Y1 - Y0):
    p = yy / (Y1 - Y0)
    light = math.sin(p * math.pi)
    bd.line([(0, yy), (X1 - X0, yy)], fill=(int(206 + 44 * light), int(186 + 40 * light), int(152 + 32 * light), 255))
# silk weave: fine cross texture
for xx in range(0, X1 - X0, 5):
    bd.line([(xx, 0), (xx, Y1 - Y0)], fill=(255, 250, 235, 14))
for yy in range(0, Y1 - Y0, 5):
    bd.line([(0, yy), (X1 - X0, yy)], fill=(120, 100, 70, 10))
# diagonal lustre band (the silk sheen)
sheen = Image.new("RGBA", body.size, (0, 0, 0, 0))
ImageDraw.Draw(sheen).polygon([(240, 140), (620, 0), (900, 0), (520, 140)], fill=(255, 252, 240, 66))
body.alpha_composite(sheen.filter(ImageFilter.GaussianBlur(28)))
# brocade mounting bands near both ends (deep teal damask with gold diamonds)
for bx in (0, X1 - X0 - 120):
    bd.rectangle([bx, 0, bx + 120, Y1 - Y0], fill=(38, 62, 62, 255))
    for ry in range(12, Y1 - Y0, 34):
        for rx in range(bx + 14, bx + 112, 30):
            bd.polygon([(rx, ry - 7), (rx + 7, ry), (rx, ry + 7), (rx - 7, ry)], outline=(198, 158, 84, 255))
    bd.line([(bx + (120 if bx == 0 else 0), 0), (bx + (120 if bx == 0 else 0), Y1 - Y0)], fill=(198, 158, 84, 255), width=3)
# ghost of the painting inside the silk (unseen, only a breath of ink)
bb = bd.textbbox((0, 0), "西湖", font=serif(58))
bd.text((430 - bb[0], 44 - bb[1]), "西湖", font=serif(58), fill=(88, 94, 86, 34))
mask = Image.new("L", body.size, 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, X1 - X0, Y1 - Y0], 66, fill=255)
bg.paste(body, (X0, Y0), mask)
d = ImageDraw.Draw(bg)
# end discs: dark wood + gold cap (the roller ends)
for ex, sgn in ((X0, -1), (X1, 1)):
    d.ellipse([ex - 26, Y0 + 18, ex + 26, Y1 - 18], fill=(96, 62, 34, 255))
    d.ellipse([ex - 17, Y0 + 30, ex + 17, Y1 - 30], fill=(122, 82, 46, 255))
    for k in range(3, 0, -1):
        d.ellipse([ex - k * 4, 500 - k * 7, ex + k * 4, 500 + k * 7], outline=(80, 52, 26, 255), width=2)
    d.ellipse([ex - 7, 493, ex + 7, 507], fill=(206, 158, 64, 255))

# ---- a loose corner of the painting curling out ----
mp = Image.open(os.path.join(BASE, "map.png")).convert("RGB")
peek = mp.crop((600, 620, 1080, 1020)).resize((330, 275)).rotate(-6, expand=True, resample=Image.BILINEAR)
pm = Image.new("L", peek.size, 0)
ImageDraw.Draw(pm).polygon([(30, 130), (330, 74), (330, 275), (30, 275)], fill=255)
pm = pm.filter(ImageFilter.GaussianBlur(4))
psh = Image.new("RGBA", peek.size, (0, 0, 0, 110))
bg.paste(psh, (1152, 566), pm)
bg.paste(peek, (1146, 556), pm)
d = ImageDraw.Draw(bg)

# ---- crimson silk cord, knot, two tassels ----
for cx in (934, 952, 970):
    d.line([(cx, Y0 - 3), (cx, Y1 + 3)], fill=(156, 32, 34, 255), width=7)
d.ellipse([928, 454, 974, 500], fill=(170, 38, 40, 255))
d.ellipse([941, 467, 961, 487], fill=(198, 60, 60, 255))
for tx in (940, 960):
    d.rectangle([tx - 7, 498, tx + 7, 512], fill=(206, 158, 64, 255))
    for s in range(6):
        d.line([(tx - 5 + s * 2, 512), (tx - 7 + s * 2, 584)], fill=(156, 32, 34, 255), width=2)

# ---- gift tag ----
tag = Image.new("RGBA", (96, 236), (246, 240, 224, 255))
td = ImageDraw.Draw(tag)
td.rectangle([7, 7, 89, 229], outline=(186, 44, 38), width=3)
td.ellipse([40, 16, 56, 32], outline=(120, 100, 70), width=3)
for j, ch in enumerate("丝绸香"):
    bb = td.textbbox((0, 0), ch, font=serif(38))
    td.text((48 - (bb[2] - bb[0]) / 2 - bb[0], 52 + j * 52), ch, font=serif(38), fill=(43, 44, 40))
# tiny 'unopened' characters at the tag's foot
for j, ch in enumerate("未展"):
    bb = td.textbbox((0, 0), ch, font=serif_r(17))
    td.text((30 + j * 22 - bb[0], 202), ch, font=serif_r(17), fill=(186, 44, 38))
tag = tag.rotate(6, expand=True, resample=Image.BILINEAR)
bg.alpha_composite(tag, (1036, 508))
d = ImageDraw.Draw(bg)
d.line([(974, 488), (1066, 524)], fill=(156, 32, 34, 255), width=4)

# ---- gold dust + signature + vignette ----
for _ in range(42):
    x, y = random.uniform(300, 1650), random.uniform(120, 900)
    r = random.uniform(1, 3); a = random.randint(28, 110)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(234, 198, 122, a))
cf = ImageFont.truetype(os.path.join(BASE, "fonts", "GreatVibes-Regular.ttf"), 66)
bb = d.textbbox((0, 0), "Adrian", font=cf)
d.text((W - 72 - (bb[2] - bb[0]), H - 122), "Adrian", font=cf, fill=(218, 180, 108))
vig = Image.new("L", (W, H), 0)
ImageDraw.Draw(vig).ellipse([-W * 0.22, -H * 0.4, W * 1.22, H * 1.4], fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(130))
dark = Image.new("RGBA", (W, H), (8, 6, 4, 255))
dark.putalpha(vig.point(lambda v: int((255 - v) * 0.55)))
bg.alpha_composite(dark)
bg.convert("RGB").save(os.path.join(BASE, "cover_silk.png"))
print("saved")
