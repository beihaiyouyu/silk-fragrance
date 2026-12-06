from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
BASE = os.path.dirname(os.path.abspath(__file__))
FD = "/usr/share/fonts/opentype/noto"
def serif(sz): return ImageFont.truetype(os.path.join(FD, "NotoSerifCJK-Bold.ttc"), sz)
def serif_r(sz): return ImageFont.truetype(os.path.join(FD, "NotoSerifCJK-Regular.ttc"), sz)
INK = (43, 44, 40)
W, H = 1920, 1080
mp = Image.open(os.path.join(BASE, "map.png")).convert("RGB")
# fill 16:9 from the 4:3 map: scale to width, crop a band that keeps lake + river
sc = W / mp.width
mp2 = mp.resize((W, int(mp.height * sc)))
top = int((mp2.height - H) * 0.34)
cov = mp2.crop((0, top, W, top + H)).convert("RGBA")
d = ImageDraw.Draw(cov)
# soft warm wash on the right paper side for title legibility
wash = Image.new("RGBA", (W, H), (0, 0, 0, 0))
wd = ImageDraw.Draw(wash)
wd.ellipse([W * 0.42, -H * 0.25, W * 1.15, H * 1.05], fill=(250, 246, 233, 120))
cov.alpha_composite(wash.filter(ImageFilter.GaussianBlur(90)))
d = ImageDraw.Draw(cov)
# gold inner frame
d.rectangle([26, 26, W - 26, H - 26], outline=(178, 138, 84), width=3)
d.rectangle([40, 40, W - 40, H - 40], outline=(178, 138, 84), width=1)
# title block centred on the right blank paper
def ctext(y, txt, fnt, fill, cx=1408):
    bb = d.textbbox((0, 0), txt, font=fnt)
    d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], y), txt, font=fnt, fill=fill)
ctext(300, "丝绸香", serif(215), INK)
ctext(580, "以西湖为中心 · 写杭州城", serif_r(52), (70, 74, 68))
ctext(662, "从古至今 · 三十五句", serif_r(40), (110, 106, 94))
# red seal, top-left
seal = Image.new("RGBA", (92, 300), (186, 44, 38, 255))
sd = ImageDraw.Draw(seal)
txt = "杭州丝绸香"
for j, ch in enumerate(txt):
    bb = sd.textbbox((0, 0), ch, font=serif(40))
    sd.text((46 - (bb[2] - bb[0]) / 2 - bb[0], 16 + j * 46), ch, font=serif(40), fill=(252, 248, 240))
cov.paste(seal, (64, 64), seal)
d = ImageDraw.Draw(cov)
# signature, bottom-right
cf = ImageFont.truetype(os.path.join(BASE, "fonts", "GreatVibes-Regular.ttf"), 64)
bb = d.textbbox((0, 0), "Adrian", font=cf)
d.text((W - 70 - (bb[2] - bb[0]) + 1, H - 118), "Adrian", font=cf, fill=(30, 30, 34))
d.text((W - 70 - (bb[2] - bb[0]), H - 120), "Adrian", font=cf, fill=(60, 56, 48))
cov.convert("RGB").save(os.path.join(BASE, "cover_16x9.png"))
print("saved")
