"""Draws the original 2D artwork used in the room (posters, rug, globe, city...)."""
import math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'art')
F = '/System/Library/Fonts/Supplemental/'
def font(n, s): return ImageFont.truetype(F + n, s)
def save(im, n): im.convert('RGB').save(os.path.join(OUT, n)); print(n, im.size)
def ctext(d, xy, t, f, fill, **k): d.text(xy, t, font=f, fill=fill, anchor='mm', **k)

def dots(im, col, step, fn, ang=0.4):
    """Halftone dots; fn(u,v)->0..1 gives the dot size."""
    d = ImageDraw.Draw(im); W, H = im.size; n = int((W + H) / step)
    c, s = math.cos(ang), math.sin(ang)
    for i in range(-n, n):
        for j in range(-n, n):
            x = W / 2 + (i * c - j * s) * step; y = H / 2 + (i * s + j * c) * step
            if -step < x < W + step and -step < y < H + step:
                r = max(0, min(1, fn(x / W, y / H))) * step * .62
                if r > .6: d.ellipse([x - r, y - r, x + r, y + r], fill=col)

def grad(size, stops):
    W, H = size; im = Image.new('RGB', (1, H))
    for y in range(H):
        t = y / (H - 1)
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            if a <= t <= b:
                k = (t - a) / (b - a); im.putpixel((0, y), tuple(int(ca[i] + (cb[i] - ca[i]) * k) for i in range(3))); break
    return im.resize(size)

# ---------------------------------------------------------------- city
def city(night):
    random.seed(11); S = 1024
    im = grad((S, S), [(0, (20, 14, 66)), (.55, (92, 34, 140)), (1, (236, 74, 150))] if night
              else [(0, (120, 196, 226)), (.5, (250, 226, 170)), (1, (255, 196, 130))])
    dots(im, (60, 40, 150) if night else (255, 246, 214), 22, lambda u, v: .75 - v if night else v * .8)
    d = ImageDraw.Draw(im)
    layers = [((62, 34, 120), (236, 170, 130), 250, 520), ((36, 22, 88), (206, 122, 104), 420, 660), ((20, 14, 56), (150, 78, 92), 610, 820)]
    for li, (cn, cd, a, b) in enumerate(layers):
        x = -30
        while x < S:
            w = random.randint(90, 190); top = random.randint(a, b); col = cn if night else cd
            col = tuple(max(0, min(255, c + random.randint(-10, 14))) for c in col)
            d.rectangle([x, top, x + w, S], fill=col)
            if random.random() < .5:  # rooftop water tower
                tx = x + w * .3; tw = 38
                d.rectangle([tx, top - 62, tx + tw, top - 16], fill=col); d.polygon([(tx - 5, top - 62), (tx + tw / 2, top - 88), (tx + tw + 5, top - 62)], fill=col)
                for k in (3, tw - 6): d.rectangle([tx + k, top - 16, tx + k + 3, top], fill=col)
            for yy in range(top + 20, S, 36):
                for xx in range(x + 12, x + w - 16, 28):
                    if night:
                        if random.random() < .5: d.rectangle([xx, yy, xx + 13, yy + 19], fill=random.choice([(255, 214, 110), (255, 150, 90), (90, 230, 255), (255, 90, 190)]))
                    else: d.rectangle([xx, yy, xx + 13, yy + 19], fill=tuple(int(c * .72) for c in col) if random.random() < .7 else (255, 240, 200))
            x += w + random.randint(-6, 12)
    if night:  # bokeh discs, printed as flat circles
        ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); o = ImageDraw.Draw(ov)
        for _ in range(26):
            x, y, r = random.randint(0, S), random.randint(300, S), random.randint(18, 62)
            c = random.choice([(60, 220, 255), (255, 60, 170), (255, 190, 80), (110, 120, 255)]); o.ellipse([x - r, y - r, x + r, y + r], fill=c + (120,), outline=c + (230,), width=4)
        im = Image.alpha_composite(im.convert('RGBA'), ov)
    # fire escape right outside the glass
    d = ImageDraw.Draw(im); ink = (14, 8, 34) if night else (66, 34, 52)
    d.rectangle([0, 800, S, 820], fill=ink); d.rectangle([0, 640, S, 652], fill=ink)
    for x in range(0, S, 44): d.rectangle([x, 640, x + 7, 810], fill=ink)
    d.line([(620, 0), (1010, 640)], fill=ink, width=16); d.line([(730, 0), (1100, 610)], fill=ink, width=16)
    for k in range(12):
        t = k / 12; d.line([(620 + 390 * t, 640 * t), (735 + 370 * t, 610 * t)], fill=ink, width=8)
    save(im, 'city_night.png' if night else 'city_day.png')
