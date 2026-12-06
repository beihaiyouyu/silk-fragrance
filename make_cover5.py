from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, math, random
BASE = os.path.dirname(os.path.abspath(__file__))
FD = "/usr/share/fonts/opentype/noto"
def serif(sz): return ImageFont.truetype(os.path.join(FD, "NotoSerifCJK-Bold.ttc"), sz)
W, H = 1920, 1080
random.seed(9)

# ---- backdrop ----
bg = Image.new("RGBA", (W, H), (30, 25, 20, 255))
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse([W * 0.12, H * 0.0, W * 0.88, H * 0.96], fill=(158, 124, 76, 112))
bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(170)))
wm = Image.new("RGBA", (W, H), (0, 0, 0, 0))
wd = ImageDraw.Draw(wm)
for j, ch in enumerate("丝绸香"):
    bb = wd.textbbox((0, 0), ch, font=serif(400))
    wd.text((290 + j * 450 - bb[0], 96 - bb[1]), ch, font=serif(400), fill=(232, 210, 168, 255))
wm.putalpha(wm.getchannel("A").point(lambda v: int(v * 0.05)))
bg.alpha_composite(wm.filter(ImageFilter.GaussianBlur(3)))
d = ImageDraw.Draw(bg)

Y0, Y1 = 218, 862            # scroll height
RL, RR = 566, 1354           # roller centres (left / right)
RW = 168                     # roll (wrapped silk) width around each roller

# ---- shadow ----
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(sh).rounded_rectangle([RL - 130, Y1 + 26, RR + 130, Y1 + 74], 26, fill=(0, 0, 0, 150))
bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
d = ImageDraw.Draw(bg)

