"""The view from the window: a leafy tree close to the glass, more greenery behind it and a row of old houses across the street.
Each layer is drawn twice, at dusk and on a sunny afternoon, with every leaf in the same place.

Lengths are metres on a flat sheet standing DEPTH metres behind the glass, in the room's own coordinates (x to the right, y up), so the
shader can look them up from any side. A grey mask, shared by both times of day, holds two things: 0 to .5 is how solid a point is, .5 to 1 how
much snow settles on it.
python3 street.py <folder> draws the layers and shows them through the window from the usual place and from close by."""
import math, random, sys
import numpy as np
from PIL import Image, ImageDraw

#        x0    x1    y0    y1    depth  place in the picture (x, y, w, h)
LAYERS = {
    'house': (-5.3, 4.7, -1.4, 3.1, 5.0, (0, 0, 2048, 922)),
    'back': (-4.4, 3.8, -1.3, 3.0, 3.3, (0, 930, 1024, 537)),
    'tree': (-3.3, 3.1, -.45, 3.25, 1.9, (0, 1476, 2048, 1184)),
}
SIZE = (2048, 2660)
INK = ('#150f33', '#2b2338')
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
mix = lambda a, b, t: tuple(round(p + (q - p) * t) for p, q in zip(a, b))
ease = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (v - a) / (b - a))))


class Sheet:
    """One layer: a dusk picture, an afternoon picture, what is solid and where snow lies, all drawn together."""
    SS = 3

    def __init__(s, name, ground, layers=None):
        s.x0, s.x1, s.y0, s.y1, _, (_, _, s.w, s.h) = (layers or LAYERS)[name]
        s.k = s.w * s.SS / (s.x1 - s.x0); size = (s.w * s.SS, s.h * s.SS)
        s.pics = [Image.new('RGB', size, rgb(c)) for c in ground]; s.solid, s.snow = Image.new('L', size, 0), Image.new('L', size, 0)
        s.d = [ImageDraw.Draw(i) for i in (*s.pics, s.solid, s.snow)]

    def px(s, pts): return [((x - s.x0) * s.k, (s.y1 - y) * s.k) for x, y in pts]
    def tones(s, c): return [rgb(v) if isinstance(v, str) else v for v in (c if isinstance(c, (tuple, list)) else (c, c))]

    def poly(s, pts, c, ink=0, snow=0, line=INK):
        """ink: width of the outline in pixels of the finished picture."""
        p = s.px(pts)
        for d, v in zip(s.d, (*s.tones(c), 255, round(255 * snow))): d.polygon(p, fill=v)
        if ink: s.line(pts + pts[:2], line, ink, snow=None)

    def line(s, pts, c, w, snow=0):
        """snow None leaves the snow below as it is."""
        p, w = s.px(pts), max(1, round(w * s.SS))
        for d, v in zip(s.d, (*s.tones(c), 255, None if snow is None else round(255 * snow))):
            if v is not None: d.line(p, fill=v, width=w, joint='curve')

    def rect(s, x, y, w, h, c, ink=0, snow=0): s.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], c, ink, snow)

    def disc(s, x, y, r, c, ink=0): s.poly([(x + r * math.cos(a * .5236), y + r * math.sin(a * .5236)) for a in range(12)], c, ink)

    def done(s):
        """dusk, afternoon and the mask at the finished size"""
        small = lambda i: np.asarray(i.resize((s.w, s.h), Image.LANCZOS), float)
        solid, snow = small(s.solid), small(s.snow); mask = solid * .5 + np.minimum(snow, solid) * .5
        return [Image.fromarray(a.round().clip(0, 255).astype('uint8')) for a in (*map(small, s.pics), mask)]


# ------------------------------------------------------------ leaves
SUN = np.array([-.50, .74, .45])      # from the upper left, a little towards us (z points at the window)
LEAF = [('#17284a', '#1c4a38'), ('#1d4654', '#2b6a3c'), ('#2b7058', '#458f3f'), ('#4f9a5a', '#74b545'), ('#93c063', '#abd552'), ('#f2c074', '#e6ee86')]
FAR = [('#22285a', '#3a6b55'), ('#28436a', '#4c855c'), ('#346170', '#679d62'), ('#4f8176', '#8ab96b'), ('#7ea07a', '#aacf7c'), ('#c0a488', '#cfe39a')]
SHAPE = [(0, 0), (.16, .15), (.36, .235), (.58, .215), (.80, .11), (1, 0)]      # half a leaf, from the stalk to the tip