city(False); city(True)

# ---------------------------------------------------------------- posters (2:3)
W, H = 600, 900
def p_nyc():
    im = grad((W, H), [(0, (255, 84, 112)), (.6, (255, 170, 80)), (1, (255, 214, 110))]); dots(im, (255, 226, 140), 26, lambda u, v: v * .9 - .1)
    d = ImageDraw.Draw(im); d.ellipse([170, 200, 430, 460], fill=(255, 240, 200)); random.seed(4); x = 0
    while x < W:
        w = random.randint(40, 90); t = random.randint(380, 640); d.rectangle([x, t, x + w, 760], fill=(38, 22, 84)); x += w
    d.polygon([(280, 380), (300, 250), (320, 380)], fill=(38, 22, 84)); d.rectangle([262, 380, 338, 760], fill=(38, 22, 84))
    for yy in range(400, 750, 24):
        for xx in range(8, W, 24):
            if random.random() < .35: d.rectangle([xx, yy, xx + 8, yy + 12], fill=(90, 230, 240))
    d.rectangle([0, 760, W, H], fill=(38, 22, 84)); ctext(d, (306, 836), 'NEW YORK', font('Impact.ttf', 124), (0, 210, 230)); ctext(d, (300, 830), 'NEW YORK', font('Impact.ttf', 124), (255, 240, 220)); save(im, 'poster_nyc.png')
def p_smash():
    im = Image.new('RGB', (W, H), (18, 160, 170)); d = ImageDraw.Draw(im)
    for k in range(18):
        a = k * math.pi / 9; d.polygon([(330, 400), (330 + 1200 * math.cos(a), 400 + 1200 * math.sin(a)), (330 + 1200 * math.cos(a + .17), 400 + 1200 * math.sin(a + .17))], fill=(40, 190, 190))
    dots(im, (10, 110, 140), 24, lambda u, v: 1.1 * math.hypot(u - .55, v - .45) - .25); d = ImageDraw.Draw(im)
    ink = (24, 16, 54)
    # shuttlecock, tilted
    T = Image.new('RGBA', (500, 600), (0, 0, 0, 0)); t = ImageDraw.Draw(T)
    t.polygon([(60, 40), (440, 40), (310, 400), (190, 400)], fill=(255, 250, 236), outline=ink)
    for k in range(7): t.line([(60 + k * 63, 40), (190 + k * 20, 400)], fill=ink, width=7)
    for y, a, b in ((180, 108, 392), (300, 154, 346)): t.line([(a, y), (b, y)], fill=(255, 70, 110), width=12)
    t.pieslice([180, 330, 320, 530], 0, 180, fill=(255, 220, 160), outline=ink, width=8); t.rectangle([184, 398, 316, 432], fill=(255, 70, 110), outline=ink, width=6)
    T = T.rotate(-32, expand=True, resample=Image.BICUBIC); im.paste(T, (-20, 40), T); d = ImageDraw.Draw(im)
    f = font('Impact.ttf', 210); ctext(d, (308, 768), 'SMASH', f, (255, 60, 130)); ctext(d, (298, 758), 'SMASH', f, (255, 236, 90), stroke_width=8, stroke_fill=ink); save(im, 'poster_smash.png')
def p_vinyl():
    im = Image.new('RGB', (W, H), (250, 206, 70)); dots(im, (255, 130, 60), 28, lambda u, v: 1 - v * 1.3); d = ImageDraw.Draw(im); c = (300, 520)
    for r, col in ((270, (28, 18, 56)), (240, (60, 40, 100)), (234, (28, 18, 56)), (200, (60, 40, 100)), (194, (28, 18, 56)), (160, (60, 40, 100)), (154, (28, 18, 56)), (96, (240, 50, 120)), (16, (250, 206, 70))): d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=col)
    d.pieslice([30, 250, 570, 790], 290, 318, fill=(0, 200, 220)); d.ellipse([204, 424, 396, 616], fill=(240, 50, 120)); d.ellipse([284, 504, 316, 536], fill=(250, 206, 70))
    ctext(d, (300, 130), 'SIDE B', font('Futura.ttc', 150), (28, 18, 56)); save(im, 'poster_vinyl.png')
