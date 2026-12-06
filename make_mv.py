# -*- coding: utf-8 -*-
"""Hangzhou poem-song code MV: one illustrated map, camera travels stop to stop.
Style follows the user's reference: rice-paper map, ink-green mountains, pale-blue
water, red seal top-left, vertical poem-phrase title right, era timeline bottom,
mini-map inset bottom-left. Audio is the user's song; scenes follow the sung order.
Canvas 1920x824 (21:9), 25fps."""
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

random.seed(42)
W, H, FPS = 1920, 824, 25
DUR = 248.36
MW, MH = 3200, 2400  # world size
BASE = os.path.dirname(os.path.abspath(__file__))

SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
SERIF_R = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"
SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

_FCACHE = {}
def _font(path, size):
    if (path, size) in _FCACHE:
        return _FCACHE[(path, size)]
    # pick the SC face inside the TTC (fontTools cmap check), fallback index 0
    try:
        from fontTools.ttLib import TTCollection
        ttc = TTCollection(path)
        for i, f in enumerate(ttc.fonts):
            cmap = f.getBestCmap()
            if ord("丝") in cmap and ord("绸") in cmap and ord("乡") in cmap:
                f = ImageFont.truetype(path, size, index=i)
                _FCACHE[(path, size)] = f
                return f
    except Exception:
        pass
    f = ImageFont.truetype(path, size)
    _FCACHE[(path, size)] = f
    return f

def serif(size): return _font(SERIF, size)
def serif_r(size): return _font(SERIF_R, size)
def sans(size): return _font(SANS, size)

INK = (43, 48, 44)
PAPER = (238, 231, 213)

# ---------------------------------------------------------------- world map
def ridge(d, y_base, amp, x0, x1, color, seed, jag=26, depth=340):
    rnd = random.Random(seed)
    pts = []
    x = x0
    while x < x1:
        pts.append((x, y_base - abs(rnd.gauss(amp, amp * 0.45))))
        x += rnd.randint(jag, jag * 2)
    pts.append((x1, y_base - amp * 0.4))
    for _ in range(3):  # round the peaks: moving-average the ridge line
        ys = [p[1] for p in pts]
        pts = [(px, (ys[max(0, j - 1)] + ys[j] * 2 + ys[min(len(ys) - 1, j + 1)]) / 4) for j, (px, _) in enumerate(pts)]
    base = [(px, py + depth) for (px, py) in reversed(pts)]
    d.polygon(pts + base, fill=color)

def build_map():
    m = Image.new("RGB", (MW, MH), PAPER)
    d = ImageDraw.Draw(m, "RGBA")
    # paper blotches
    rnd = random.Random(7)
    for _ in range(500):
        x, y = rnd.uniform(0, MW), rnd.uniform(0, MH)
        r = rnd.uniform(20, 130)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(226, 216, 192, rnd.randint(10, 30)))
    # city texture (east + north-east): tiny house glyphs
    for gx in range(1560, 3120, 38):
        for gy in range(120, 1560, 34):
            ramp = min(0.85, 0.18 + (gx - 1560) / 1400)
            if rnd.random() < ramp:
                c = (221, 213, 194, 255)
                d.rectangle([gx, gy + 6, gx + 10, gy + 14], fill=c)
                d.polygon([(gx - 2, gy + 7), (gx + 5, gy), (gx + 12, gy + 7)], fill=(214, 204, 182, 255))
    # mountains: far to near, west massif + south band
    greens = [(172, 188, 164), (150, 172, 148), (126, 156, 130), (104, 138, 114), (86, 120, 98)]
    alphas = [105, 120, 140, 165, 195]
    for i, g in enumerate(greens):
        ridge(d, 430 + i * 95, 300 - i * 26, -50, 1640, g + (alphas[i],), 100 + i, depth=330 + i * 30)
        ridge(d, 1520 + i * 62, 250 - i * 20, -50, 1760, g + (alphas[i],), 200 + i, depth=300 + i * 30)
        ridge(d, 2060 + i * 42, 190 - i * 16, 1500, 3250, g + (alphas[i] - 15,), 300 + i, depth=260 + i * 26)
    # mist bands
    for _ in range(52):
        x, y = rnd.uniform(0, 1700), rnd.uniform(200, 1900)
        wdt = rnd.uniform(260, 700)
        d.ellipse([x, y, x + wdt, y + rnd.uniform(16, 38)], fill=(247, 246, 238, 24))
    # --- Qiantang river: wide band across the south, big bend
    river = [(120, 2130), (700, 2060), (1250, 2050), (1750, 2000), (2100, 1880),
             (2450, 1760), (2900, 1720), (3250, 1760), (3250, 2050), (2850, 1990),
             (2400, 2030), (2050, 2160), (1600, 2290), (900, 2330), (300, 2380), (120, 2330)]
    d.polygon(river, fill=(158, 193, 204))
    # Grand Canal: vertical band in the east
    d.polygon([(2032, -10), (2086, -10), (2140, 700), (2180, 1300), (2240, 1560),
               (2190, 1580), (2110, 1320), (2050, 720)], fill=(163, 196, 206))
    # Xixi wetlands ponds (west)
    for (x, y, r) in [(430, 740, 90), (520, 820, 60), (350, 850, 55), (470, 660, 48)]:
        d.ellipse([x - r, y - r * 0.62, x + r, y + r * 0.62], fill=(165, 198, 202))
    # Longjing tea field
    d.rounded_rectangle([560, 1140, 860, 1310], 60, fill=(128, 168, 96))
    for i in range(46):
        x, y = rnd.uniform(580, 840), rnd.uniform(1160, 1290)
        d.ellipse([x, y, x + 9, y + 7], fill=(96, 142, 70))
    # Nine-creeks stream: wavy line from hills to the river
    pts = []
    for k in range(41):
        t = k / 40
        pts.append((830 + 130 * math.sin(t * 9.0) * (1 - t * 0.4) + 60 * t, 1450 + t * 560))
    d.line(pts, fill=(158, 193, 204), width=17)
    d.line(pts, fill=(190, 216, 222), width=7)
    # --- West Lake blob
    lake = [(700, 700), (860, 620), (1120, 590), (1360, 640), (1500, 760),
            (1520, 980), (1460, 1180), (1300, 1330), (1050, 1360), (830, 1280),
            (690, 1080), (660, 860)]
    d.polygon(lake, fill=(159, 197, 204))
    d.line(lake + [lake[0]], fill=(140, 178, 186), width=4)
    # islands: Gushan (NW), lake-heart pavilion isle, Xiaoyingzhou (S)
    d.ellipse([800, 690, 1010, 790], fill=(134, 168, 110))
    d.ellipse([1005, 950, 1125, 1030], fill=(140, 172, 114))
    d.ellipse([1030, 1130, 1200, 1225], fill=(140, 172, 114))
    # causeways: Su (west, vertical) + Bai (north)
    d.line([(735, 760), (760, 1000), (800, 1260)], fill=(146, 176, 118), width=15)
    d.line([(790, 700), (1080, 655), (1445, 690)], fill=(146, 176, 118), width=13)
    for k in range(9):  # causeway trees
        t = k / 8
        x, y = 735 + 65 * t + 8 * math.sin(t * 9), 770 + 490 * t
        d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=(104, 148, 88))
        x2 = 800 + 640 * t
        d.ellipse([x2 - 11, 668 + 26 * math.sin(t * 3.1) - 11, x2 + 11, 668 + 26 * math.sin(t * 3.1) + 11], fill=(104, 148, 88))
    # big faint water names
    f = serif(168)
    d.text((868, 905), "西 湖", font=f, fill=(96, 128, 140, 66))
    f2 = serif(120)
    d.text((1750, 1995), "钱 塘 江", font=f2, fill=(96, 128, 140, 80))
    # place markers + labels
    for name, (x, y) in PLACES.items():
        d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=(186, 52, 44))
        d.text((x + 16, y - 13), name, font=sans(25), fill=(70, 66, 58))
    return m

PLACES = {
    "良渚古城": (520, 300), "西溪湿地": (440, 770), "灵隐寺": (770, 835),
    "法喜寺": (690, 960), "马家坞": (545, 1095), "龙井村": (700, 1225),
    "虎跑寺": (905, 1335), "济公殿": (985, 1395), "九溪": (880, 1560),
    "孤山": (905, 735), "西泠桥": (745, 705), "白堤": (1100, 640),
    "断桥残雪": (1470, 700), "苏堤": (790, 1010), "湖心亭": (1065, 985),
    "三潭印月": (1115, 1175), "长桥": (1415, 1170), "湖滨": (1565, 950),
    "胡雪岩故居": (1690, 1130), "南宋古都": (1920, 1300), "净慈寺": (1085, 1420),
    "雷峰塔": (1200, 1395), "钱江两岸": (2300, 1815), "杭州奥体中心": (2380, 2010),
    "钱塘区": (2680, 1705), "京杭大运河": (2115, 620),
}

