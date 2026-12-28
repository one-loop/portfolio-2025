"""The view from the window in three layers (sky, far buildings, near buildings) so the shader can move them apart."""
from kit import *
A = {}
W, H = 1536, 640
class Clear(Art):
    def __init__(s, w, h): super().__init__(w, h, 'none', 1.5, 0); s.out = []
def sky():
    a = Art(W, H, '#1c2a6a', 5, .03); a.rect(0, 0, W, H, a.grad([(0, '#1a2560'), (.30, '#34489c'), (.52, '#7a5cb8'), (.70, '#d9689c'), (.84, '#ff9a72'), (1, '#ffd089')])); rn = random.Random(6)
    a.dots('#ffc27a', 15, lambda u, v: max(0, v - .62) * 1.7, op=.55); a.dots('#141c50', 15, lambda u, v: max(0, .42 - v) * 1.3, op=.5)
    for k in range(34):      # long brushed clouds
        y = rn.uniform(30, 520); x = rn.uniform(-200, W); l = rn.uniform(160, 620); t = rn.uniform(5, 26) * (1.2 - y / H); c = '#2a2f74' if y < 230 else ('#8a4f9c' if y < 370 else '#ffb99a'); a.path(f'M{x},{y} C{x + l * .3},{y - t} {x + l * .7},{y - t * .7} {x + l},{y} C{x + l * .7},{y + t * .5} {x + l * .3},{y + t * .6} {x},{y}Z', c, opacity=rn.uniform(.35, .75))
    return a
WIN = ['#ffd98a', '#ffe9b0', '#ffb765', '#8fe0f0']
def far():
    a = Clear(W, H); skyline(a, H, W, 130, 300, '#6a4f9e', 11, (34, 80), win=['#ffc98f', '#c98ac0'], wc=9, prob=.24); skyline(a, H, W, 90, 240, '#4a3c86', 23, (36, 92), win=WIN, wc=9, prob=.30)
    x = 960; a.path(f'M{x - 34},640 V330 H{x - 26} V262 H{x - 17} V214 H{x - 9} L{x},96 L{x + 9},214 H{x + 17} V262 H{x + 26} V330 H{x + 34} V640Z', '#3c3278'); a.path(''.join(f'M{x - 28 + i * 8},{342 + j * 13}h4v7h-4z' for i in range(8) for j in range(23) if (i * 7 + j * 3) % 5), '#ffd98a'); a.rect(x - 8, 218, 16, 40, '#ff8a9a')
    x = 470; a.path(f'M{x - 30},640 V300 L{x},188 L{x + 30},300 V640Z', '#3c3278'); a.path(''.join(f'M{x - 24 + i * 8},{312 + j * 13}h4v7h-4z' for i in range(7) for j in range(25) if (i * 5 + j * 3) % 4), '#ffd98a'); a.line([(x, 190), (x, 130)], '#3c3278', 4); return a
