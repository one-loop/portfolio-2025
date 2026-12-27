"""Original artwork for the cozy room. Reuses the poster set from ../spiderverse-room/art."""
import math, os, random, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OLD = os.path.join(HERE, '..', 'spiderverse-room')
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = os.path.join(HERE, 'art'); F = '/System/Library/Fonts/Supplemental/'
def font(n, s): return ImageFont.truetype(F + n, s)
def save(im, n): im.convert('RGB').save(os.path.join(OUT, n)); print(n, im.size)
def grad(W, H, stops):
    im = Image.new('RGB', (1, H))
    for y in range(H):
        t = y / (H - 1)
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            if a <= t <= b: k = (t - a) / (b - a); im.putpixel((0, y), tuple(int(p + (q - p) * k) for p, q in zip(ca, cb))); break
    return im.resize((W, H))
for n in ('poster_smash', 'poster_goal', 'poster_nyc', 'pennant', 'globe', 'comic0', 'comic1', 'comic2', 'screen_laptop'): shutil.copy(os.path.join(OLD, 'art', n + '.png'), OUT)

# ---- New York at dusk, wide enough for the parallax window
def city():
    R = random.Random(7); W, H = 1536, 1024; im = grad(W, H, [(0, (66, 108, 190)), (.30, (120, 140, 214)), (.48, (208, 142, 200)), (.62, (255, 150, 150)), (.76, (255, 190, 120)), (1, (255, 170, 110))]); d = ImageDraw.Draw(im)
    for _ in range(46):  # streaky painted clouds
        y = R.randint(150, 620); x = R.randint(-200, W); l = R.randint(200, 700); c = R.choice([(236, 160, 206), (255, 184, 170), (150, 150, 220), (255, 206, 160)])
        for k in range(R.randint(2, 5)): d.line([(x + R.randint(-60, 60), y + k * 5), (x + l + R.randint(-90, 90), y + k * 5 - 3)], fill=c, width=R.randint(2, 4))
    def tower(x, w, top, col, lit, dens):
        d.rectangle([x, top, x + w, H], fill=col); d.rectangle([x, top, x + max(3, w // 7), H], fill=tuple(min(255, int(c * 1.25) + 12) for c in col))
        for yy in range(top + 12, H, 15):
            for xx in range(x + 8, x + w - 8, 12):
                if R.random() < dens: d.rectangle([xx, yy, xx + 6, yy + 7], fill=R.choice(lit))
    warm = [(255, 214, 120), (255, 180, 100), (255, 236, 170), (120, 210, 255)]
    x = -20
    while x < W: w = R.randint(50, 110); tower(x, w, R.randint(560, 720), (112, 104, 176), warm, .16); x += w + R.randint(-8, 6)
    # Empire State style spire and a tapered glass tower
    ex = 1010; c = (74, 78, 158)
    for hw, t in ((62, 560), (50, 470), (38, 400), (24, 350), (12, 318)): d.rectangle([ex - hw, t, ex + hw, H], fill=c)
    d.polygon([(ex - 7, 320), (ex, 220), (ex + 7, 320)], fill=c)
    for yy in range(410, 900, 14):
        for xx in range(ex - 34, ex + 32, 11):
            if R.random() < .42: d.rectangle([xx, yy, xx + 5, yy + 7], fill=R.choice(warm))
    gx = 430; d.polygon([(gx - 56, H), (gx - 34, 380), (gx + 34, 380), (gx + 56, H)], fill=(84, 96, 178)); d.polygon([(gx - 56, H), (gx - 34, 380), (gx - 8, 380), (gx - 20, H)], fill=(132, 140, 214)); d.line([(gx, 380), (gx, 270)], fill=(84, 96, 178), width=6)
    x = -40
    while x < W: w = R.randint(80, 170); tower(x, w, R.randint(690, 830), R.choice([(58, 58, 132), (66, 60, 140), (48, 52, 118)]), warm, .34); x += w + R.randint(-6, 10)
    x = -30
    while x < W:
        w = R.randint(110, 220); t = R.randint(840, 930); tower(x, w, t, R.choice([(36, 36, 92), (42, 36, 96)]), warm, .40)
        if R.random() < .5: tx = x + w // 3; d.rectangle([tx, t - 46, tx + 32, t - 12], fill=(30, 28, 78)); d.polygon([(tx - 5, t - 46), (tx + 16, t - 68), (tx + 37, t - 46)], fill=(30, 28, 78)); d.rectangle([tx + 4, t - 12, tx + 7, t], fill=(30, 28, 78)); d.rectangle([tx + 25, t - 12, tx + 28, t], fill=(30, 28, 78))
        x += w + R.randint(-4, 12)
    save(im, 'city_dusk.png')
city()

# ---- red patterned rug
def rug():
    R = random.Random(5); W, H = 900, 1320; im = Image.new('RGB', (W, H), (150, 22, 52)); d = ImageDraw.Draw(im)
    for r, c in ((26, (214, 60, 70)), (40, (96, 18, 52)), (120, (232, 70, 72)), (134, (186, 26, 54))): d.rectangle([r, r, W - r, H - r], fill=c)
    def flower(x, y, s, c, c2):
        for k in range(8): a = k * math.pi / 4; q = s * .55; d.ellipse([x + q * math.cos(a) - s * .34, y + q * math.sin(a) - s * .34, x + q * math.cos(a) + s * .34, y + q * math.sin(a) + s * .34], fill=c)
        d.ellipse([x - s * .3, y - s * .3, x + s * .3, y + s * .3], fill=c2)
    for i in range(9):
        for y in (80, H - 80): flower(80 + i * (W - 160) / 8, y, 30, (222, 96, 84) if i % 2 else (236, 160, 110), (96, 18, 52))
    for i in range(1, 13):
        for x in (80, W - 80): flower(x, 80 + i * (H - 160) / 13, 30, (222, 96, 84) if i % 2 else (236, 160, 110), (96, 18, 52))
    for _ in range(70): x, y = R.randint(190, W - 190), R.randint(190, H - 190); flower(x, y, R.randint(14, 30), R.choice([(214, 58, 66), (156, 18, 48), (232, 96, 84)]), R.choice([(240, 170, 120), (110, 14, 44)]))
    for s, c in ((1, (110, 14, 44)), (.9, (228, 66, 70)), (.7, (150, 20, 50)), (.55, (240, 150, 104)), (.42, (176, 26, 54))): d.polygon([(W / 2, H / 2 - 330 * s), (W / 2 + 210 * s, H / 2), (W / 2, H / 2 + 330 * s), (W / 2 - 210 * s, H / 2)], fill=c)
    flower(W / 2, H / 2, 70, (240, 170, 120), (110, 14, 44)); save(im, 'rug_red.png')
rug()

# ---- book spines: 32 columns. Top 86% spine art, next strip plain cover, bottom strip page edges
def spines():
    R = random.Random(3); N, w, H = 32, 48, 512; im = Image.new('RGB', (N * w, H)); d = ImageDraw.Draw(im)
    pal = [(224, 214, 196), (236, 226, 206), (206, 192, 178), (176, 58, 60), (208, 92, 62), (58, 88, 150), (38, 52, 104), (232, 176, 92), (96, 128, 128), (122, 66, 104), (60, 110, 112), (150, 44, 66), (244, 236, 222), (92, 74, 120), (198, 128, 84), (44, 44, 78)]
    for i in range(N):
        c = pal[i % 16]; c = tuple(max(0, min(255, v + R.randint(-12, 12))) for v in c); x = i * w; d.rectangle([x, 0, x + w, H], fill=c); dark = sum(c) < 380; ink = (240, 226, 196) if dark else (52, 38, 66); acc = R.choice([(230, 90, 70), (240, 190, 90), (80, 150, 170), ink])
        d.rectangle([x, 0, x + 5, 440], fill=tuple(int(v * .8) for v in c)); k = i % 4
        if k == 0: d.rectangle([x, 40, x + w, 62], fill=acc); d.rectangle([x, 380, x + w, 392], fill=acc)
        if k == 1: d.rectangle([x + 8, 70, x + w - 6, 230], fill=acc)
        if k == 2: d.ellipse([x + 12, 372, x + w - 10, 398], fill=acc)
        for j in range(R.randint(1, 2)):  # abstract lettering, no real titles
            xx = x + 17 + j * 13; y = 90
            while y < 330: l = R.randint(8, 26); d.rectangle([xx, y, xx + 6, y + l], fill=ink if k != 1 or y > 235 else c); y += l + 7
        d.rectangle([x, 440, x + w, 475], fill=c); d.rectangle([x, 476, x + w, H], fill=(232, 214, 180))
        for q in range(480, H, 6): d.line([(x, q), (x + w, q)], fill=(204, 182, 148))
    save(im, 'spines.png')
spines()

# ---- framed prints
def paper(w, h, c=(226, 208, 176)): im = Image.new('RGB', (w, h), c); return im, ImageDraw.Draw(im)
def cassette():
    im, d = paper(480, 640); ink = (58, 42, 62); d.rounded_rectangle([60, 210, 420, 450], 22, fill=ink); d.rounded_rectangle([86, 234, 394, 372], 10, fill=(208, 120, 84))
    for x in (165, 315): d.ellipse([x - 48, 262, x + 48, 358], fill=ink); d.ellipse([x - 18, 292, x + 18, 328], fill=(226, 208, 176))
    d.polygon([(130, 450), (160, 398), (320, 398), (350, 450)], fill=(88, 66, 88)); [d.line([(240, 200), (240 + 60 * math.sin(a), 200 - 90 * math.cos(a))], fill=(70, 110, 84), width=10) for a in (-.9, -.45, 0, .45, .9)]
    d.text((240, 540), 'SIDE A', font=font('Futura.ttc', 56), fill=ink, anchor='mm'); save(im, 'print_cassette.png')
def sun():
    im, d = paper(480, 480, (240, 218, 176)); d.ellipse([110, 100, 370, 360], fill=(206, 36, 48)); d.polygon([(110, 300), (200, 190), (250, 250), (300, 200), (372, 300), (330, 350), (150, 350)], fill=(240, 218, 176)); d.line([(150, 330), (330, 330)], fill=(206, 36, 48), width=10); d.rectangle([24, 24, 456, 456], outline=(206, 36, 48), width=6)
    d.text((240, 412), 'GOOD NIGHT CITY', font=font('Futura.ttc', 38), fill=(60, 32, 48), anchor='mm'); save(im, 'print_sun.png')
def street():
    R = random.Random(2); im = grad(760, 860, [(0, (70, 20, 54)), (.5, (150, 44, 70)), (1, (60, 18, 48))]); d = ImageDraw.Draw(im); d.polygon([(300, 480), (460, 480), (720, 860), (40, 860)], fill=(110, 34, 60))
    for s in (-1, 1):
        for k in range(6): x = 380 + s * (90 + k * 58); t = 330 - k * 52; w = 56; d.rectangle([x - w / 2, t, x + w / 2, 560 + k * 48], fill=(74 - k * 6, 22, 52)); [d.rectangle([x - 18 + (i % 2) * 22, t + 24 + i // 2 * 40, x - 4 + (i % 2) * 22, t + 46 + i // 2 * 40], fill=R.choice([(255, 150, 90), (255, 90, 90), (120, 30, 60)])) for i in range(10)]
    for i in range(12): x = 60 + i * 58; y = 150 + 60 * math.sin(i * .28 + .3); d.ellipse([x - 12, y - 14, x + 12, y + 14], fill=(255, 170, 96)); d.line([(x, y - 14), (x + 58, y - 10)], fill=(40, 10, 34), width=3)
    d.rectangle([80, 520, 250, 580], fill=(255, 110, 90)); d.text((165, 550), 'DINER', font=font('Impact.ttf', 52), fill=(60, 14, 40), anchor='mm'); save(im, 'print_street.png')
def botanic():
    im, d = paper(360, 480, (214, 206, 186)); d.line([(180, 430), (180, 90)], fill=(58, 88, 74), width=8)
    for i in range(7): y = 380 - i * 46; [d.ellipse([180 + s * 62 - 44, y - 40, 180 + s * 62 + 44, y - 8], fill=(74, 118 + i * 6, 92)) for s in (-1, 1)]
    save(im, 'print_botanic.png')
def subway():
    im, d = paper(360, 520, (232, 226, 212))
    for i, c in enumerate(((214, 50, 52), (44, 96, 182), (244, 150, 40), (52, 140, 84), (128, 64, 150))): x = 60 + i * 52; pts = [(x, 40), (x, 150 + i * 22), (x + 60 - i * 26, 230 + i * 18), (x + 60 - i * 26, 480)]; d.line(pts, fill=c, width=13, joint='curve'); [d.ellipse([p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9], fill=(255, 255, 250), outline=(40, 34, 60), width=4) for p in pts]
    save(im, 'print_subway.png')
cassette(); sun(); street(); botanic(); subway()
im = Image.new('RGB', (800, 800), (46, 66, 128)); d = ImageDraw.Draw(im); R = random.Random(1)
for _ in range(170): x, y, r = R.randint(0, 800), R.randint(0, 800), R.randint(5, 13); d.ellipse([x - r, y - r, x + r, y + r], fill=R.choice([(74, 98, 170), (232, 200, 130), (34, 48, 104)]))
save(im, 'duvet_blue.png')