# ---------------------------------------------------------------- stops
# (t0, t1, cx, cy, view_w, seal, title, era, icon, night)
STOPS = [
    (0.0,   25.0,  1500, 1180, 3250, "", "", 0.0, "maintitle", False),
    (25.0,  31.4,  520,  300,  1250, "良渚古城", "良渚造就古文明", 0.02, "jade", False),
    (31.4,  34.4,  1920, 1300, 1550, "南宋古都", "南宋瓷画古流洋", 0.34, "porcelain", False),
    (34.4,  37.4,  2115, 620,  1550, "京杭大运河", "吴越文化京航运", 0.30, "barge", False),
    (37.4,  40.4,  770,  835,  1100, "灵隐寺", "古刹灵隐香火旺", 0.42, "incense", False),
    (40.4,  44.3,  690,  960,  1050, "法喜寺", "法喜可求姻缘香", 0.44, "knot", False),
    (44.3,  47.3,  905,  1335, 1100, "虎跑寺", "弘一出家虎跑寺", 0.47, "monk", False),
    (47.3,  50.3,  985,  1395, 1100, "济公殿", "疯癫和尚此涅槃", 0.47, "lotus", False),
    (50.3,  53.3,  905,  735,  1150, "孤山", "文人骚客诗篇作", 0.40, "plum", False),
    (53.3,  60.0,  790,  1010, 1250, "苏堤", "流芳百世苏美杭", 0.38, "willow", False),
    (60.0,  67.0,  1690, 1130, 1450, "胡雪岩故居", "红顶商人抄满门", 0.62, "hat", False),
    (67.0,  74.0,  545,  1095, 1250, "马家坞", "马家坞观日落黄", 0.80, "sunset", False),
    (74.0,  81.5,  1565, 950,  1450, "湖滨", "西子湖畔人山海", 0.85, "crowd", False),
    (81.5,  87.0,  1100, 640,  1450, "白堤", "随处可见长焦距", 0.86, "lens", False),
    (87.0,  92.5,  1115, 1175, 1200, "三潭印月", "定格美人画天仙", 0.87, "moonstones", False),
    (92.5,  97.5,  1470, 700,  1200, "断桥残雪", "断桥不断水长流", 0.50, "bridge", False),
    (97.5,  101.0, 1100, 640,  1350, "白堤", "绿柳长廊阴柔美", 0.50, "willow", False),
    (101.0, 105.4, 1470, 700,  1250, "断桥", "白蛇许仙桥相遇", 0.50, "bridgefigures", False),
    (105.4, 108.4, 1415, 1170, 1200, "长桥", "梁祝为此雨化蝶", 0.48, "butterflies", False),
    (108.4, 111.4, 1065, 985,  1300, "西湖西子", "范蠡西施钟有情", 0.18, "boatcouple", False),
    (111.4, 114.5, 1200, 1395, 1200, "雷峰塔", "千百年来重生聚", 0.50, "pagoda", False),
    (114.5, 118.7, 1085, 1420, 1200, "净慈寺", "聚散无常空如喜", 0.52, "bell", False),
    (118.7, 121.7, 1065, 985,  1150, "湖心亭", "人生难忘三两事", 0.55, "pavilion", False),
    (121.7, 124.7, 1470, 700,  1750, "断桥", "跨越断桥心意空", 0.60, "bridgefigures", False),
    (124.7, 128.7, 745,  705,  1150, "西泠桥", "西泠桥望人间情", 0.58, "bridgefigures", False),
    (128.7, 131.7, 440,  770,  1250, "西溪湿地", "西溪湿地原生态", 0.90, "reeds", False),
    (131.7, 134.7, 880,  1560, 1250, "九溪", "九溪烟雨细水流", 0.90, "rain", False),
    (134.7, 137.7, 700,  1225, 1150, "龙井村", "龙井村茶满山香", 0.88, "teacup", False),
    (137.7, 140.7, 1750, 2030, 1950, "钱塘江", "鸟瞰钱江江似龙", 0.93, "waves", False),
    (140.7, 143.7, 2200, 1840, 2200, "钱江新城", "日月交晖接应龙", 0.94, "sunmooncity", False),
    (143.7, 147.7, 2300, 1815, 1750, "钱江两岸", "钱江两岸光影秀", 0.97, "skyline", True),
    (147.7, 150.7, 2380, 2010, 1550, "杭州奥体中心", "亚运起风助推航", 0.98, "stadium", False),
    (150.7, 153.7, 2680, 1705, 1650, "钱塘区", "钱塘一线经贸起", 0.98, "ship", False),
    (153.7, 156.7, 2050, 1650, 2150, "杭州城", "浪漫禅意绵延城", 0.99, "citydusk", False),
    (156.7, 160.7, 1500, 1150, 2450, "西湖文化景观", "人文底蕴地杰灵", 0.99, "scroll", False),
    (160.7, 168.7, 1750, 2030, 1950, "钱塘江", "鸟瞰钱江江似龙", 1.0, "waves", True),
    (168.7, 183.1, 2200, 1840, 2050, "钱江新城", "日月交晖接应龙", 1.0, "sunmooncity", True),
    (183.1, 197.4, 2380, 2010, 1550, "杭州奥体中心", "亚运起风助推航", 1.0, "stadium", True),
    (197.4, 200.4, 2050, 1650, 2050, "杭州城", "浪漫禅意绵延城", 1.0, "skyline", True),
    (200.4, 213.8, 1065, 985,  1500, "吾乡", "文人归属似二乡", 1.0, "moonboat", False),
    (213.8, 248.36, 1600, 1200, 3300, "", "", 1.0, "outro", False),
]

def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)

def camera_at(t):
    """returns (cx, cy, view_w, stop_index, local_p)"""
    for i, s in enumerate(STOPS):
        if s[0] <= t < s[1] or (i == len(STOPS) - 1 and t >= s[0]):
            p = (t - s[0]) / max(0.01, s[1] - s[0])
            if i == 0:
                return s[2], s[3], s[4], i, p
            prev = STOPS[i - 1]
            b = smooth(p / 0.42)
            cx = prev[2] + (s[2] - prev[2]) * b
            cy = prev[3] + (s[3] - prev[3]) * b
            vw = prev[4] + (s[4] - prev[4]) * b
            vw *= (1 - 0.07 * smooth(p))  # gentle push-in while holding
            return cx, cy, vw, i, p
    s = STOPS[-1]
    return s[2], s[3], s[4], len(STOPS) - 1, 1.0

def era_at(t):
    for i, s in enumerate(STOPS):
        if s[0] <= t < s[1] or (i == len(STOPS) - 1 and t >= s[0]):
            if i == 0:
                return s[7]
            p = (t - s[0]) / max(0.01, s[1] - s[0])
            return STOPS[i - 1][7] + (s[7] - STOPS[i - 1][7]) * smooth(p / 0.42)
    return 1.0