def p_goal():
    im = Image.new('RGB', (W, H), (110, 40, 170)); dots(im, (70, 20, 130), 24, lambda u, v: u); d = ImageDraw.Draw(im)
    d.polygon([(0, 620), (W, 480), (W, H), (0, H)], fill=(40, 190, 110)); d.line([(0, 700), (W, 560)], fill=(240, 255, 240), width=12)
    for k in range(9): d.line([(40 + k * 14, 860 - k * 8), (330 + k * 10, 420 - k * 14)], fill=(255, 220, 90) if k % 2 else (255, 90, 120), width=9)
    d.ellipse([250, 180, 530, 460], fill=(255, 252, 240), outline=(24, 14, 50), width=10); cx, cy = 390, 320
    pent = lambda x, y, r, a: [(x + r * math.cos(a + i * 1.2566), y + r * math.sin(a + i * 1.2566)) for i in range(5)]
    d.polygon(pent(cx, cy, 48, -1.57), fill=(24, 14, 50))
    for i in range(5):
        a = -1.57 + i * 1.2566; d.line([(cx + 48 * math.cos(a), cy + 48 * math.sin(a)), (cx + 92 * math.cos(a), cy + 92 * math.sin(a))], fill=(24, 14, 50), width=8); d.polygon(pent(cx + 112 * math.cos(a), cy + 112 * math.sin(a), 26, a + 3.14), fill=(24, 14, 50))
    ctext(d, (206, 116), 'GOAL!', font('Impact.ttf', 160), (255, 230, 80), stroke_width=7, stroke_fill=(24, 14, 50)); save(im, 'poster_goal.png')
def p_code():
    im = Image.new('RGB', (W, H), (16, 18, 48)); dots(im, (40, 40, 110), 24, lambda u, v: v); d = ImageDraw.Draw(im); f = font('Arial Black.ttf', 330)
    for dx, c in ((-10, (255, 40, 130)), (10, (0, 220, 240)), (0, (255, 250, 240))): ctext(d, (300 + dx, 380), '{ }', f, c)
    ctext(d, (300, 700), 'MAKE COOL', font('Impact.ttf', 104), (255, 250, 240)); ctext(d, (300, 806), 'THINGS', font('Impact.ttf', 104), (255, 220, 70)); save(im, 'poster_code.png')
p_nyc(); p_smash(); p_vinyl(); p_goal(); p_code()

# ---------------------------------------------------------------- comics (stack of covers)
for i, (a, b, t) in enumerate([((230, 40, 80), (255, 220, 80), 'ZAP'), ((30, 120, 220), (255, 120, 60), 'BOOM'), ((40, 180, 140), (250, 240, 200), 'WHOOSH')]):
    im = Image.new('RGB', (400, 560), a); dots(im, tuple(int(c * .7) for c in a), 20, lambda u, v: v); d = ImageDraw.Draw(im); pts = []
    for k in range(28):
        r = 190 if k % 2 else 120; q = k * math.pi / 14; pts.append((200 + r * math.cos(q), 330 + r * .9 * math.sin(q)))
    d.polygon(pts, fill=b, outline=(20, 12, 40)); d.rectangle([0, 0, 400, 90], fill=(20, 12, 40)); ctext(d, (200, 46), 'COMICS', font('Impact.ttf', 74), (255, 250, 230)); ctext(d, (200, 330), t, font('Impact.ttf', 96 if len(t) < 6 else 62), (20, 12, 40)); save(im, f'comic{i}.png')

# ---------------------------------------------------------------- NYU pennant (UV: triangle point on the right)
im = Image.new('RGB', (900, 400), (87, 6, 140)); d = ImageDraw.Draw(im); dots(im, (70, 0, 118), 18, lambda u, v: u); d = ImageDraw.Draw(im)
d.rectangle([0, 0, 46, 400], fill=(250, 246, 255)); ctext(d, (300, 200), 'NYU', font('Futura.ttc', 210), (250, 246, 255), stroke_width=6, stroke_fill=(250, 246, 255)); save(im, 'pennant.png')

# ---------------------------------------------------------------- rug
im = Image.new('RGB', (1200, 800), (52, 30, 104)); d = ImageDraw.Draw(im); random.seed(3)
for r, c in ((40, (255, 96, 120)), (64, (52, 30, 104)), (84, (255, 190, 80)), (100, (40, 150, 170))): d.rectangle([r, r, 1200 - r, 800 - r], fill=c)
dots(im, (30, 120, 150), 34, lambda u, v: .55); d = ImageDraw.Draw(im)
for r, c in ((280, (255, 190, 80)), (236, (255, 96, 120)), (176, (52, 30, 104)), (92, (255, 230, 190))): d.polygon([(600 - r * 1.5, 400), (600, 400 - r), (600 + r * 1.5, 400), (600, 400 + r)], fill=c)
for x in (180, 1020):
    for y in (180, 620): d.polygon([(x - 60, y), (x, y - 60), (x + 60, y), (x, y + 60)], fill=(255, 96, 120))