def leaves(sheet, clumps, size, density, tones, seed, ink=.8, blossom=0, flower=('#f0a0b0', '#fff2ea')):
    """Leaves around clumps (x, y, z, radius). They hang outwards and down, are brightest where the sun reaches them, and go dark inside the crown."""
    rn = np.random.default_rng(seed); C = np.array([c[:3] for c in clumps], float); R = np.array([c[3] for c in clumps], float); squash = np.array([1, .74, .8]); todo = []
    for k, (c, r) in enumerate(zip(C, R)):
        n = int(density * r * r); way = rn.normal(size=(n, 3)); way /= np.linalg.norm(way, axis=1)[:, None]; far = r * rn.uniform(.35, 1.08, n) ** .55; at = c + way * far[:, None] * squash
        light = way @ SUN * .5 + .5
        shade = np.zeros(n); above = np.zeros(n)
        for j in range(len(C)):      # do other clumps stand between this leaf and the sun, or the sky?
            if j == k: continue
            for ray, out, reach in ((SUN, shade, .92), (np.array([0, 1., 0]), above, .8)):
                q = (C[j] - at) / squash; u = ray / squash; t = q @ u / (u @ u); miss = np.linalg.norm(q - t[:, None] * u, axis=1) / (R[j] * reach); out += np.where(t > 0, np.clip(1.25 - miss, 0, 1), 0)
        light = light * (1 - .50 * np.clip(shade, 0, 1.2) / 1.2) * (.62 + .38 * far / r); tone = light * 6.1 - .55 + rn.normal(0, .55, n)
        cold = np.clip((way[:, 1] - .15) * 1.7, 0, 1) * np.clip(1 - above * .9, 0, 1) * (rn.random(n) < .86)
        for i in range(n): todo.append((at[i, 2] + rn.normal(0, .03), at[i], way[i], tone[i], cold[i], rn.random(4)))
    todo.sort(key=lambda t: t[0])
    for z, (x, y, _), (wx, wy, wz), tone, cold, u in todo:
        a = math.atan2(wy * .8 - .62, wx + (u[0] - .5) * .5) + (u[1] - .5) * 1.5; l = size * (.72 + .55 * u[2]); wide = .55 + .55 * u[3]; ca, sa = math.cos(a) * l, math.sin(a) * l
        def half(q): return [(x + px * ca - q * py * wide * sa, y + px * sa + q * py * wide * ca) for px, py in SHAPE]
        top = len(tones) - 1; t = int(min(top, max(0, tone))); up, low = half(1), half(-1); lighter = tones[min(top, t + (tone % 1 > .45))]; first, second = (up, low) if ca > 0 else (low, up)
        sheet.poly(up + low[-2:0:-1], tones[t], ink, cold, line=tones[max(0, t - 2)] if t > 1 else INK if t else tones[0]); sheet.poly(first, lighter, 0, cold)
        if blossom and u[3] > 1 - blossom: sheet.disc(x, y, size * .2, flower, .6)