# ---------------------------------------------------------------- icons (screen space)
def draw_icon(d, kind, x, y, k, t, ov):
    """x,y = anchor screen pos; k = size scale (~1.0-2.2); ov = overlay draw for glows."""
    u = 52 * k  # base unit
    if kind == "jade":
        d.rounded_rectangle([x - u, y - u * 0.8, x + u, y + u * 0.8], 8 * k, outline=(96, 116, 96), width=max(2, int(7 * k)))
        d.ellipse([x - u * 0.52, y - u * 0.42, x + u * 0.52, y + u * 0.42], outline=(96, 116, 96), width=max(2, int(6 * k)))
        d.ellipse([x - 5 * k, y - 5 * k, x + 5 * k, y + 5 * k], fill=(150, 90, 60))
    elif kind == "porcelain":
        d.polygon([(x - u * 0.34, y - u), (x + u * 0.34, y - u), (x + u * 0.6, y + u * 0.3),
                   (x + u * 0.4, y + u), (x - u * 0.4, y + u), (x - u * 0.6, y + u * 0.3)], fill=(196, 216, 210))
        d.arc([x - u * 0.5, y - u * 0.4, x + u * 0.5, y + u * 0.5], 20, 160, fill=(120, 150, 140), width=max(2, int(3 * k)))
    elif kind == "barge":
        d.polygon([(x - u * 1.2, y + u * 0.4), (x + u * 1.2, y + u * 0.4), (x + u * 0.8, y + u * 0.85), (x - u * 0.8, y + u * 0.85)], fill=(96, 74, 54))
        d.polygon([(x, y - u * 1.1), (x, y + u * 0.35), (x + u * 0.85, y + u * 0.35)], fill=(232, 222, 196))
        d.line([(x, y - u * 1.1), (x, y + u * 0.4)], fill=(70, 56, 40), width=max(2, int(4 * k)))
    elif kind == "incense":
        d.polygon([(x - u * 0.9, y + u * 0.2), (x + u * 0.9, y + u * 0.2), (x + u * 0.55, y + u * 0.8), (x - u * 0.55, y + u * 0.8)], fill=(122, 88, 52))
        for dx in (-0.4, 0, 0.4):
            d.line([(x + dx * u, y + u * 0.2), (x + dx * u, y - u * 0.55)], fill=(150, 60, 40), width=max(2, int(4 * k)))
            d.ellipse([x + dx * u - 3 * k, y - u * 0.62, x + dx * u + 3 * k, y - u * 0.5], fill=(255, 150, 60))
        for j in range(3):
            ph = (t * 0.35 + j / 3) % 1.0
            sx = x + math.sin(ph * 9 + j) * 12 * k
            sy = y - u * 0.7 - ph * u * 1.5
            r = (4 + ph * 15) * k
            ov.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(250, 248, 240, int(70 * (1 - ph))))
    elif kind == "knot":
        d.polygon([(x, y - u), (x + u * 0.55, y - u * 0.3), (x, y + u * 0.4), (x - u * 0.55, y - u * 0.3)], outline=(196, 48, 42), width=max(2, int(6 * k)))
        d.polygon([(x, y - u * 0.55), (x + u * 0.3, y - u * 0.3), (x, y - u * 0.05), (x - u * 0.3, y - u * 0.3)], outline=(196, 48, 42), width=max(2, int(4 * k)))
        for j in range(5):
            d.line([(x - u * 0.3 + j * u * 0.15, y + u * 0.4), (x - u * 0.3 + j * u * 0.15, y + u * 1.05)], fill=(196, 48, 42), width=max(2, int(3 * k)))
    elif kind == "monk":
        d.ellipse([x - u * 0.26, y - u * 0.95, x + u * 0.26, y - u * 0.43], fill=(216, 190, 150))
        d.polygon([(x - u * 0.85, y + u * 0.85), (x - u * 0.4, y - u * 0.4), (x + u * 0.4, y - u * 0.4), (x + u * 0.85, y + u * 0.85)], fill=(178, 138, 84))
        d.ellipse([x - u * 1.05, y + u * 0.8, x + u * 1.05, y + u * 1.0], fill=(150, 112, 66))
    elif kind == "lotus":
        for dx, s2 in [(-0.5, 0.7), (0, 1.0), (0.5, 0.7)]:
            d.pieslice([x + dx * u - u * 0.34 * s2, y - u * 0.7 * s2, x + dx * u + u * 0.34 * s2, y + u * 0.45 * s2], 180, 360, fill=(238, 168, 188))
        d.ellipse([x - u * 1.3, y + u * 0.42, x - u * 0.15, y + u * 0.72], fill=(104, 150, 88))
        d.ellipse([x + u * 0.25, y + u * 0.48, x + u * 1.35, y + u * 0.78], fill=(104, 150, 88))
    elif kind == "plum":
        d.line([(x - u * 1.5, y + u * 0.7), (x - u * 0.4, y + u * 0.1), (x + u * 0.5, y - u * 0.35), (x + u * 1.5, y - u * 0.6)], fill=(70, 54, 44), width=max(2, int(6 * k)))
        d.line([(x - u * 0.4, y + u * 0.1), (x + u * 0.1, y - u * 0.6)], fill=(70, 54, 44), width=max(2, int(4 * k)))
        rnd = random.Random(5)
        for _ in range(9):
            bx = x + rnd.uniform(-1.4, 1.5) * u
            by = y + rnd.uniform(-0.7, 0.5) * u
            for a in range(5):
                ang = a / 5 * 6.283
                d.ellipse([bx + math.cos(ang) * 7 * k - 5 * k, by + math.sin(ang) * 7 * k - 5 * k,
                           bx + math.cos(ang) * 7 * k + 5 * k, by + math.sin(ang) * 7 * k + 5 * k], fill=(242, 178, 196))
            d.ellipse([bx - 3 * k, by - 3 * k, bx + 3 * k, by + 3 * k], fill=(230, 120, 130))
    elif kind == "willow":
        for j in range(7):
            x0 = x - u * 1.1 + j * u * 0.36
            sway = math.sin(t * 1.1 + j) * 6 * k
            pts = [(x0 + math.sin(s / 26 + j) * 5 * k + sway * s / (u * 1.7), y - u * 0.8 + s) for s in range(0, int(u * 1.7), 13)]
            d.line(pts, fill=(96, 146, 84), width=max(2, int(4 * k)))
        d.rectangle([x - u * 1.25, y - u * 0.95, x + u * 1.25, y - u * 0.75], fill=(110, 88, 60))
    elif kind == "hat":
        d.pieslice([x - u * 0.8, y - u * 0.9, x + u * 0.8, y + u * 0.5], 180, 360, fill=(178, 44, 40))
        d.rectangle([x - u * 1.15, y - u * 0.22, x + u * 1.15, y - u * 0.02], fill=(40, 38, 40))
        d.rectangle([x - u * 0.75, y + u * 0.02, x + u * 0.75, y + u * 0.3], fill=(58, 50, 44))
        for j, dx in enumerate((-1.5, -1.25, 1.3, 1.55)):
            yy = y + u * (0.35 + 0.3 * (j % 2))
            d.ellipse([x + dx * u - u * 0.17, yy - u * 0.17, x + dx * u + u * 0.17, yy + u * 0.17], fill=(226, 178, 74))
            d.rectangle([x + dx * u - u * 0.06, yy - u * 0.06, x + dx * u + u * 0.06, yy + u * 0.06], fill=(190, 140, 50))
    elif kind == "sunset":
        ov.ellipse([x - u * 1.05, y - u * 1.05, x + u * 1.05, y + u * 1.05], fill=(255, 170, 80, 60))
        d.ellipse([x - u * 0.8, y - u * 0.8, x + u * 0.8, y + u * 0.8], fill=(238, 116, 52))
        d.polygon([(x - u * 2.1, y + u * 0.85), (x - u * 0.6, y + u * 0.25), (x + u * 0.7, y + u * 0.55), (x + u * 2.1, y + u * 0.85)], fill=(70, 84, 74))
        for j in range(3):
            d.line([(x - u * (0.5 - j * 0.09), y + u * (1.05 + j * 0.22)), (x + u * (0.5 - j * 0.09), y + u * (1.05 + j * 0.22))], fill=(240, 150, 80), width=max(2, int(4 * k)))
    elif kind == "crowd":
        rnd = random.Random(11)
        cols = [(196, 90, 80), (90, 110, 160), (220, 180, 90), (110, 150, 110), (240, 235, 220), (170, 120, 160)]
        for _ in range(16):
            px = x + rnd.uniform(-1.7, 1.7) * u
            py = y + rnd.uniform(-0.5, 0.8) * u
            c = cols[rnd.randrange(len(cols))]
            d.ellipse([px - 7 * k, py - 16 * k, px + 7 * k, py - 2 * k], fill=(232, 200, 168))
            d.rectangle([px - 8 * k, py - 2 * k, px + 8 * k, py + 18 * k], fill=c)
    elif kind == "lens":
        d.ellipse([x - u, y - u, x + u, y + u], fill=(38, 42, 50))
        d.ellipse([x - u * 0.72, y - u * 0.72, x + u * 0.72, y + u * 0.72], fill=(52, 66, 88))
        d.ellipse([x - u * 0.4, y - u * 0.4, x + u * 0.4, y + u * 0.4], fill=(84, 120, 168))
        d.ellipse([x - u * 0.16, y - u * 0.16, x + u * 0.16, y + u * 0.16], fill=(16, 22, 34))
        for cx2, cy2, sx, sy in [(-1.35, -1.35, 1, 1), (1.35, -1.35, -1, 1), (-1.35, 1.35, 1, -1), (1.35, 1.35, -1, -1)]:
            d.line([(x + cx2 * u, y + cy2 * u), (x + cx2 * u - sx * u * 0.4, y + cy2 * u)], fill=(196, 48, 42), width=max(2, int(5 * k)))
            d.line([(x + cx2 * u, y + cy2 * u), (x + cx2 * u, y + cy2 * u - sy * u * 0.4)], fill=(196, 48, 42), width=max(2, int(5 * k)))
    elif kind == "moonstones":
        d.ellipse([x + u * 0.9, y - u * 1.6, x + u * 1.7, y - u * 0.8], fill=(243, 236, 205))
        for dx in (-0.9, 0, 0.9):
            bx = x + dx * u
            d.polygon([(bx - u * 0.16, y + u * 0.5), (bx + u * 0.16, y + u * 0.5), (bx + u * 0.1, y - u * 0.3), (bx - u * 0.1, y - u * 0.3)], fill=(90, 96, 92))
            d.ellipse([bx - u * 0.09, y - u * 0.48, bx + u * 0.09, y - u * 0.3], fill=(90, 96, 92))
            d.line([(bx - u * 0.2, y + u * 0.72), (bx + u * 0.2, y + u * 0.72)], fill=(230, 224, 200), width=max(2, int(3 * k)))
    elif kind == "bridgefigures":
        d.arc([x - u * 1.9, y - u * 0.5, x + u * 1.9, y + u * 1.3], 180, 360, fill=(120, 124, 118), width=max(3, int(13 * k)))
        for dx, c in [(-0.25, (240, 240, 238)), (0.3, (60, 62, 66))]:
            bx = x + dx * u
            by = y - u * 0.52 - abs(dx) * u * 0.1
            d.ellipse([bx - 6 * k, by - 15 * k, bx + 6 * k, by - 3 * k], fill=(232, 200, 168))
            d.rectangle([bx - 7 * k, by - 3 * k, bx + 7 * k, by + 16 * k], fill=c)
    elif kind == "butterflies":
        for (ox, oy, c, ph) in [(-0.5, -0.2, (240, 190, 90), 0.0), (0.55, 0.15, (120, 150, 230), 2.1)]:
            bx = x + ox * u + math.sin(t * 0.9 + ph) * u * 0.3
            by = y + oy * u + math.cos(t * 1.3 + ph) * u * 0.18
            fl = abs(math.sin(t * 9 + ph)) * 0.8 + 0.2
            d.ellipse([bx - 36 * k * fl, by - 20 * k, bx - 2 * k, by + 17 * k], fill=c)
            d.ellipse([bx + 2 * k, by - 20 * k, bx + 36 * k * fl, by + 17 * k], fill=c)
            d.rectangle([bx - 2 * k, by - 10 * k, bx + 2 * k, by + 12 * k], fill=(60, 54, 48))
    elif kind == "boatcouple":
        bob = math.sin(t * 1.4) * 4 * k
        yy = y + bob
        d.polygon([(x - u * 1.25, yy + u * 0.3), (x + u * 1.25, yy + u * 0.3), (x + u * 0.85, yy + u * 0.72), (x - u * 0.85, yy + u * 0.72)], fill=(96, 74, 54))
        for dx, c in [(-0.35, (70, 92, 140)), (0.35, (226, 160, 175))]:
            bx = x + dx * u
            d.ellipse([bx - 8 * k, yy - u * 0.28, bx + 8 * k, yy - u * 0.1], fill=(232, 200, 168))
            d.rectangle([bx - 9 * k, yy - u * 0.1, bx + 9 * k, yy + u * 0.3], fill=c)
        d.line([(x + u * 0.95, yy + u * 0.1), (x + u * 1.35, yy + u * 0.75)], fill=(80, 62, 42), width=max(2, int(4 * k)))
    elif kind == "pagoda":
        tiers = 5
        for j in range(tiers):
            wdt = u * (1.55 - j * 0.24)
            y0 = y + u * 0.95 - j * u * 0.42
            d.rectangle([x - wdt * 0.32, y0 - u * 0.3, x + wdt * 0.32, y0], fill=(146, 84, 62))
            d.polygon([(x - wdt * 0.55, y0 - u * 0.28), (x + wdt * 0.55, y0 - u * 0.28), (x + wdt * 0.3, y0 - u * 0.52), (x - wdt * 0.3, y0 - u * 0.52)], fill=(70, 66, 62))
            d.rectangle([x - wdt * 0.1, y0 - u * 0.22, x + wdt * 0.1, y0 - u * 0.06], fill=(255, 196, 96))
        d.line([(x, y - u * 1.35), (x, y - u * 1.05)], fill=(70, 66, 62), width=max(2, int(4 * k)))
    elif kind == "bell":
        sw = math.sin(t * 0.9) * u * 0.08
        d.rectangle([x - u * 1.2, y - u * 1.15, x + u * 1.2, y - u * 0.95], fill=(110, 74, 50))
        d.rectangle([x - u * 1.2, y - u * 1.15, x - u * 1.05, y + u * 0.6], fill=(110, 74, 50))
        d.rectangle([x + u * 1.05, y - u * 1.15, x + u * 1.2, y + u * 0.6], fill=(110, 74, 50))
        d.polygon([(x - u * 0.5 + sw, y - u * 0.9), (x + u * 0.5 + sw, y - u * 0.9), (x + u * 0.68 + sw, y + u * 0.35), (x - u * 0.68 + sw, y + u * 0.35)], fill=(186, 148, 84))
        d.rectangle([x - u * 0.72 + sw, y + u * 0.35, x + u * 0.72 + sw, y + u * 0.5], fill=(160, 124, 66))
        for j in range(2):
            ph = (t * 0.45 + j * 0.5) % 1.0
            r = u * (0.7 + ph * 1.1)
            ov.ellipse([x + sw - r, y - r * 0.55, x + sw + r, y + r * 0.55], outline=(250, 240, 210, int(90 * (1 - ph))), width=max(2, int(3 * k)))
    elif kind == "pavilion":
        d.ellipse([x - u * 1.5, y + u * 0.55, x + u * 1.5, y + u * 0.95], fill=(140, 172, 114))
        for dx in (-0.55, 0.55):
            d.rectangle([x + dx * u - 4 * k, y - u * 0.15, x + dx * u + 4 * k, y + u * 0.6], fill=(150, 60, 48))
        d.polygon([(x - u * 1.05, y - u * 0.15), (x + u * 1.05, y - u * 0.15), (x + u * 0.55, y - u * 0.62), (x - u * 0.55, y - u * 0.62)], fill=(52, 56, 58))
        d.polygon([(x - u * 0.55, y - u * 0.62), (x + u * 0.55, y - u * 0.62), (x, y - u * 1.0)], fill=(52, 56, 58))
    elif kind == "reeds":
        rnd = random.Random(3)
        for _ in range(24):
            x0 = x + rnd.uniform(-2.0, 2.0) * u
            hgt = rnd.uniform(0.7, 1.5) * u
            d.line([(x0, y + u * 0.8), (x0 + rnd.uniform(-4, 4) * k, y + u * 0.8 - hgt)], fill=(150, 148, 96), width=max(2, int(3 * k)))
            if rnd.random() < 0.5:
                d.ellipse([x0 - 4 * k, y + u * 0.8 - hgt - 12 * k, x0 + 4 * k, y + u * 0.8 - hgt + 8 * k], fill=(140, 104, 64))
        ex = x - u * 2.2 + (t * 26 * k) % (u * 4.4)
        ey = y - u * 0.7 + math.sin(t * 2.2) * 5 * k
        d.polygon([(ex, ey), (ex + 22 * k, ey + 5 * k), (ex + 2 * k, ey + 9 * k)], fill=(248, 248, 244))
        d.line([(ex + 4 * k, ey + 2 * k), (ex - 12 * k, ey - 6 * k)], fill=(248, 248, 244), width=max(2, int(3 * k)))
    elif kind == "rain":
        rnd = random.Random(int(t * 3) % 97)
        for _ in range(46):
            x0 = x + rnd.uniform(-2.4, 2.4) * u
            y0 = y + rnd.uniform(-1.2, 1.2) * u
            d.line([(x0, y0), (x0 - 6 * k, y0 + 17 * k)], fill=(190, 205, 215), width=max(1, int(2 * k)))
        ov.ellipse([x - u * 2.2, y - u * 0.4, x + u * 0.4, y + u * 0.5], fill=(246, 246, 240, 60))
        ov.ellipse([x - u * 0.2, y - u * 0.7, x + u * 2.3, y + u * 0.2], fill=(246, 246, 240, 50))
    elif kind == "teacup":
        d.pieslice([x - u * 0.85, y - u * 0.3, x + u * 0.85, y + u * 0.95], 0, 180, fill=(246, 244, 238))
        d.arc([x + u * 0.7, y - u * 0.05, x + u * 1.25, y + u * 0.5], -80, 80, fill=(220, 218, 210), width=max(2, int(4 * k)))
        d.line([(x - u * 1.0, y + u * 0.68), (x + u * 1.0, y + u * 0.68)], fill=(200, 196, 186), width=max(2, int(3 * k)))
        for j in range(2):
            ph = (t * 0.5 + j * 0.5) % 1.0
            sx = x - u * 0.2 + j * u * 0.4 + math.sin(ph * 7 + j * 2) * 6 * k
            ov.ellipse([sx - 5 * k, y - u * (0.45 + ph * 0.7), sx + 5 * k, y - u * (0.3 + ph * 0.7)], fill=(250, 250, 246, int(80 * (1 - ph))))
        d.polygon([(x + u * 1.05, y - u * 0.75), (x + u * 1.45, y - u * 1.0), (x + u * 1.35, y - u * 0.55)], fill=(110, 160, 84))
    elif kind == "waves":
        for j in range(4):
            ph = (t * 0.5 + j * 0.25) % 1.0
            yy = y - u * 0.5 + ph * u * 1.5
            alpha = int(200 * (1 - ph) * min(1, ph * 4))
            ov.arc([x - u * 2.6, yy - u * 0.5, x + u * 2.6, yy + u * 0.6], 180, 360, fill=(255, 255, 255, alpha), width=max(2, int(6 * k)))
    elif kind == "sunmoon":
        d.ellipse([x - u * 1.7, y - u * 1.5, x - u * 0.5, y - u * 0.3], fill=(246, 178, 84))
        d.ellipse([x + u * 0.75, y - u * 1.55, x + u * 1.85, y - u * 0.45], fill=(243, 236, 205))
        d.ellipse([x + u * 1.05, y - u * 1.62, x + u * 2.05, y - u * 0.55], fill=(168, 196, 208))
        for j in range(3):
            ph = (t * 0.6 + j * 0.33) % 1.0
            yy = y + u * (0.1 + ph * 0.9)
            ov.arc([x - u * 2.2, yy - u * 0.4, x + u * 2.2, yy + u * 0.45], 180, 360, fill=(255, 255, 255, int(170 * (1 - ph))), width=max(2, int(5 * k)))
    elif kind in ("skyline", "citydusk"):
        rnd = random.Random(23)
        bx = x - u * 2.6
        while bx < x + u * 2.6:
            bw = rnd.uniform(0.42, 0.8) * u
            bh = rnd.uniform(0.9, 2.1) * u
            d.rectangle([bx, y + u * 0.9 - bh, bx + bw, y + u * 0.9], fill=(52, 58, 74) if kind == "skyline" else (84, 78, 84))
            for wy in range(int(y + u * 0.9 - bh) + 8, int(y + u * 0.82), int(15 * k)):
                for wx in range(int(bx) + 5, int(bx + bw) - 5, int(13 * k)):
                    if rnd.random() < 0.4:
                        d.rectangle([wx, wy, wx + 5 * k, wy + 7 * k], fill=(255, 206, 110))
            bx += bw + u * 0.12
        if kind == "skyline":
            for j, ang0 in enumerate((-0.5, 0.15, 0.8)):
                ang = ang0 + math.sin(t * 0.6 + j * 2.1) * 0.35
                x2 = x + math.sin(ang) * u * 3.4
                y2 = y + u * 0.9 - math.cos(ang) * u * 3.4
                ov.polygon([(x + (j - 1) * u * 1.4, y + u * 0.85), (x2 - 14 * k, y2), (x2 + 14 * k, y2)], fill=(255, 120, 160, 34) if j % 2 else (120, 200, 255, 34))
    elif kind == "stadium":
        ov.ellipse([x - u * 1.9, y - u * 1.15, x + u * 1.9, y + u * 1.0], fill=(255, 240, 200, 46))
        d.pieslice([x - u * 1.7, y - u * 0.6, x + u * 1.7, y + u * 1.05], 0, 180, fill=(226, 220, 210))
        d.pieslice([x - u * 1.45, y - u * 0.95, x + u * 1.45, y + u * 0.6], 0, 180, fill=(206, 200, 192))
        d.ellipse([x - u * 0.95, y - u * 0.92, x + u * 0.95, y - u * 0.35], fill=(120, 168, 110))
        for j in range(6):
            d.line([(x - u * 1.5 + j * u * 0.6, y + u * 0.28), (x - u * 1.5 + j * u * 0.6, y + u * 0.62)], fill=(255, 210, 120), width=max(2, int(3 * k)))
    elif kind == "ship":
        mx = math.sin(t * 0.22) * u * 0.5
        d.polygon([(x - u * 1.9 + mx, y + u * 0.25), (x + u * 1.9 + mx, y + u * 0.25), (x + u * 1.5 + mx, y + u * 0.8), (x - u * 1.5 + mx, y + u * 0.8)], fill=(70, 78, 92))
        cols = [(196, 90, 80), (90, 130, 180), (110, 160, 110), (220, 170, 80)]
        rnd = random.Random(9)
        for r in range(2):
            for cidx in range(5):
                cx0 = x - u * 1.5 + mx + cidx * u * 0.58
                d.rectangle([cx0, y - u * 0.05 - r * u * 0.3, cx0 + u * 0.5, y + u * 0.22 - r * u * 0.3], fill=cols[rnd.randrange(4)])
        d.rectangle([x + u * 1.35 + mx, y - u * 0.85, x + u * 1.8 + mx, y + u * 0.25], fill=(232, 230, 224))
    elif kind == "bridge":
        d.arc([x - u * 1.9, y - u * 0.5, x + u * 1.9, y + u * 1.3], 180, 360, fill=(120, 124, 118), width=max(3, int(13 * k)))
        d.arc([x - u * 1.9, y - u * 0.62, x + u * 1.9, y + u * 1.18], 180, 360, fill=(250, 250, 248), width=max(2, int(5 * k)))
    elif kind == "scroll":
        d.rectangle([x - u * 1.9, y - u * 1.0, x + u * 1.9, y + u * 1.0], fill=(122, 84, 56))
        d.rectangle([x - u * 1.74, y - u * 0.84, x + u * 1.74, y + u * 0.84], fill=(243, 237, 220))
        d.polygon([(x - u * 1.3, y + u * 0.35), (x - u * 0.75, y - u * 0.35), (x - u * 0.2, y + u * 0.35)], fill=(110, 138, 112))
        d.polygon([(x - u * 0.55, y + u * 0.35), (x + u * 0.05, y - u * 0.5), (x + u * 0.6, y + u * 0.35)], fill=(88, 118, 96))
        for j in range(3):
            d.line([(x - u * 1.2, y + u * (0.52 + j * 0.14)), (x + u * 0.9, y + u * (0.52 + j * 0.14))], fill=(150, 178, 186), width=max(2, int(3 * k)))
        d.rectangle([x + u * 1.15, y + u * 0.42, x + u * 1.5, y + u * 0.72], fill=(196, 48, 42))
        for j in range(3):
            d.line([(x + u * 1.28 + j * u * 0.14, y - u * 0.62), (x + u * 1.28 + j * u * 0.14, y - u * 0.3)], fill=(60, 60, 58), width=max(2, int(3 * k)))
    elif kind == "sunmooncity":
        # dashed civic axis between the pair
        for yy in range(int(y - u * 1.15), int(y + u * 1.3), int(16 * k)):
            d.line([(x, yy), (x, yy + 8 * k)], fill=(150, 130, 100), width=max(2, int(3 * k)))
        # sun: the golden sphere hotel
        sx = x - u * 1.55
        ov.ellipse([sx - u * 0.78, y - u * 0.78, sx + u * 0.78, y + u * 0.78], fill=(255, 190, 80, 60))
        d.ellipse([sx - u * 0.58, y - u * 0.58, sx + u * 0.58, y + u * 0.58], fill=(238, 178, 74))
        d.ellipse([sx - u * 0.34, y - u * 0.4, sx + u * 0.05, y - u * 0.05], fill=(252, 214, 130))
        d.line([(sx - u * 0.58, y + u * 0.2), (sx + u * 0.58, y + u * 0.2)], fill=(214, 150, 54), width=max(2, int(3 * k)))
        d.line([(sx - u * 0.5, y + u * 0.42), (sx + u * 0.5, y + u * 0.42)], fill=(214, 150, 54), width=max(2, int(3 * k)))
        # moon: the crescent grand theatre
        mx = x + u * 1.55
        ov.ellipse([mx - u * 0.72, y - u * 0.72, mx + u * 0.72, y + u * 0.72], fill=(230, 236, 245, 46))
        d.ellipse([mx - u * 0.55, y - u * 0.55, mx + u * 0.55, y + u * 0.55], fill=(226, 230, 236))
        d.ellipse([mx - u * 0.18, y - u * 0.62, mx + u * 0.72, y + u * 0.48], fill=(0, 0, 0, 0))
        # tide answering below (the dragon river)
        for j in range(3):
            ph = (t * 0.6 + j * 0.33) % 1.0
            yy = y + u * (1.5 + ph * 0.8)
            ov.arc([x - u * 2.4, yy - u * 0.4, x + u * 2.4, yy + u * 0.45], 180, 360, fill=(255, 255, 255, int(160 * (1 - ph))), width=max(2, int(5 * k)))
    elif kind == "moonboat":
        d.ellipse([x - u * 0.4, y - u * 1.9, x + u * 1.5, y - u * 0.0], fill=(243, 236, 205))
        for j in range(3):
            d.line([(x + u * (0.1 + j * 0.25), y + u * (0.55 + j * 0.22)), (x + u * (0.85 + j * 0.25), y + u * (0.55 + j * 0.22))], fill=(230, 224, 200), width=max(2, int(3 * k)))
        bob = math.sin(t * 1.2) * 3 * k
        d.polygon([(x - u * 0.5, y + u * 0.55 + bob), (x + u * 0.75, y + u * 0.55 + bob), (x + u * 0.45, y + u * 0.85 + bob), (x - u * 0.2, y + u * 0.85 + bob)], fill=(40, 44, 48))
        d.polygon([(x + u * 0.1, y + u * 0.1 + bob), (x + u * 0.32, y - u * 0.35 + bob), (x + u * 0.5, y + u * 0.1 + bob), (x + u * 0.4, y + u * 0.55 + bob), (x + u * 0.2, y + u * 0.55 + bob)], fill=(40, 44, 48))
        for j in range(5):
            x0 = x - u * 1.6 + j * u * 0.22
            pts = [(x0 + math.sin(s / 24 + j) * 4 * k, y - u * 1.3 + s) for s in range(0, int(u * 1.9), 12)]
            d.line(pts, fill=(80, 110, 74), width=max(2, int(4 * k)))