# ---- the revealed sliver of painting between the rolls ----
mp = Image.open(os.path.join(BASE, "map.png")).convert("RGB")
sliver = mp.crop((560, 470, 1180, 1110)).resize((RR - RL - RW + 24, Y1 - Y0))
bg.paste(sliver, (RL + RW // 2 - 12, Y0))
d = ImageDraw.Draw(bg)
# curl shading where the painting disappears into each roll
for sgn, ex in ((-1, RL + RW // 2 - 12), (1, RR - RW // 2 + 12)):
    for k in range(26):
        a = int(120 * (1 - k / 26) ** 2)
        x = ex + sgn * k
        d.line([(x, Y0), (x, Y1)], fill=(40, 34, 26, a))

def draw_roll(cx):
    """A rolled silk mass around a vertical wooden roller."""
    x0, x1 = cx - RW // 2, cx + RW // 2
    roll = Image.new("RGBA", (RW, Y1 - Y0), (0, 0, 0, 0))
    rd = ImageDraw.Draw(roll)
    for xx in range(RW):
        p = xx / RW
        light = math.sin(p * math.pi)
        rd.line([(xx, 0), (xx, Y1 - Y0)], fill=(int(198 + 48 * light), int(178 + 44 * light), int(144 + 36 * light), 255))
    for yy in range(0, Y1 - Y0, 5):
        rd.line([(0, yy), (RW, yy)], fill=(255, 250, 235, 12))
    # spiral wraps: soft horizontal bands of shadow (the rolled layers)
    for k in range(5):
        yy = 60 + k * 130
        rd.line([(6, yy), (RW - 6, yy)], fill=(120, 100, 70, 26), width=7)
    sheen = Image.new("RGBA", roll.size, (0, 0, 0, 0))
    ImageDraw.Draw(sheen).polygon([(58, 0), (98, 0), (74, Y1 - Y0), (34, Y1 - Y0)], fill=(255, 252, 240, 55))
    roll.alpha_composite(sheen.filter(ImageFilter.GaussianBlur(14)))
    m = Image.new("L", roll.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, RW, Y1 - Y0], 26, fill=255)
    bg.paste(roll, (x0, Y0), m)
    dd = ImageDraw.Draw(bg)
    # brocade collar at the top of the roll
    dd.rounded_rectangle([x0 + 8, Y0 + 6, x1 - 8, Y0 + 74], 14, fill=(38, 62, 62, 255))
    for ry in range(Y0 + 24, Y0 + 66, 22):
        for rx in range(x0 + 24, x1 - 16, 26):
            dd.polygon([(rx, ry - 6), (rx + 6, ry), (rx, ry + 6), (rx - 6, ry)], outline=(198, 158, 84, 255))
    # the wooden roller rod + gold finials
    dd.rounded_rectangle([cx - 15, Y0 - 34, cx + 15, Y1 + 34], 12, fill=(104, 68, 38, 255))
    dd.line([(cx - 5, Y0 - 22), (cx - 5, Y1 + 22)], fill=(146, 104, 60, 255), width=4)
    for fy in (Y0 - 46, Y1 + 46):
        dd.ellipse([cx - 13, fy - 13, cx + 13, fy + 13], fill=(206, 158, 64, 255))
        dd.ellipse([cx - 6, fy - 6, cx + 6, fy + 6], fill=(164, 120, 44, 255))
    return dd

d = draw_roll(RL)
d = draw_roll(RR)

# ---- crimson cord around the right roll + tassels ----
TY = 470
for yy in (TY, TY + 15, TY + 30):
    d.line([(RR - RW // 2 - 4, yy), (RR + RW // 2 + 4, yy)], fill=(156, 32, 34, 255), width=7)
d.ellipse([RR - 24, TY - 12, RR + 24, TY + 42], fill=(170, 38, 40, 255))
d.ellipse([RR - 11, TY + 2, RR + 11, TY + 28], fill=(198, 60, 60, 255))
for tx in (RR - 12, RR + 12):
    d.rectangle([tx - 7, TY + 40, tx + 7, TY + 54], fill=(206, 158, 64, 255))
    for s in range(6):
        d.line([(tx - 5 + s * 2, TY + 54), (tx - 7 + s * 2, TY + 118)], fill=(156, 32, 34, 255), width=2)

# ---- gift tag with the signature, hanging off the right roll ----
tag = Image.new("RGBA", (330, 168), (246, 240, 224, 255))
td = ImageDraw.Draw(tag)
td.rectangle([8, 8, 322, 160], outline=(186, 44, 38), width=3)
td.ellipse([18, 66, 42, 90], outline=(120, 100, 70), width=4)
cf = ImageFont.truetype(os.path.join(BASE, "fonts", "GreatVibes-Regular.ttf"), 74)
bb = td.textbbox((0, 0), "Adrian", font=cf)
td.text((178 - (bb[2] - bb[0]) / 2 - bb[0], 84 - (bb[3] - bb[1]) / 2 - bb[1]), "Adrian", font=cf, fill=(52, 48, 42))
tag = tag.rotate(-6, expand=True, resample=Image.BILINEAR)
bg.alpha_composite(tag, (1452, 560))
d = ImageDraw.Draw(bg)
d.line([(RR + 18, TY + 14), (1486, 616)], fill=(156, 32, 34, 255), width=4)
d.line([(RR + 10, TY + 30), (1484, 636)], fill=(156, 32, 34, 255), width=3)

# ---- title seal stamped on the painting itself, lower-left of the sliver ----
seal = Image.new("RGBA", (70, 190), (186, 44, 38, 255))
sd = ImageDraw.Draw(seal)
for j, ch in enumerate("丝绸香"):
    bb = sd.textbbox((0, 0), ch, font=serif(36))
    sd.text((35 - (bb[2] - bb[0]) / 2 - bb[0], 14 + j * 56), ch, font=serif(36), fill=(252, 248, 240))
bg.alpha_composite(seal.rotate(-4, expand=True, resample=Image.BILINEAR), (RL + RW // 2 + 26, Y1 - 226))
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
bg.convert("RGB").save(os.path.join(BASE, "cover_silk_lr.png"))
print("saved")