def limb(sheet, pts, r0, r1, seed=0, bark=(('#2a1d45', '#5b4337'), ('#4b3560', '#8f6b4e'), ('#c98672', '#c9a072'))):
    """A branch along a smooth line through pts, thick to thin, lit on its upper left side. Returns the line."""
    P = np.array(pts, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); line = []; rn = random.Random(seed)
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, 12, endpoint=False): a, b, c, d = P[i - 1:i + 3]; line.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    line = np.array(line + [P[-2]]); way = np.gradient(line, axis=0); side = np.stack([-way[:, 1], way[:, 0]], 1) / np.linalg.norm(way, axis=1)[:, None]; side[side @ np.array([-.55, .83]) < 0] *= -1
    r = np.linspace(r0, r1, len(line)); strip = lambda a, b: [tuple(v) for v in line + side * (r * a)[:, None]] + [tuple(v) for v in (line + side * (r * b)[:, None])[::-1]]
    sheet.poly(strip(1, -1), bark[0], 1.3); sheet.poly(strip(.94, -.15), bark[1]); sheet.poly(strip(.94, .55), bark[2], 0, .9 if abs(way[len(way) // 2, 0]) > abs(way[len(way) // 2, 1]) else 0)
    for _ in range(int(r0 * 260)): i = rn.randrange(2, len(line) - 6); q = rn.uniform(-.7, .5); sheet.line([tuple(line[i + j] + side[i + j] * r[i + j] * q) for j in range(4)], bark[0], .9, None)
    return line


def tree():
    """The crown fills the upper half and hangs down on the right, so the house shows through below and between the branches."""
    s = Sheet('tree', LEAF[1]); rn = random.Random(4)
    trunk = [(1.06, -.7), (.96, -.05), (.82, .50), (.68, .95), (.52, 1.45), (.32, 2.0), (.12, 2.9)]
    limbs = [([(.86, .36), (.70, .80), (.34, 1.12), (-.20, 1.29), (-.92, 1.36), (-1.75, 1.60), (-2.6, 1.72)], .070, .012), ([(.92, .16), (.92, .62), (1.20, 1.18), (1.75, 1.55), (2.7, 1.75)], .064, .012), ([(.60, .96), (.30, 1.10), (-.06, 1.04), (-.42, 1.10), (-.80, 1.00)], .030, .006),
             ([(.02, 1.23), (-.24, 1.40), (-.66, 1.70), (-1.15, 2.2)], .036, .01), ([(.50, 1.50), (.62, 1.80), (.98, 2.15), (1.5, 2.6)], .040, .01), ([(-.70, 1.345), (-1.05, 1.36), (-1.45, 1.27), (-1.80, 1.12)], .024, .005), ([(1.12, 1.06), (1.24, 1.10), (1.42, .97), (1.70, .82)], .026, .006)]
    back, front = [], []
    for i in range(150):      # the crown, thinner towards its lower edge and with a few holes to look through
        x = -3.3 + 6.4 * ((i * .6180) % 1); edge = 1.32 + .12 * math.sin(x * 2.9 + .8) + .09 * math.sin(x * 6.1) - .36 * ease(.15, .9, x) - .34 * ease(-1.25, -2.1, x)
        y = edge + (3.35 - edge) * rn.random() ** 1.15; hole = any(math.hypot((x - a) / r, (y - b) / r) < 1 for a, b, r in ((-1.02, 1.66, .20), (.06, 1.72, .17), (-.30, 2.45, .24), (1.02, 1.62, .16), (-1.75, 2.35, .2)))
        if not hole: (back if i % 3 else front).append((x, y, rn.uniform(-.6, -.05) if i % 3 else rn.uniform(.05, .5), rn.uniform(.15, .27) + .05 * ease(1.6, 2.6, y)))
    front += [(-.80, 1.00, .3, .13), (-.56, 1.08, .2, .12), (-1.02, 1.12, .25, .13), (-.05, 1.08, .3, .14), (-1.80, 1.06, .3, .2), (-1.50, 1.22, .2, .15), (.30, .98, .35, .16), (.62, 1.02, .3, .18), (1.70, .80, .3, .2), (1.42, .96, .3, .17), (.10, 1.24, .1, .15), (-.36, 1.36, .2, .15), (-.62, 1.44, .15, .14), (1.15, .92, .35, .15)]
    leaves(s, back, .086, 3000, LEAF[:5], 1)
    for i, (p, a, b) in enumerate(limbs): limb(s, p, a, b, i + 2)
    limb(s, trunk, .150, .014, 1)
    for x, y, _, r in front + back[::4]:      # twigs from the nearest limb into each clump
        near = min((q for p, *_ in limbs for q in p[2:]), key=lambda q: math.dist(q, (x, y)))
        if .08 < math.dist(near, (x, y)) < .7: limb(s, [near, ((near[0] + x) / 2 + rn.uniform(-.05, .05), (near[1] + y) / 2 + .05), (x, y - r * .2)], .010, .004)
    leaves(s, front, .086, 2700, LEAF, 2); return s.done()


def back():
    """A smaller tree by the house, and bushes along the street."""
    s = Sheet('back', FAR[1]); rn = random.Random(8); c = []
    for x, y, r, n in ((-3.5, 1.25, .80, 12), (-2.45, .45, .52, 7), (1.75, .50, .50, 7), (2.6, 1.05, .85, 12)):      # round crowns on both sides
        limb(s, [(x + .1, -1.4), (x, -.4), (x - .05, y)], .07, .04, 3)
        for i in range(n): a = i * 2.4; q = r * math.sqrt((i + .5) / n); c.append((x + q * math.cos(a), y + q * math.sin(a) * .9, rn.uniform(-.3, .3), rn.uniform(.26, .38)))
    for i in range(30): x = -4.4 + 8.2 * i / 29; c.append((x, -.78 + .16 * math.sin(x * 2.3) + rn.uniform(-.1, .1), rn.uniform(-.2, .4), rn.uniform(.24, .34)))
    for i in range(34): c.append((-4.4 + 8.2 * i / 33, -1.12 + .10 * (-1) ** i, rn.uniform(.8, 1.1), rn.uniform(.22, .30)))      # in front, seen from above
    s.rect(-4.5, -1.4, 8.4, .5, FAR[1]); leaves(s, c, .125, 900, FAR, 5, .6, .06); return s.done()


# ------------------------------------------------------------ the houses
WARM = [('#ffd98a', '#a9cbd8'), ('#ffc46a', '#98bccd'), ('#ffe6ae', '#b9d7df')]; OFF = ('#2f2a66', '#7ea3b8')


def window(s, x, y, w, h, lit, frame=('#3a2850', '#5a4334'), cols=2, rows=2, curtain=True, sill=True):
    """x is the middle, y the lower edge"""
    l = x - w / 2; glass = WARM[lit] if lit is not None else OFF; s.rect(l - .028, y - .028, w + .056, h + .056, frame, 1.1); s.rect(l, y, w, h, glass)
    if lit is not None: s.poly([(l, y), (l + w, y), (l + w, y + h * .35), (l, y + h * .22)], ('#ffb45e', '#8fb2c4'))
    if curtain:
        c = ('#ffe9c4', '#f6efe0') if lit is not None else ('#4a4183', '#cfd9da'); e = ('#e0a266', '#d5cbb8') if lit is not None else ('#37306f', '#b3c1c6')
        for q in (-1, 1): a = x + q * w / 2; s.poly([(a, y), (a - q * w * .16, y), (a - q * w * .24, y + h * .5), (a - q * w * .36, y + h), (a, y + h)], c); s.line([(a - q * w * .10, y), (a - q * w * .14, y + h)], e, .9)
    s.poly([(l + w * .55, y + h), (l + w * .72, y + h), (l + w * .30, y), (l + w * .13, y)], tuple(mix(rgb(g), (255, 255, 255), .22) for g in glass)) if not curtain else None
    for i in range(1, cols): s.line([(l + w * i / cols, y), (l + w * i / cols, y + h)], frame, 2.2)
    for i in range(1, rows): s.line([(l, y + h * i / rows), (l + w, y + h * i / rows)], frame, 1.6)
    s.rect(l, y + h - .035, w, .035, tuple(mix(rgb(g), rgb('#3a2850'), .45) for g in glass))
    if sill: s.rect(l - .06, y - .065, w + .12, .04, ('#8f6f94', '#e8dcc4'), .9, 1)


def roof(s, x0, x1, y0, y1, inset, c, dark, light):
    """Tiles in rows, with rounded lower edges and a ridge on top"""
    s.poly([(x0, y0), (x1, y0), (x1 - inset, y1), (x0 + inset, y1)], c, 1.4, .92); rows = 9
    for j in range(rows):
        t0, t1 = j / rows, (j + 1) / rows; ya, yb = y1 + (y0 - y1) * t0, y1 + (y0 - y1) * t1; a, b = x0 + inset * (1 - t1), x1 - inset * (1 - t1); n = int((b - a) / .105)
        s.line([(a, yb), (b, yb)], dark, 1.5, None)
        for i in range(n):
            x = a + (b - a) * (i + .5 * (j % 2)) / n
            if x0 + inset * (1 - t0) < x < x1 - inset * (1 - t0): s.line([(x, yb), (x, ya)], dark, 1.0, None); s.line([(x + .03, yb + .012), (x + .03, ya - .012)], light, 1.2, None) if (i * 7 + j * 5) % 3 == 0 else None
    s.rect(x0 + inset - .06, y1 - .015, x1 - x0 - 2 * inset + .12, .07, light, 1.2, 1); s.rect(x0 - .02, y0 - .05, x1 - x0 + .04, .06, dark, 1.2, .5)


def pot(s, x, y, r=.05, seed=0, flower=None):
    rn = random.Random(seed); s.poly([(x - r * .7, y), (x + r * .7, y), (x + r, y + r * 1.4), (x - r, y + r * 1.4)], ('#a5506a', '#c9744f'), .9)
    for i in range(17): a = rn.uniform(.35, 2.8); q = rn.uniform(1.2, 2.9) * r; s.line([(x, y + r * 1.4), (x + q * math.cos(a), y + r * 1.4 + q * math.sin(a))], rn.choice(LEAF[2:5]), 1.7)
    if flower: [s.disc(x + rn.uniform(-1.6, 1.6) * r, y + rn.uniform(2.3, 4) * r, r * .32, flower) for _ in range(6)]


def shutters(s, x, y, w, h, c):
    dark = tuple(mix(v, rgb('#1d1740'), .35) for v in s.tones(c))
    for q in (-1, 1):
        a = x + q * (w / 2 + .10); s.rect(a - .065, y - .02, .13, h + .04, c, 1.1)
        for i in range(1, 7): s.line([(a - .045, y + h * i / 7), (a + .045, y + h * i / 7)], dark, 1)


def box(s, x, y, w, seed, flower):
    """A box of flowers under a window"""
    rn = random.Random(seed); s.rect(x - w / 2, y - .085, w, .085, ('#6d4258', '#a8704c'), 1, .4)
    for _ in range(int(w * 90)): a = x + rn.uniform(-.5, .5) * w; b = y + rn.uniform(-.055, .06); s.poly([(a, b), (a + .022, b + .018), (a + rn.uniform(.03, .05), b + rn.uniform(-.02, .03)), (a + .02, b - .014)], rn.choice(LEAF[1:4]))
    for _ in range(int(w * 30)): s.disc(x + rn.uniform(-.48, .48) * w, y + rn.uniform(-.04, .075), rn.uniform(.013, .021), flower if rn.random() < .75 else ('#ffe9d8', '#ffffff'))


def ivy(s, line, seed):
    """Climbs along the edge of a house"""
    rn = random.Random(seed); clumps = []
    for (xa, ya), (xb, yb) in zip(line, line[1:]): clumps += [(xa + (xb - xa) * t + rn.uniform(-.06, .06), ya + (yb - ya) * t, rn.uniform(-.05, .05), rn.uniform(.08, .16)) for t in (0, .25, .5, .75)]
    leaves(s, clumps, .060, 3600, LEAF[:5], seed, .6)


def shop(s, x0, w, c, seed=1):
    """A small shop on the ground floor under a striped awning, lit from inside"""
    rn = random.Random(seed); wood = ('#4a2f56', '#7b5236'); s.rect(x0, -1, w, .66, wood, 1.2); s.rect(x0 + .06, -.92, w * .62, .50, WARM[0]); door = x0 + w * .62 + .14; s.rect(door, -1, w - w * .62 - .22, .58, WARM[1], 1)
    for i in range(1, 4): s.line([(x0 + .06 + w * .155 * i, -.92), (x0 + .06 + w * .155 * i, -.42)], wood, 1.8)
    for j in range(2):      # things on the shelves
        s.line([(x0 + .06, -.86 + .22 * j), (x0 + .06 + w * .62, -.86 + .22 * j)], wood, 1.6)
        for i in range(9): h = rn.uniform(.05, .12); s.rect(x0 + .10 + i * w * .066, -.85 + .22 * j, .07, h, rn.choice((('#c0744e', '#d99a5c'), ('#b0506a', '#d8705c'), ('#6a6fae', '#7fa8b4'), ('#e8a860', '#f0cf8a'))), .7)
    n = max(6, round(w / .16)); step = (w + .16) / n
    for i in range(n): a = x0 - .08 + i * step; q = c if i % 2 == 0 else ('#f0d2c4', '#fbf4e6'); s.poly([(a + .03, -.20), (a + step + .03 * (i < n - 1), -.20), (a + step, -.42), (a, -.42)], q, 0, .85); s.disc(a + step / 2, -.42, step / 2, q); s.poly([(a, -.405), (a + step, -.405), (a + step, -.43), (a, -.43)], q)
    s.line([(x0 - .08, -.42), (x0 + w + .08, -.42)], tuple(mix(v, rgb('#1d1740'), .3) for v in s.tones(c)), 1.2); s.line([(x0 - .06, -.20), (x0 + w + .08, -.20)], INK, 1.3)


def far_house(s, x, w, y, h, c, n):
    """A gable behind the front row; far away, so it is pale and has no dark outline"""
    wall = (('#8a6aa4', '#e6d3b8'), ('#94709e', '#e8c4a4'), ('#7f6aa8', '#d9d2c4'))[c]; tile = (('#6a5a9c', '#b98a78'), ('#5f5c9e', '#8fa3ae'), ('#75588f', '#c0927c'))[c]; edge = tuple(mix(v, rgb('#2b2360'), .3) for v in s.tones(tile))
    s.rect(x, .8, w, y - .8, wall); s.poly([(x, y), (x + w, y), (x + w / 2, y + h)], wall)
    for q in (-1, 1): s.poly([(x + w / 2, y + h + .07), (x + w / 2 + q * (w / 2 + .10), y - .05), (x + w / 2 + q * (w / 2 + .02), y - .05), (x + w / 2, y + h - .05)], tile, 0, 1)
    s.line([(x - .10, y - .05), (x + w / 2, y + h + .07), (x + w + .10, y - .05)], edge, 1.2, None)
    for i in range(n): a = x + w / 2 + (i - (n - 1) / 2) * .30; s.rect(a - .085, y + .08, .17, .22, edge); s.rect(a - .07, y + .095, .14, .19, ('#ffd08a', '#c4dbe0')); s.line([(a, y + .095), (a, y + .285)], edge, 1.2)


def lights(s, a, b, sag):
    """A string of bulbs between two houses"""
    p = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t)) for t in np.linspace(0, 1, 49)]; s.line(p, INK, 1.3)
    for x, y in p[3::5]: s.line([(x, y), (x, y - .035)], INK, 1.2); s.disc(x, y - .055, .030, ('#ffbe62', '#ffe6a6'), .8); s.disc(x - .004, y - .052, .016, ('#fff0c0', '#fffbe8'))