def near():
    a = Clear(W, H); rn = random.Random(12); x = -10
    while x < W:
        b = rn.uniform(90, 190); h = rn.uniform(110, 330); c = rn.choice(['#231d56', '#2a2260', '#1d1a4c', '#30245e']); a.rect(x, H - h, b, h + 4, c); a.rect(x - 4, H - h - 7, b + 8, 9, '#171440'); a.rect(x, H - h, 7, h, '#4a3a86'); cw, ch = rn.choice([(22, 30), (18, 26), (26, 34)]); d = {}
        for i in range(int((b - 18) / cw)):
            for j in range(int((h - 16) / ch)): d.setdefault(rn.choice(WIN) if rn.random() < .44 else '#171440', []).append(f'M{x + 14 + i * cw:.0f},{H - h + 14 + j * ch:.0f}h{cw * .58:.0f}v{ch * .58:.0f}h{-cw * .58:.0f}z')
        for q, p in d.items(): a.path(''.join(p), q)
        k = rn.random()
        if k < .34: t = x + b * .5; a.path(f'M{t - 20},{H - h - 8} l5,-22 M{t + 20},{H - h - 8} l-5,-22', stroke='#171440', stroke_width=4); a.rect(t - 21, H - h - 66, 42, 38, '#5a3a52'); a.path(f'M{t - 25},{H - h - 66} L{t},{H - h - 90} L{t + 25},{H - h - 66}Z', '#171440')
        elif k < .6: a.rect(x + b * .2, H - h - 28, 34, 22, '#171440'); a.line([(x + b * .7, H - h), (x + b * .7, H - h - 58)], '#171440', 4); a.line([(x + b * .7 - 12, H - h - 46), (x + b * .7 + 12, H - h - 46)], '#171440', 3)
        x += b + rn.uniform(-2, 16)
    for x, y, t, c in ((250, 452, 'HOTEL', '#ff5fa8'), (1130, 470, 'DINER', '#4ff0ff')): a.rect(x - 22, y - 30, 44, 176, '#120f36', 6, stroke=c, stroke_width=4); [a.text(x, y + 2 + i * 31, ch, 32, c, 'DIN Condensed', font_weight='bold') for i, ch in enumerate(t)]
    a.rect(660, 388, 196, 88, '#120f36', 6, stroke='#ffd84a', stroke_width=5); a.text(758, 450, 'one-loop', 48, '#ffd84a', 'Marker Felt'); [a.rect(x, 476, 7, 60, '#120f36') for x in (690, 820)]; return a
A.update(city_sky=sky(), city_far=far(), city_near=near())

# The same buildings on a sunny afternoon: repainted by colour, so every roof and window stays where it was.
SUN = {'#6a4f9e': '#a9bfd8', '#4a3c86': '#8ea6c4', '#3c3278': '#8197b8', '#ffc98f': '#c6d8e8', '#c98ac0': '#d8e4ee', '#ffd98a': '#e9f0f2', '#ffe9b0': '#cfe2ee', '#ffb765': '#ffe3b0', '#8fe0f0': '#a9d2e6', '#ff8a9a': '#e88a7a',
       '#231d56': '#b8694a', '#2a2260': '#d08d5c', '#1d1a4c': '#9c5a48', '#30245e': '#c9a27a', '#171440': '#5b4a5c', '#4a3a86': '#f0bd84', '#5a3a52': '#94583c', '#120f36': '#4a3548', '#ff5fa8': '#f0899c', '#4ff0ff': '#8fd6d8'}
def repaint(a):
    b = Clear(W, H); t = ''.join(a.out)
    for k, v in SUN.items(): t = t.replace(k, v)
    b.out = [t]; return b
def day_sky():
    a = Art(W, H, '#4fa3e0', 5, .03); a.rect(0, 0, W, H, a.grad([(0, '#3f8fd8'), (.40, '#74b8ea'), (.68, '#b5dcf0'), (.86, '#fbe6bf'), (1, '#ffd79a')])); rn = random.Random(9); a.dots('#ffffff', 15, lambda u, v: max(0, v - .55) * 1.1, op=.35)
    for k in range(13):      # heaped clouds with a warm underside
        x = (k * 137 + rn.uniform(-40, 40)) % W; y = 90 + (k * 97) % 330; s = rn.uniform(.6, 1.25) * (1.25 - y / H); puffs = [(rn.uniform(-90, 90) * s, rn.uniform(-26, 4) * s, rn.uniform(24, 46) * s) for _ in range(9)]
        for dx in (-W, 0, W):
            for q, c in ((9 * s, '#e9c9b4'), (0, '#ffffff')): [a.circle(x + dx + px, y + py + q, r, c) for px, py, r in puffs]; a.rect(x + dx - 112 * s, y - 14 * s + q, 224 * s, 26 * s, c, 13 * s)
    return a
DAY = dict(city_sky=day_sky(), city_far=repaint(A['city_far']), city_near=repaint(A['city_near']))