# ---------------------------------------------------------------- frame render
MAP = None
THUMB = None
VIG = None
VIG_OV = None

def load_assets():
    global MAP, THUMB, VIG
    p = os.path.join(BASE, "map.png")
    if os.path.exists(p):
        MAP = Image.open(p).convert("RGB")
    else:
        MAP = build_map()
        MAP.save(p)
    THUMB = MAP.resize((264, 198))
    VIG = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(VIG)
    vd.ellipse([-W * 0.25, -H * 0.45, W * 1.25, H * 1.45], fill=255)
    VIG = VIG.filter(ImageFilter.GaussianBlur(120))
    global VIG_OV
    VIG_OV = Image.new("RGBA", (W, H), (30, 28, 22, 255))
    VIG_OV.putalpha(VIG.point(lambda v: int((255 - v) * 0.38)))
    global MIST_FAR, MIST_NEAR
    def _mist(w, h, alpha):
        m = Image.new("L", (w, h), 0)
        md = ImageDraw.Draw(m)
        md.ellipse([w * 0.06, h * 0.2, w * 0.94, h * 0.8], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(w // 5))
        win = Image.new("L", (w, h), 0)
        wd = ImageDraw.Draw(win)
        wd.rectangle([w * 0.1, h * 0.1, w * 0.9, h * 0.9], fill=255)
        win = win.filter(ImageFilter.GaussianBlur(w // 7))
        from PIL import ImageChops
        m = ImageChops.multiply(m, win)
        im = Image.new("RGBA", (w, h), (252, 252, 248, 255))
        im.putalpha(m.point(lambda v: int(v * alpha / 255)))
        return im
    MIST_FAR = _mist(1150, 300, 44)
    MIST_NEAR = _mist(1500, 360, 30)

_MIST_CACHE = {}
def _mist_cached(sprite, bw, bh, vw):
    key = (id(sprite), int(vw // 20))
    im = _MIST_CACHE.get(key)
    if im is None:
        if len(_MIST_CACHE) > 48:
            _MIST_CACHE.clear()
        sc = W / vw
        im = sprite.resize((max(2, int(bw * sc)), max(2, int(bh * sc))))
        _MIST_CACHE[key] = im
    return im

def crop_view(cx, cy, vw):
    vh = vw * H / W
    if vw >= MW:
        scale = W / vw
        img = MAP.resize((int(MW * scale), int(MH * scale)))
        fr = Image.new("RGB", (W, H), PAPER)
        fr.paste(img, ((W - img.width) // 2, (H - img.height) // 2))
        return fr
    x0 = min(max(cx - vw / 2, 0), MW - vw)
    y0 = min(max(cy - vh / 2, 0), MH - vh)
    return MAP.crop((int(x0), int(y0), int(x0 + vw), int(y0 + vh))).resize((W, H), Image.BILINEAR)

def w2s(wx, wy, cx, cy, vw):
    vh = vw * H / W
    x0 = min(max(cx - vw / 2, 0), MW - vw) if vw < MW else (MW - vw) / 2
    y0 = min(max(cy - vh / 2, 0), MH - vh) if vw < MW else (MH - vh) / 2
    return (wx - x0) * W / vw, (wy - y0) * W / vw

def night_factor(t):
    for i, s in enumerate(STOPS):
        if s[0] <= t < s[1] or (i == len(STOPS) - 1 and t >= s[0]):
            if i == 0:
                return 1.0 if s[9] else 0.0
            p = (t - s[0]) / max(0.01, s[1] - s[0])
            a = 1.0 if STOPS[i - 1][9] else 0.0
            b = 1.0 if s[9] else 0.0
            return a + (b - a) * smooth(p / 0.42)
    return 0.0

def vtext(d, cx, y, text, font, fill, step):
    for j, ch in enumerate(text):
        bb = d.textbbox((0, 0), ch, font=font)
        d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], y + j * step), ch, font=font, fill=fill)
    return y + len(text) * step

PARTICLES = [(random.uniform(0, W), random.uniform(0, H), random.uniform(0.5, 1.6), random.uniform(0, 6.28), random.uniform(1.5, 3.5)) for _ in range(70)]
SHIMMER = [(900, 800), (1200, 900), (1000, 1100), (1350, 1050), (800, 950), (1500, 2120), (2000, 1980), (2400, 1850), (2800, 1800), (620, 760)]
_r = random.Random(11)
SPARKS = []
for _ in range(46):  # west lake surface
    SPARKS.append((1050 + _r.uniform(-400, 400), 1000 + _r.uniform(-290, 290)))
for _ in range(40):  # qiantang river band
    _x = _r.uniform(150, 3150)
    SPARKS.append((_x, 2075 - (_x - 150) * 0.115 + _r.uniform(-70, 130)))
for _ in range(10):  # xixi ponds
    SPARKS.append((_r.uniform(300, 620), _r.uniform(620, 900)))
PETALS = [(random.uniform(0, W), random.uniform(0, H), random.uniform(0.55, 1.25), random.uniform(0, 6.28), random.uniform(5, 9)) for _ in range(22)]


_SILK_BG = None
def _silk_backdrop():
    """The scroll rests on silk: flowing fold shading, a diagonal lustre band, fine weave noise. No hard lines."""
    global _SILK_BG
    if _SILK_BG is None:
        import numpy as _np
        yy, xx = _np.mgrid[0:H, 0:W].astype(_np.float32)
        fold = 9 * _np.sin((xx * 0.65 + yy) * 0.0042) + 6 * _np.sin((xx * 0.3 - yy * 0.8) * 0.009) + 4 * _np.sin(xx * 0.0016 + yy * 0.0011)
        sheen = 17 * _np.exp(-(((xx - yy * 0.55) - 620) ** 2) / (2 * 330 ** 2))
        weave = _np.random.default_rng(7).normal(0, 1.6, (H, W)).astype(_np.float32)
        lum = fold + sheen + weave
        arr = _np.zeros((H, W, 3), _np.float32)
        for i, c in enumerate((209, 197, 169)):
            arr[:, :, i] = c + lum * (0.92, 1.0, 1.06)[i]
        _SILK_BG = Image.fromarray(_np.clip(arr, 0, 255).astype("uint8")).convert("RGBA")
    return _SILK_BG.copy()

def render_frame(t):
    cx, cy, vw, i, p = camera_at(t)
    s = STOPS[i]
    fr = crop_view(cx, cy, vw)
    nf = night_factor(t)
    if nf > 0.01:
        dark = Image.new("RGB", (W, H), (24, 32, 62))
        fr = Image.blend(fr, dark, 0.52 * nf)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    fade = min(smooth(p / 0.14), smooth((1 - p) / 0.14)) if s[1] - s[0] < 20 else min(smooth(p / 0.05), smooth((1 - p) / 0.05))
    # far mist band drifting through the world (parallax layer behind icons)
    for j, (mwx, mwy, msp) in enumerate([(300, 700, 5.0), (1700, 1150, 3.6), (2500, 500, 4.4)]):
        mx, my = w2s((mwx + t * msp) % 3400 - 100, mwy, cx, cy, vw)
        msc = W / vw
        mist = _mist_cached(MIST_FAR, 1150, 300, vw)
        ov.alpha_composite(mist, (int(mx - mist.width / 2), int(my - mist.height / 2)))
    d = ImageDraw.Draw(ov)
    # water sparkles (twinkling dashes + occasional glints on lake / river / ponds)
    for j, (wx, wy) in enumerate(SPARKS):
        sx, sy = w2s(wx, wy, cx, cy, vw)
        if -30 < sx < W + 30 and -20 < sy < H + 20:
            tw = math.sin(t * 2.2 + j * 1.7)
            a = int(30 + 44 * max(0.0, tw))
            if a > 4:
                ln = 8 + 6 * max(0.0, tw)
                d.line([(sx - ln, sy), (sx + ln, sy)], fill=(255, 255, 255, a), width=3)
                if tw > 0.86:
                    d.line([(sx, sy - 6), (sx, sy + 6)], fill=(255, 255, 255, a // 2), width=2)
    # icon at the stop's own anchor
    kind = s[8]
    if kind not in ("maintitle", "outro", "none") and fade > 0.02:
        ax, ay = w2s(s[2], s[3] + 40, cx, cy, vw)
        # breathing pulse rings under the active place
        for j in range(2):
            ph = (t * 0.45 + j * 0.5) % 1.0
            rr = 14 + ph * 66
            d.ellipse([ax - rr, ay - rr * 0.62, ax + rr, ay + rr * 0.62], outline=(255, 214, 120, int(120 * (1 - ph) * fade)), width=3)
        _u = 26 * max(1.0, min(3.0, 2250 / vw))
        d.ellipse([ax - _u * 1.7, ay + _u * 1.15, ax + _u * 1.7, ay + _u * 1.6], fill=(28, 30, 28, 66))
        ay = ay + math.sin(t * 1.25) * 3.5
        k = max(1.0, min(3.0, 2250 / vw)) * (1 + 0.03 * math.sin(t * 1.1))
        icon_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        idd = ImageDraw.Draw(icon_ov)
        draw_icon(idd, kind, ax, ay, k, t, idd)
        icon_ov.putalpha(icon_ov.getchannel("A").point([int(a * fade) for a in range(256)]))
        ov = Image.alpha_composite(ov, icon_ov)
        d = ImageDraw.Draw(ov)
    # particles (snow on the broken-bridge snow stop)
    snowy = kind in ("bridge", "bridgefigures") and 92 <= s[0] < 106
    for (px, py, sp, ph, sz) in PARTICLES:
        x = (px + t * 14 * sp + math.sin(t * 0.8 + ph) * 16) % (W + 30) - 15
        y = (py + t * (10 if not snowy else 30) * sp) % (H + 30) - 15
        r = sz * (1.7 if snowy else 1.0)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 252, 165 if snowy else 70))
    # drifting petals (screen-space life layer)
    if not snowy:
        for (px, py, sp, ph, sz) in PETALS:
            x = (px + t * 20 * sp + math.sin(t * 0.9 + ph) * 26) % (W + 40) - 20
            y = (py + t * 13 * sp + math.cos(t * 0.7 + ph) * 10) % (H + 40) - 20
            d.ellipse([x - sz, y - sz * 0.55, x + sz, y + sz * 0.55], fill=(250, 205, 212, 120))
            d.ellipse([x - sz * 0.4, y - sz * 0.25, x + sz * 0.4, y + sz * 0.25], fill=(255, 226, 230, 130))
    # bird flocks crossing now and then
    for f in range(7):
        st = 16 + f * 34
        if st < t < st + 15:
            bx = -120 + (t - st) / 15 * (W + 240)
            by = 110 + (f * 53) % 210
            for b in range(5):
                ox, oy = bx - b * 44, by + (b % 2) * 22 + b * 7
                flap = math.sin(t * 9 + b * 1.3) * 5
                d.arc([ox - 11, oy - 6 - flap, ox, oy + 6 - flap], 200, 320, fill=(52, 56, 54, 170), width=3)
                d.arc([ox, oy - 6 - flap, ox + 11, oy + 6 - flap], 220, 340, fill=(52, 56, 54, 170), width=3)
    # fireflies on night stops
    if nf > 0.3:
        for j, (px, py, sp, ph, sz) in enumerate(PARTICLES[:26]):
            x = (px + math.sin(t * 0.4 * sp + ph) * 34) % W
            y = (py + math.cos(t * 0.3 * sp + ph * 2) * 22) % H
            tw = 0.5 + 0.5 * math.sin(t * 2.4 + ph * 3)
            a = int(150 * tw * nf)
            d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(255, 214, 130, a // 4))
            d.ellipse([x - 2.2, y - 2.2, x + 2.2, y + 2.2], fill=(255, 226, 150, a))
    # near mist band (front parallax layer)
    for j, (mwx, mwy, msp) in enumerate([(900, 1500, 9.0), (2300, 850, 7.2)]):
        mx, my = w2s((mwx + t * msp) % 3600 - 200, mwy, cx, cy, vw)
        msc = W / vw
        mist = _mist_cached(MIST_NEAR, 1500, 360, vw)
        ov.alpha_composite(mist, (int(mx - mist.width / 2), int(my - mist.height / 2)))
    d = ImageDraw.Draw(ov)
    # seal (top-left)
    if s[5] and fade > 0.02:
        seal = s[5]
        fh = 34 + len(seal) * 40
        seal_im = Image.new("RGBA", (64, fh + 16), (186, 44, 38, 255))
        sd = ImageDraw.Draw(seal_im)
        vtext(sd, 32, 10, seal, serif(29), (252, 248, 240, 255), 40)
        seal_im.putalpha(seal_im.getchannel("A").point([int(a * fade) for a in range(256)]))
        ov.paste(seal_im, (34, 30), seal_im)
        d = ImageDraw.Draw(ov)
    # vertical title (right)
    if s[6] and fade > 0.02:
        tit = Image.new("RGBA", (110, 760), (0, 0, 0, 0))
        td = ImageDraw.Draw(tit)
        vtext(td, 55, 4, s[6], serif(56), INK + (255,), 68)
        tit.putalpha(tit.getchannel("A").point([int(a * fade) for a in range(256)]))
        ov.paste(tit, (W - 128, 66), tit)
        d = ImageDraw.Draw(ov)
    fr = Image.alpha_composite(fr.convert("RGBA"), ov)
    d = ImageDraw.Draw(fr)
    # foreground parallax layer: corner willow / reeds drifting against the map (2.5D depth)
    _cx0, _cy0 = camera_at(s[0] + 0.001)[0:2]
    _fx = max(-260.0, min(260.0, (cx - _cx0) * (W / vw) * 0.32))
    _fy = max(-260.0, min(260.0, (cy - _cy0) * (W / vw) * 0.32))
    _fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _fd = ImageDraw.Draw(_fg)
    for b in range(3):  # willow branches, top-left
        bx0, by0 = -30 - _fx + b * 66, -14 - _fy * 0.6
        _fd.arc([bx0, by0, bx0 + 190, by0 + 130], 20, 105, fill=(34, 50, 38, 105), width=5)
        for lf in range(6):
            lx = bx0 + 34 + lf * 24
            ly = by0 + 44 + math.sin(lf * 1.2 + b) * 10 + lf * 7
            _fd.ellipse([lx - 5, ly - 12, lx + 5, ly + 12], fill=(44, 66, 46, 95))
    for rdx in range(6):  # reeds, bottom-right
        rx0 = W - 190 + rdx * 30 - _fx * 0.8
        _fd.arc([rx0 - 26, H - 128 - (rdx % 3) * 16 - _fy * 0.5, rx0 + 30, H + 30], 250, 305, fill=(34, 50, 38, 95), width=5)
        _fd.ellipse([rx0 + 12, H - 132 - (rdx % 3) * 16 - _fy * 0.5, rx0 + 19, H - 112 - (rdx % 3) * 16 - _fy * 0.5], fill=(96, 84, 52, 160))
    fr.alpha_composite(_fg)
    d = ImageDraw.Draw(fr)
    # mini-map inset
    fr.paste(THUMB, (30, H - 198 - 62))
    d.rectangle([30, H - 198 - 62, 30 + 264, H - 62], outline=(120, 110, 95), width=2)
    vh = vw * H / W
    rx = 30 + (cx - vw / 2) / MW * 264
    ry = (H - 198 - 62) + (cy - vh / 2) / MH * 198
    d.rectangle([rx, ry, rx + vw / MW * 264, ry + vh / MH * 198], outline=(196, 48, 42), width=3)
    # era timeline
    y0 = H - 34
    d.line([(150, y0), (W - 150, y0)], fill=(130, 120, 104), width=2)
    for lab, e in [("良渚·五千年前", 0.0), ("吴越", 0.30), ("南宋", 0.37), ("明清", 0.55), ("近现代", 0.80), ("今", 1.0)]:
        ex = 150 + e * (W - 300)
        d.ellipse([ex - 3, y0 - 3, ex + 3, y0 + 3], fill=(130, 120, 104))
        bb = d.textbbox((0, 0), lab, font=sans(19))
        d.text((ex - (bb[2] - bb[0]) / 2, y0 - 30), lab, font=sans(19), fill=(110, 102, 88))
    ex = 150 + era_at(t) * (W - 300)
    d.ellipse([ex - 7, y0 - 7, ex + 7, y0 + 7], fill=(196, 48, 42), outline=(252, 248, 240), width=2)
    # main title / outro
    if kind == "maintitle":
        a = min(smooth(t / 3), smooth((25 - t) / 3) if t > 20 else 1.0)
        tit = Image.new("RGBA", (900, 420), (0, 0, 0, 0))
        td = ImageDraw.Draw(tit)
        def _c(y, txt, fnt, fill):
            bb = td.textbbox((0, 0), txt, font=fnt)
            td.text((450 - (bb[2] - bb[0]) / 2 - bb[0], y), txt, font=fnt, fill=fill)
        _c(66, "丝绸香", serif(118), INK + (255,))
        _c(238, "以西湖为中心 · 写杭州城", serif_r(30), (70, 74, 68, 255))
        _c(292, "从古至今 · 三十五句", serif_r(25), (110, 106, 94, 255))
        tit.putalpha(tit.getchannel("A").point([int(v * a) for v in range(256)]))
        fr.paste(tit, (1010, 205), tit)
        d = ImageDraw.Draw(fr)
    if kind == "outro":
        a = smooth((t - 232) / 4) if t > 232 else 0.0
        if a > 0.02:
            tit = Image.new("RGBA", (900, 300), (0, 0, 0, 0))
            td = ImageDraw.Draw(tit)
            def _c2(y, txt, fnt, fill):
                bb = td.textbbox((0, 0), txt, font=fnt)
                td.text((450 - (bb[2] - bb[0]) / 2 - bb[0], y), txt, font=fnt, fill=fill)
            _c2(52, "丝绸香", serif(100), INK + (255,))
            _c2(196, "文人归属似二乡", serif_r(30), (70, 74, 68, 255))
            tit.putalpha(tit.getchannel("A").point([int(v * a) for v in range(256)]))
            fr.paste(tit, (1010, 235), tit)
            d = ImageDraw.Draw(fr)
    # ---- scroll: unrolls from the centre at the opening, rolls back at the end ----
    SLIT = 0.13  # the teasing gap: painting peeks through a slit, signature across it
    if t < 0.4:
        _open = 0.0
    elif t < 2.2:
        _open = SLIT * smooth((t - 0.4) / 1.8)
    elif t < 6.5:
        _open = SLIT
    elif t < 11.0:
        _open = SLIT + (1 - SLIT) * smooth((t - 6.5) / 4.5)
    else:
        _open = 1.0
    if t < 239:
        _close = 1.0
    elif t < 242.5:
        _close = 1 - (1 - SLIT) * smooth((t - 239) / 3.5)
    elif t < 247.0:
        _close = SLIT
    else:
        _close = SLIT * (1 - smooth((t - 247.0) / 1.36))
    _a = min(_open, _close)
    _sig_a = 0.0
    if t < 9:
        _sig_a = max(0.0, smooth((t - 2.4) / 1.2) * (1 - smooth((t - 6.2) / 1.4)))
    if t > 242.5:
        _sig_a = max(_sig_a, smooth((t - 243.0) / 1.2))
    if _a < 0.999 or _sig_a > 0.01:
        bd = _silk_backdrop()
        half = _a * (W / 2 - 14)
        if half > 4:
            inner = fr.resize((max(2, int(half * 2)), H))
            sx0 = int(W / 2 - half)
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(sh).rectangle([sx0 - 6, 0, sx0 + half * 2 + 6, H], fill=(60, 48, 30, 90))
            sh = sh.filter(ImageFilter.GaussianBlur(10))
            bd.alpha_composite(sh)
            bd.paste(inner, (sx0, 0))
            _rd = ImageDraw.Draw(bd)
            for ex in (sx0, sx0 + half * 2):  # paper curl shading at both edges
                for gx in range(12):
                    _alp = int(120 * (1 - gx / 12))
                    _rd.line([(ex - 12 + gx if ex == sx0 else ex + 12 - gx, 0), (ex - 12 + gx if ex == sx0 else ex + 12 - gx, H)], fill=(70, 58, 40, _alp))
        _rd2 = ImageDraw.Draw(bd)
        for rx in (W / 2 - half - 13, W / 2 + half + 13):  # rollers always present, even fully closed
            _rd2.rounded_rectangle([int(rx) - 14, -8, int(rx) + 14, H + 8], 10, fill=(116, 78, 46, 255))
            _rd2.line([(rx - 4, 6), (rx - 4, H - 6)], fill=(146, 104, 62, 255), width=3)
            _rd2.line([(rx + 6, 6), (rx + 6, H - 6)], fill=(84, 54, 28, 255), width=3)
            for fy in (-2, H - 22):
                _rd2.rounded_rectangle([rx - 16, fy, rx + 16, fy + 24], 8, fill=(196, 150, 60, 255))
                _rd2.ellipse([rx - 6, fy + 7, rx + 6, fy + 19], fill=(160, 116, 40, 255))
        fr = bd
        d = ImageDraw.Draw(fr)
    try:  # top-right credit, whole film: ADRIAN
        cf2 = serif_r(27)
        ctxt2 = "A D R I A N"
        bb = d.textbbox((0, 0), ctxt2, font=cf2)
        cc = tuple(int(INK[i] + ((246, 243, 233)[i] - INK[i]) * nf) for i in range(3))
        d.text((W - 38 - (bb[2] - bb[0]) + 1, 25), ctxt2, font=cf2, fill=(30, 30, 34, 80))
        d.text((W - 38 - (bb[2] - bb[0]), 24), ctxt2, font=cf2, fill=cc + (215,))
    except Exception:
        pass
    if _sig_a > 0.01:  # producer signature, centre of the scroll, large and clear
        try:
            cf = ImageFont.truetype(os.path.join(BASE, "fonts", "GreatVibes-Regular.ttf"), 118)
            ctxt = "Adrian"
            bb = d.textbbox((0, 0), ctxt, font=cf)
            cxp = W / 2 - (bb[2] - bb[0]) / 2 - bb[0]
            cyp = H / 2 - (bb[3] - bb[1]) / 2 - bb[1]
            _sa = int(255 * _sig_a)
            d.text((cxp + 2, cyp + 3), ctxt, font=cf, fill=(30, 28, 24, int(110 * _sig_a)))
            d.text((cxp, cyp), ctxt, font=cf, fill=(38, 36, 32, _sa))
        except Exception:
            pass
    # vignette + final fade to paper
    fr = Image.alpha_composite(fr, VIG_OV)
    if t > DUR - 2.5:
        fr = Image.blend(fr, Image.new("RGBA", (W, H), PAPER + (255,)), (t - (DUR - 2.5)) / 2.5)
    return fr.convert("RGB")

def main():
    load_assets()
    mode = sys.argv[1] if len(sys.argv) > 1 else "stills"
    if mode == "stills":
        for ts in [8, 28, 39, 42, 55, 63, 70, 77, 84, 91, 100, 107, 112.5, 116, 120, 123, 126.5, 130, 133, 136, 139, 142, 145.5, 149, 152, 155, 158.5, 164, 175, 190, 199, 206, 220, 244]:
            render_frame(ts).save(os.path.join(BASE, "qc", f"q_{ts:06.1f}.png"))
        print("stills done")
    elif mode == "render":
        outdir = os.path.join(BASE, "frames")
        os.makedirs(outdir, exist_ok=True)
        start = int(sys.argv[2]) if len(sys.argv) > 2 else 0
        end = int(sys.argv[3]) if len(sys.argv) > 3 else int(DUR * FPS)
        for f in range(start, end):
            render_frame(f / FPS).save(os.path.join(outdir, f"f{f:05d}.png"))
            if f % 250 == 0:
                print(f"frame {f}/{end}", flush=True)
        print("render done")

if __name__ == "__main__":
    main()