def cat(s, x, y):
    """Looks out of the window, over the flowers"""
    c = ('#3a2a52', '#6b5a55'); s.poly([(x - .055, y), (x + .055, y), (x + .045, y + .09), (x - .045, y + .09)], c); s.disc(x, y + .115, .045, c)
    for q in (-1, 1): s.poly([(x + q * .043, y + .125), (x + q * .040, y + .180), (x + q * .010, y + .153)], c); s.disc(x + q * .017, y + .120, .007, ('#ffd98a', '#f0e08a'))


def house():
    s = Sheet('house', ('#4a3a78', '#e6d8bc')); rn = random.Random(3); wood, woodlit = ('#4a2f56', '#7b5236'), ('#8a5568', '#b98455')
    # rooftops further back, paler, so there is little open sky between the houses
    for x, w, y, h, c, n in ((-3.05, 1.25, 1.62, .62, 0, 1), (-1.95, 1.35, 1.50, .74, 1, 2), (-.72, 1.20, 1.60, .56, 2, 1), (.30, 1.35, 1.52, .78, 0, 2)): far_house(s, x, w, y, h, c, n)
    # left neighbour: a plaster house, wall to wall with the timber one, with a bakery downstairs
    s.rect(-5.4, -1, 2.68, 3.02, ('#8a527c', '#e9b98c'), 1.3); s.rect(-2.86, -1, .14, 3.0, ('#643f76', '#c9956c'))
    roof(s, -5.7, -2.60, 1.98, 2.52, .50, ('#7a4274', '#c0694c'), ('#4c2a5c', '#8e4736'), ('#b8708c', '#e09a74'))
    for y in (.30, 1.14):
        for x in (-4.95, -4.10, -3.28): window(s, x, y, .34, .52, {(-3.28, .30): 1, (-3.28, 1.14): 0, (-4.10, .30): 0, (-4.95, 1.14): 2}.get((x, y)), ('#e3b9b4', '#fbf3e2')); shutters(s, x, y, .34, .52, ('#3f6a80', '#5f9a8e')); box(s, x, y - .04, .42, round(x * 100 + y * 10), ('#ff9ab0', '#ee6f86') if y < 1 else ('#ffd27a', '#ffcf4a'))
    shop(s, -5.0, 1.95, ('#c0586c', '#d8604e')); ivy(s, [(-2.92, -.6), (-2.90, .1), (-2.96, .7), (-2.90, 1.3), (-3.0, 1.75)], 11)
    # right neighbour: a brick townhouse, also wall to wall
    s.rect(1.16, -1, 3.7, 3.20, ('#7a3f62', '#c47a5a'), 1.3)
    for j in range(40):      # rows of brick, only hinted at
        y = -.96 + j * .08
        for i in range(9): x = rn.uniform(1.2, 4.6); s.line([(x, y), (x + rn.uniform(.05, .16), y)], ('#935474', '#d99474') if (i + j) % 3 else ('#64325a', '#a9624a'), 1.6)
    s.rect(1.16, -.12, 3.7, .06, ('#a8789a', '#f0ddc0'), .9, .4); s.rect(1.16, 2.12, 3.7, .08, ('#a8789a', '#f0ddc0'), .9)
    roof(s, 1.02, 5.0, 2.16, 2.74, .42, ('#3f4a86', '#5d7486'), ('#272a60', '#3e5264'), ('#7c88bc', '#9cb2bf'))
    for y in (.16, 1.22):
        for x in (1.70, 2.48, 3.26, 4.04): window(s, x, y, .38, .62, {(1.70, .16): 0, (1.70, 1.22): 2, (2.48, 1.22): 1, (3.26, .16): 1, (4.04, 1.22): 0}.get((x, y)), ('#e3c4c0', '#fbf5e8')); shutters(s, x, y, .38, .62, ('#4d7a70', '#4f7f6a')); box(s, x, y - .04, .46, round(x * 100 + y * 10) + 5, ('#ffb3c4', '#fff0ea') if y > 1 else ('#ff8fa0', '#e85f6c'))
    s.rect(1.40, 2.62, .22, .42, ('#8a4f68', '#b8694c'), 1.2); s.rect(1.37, 3.02, .28, .05, ('#a86a7c', '#d08a68'), 1.1, 1)
    shop(s, 1.62, 1.75, ('#3f7c86', '#3f8d80'), 4); ivy(s, [(1.34, -.7), (1.30, -.1), (1.36, .5), (1.30, 1.0), (1.42, 1.5), (1.34, 1.9)], 12)
    # the house across: cream plaster and timber under a blue tiled roof
    x0, x1 = -2.72, 1.18; wall, wshade = ('#9a7196', '#f3e3c2'), ('#6b4d82', '#cdb08c')
    s.rect(x0, -1, x1 - x0, 2.02, wall, 1.4); s.poly([(x0, 1.02), (x1, 1.02), (x1, .86), (x0, .92)], wshade); s.rect(x1 - .10, -1, .10, 2.0, wshade)
    for i in range(46): x, y = rn.uniform(x0 + .1, x1 - .2), rn.uniform(-.9, .8); s.line([(x, y), (x + rn.uniform(.03, .10), y + rn.uniform(-.006, .006))], ('#86618c', '#e2cda6'), 1)      # brush marks in the plaster
    for x in (x0 + .04, -1.86, -.42, .50, x1 - .05): s.rect(x - .035, -1, .07, 2.0, wood, .9)
    s.rect(x0 - .03, -.06, x1 - x0 + .06, .085, wood, 1); s.rect(x0 - .03, -.002, x1 - x0 + .06, .022, woodlit)
    window(s, -2.29, .24, .44, .50, 0); window(s, .03, .24, .50, .50, 1, cols=3); window(s, .82, .30, .36, .42, None)
    window(s, -1.14, .04, .92, .78, 2, cols=4, rows=1, sill=False)      # the balcony door
    s.disc(-1.72, .66, .045, ('#fff0b8', '#fff6dc'), 1); s.line([(-1.72, .705), (-1.72, .76)], INK, 1.2)
    s.rect(-1.86, -.06, 1.44, .07, woodlit, 1.1, .3)
    for i in range(16): x = -1.82 + i * 1.36 / 15; s.line([(x, .0), (x, .27)], wood, 2)
    s.rect(-1.88, .26, 1.48, .045, woodlit, 1.1, 1); pot(s, -1.66, .305, .05, 1, ('#ff9ab0', '#f07f8f')); pot(s, -1.50, .305, .04, 2); pot(s, -.60, .305, .052, 3, ('#ffd27a', '#ffd45e'))
    s.line([(-1.40, .335), (-1.05, .325), (-.74, .335)], INK, 1)
    for x, w, h, c in ((-1.34, .13, .17, ('#f3d2c0', '#fbf6ec')), (-1.17, .15, .21, ('#c0586c', '#d9705a')), (-.98, .16, .15, ('#6f8fc0', '#7fa8c4'))): s.poly([(x, .33), (x + w, .33), (x + w * .96, .33 - h), (x + w * .5, .32 - h), (x, .335 - h)], c, 1)      # washing on the rail
    # ground floor: a paper screen, a door under a small roof, a lattice window
    window(s, -2.29, -.80, .46, .52, 1, cols=4, rows=4, curtain=False); window(s, .82, -.78, .40, .46, 0, cols=3, rows=3, curtain=False)
    s.rect(-1.42, -1, .56, .74, wood, 1.2); s.rect(-1.37, -1, .46, .68, WARM[1]); [s.line([(-1.37 + .092 * i, -1), (-1.37 + .092 * i, -.32)], wood, 1.4) for i in range(6)]
    for i in range(3): s.rect(-1.39 + i * .17, -.50, .16, .18, ('#3c4f96', '#4b6f9c'), .8)
    roof(s, -1.76, -.52, -.24, -.10, .10, ('#4a4f92', '#6f8ba0'), ('#2c2c68', '#475f74'), ('#8088bc', '#a5bccb')); window(s, -.10, -.72, .52, .42, 2, cols=4, rows=3, curtain=False)
    roof(s, x0 - .26, x1 + .26, 1.0, 1.66, .62, ('#4b5097', '#6d8ba3'), ('#2b2b66', '#45607a'), ('#8c94c8', '#a9c2d2'))
    s.rect(.30, 1.52, .20, .34, ('#8a4f68', '#b8694c'), 1.2); s.rect(.27, 1.85, .26, .05, ('#a86a7c', '#d08a68'), 1.1, 1)
    box(s, .82, .27, .42, 21, ('#ffd27a', '#ffcf4a')); box(s, .03, .21, .54, 22, ('#ff9ab0', '#ee6f86')); box(s, -2.29, .21, .48, 23, ('#ffb3c4', '#fff0ea')); cat(s, .16, .27)
    # by the door: flowers under the windows, pots, a bench, and lights along the beam
    for x, y, w, k in ((-2.29, -.83, .50, 31), (-.10, -.75, .56, 32), (.82, -.81, .44, 33)): box(s, x, y, w, k, ('#ff9ab0', '#ee6f86') if k % 2 else ('#ffd27a', '#ffcf4a'))
    for x, q, k, c in ((-1.53, .062, 5, ('#ffd27a', '#ffd45e')), (-.74, .062, 6, ('#ff9ab0', '#f07f8f')), (-1.68, .045, 7, None), (.50, .055, 8, ('#ffb3c4', '#fff0ea'))): pot(s, x, -1.0, q, k, c)
    s.rect(-.42, -.90, .66, .035, woodlit, 1, .8); s.rect(-.42, -.80, .66, .03, woodlit, .9, .4); [s.rect(x, -1, .03, .23, wood, .8) for x in (-.38, .17)]
    lights(s, (-2.70, -.08), (-1.80, -.08), .05); lights(s, (-.46, -.08), (1.14, -.08), .07)
    # strings of light from house to house, and a street lamp
    lights(s, (-3.9, 1.02), (-1.90, .92), .24); lights(s, (-1.90, .92), (.46, .92), .20); lights(s, (.46, .92), (2.9, 1.10), .28)
    for x in (-2.50, 1.02): s.line([(x, -1), (x, -.28)], ('#241a48', '#3d3a46'), 3.4); s.line([(x, -1), (x, -.86)], ('#241a48', '#3d3a46'), 6); s.poly([(x - .045, -.28), (x + .045, -.28), (x + .07, -.13), (x - .07, -.13)], ('#ffe2a0', '#fff3cf'), 1.3); s.poly([(x - .09, -.13), (x + .09, -.13), (x, -.05)], ('#241a48', '#3d3a46'), 1, .8)
    # low wall along the street
    s.rect(-5.4, -1.45, 10.2, .50, ('#3b2f6b', '#b9ab92'), 1.2); s.rect(-5.4, -.98, 10.2, .05, ('#5d4b8c', '#d9cdb3'), 1, 1); return s.done()