d.rectangle([0, 0, 1199, 799], outline=(255, 230, 190), width=16); save(im, 'rug.png')

# ---------------------------------------------------------------- globe (rough equirectangular continents)
im = Image.new('RGB', (1440, 720), (30, 130, 190)); dots(im, (60, 170, 215), 22, lambda u, v: .5); d = ImageDraw.Draw(im)
L = [([(-168, 66), (-140, 70), (-95, 72), (-80, 64), (-60, 54), (-66, 45), (-76, 36), (-81, 26), (-90, 30), (-97, 26), (-95, 17), (-83, 9), (-105, 20), (-117, 33), (-125, 48), (-150, 60)], (250, 190, 80)),
     ([(-78, 8), (-60, 9), (-35, -6), (-40, -22), (-58, -36), (-68, -54), (-74, -46), (-70, -18), (-81, -4)], (120, 200, 90)),
     ([(-16, 14), (-6, 35), (11, 37), (32, 31), (43, 12), (51, 11), (40, -5), (35, -24), (20, -35), (12, -16), (9, 4), (-8, 5)], (255, 130, 80)),
     ([(-9, 37), (-9, 44), (0, 49), (8, 58), (18, 70), (60, 70), (105, 77), (170, 69), (160, 58), (142, 52), (128, 37), (121, 28), (108, 18), (103, 2), (98, 16), (89, 22), (79, 8), (70, 22), (57, 26), (55, 17), (44, 13), (35, 30), (36, 37), (24, 36), (14, 42)], (240, 90, 120)),
     ([(114, -22), (131, -12), (142, -11), (153, -28), (144, -39), (130, -32), (115, -34)], (250, 210, 90)),
     ([(-50, 60), (-22, 70), (-20, 82), (-60, 82)], (240, 240, 250)), ([(80, 9), (82, 7), (81, 5.8), (79.6, 7)], (255, 240, 120)),
     ([(-180, -70), (180, -70), (180, -90), (-180, -90)], (240, 240, 250))]
for pts, c in L: d.polygon([((x + 180) * 4, (90 - y) * 4) for x, y in pts], fill=c, outline=(24, 30, 80))
save(im, 'globe.png')

# ---------------------------------------------------------------- screens
def screen(n, size):
    random.seed(9); im = Image.new('RGB', size, (22, 20, 54)); d = ImageDraw.Draw(im); w, h = size
    d.rectangle([0, 0, w * .2, h], fill=(32, 28, 78)); d.rectangle([0, 0, w, 40], fill=(58, 40, 120))
    for k, c in enumerate(((255, 90, 110), (255, 200, 80), (80, 220, 140))): d.ellipse([16 + k * 28, 11, 34 + k * 28, 29], fill=c)
    y = 70
    while y < h - 30:
        x = w * .24 + random.choice([0, 36, 36, 72])
        for _ in range(random.randint(1, 5)):
            l = random.randint(30, 130); d.rounded_rectangle([x, y, x + l, y + 13], 6, fill=random.choice([(255, 90, 170), (90, 230, 250), (255, 214, 100), (180, 160, 255), (240, 240, 255)])); x += l + 14
            if x > w * .68: break
        if random.random() < .8: d.rounded_rectangle([20, y, 20 + random.randint(50, int(w * .15)), y + 10], 5, fill=(110, 100, 190))
        y += 30
    d.rounded_rectangle([w * .72, 70, w - 24, h * .55], 12, fill=(255, 80, 140)); d.ellipse([w * .78, 110, w * .92, 110 + w * .14], fill=(255, 226, 110)); save(im, n)
screen('screen_main.png', (1280, 720)); screen('screen_laptop.png', (960, 600))

# ---------------------------------------------------------------- duvet
im = Image.new('RGB', (900, 900), (44, 48, 132)); dots(im, (62, 74, 176), 40, lambda u, v: .9 - v * .8); d = ImageDraw.Draw(im)
for k, c in ((610, (250, 70, 130)), (668, (255, 200, 90)), (700, (40, 190, 200))): d.rectangle([0, k, 900, k + (46 if k == 610 else 20)], fill=c)
save(im, 'duvet.png')