def draw():
    """{name: picture} for dusk, the afternoon and the mask"""
    out = {'street': Image.new('RGB', SIZE), 'street_day': Image.new('RGB', SIZE), 'street_mask': Image.new('L', SIZE)}
    for name, fn in (('house', house), ('back', back), ('tree', tree)):
        x, y, w, h = LAYERS[name][5]
        for sheet, im in zip(out.values(), fn()):
            for dy in (0, 3, -3): sheet.paste(im, (x, y + dy))      # a few spare rows, so small versions do not mix neighbours
            sheet.paste(im, (x, y))
    return out


def look(sheet, mask, eye, day, w=1000):
    """The layers as the shader puts them together, through the glass of the window (measurements from room.json)."""
    X0, X1, Y0, Y1 = -1.12, .66, .9, 2.12; h = round(w * (Y1 - Y0) / (X1 - X0)); px, py = np.meshgrid(np.linspace(X0, X1, w), np.linspace(Y1, Y0, h)); d = eye[2] + 1.98; vx, vy = (px - eye[0]) / d, (py - eye[1]) / d; t = np.clip((py + vy * 3 - .6) / 3, 0, 1)[..., None]
    c = (np.array([[255, 208, 150]] if not day else [[214, 236, 246]]) * (1 - t) + np.array([[92, 80, 170]] if not day else [[84, 160, 224]]) * t); A = np.dstack([sheet, mask]).astype(float)
    for n in ('house', 'back', 'tree'):
        x0, x1, y0, y1, z, (sx, sy, sw, sh) = LAYERS[n]; u, v = (px + vx * z - x0) / (x1 - x0), (y1 - py - vy * z) / (y1 - y0); u = np.abs((u + 1) % 2 - 1); s = A[(sy + np.clip(v, .002, .998) * sh).astype(int), (sx + np.clip(u, .001, .999) * sw).astype(int)]; a = np.clip(s[..., 3:] / 127, 0, 1); c = c * (1 - a) + s[..., :3] * a
    return Image.fromarray(c.clip(0, 255).astype('uint8'))


if __name__ == '__main__':
    sheets = draw(); page = Image.new('RGB', (2010, 1390))
    for i, name in enumerate(('street', 'street_day')):
        for j, eye in enumerate(((1, 2.53, 7.09), (-.12, 1.6, -.1))): page.paste(look(sheets[name], sheets['street_mask'], eye, i), (i * 1010, j * 700))
    page.save(f'{sys.argv[1]}/look.png')
