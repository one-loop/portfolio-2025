"""Another view from the window: a hillside at dusk. A big house with glowing windows, a town going down the slope below it, and the lights of
a city under dark hills. Drawn with the tools of street.py, twice (dusk and a sunny day), and used in the same way.
python3 town.py <folder> shows it through the window from the usual place and from close by."""
import math, random, sys
import numpy as np
from PIL import Image
import street
from street import Sheet, leaves, limb, mix, rgb, ease

#        x0    x1    y0    y1    depth  place in the picture (x, y, w, h). The same numbers are in streetFragment (shaders.js), with y less LOWER.
LAYERS = {
    'far': (-8.0, 6.0, -.60, 1.50, 9.0, (0, 0, 2048, 307)),
    'town': (-5.6, 4.6, -1.90, 1.25, 6.5, (0, 315, 2048, 632)),
    'house': (-4.4, 3.4, -1.10, 2.75, 4.2, (0, 955, 2048, 1011)),
    'trees': (-3.5, 2.9, -.75, 2.30, 3.0, (0, 1974, 2048, 976)),
}
SIZE = (2048, 2952)
LOWER = {'far': .38, 'town': .22, 'house': 0, 'trees': 0}      # hung this much lower, so that the crossbar of the window is not in front of the skyline
INK = ('#120f24', '#33293a')
GLOW = [('#ffb843', '#a9c8d3'), ('#ff9f35', '#94b8c6'), ('#ffcf6e', '#bfd9de')]; DARK = ('#34425f', '#7c9cac')
HAZE = ('#3d4a68', '#bccad0')
num = lambda v: v if isinstance(v, tuple) else rgb(v)
tint = lambda c, t, to=HAZE: tuple(mix(num(v), num(h), t) for v, h in zip(c, to))


def far():
    """Two ridges, and a plain full of lights in front of them"""
    s = Sheet('far', ('#2a3854', '#9fb4b4'), LAYERS); rn = random.Random(5)
    ridge = lambda base, *w: [(x, base + sum(a * math.sin(x * f + p) for a, f, p in w)) for x in np.linspace(-8.1, 6.1, 160)]
    down = lambda top: top + [(6.1, -.7), (-8.1, -.7)]
    s.poly(down(ridge(1.10, (.085, .55, 2.2), (.035, 1.7, .5), (.012, 5.3, 1))), ('#39466f', '#9fb6c8'), 0, .35)
    s.poly(down(ridge(.96, (.07, .8, .4), (.03, 2.3, 2), (.010, 7.1, 0))), ('#27345a', '#86a3ac'), 0, .25)
    s.poly(down(ridge(.80, (.02, 1.3, 1), (.008, 6, 0))), ('#243250', '#93aca6'))
    for _ in range(900):      # low roofs and trees, seen from the side
        y = .80 - 1.35 * rn.random() ** 1.25; near = ease(.8, -.4, y); x = rn.uniform(-8, 6); w = rn.uniform(.05, .12) * (1 + 1.3 * near); h = w * rn.uniform(.28, .5)
        c = rn.choice((('#2f3b5a', '#b7a79c'), ('#34384f', '#c3a08c'), ('#1f3044', '#7f9c84'), ('#1d2d40', '#8aa68a'), ('#3b4766', '#cfcdc2')))
        s.poly([(x - w / 2, y), (x + w / 2, y), (x + w * .32, y + h), (x - w * .32, y + h)], tint(c, .35 * (1 - near)))
    for _ in range(95):      # taller buildings in the middle of the city
        x = rn.gauss(-.4, 2.3); y = rn.uniform(.66, .78); w = rn.uniform(.035, .085); h = abs(rn.gauss(.10, .06)) * (1.35 - .13 * abs(x + .4)) + .03; s.rect(x, y, w, h, rn.choice((('#2c3a5c', '#c4ccd0'), ('#35426a', '#d9d8d2'), ('#26324f', '#aebdc4'))), 0, .5)
        for j in range(int(h / .022)):
            for i in range(int(w / .017)):
                if rn.random() < .5: s.rect(x + .006 + i * .017, y + .008 + j * .022, .009, .011, rn.choice((('#ffc252', '#eef0e6'), ('#ffdf9a', '#93aab8'), ('#f7a045', '#93aab8'))))
    for _ in range(1500):      # street lamps and windows, thinner towards us
        y = .775 - .95 * rn.random() ** 2.1; x = rn.gauss(-.4, 3.3) if rn.random() < .7 else rn.uniform(-8, 6); r = rn.uniform(.0060, .0115) * (1 + .5 * ease(.7, 0, y))
        s.rect(x - r, y - r, 2 * r, 2 * r, rn.choice((('#ffbf4c', '#e9e4d2'), ('#ffd98a', '#f4f2ea'), ('#ff9d45', '#d8b9a0'), ('#fff0c4', '#dfe6e6'))))
    for x, h in ((-1.35, .34), (1.7, .27)): s.line([(x, .72), (x, .72 + h)], ('#2c3a5c', '#b4bcc2'), 1.6); s.rect(x - .012, .72 + h, .024, .024, ('#ff6a4a', '#d8705c'))
    return s.done()


def pane(s, x, y, w, h, lit, frame=('#2a1d2c', '#5f4636'), n=1, ink=1):
    """A small window of a house down the slope"""
    s.rect(x - .014, y - .014, w + .028, h + .028, frame, 0); s.rect(x, y, w, h, GLOW[lit] if lit is not None else DARK)
    for i in range(1, n + 1): s.line([(x + w * i / (n + 1), y), (x + w * i / (n + 1), y + h)], frame, ink)
    s.line([(x, y + h * .62), (x + w, y + h * .62)], frame, ink)


def tiles(s, a, b, c, d, dark, light, seed, step=.055, wide=.075, sw=1):
    """Rows of small tiles over a roof with the corners a, b (eave) and c, d (ridge, right to left), as short strokes in changing tones"""
    rn = random.Random(seed); a, b, c, d = map(np.array, (a, b, c, d)); rows = max(3, int(np.linalg.norm(d - a) / step))
    for j in range(rows):
        at = lambda u, v: tuple((a + (d - a) * v) * (1 - u) + (b + (c - b) * v) * u); t = j / rows; n = max(2, int(np.linalg.norm(np.subtract(at(1, t), at(0, t))) / wide)); s.line([at(0, t), at(1, t)], dark, .9 * sw, None)
        for i in range(n):
            if rn.random() < .62:
                p = (i + rn.random() * .5) / n; q = min(.995, p + rn.uniform(.45, .85) / n); lo, hi = (j + .18) / rows, (j + .82) / rows
                s.poly([at(p, lo), at(q, lo), at(q, hi), at(p, hi)], light if rn.random() < .45 else tint(light, .5, dark))


ROOFS = [('#3a2937', '#a5604a'), ('#43303a', '#b9705a'), ('#322b40', '#8c5a50'), ('#4b3440', '#c4805f')]
WALLS = [('#5f7694', '#efe7d6'), ('#6d7d96', '#f2dcc0'), ('#536a8a', '#dfe3e0'), ('#75829a', '#f6efe2')]


def gable(s, x, y, w, h, roof, wall, away, seed, back=.9, lit=(0, None)):
    """A house with its gable towards us and the roof going back to the right. away: 0 near to 1 far, for the haze"""
    k = lambda c: tint(c, away * .55); rise = w * .52; r = k(roof); ink = 1.2 * (1 - away * .7); e = tuple(mix(v, rgb(i), .45) for v, i in zip(r, INK)); top = (x + w / 2, y + h + rise); end = (x + w / 2 + w * back, y + h + rise)
    s.rect(x + w * .9, y, w * back, h, tuple(mix(v, rgb('#1c2036'), .22) for v in k(wall))); slope = [(x + w + .03, y + h - .03), (x + w * (1 + back) + .06, y + h - .03), end, top]; s.poly(slope, r, ink, .85); tiles(s, *slope, e, tuple(mix(v, (255, 214, 190), .13) for v in r), seed, .05, .08, .8)
    s.poly([(x, y), (x + w, y), (x + w, y + h), top, (x, y + h)], k(wall), ink); s.line([(x - .05, y + h - .05), (top[0], top[1] + .02), (x + w + .05, y + h - .05)], e, 3.4 * (1 - away * .5), .9)
    n = len(lit)
    for i, l in enumerate(lit): pw = min(.13, w * .2); pane(s, x + w * (i + .5) / n - pw / 2, y + h * .42, pw, pw * 1.35, l)
    if w > .7: pane(s, x + w / 2 - .055, y + h + rise * .22, .11, .14, lit[0])
    if seed % 4 == 3: cx = x + w * (.5 + back * .55); s.rect(cx, y + h + rise - .06, .075, .22, k(('#5a5f7c', '#c9b8a6')), ink * .9, .3); s.rect(cx - .015, y + h + rise + .15, .105, .03, k(('#2d2435', '#8a5b4c')), ink * .8, 1)


def side(s, x, y, w, h, up, roof, wall, away, seed, skylight=False, lit=()):
    """A house with its long side and a big roof towards us"""
    k = lambda c: tint(c, away * .55); r = k(roof); ink = 1.2 * (1 - away * .7); e = tuple(mix(v, rgb(i), .45) for v, i in zip(r, INK)); i_ = up * .45
    s.rect(x, y, w, h, k(wall), ink); slope = [(x - .07, y + h - .02), (x + w + .07, y + h - .02), (x + w - i_, y + h + up), (x + i_ * .3, y + h + up)]; s.poly(slope, r, ink, .9); tiles(s, *slope, e, tuple(mix(v, (255, 214, 190), .13) for v in r), seed, .055, .085, .8)
    for i, l in enumerate(lit): pane(s, x + w * (i + .5) / len(lit) - .06, y + h * .35, .12, min(.17, h * .5), l)
    if skylight: cx = x + w * .42; s.poly([(cx, y + h + up * .34), (cx + .22, y + h + up * .34), (cx + .21, y + h + up * .60), (cx + .01, y + h + up * .60)], ('#8fa0b4', '#e8e6de'), 1.1, .6); s.rect(cx + .03, y + h + up * .37, .155, up * .14, DARK, .8)
    if away > .3 and seed % 3: return
    cx = x + w * (.25 if seed % 2 else .7); s.rect(cx, y + h + up - .10, .085, .10 + .17 * (1 - away), k(('#5a5f7c', '#c9b8a6')), ink * .9, .3); s.rect(cx - .015, y + h + up + .17 * (1 - away), .115, .03, k(('#2d2435', '#8a5b4c')), ink * .8, 1)


DUSKY = [('#101a2b', '#1f4a36'), ('#162838', '#2a6340'), ('#1e3a46', '#418648'), ('#2b5050', '#68a950'), ('#456e58', '#9ac75a'), ('#7f8c54', '#d6e384')]


def town():
    """Roofs going down the slope, smaller and paler with distance, with trees between them"""
    s = Sheet('town', ('#26334d', '#8fa79a'), LAYERS); rn = random.Random(12)
    s.poly([(-5.7, .28), (4.7, .30), (4.7, -2), (-5.7, -2)], ('#25324b', '#8fa88f'))
    pick = lambda l: rn.choice(l)
    for row, (y, w, away, n) in enumerate(((.24, .30, 1, 34), (.10, .38, .85, 28), (-.08, .48, .68, 22), (-.32, .60, .48, 17))):
        for i in range(n):
            x = -5.6 + 10.2 * (i + rn.uniform(-.25, .25)) / n; q = w * rn.uniform(.8, 1.15); yy = y + rn.uniform(-.05, .05); lit = [pick((0, 1, 2, None, None)) for _ in range(2)]
            if rn.random() < .45: gable(s, x, yy - .2, q * .8, .2 + q * .16, pick(ROOFS), pick(WALLS), away, row * 40 + i, .9, lit)
            else: side(s, x, yy - .2, q * 1.35, .2 + q * .10, q * .42, pick(ROOFS), pick(WALLS), away, row * 40 + i, False, lit)
        leaves(s, [(rn.uniform(-5.6, 4.6), y - .05 + rn.uniform(-.06, .04), 0, rn.uniform(.07, .13) * (1 + .3 * row)) for _ in range(16)], .055, 1500, [tint(c, away * .5) for c in DUSKY[:5]], 30 + row, .4)
    # the houses closest to us: a white gable with two lit windows, and big roofs in front of it
    side(s, 1.55, -.95, 1.5, .50, .55, ROOFS[0], WALLS[2], .22, 7, False, (None, 0, 1)); side(s, -3.9, -.95, 1.7, .45, .60, ROOFS[1], WALLS[0], .22, 6, True, (0, None, 2)); gable(s, .02, -.75, .78, .62, ROOFS[1], ('#8b9bb2', '#fbf5e8'), .12, 11, 1.05, (0, 1))
    leaves(s, [(x + rn.uniform(-.1, .1), y, 0, r) for x, y, r in ((1.45, -.35, .30), (1.75, -.22, .28), (2.05, -.40, .30), (1.55, -.70, .34), (-1.9, -.5, .28), (-2.2, -.7, .3), (3.4, -.5, .4), (3.8, -.3, .4), (-4.6, -.5, .45), (-5.1, -.35, .45))], .070, 1700, DUSKY, 3, .6)
    side(s, -1.55, -1.55, 2.05, .62, .86, ROOFS[2], WALLS[2], .05, 9, True, (1, None, 0, None)); side(s, .72, -1.85, 1.55, .62, .62, ROOFS[0], WALLS[1], .05, 8, False, (0, 2, None)); gable(s, -3.1, -1.85, 1.0, .7, ROOFS[3], WALLS[3], .05, 13, .9, (None, 0)); gable(s, 2.7, -1.85, 1.05, .8, ROOFS[1], WALLS[0], .05, 15, .9, (2, None))
    leaves(s, [(x, -1.62 + .16 * math.sin(x * 2.1) + rn.uniform(-.12, .12), rn.uniform(-.2, .3), rn.uniform(.26, .40)) for x in np.linspace(-5.6, 4.6, 34)], .080, 1300, DUSKY, 4, .6)
    s.rect(-5.7, -2, 10.4, .22, DUSKY[1]); return s.done()


def big(s, x, y, w, h, lit, seed=0, cols=(.2, .8), bar=.72):
    """A tall window with small panes along the top. x, y is the lower left corner"""
    f, fl = ('#2a1c2a', '#5a4030'), ('#513548', '#8f6a4c'); rn = random.Random(seed); g = GLOW[lit]; s.rect(x - .045, y - .045, w + .09, h + .09, f, 1.2); s.rect(x, y, w, h, g)
    s.poly([(x, y), (x + w, y), (x + w, y + h * .50), (x + w * .45, y + h * .62), (x, y + h * .42)], ('#ffd684', '#c9dfe2')); s.poly([(x, y), (x + w, y), (x + w, y + h * .16), (x, y + h * .20)], ('#f08a34', '#86a9b8'))
    px = x + w * rn.uniform(.38, .56); s.poly([(px - .035, y), (px + .035, y), (px + .045, y + .07), (px - .045, y + .07)], ('#8a3f30', '#b8694c'))      # a plant on the sill, and a few things beside it
    for _ in range(9): a = rn.uniform(.5, 2.6); q = rn.uniform(.05, .13); s.line([(px, y + .07), (px + q * math.cos(a), y + .07 + q * math.sin(a))], ('#7a4a2a', '#4f7f5a'), 1.5); s.disc(px + q * math.cos(a), y + .07 + q * math.sin(a), .014, ('#d8584a', '#e0707a'))
    for i in range(3): s.rect(px + .08 + i * .045, y, .034, rn.uniform(.03, .08), rn.choice((('#a0482e', '#7a9aa8'), ('#7f3a34', '#9a6a5a'))))
    for q in (-1, 1): e = x if q < 0 else x + w; s.poly([(e, y), (e - q * w * .13, y), (e - q * w * .17, y + h), (e, y + h)], ('#ffc765', '#f4eee0'))
    for c in cols: s.rect(x + w * c - .014, y, .028, h, f)
    s.rect(x, y + h * bar - .014, w, .028, f); s.rect(x - .075, y - .085, w + .15, .045, fl, 1, 1); s.line([(x - .045, y + h + .045), (x + w + .045, y + h + .045)], fl, 1.4, None)


def house():
    s = Sheet('house', ('#33425c', '#d9d6ca'), LAYERS); rn = random.Random(2)
    wall, shade, pale = ('#58708f', '#ece6d6'), ('#465a79', '#d3ccbd'), ('#6d93a0', '#f6f2e6'); roof, dark, light = ('#2b2130', '#8a5142'), ('#1a1422', '#693c33'), ('#453240', '#a96b55')
    # the big house on the left
    R, E = -.62, 1.12; s.rect(-4.5, -1.2, R + 4.5, E + 1.25, wall, 1.4); s.rect(-4.5, -1.2, 2.35, E + 1.25, shade)
    for x, y, w, h, c in ((-1.62, -1.2, .98, .70, pale), (-1.62, .18, .98, .30, ('#5f7f97', '#f1ecdf')), (-2.15, -1.2, .53, 1.0, ('#50668a', '#dfd9ca'))): s.rect(x, y, w, h, c)
    for _ in range(260): x, y = rn.uniform(-4.3, R - .1), rn.uniform(-1.05, 1.0); s.line([(x, y), (x + rn.uniform(-.01, .01), y - rn.uniform(.04, .14))], tuple(mix(rgb(v), rgb(k), rn.uniform(.1, .3)) for v, k in zip(wall, rn.choice((pale, ('#394a68', '#c4bcae'))))), 1.4)      # brush marks
    for x in (-2.15, -1.62): s.line([(x, -1.2), (x, E)], ('#3a4a68', '#c4bcae'), 1.3)
    s.poly([(-4.5, E), (R, E), (R, E - .09), (-4.5, E - .15)], ('#2d3a56', '#b5ab9b'))
    big(s, -1.46, .40, .62, .56, 0, 1); big(s, -1.44, -.56, .60, .56, 2, 2); s.rect(-1.36, -1.2, .52, .42, ('#4a2a36', '#8a4a3e'), 1.2); [s.line([(-1.36 + .065 * i, -1.2), (-1.36 + .065 * i, -.78)], ('#2e1a26', '#693630'), 1.2) for i in range(1, 8)]
    for x, y, w, h, l in ((-1.96, .72, .16, .20, 1), (-2.36, .80, .20, .13, 1), (-2.86, .74, .14, .16, 0), (-3.62, .42, .46, .54, 0), (-1.94, -.26, .17, .23, 1), (-2.55, -.30, .40, .50, None), (-3.6, -.55, .46, .54, 2), (-2.10, -1.0, .30, .34, 1)):
        s.rect(x - .03, y - .03, w + .06, h + .06, ('#2a1c2a', '#5a4030'), 1.1); s.rect(x, y, w, h, GLOW[l] if l is not None else DARK); s.poly([(x, y), (x + w, y), (x + w, y + h * .55), (x, y + h * .4)], ('#ffcf7a', '#c9dfe2')) if l is not None else None
        for i in range(1, max(2, round(w / .15))): s.line([(x + w * i / max(2, round(w / .15)), y), (x + w * i / max(2, round(w / .15)), y + h)], ('#2a1c2a', '#5a4030'), 2)
        s.rect(x - .045, y - .06, w + .09, .032, ('#513548', '#8f6a4c'), .8, 1)
    slope = [(-4.6, E - .04), (R + .34, E - .04), (-1.22, 2.10), (-4.6, 2.03)]; s.poly(slope, roof, 1.6, .9); tiles(s, *slope, dark, light, 3, .062, .10); s.line(slope[:2], dark, 5, .9); s.line(slope[1:3], light, 2.6, .9); s.line(slope[2:], light, 3, 1)
    # the dormer, the chimney and the aerial
    s.rect(-2.30, 1.38, .62, .42, ('#241b2b', '#75463a'), 1.3); [s.line([(-2.30, 1.38 + .06 * i), (-1.68, 1.38 + .06 * i)], dark, 1) for i in range(1, 7)]; s.poly([(-2.36, 1.78), (-1.62, 1.78), (-1.99, 2.10)], ('#30242f', '#8a5545'), 1.3)
    for i in range(1, 5): t = i / 5; s.line([(-2.36 + .37 * t, 1.78 + .32 * t), (-1.62 - .37 * t, 1.78 + .32 * t)], dark, 1)
    s.poly([(-2.62, 1.74), (-2.40, 1.70), (-1.99, 2.13), (-2.22, 2.12)], ('#54394a', '#b57a62'), 1.4, 1); s.line([(-2.42, 1.70), (-1.99, 2.13), (-1.56, 1.70)], ('#1d1524', '#5c382f'), 4.5, 1)
    s.rect(-2.22, 1.46, .46, .28, ('#1c1420', '#4f362c'), 1); s.rect(-2.19, 1.49, .19, .22, GLOW[1]); s.poly([(-2.19, 1.49), (-2.0, 1.49), (-2.0, 1.60), (-2.19, 1.64)], ('#ffcf7a', '#c9dfe2')); s.rect(-1.97, 1.49, .18, .22, DARK); s.rect(-2.0, 1.49, .03, .22, ('#1c1420', '#4f362c')); s.rect(-2.28, 1.41, .58, .04, ('#513548', '#8f6a4c'), 1, 1)
    s.rect(-1.72, 1.86, .20, .58, ('#5a6884', '#e3dccc'), 1.4); s.rect(-1.72, 1.86, .06, .58, ('#465271', '#c9c0b0')); s.rect(-1.75, 2.42, .26, .10, ('#1f1826', '#6b4a40'), 1.2, 1)
    s.line([(-2.62, 2.05), (-2.62, 2.66)], INK, 2); [s.line([(-2.62 - w, y), (-2.62 + w, y)], INK, 1.4) for y, w in ((2.58, .12), (2.50, .08), (2.30, .05))]
    # a neighbour on the right
    s.rect(1.62, -1.2, 2.0, 2.10, ('#61789a', '#efe4d2'), 1.4); s.rect(1.62, -1.2, .16, 2.10, ('#7389a4', '#fbf4e6'))
    for x, y, w, l in ((1.86, .34, .16, 0), (2.18, .30, .34, 1), (2.75, .34, .34, None), (1.92, -.36, .34, 2), (2.6, -.36, .34, 0)):
        s.rect(x - .03, y - .03, w + .06, .46, ('#2a1c2a', '#5a4030'), 1.1); s.rect(x, y, w, .40, GLOW[l] if l is not None else DARK); s.line([(x + w / 2, y), (x + w / 2, y + .4)], ('#2a1c2a', '#5a4030'), 2) if w > .2 else None; s.line([(x, y + .27), (x + w, y + .27)], ('#2a1c2a', '#5a4030'), 1.8); s.rect(x - .05, y - .065, w + .10, .035, ('#513548', '#8f6a4c'), .8, 1)
    slope = [(1.40, .86), (3.6, .86), (3.6, 1.88), (2.06, 1.84)]; s.poly(slope, ('#4a3341', '#a5604a'), 1.6, .9); tiles(s, *slope, ('#2c1f2c', '#7a4337'), ('#6a4a58', '#c07e63'), 5, .062, .10); s.line(slope[:2], ('#2c1f2c', '#7a4337'), 4.5, .9)
    s.rect(2.12, 1.12, .28, .26, ('#5a6c8a', '#e8dfcf'), 1.2); s.rect(2.17, 1.16, .18, .17, DARK, .9); s.poly([(2.06, 1.37), (2.46, 1.37), (2.38, 1.50), (2.14, 1.50)], ('#6a4a58', '#c07e63'), 1.2, 1); return s.done()


def trees():
    """A thin tree before the big house, a full one on the right, and flowering bushes along the garden"""
    s = Sheet('trees', DUSKY[1], LAYERS); rn = random.Random(6); bark = (('#120f1f', '#4f3b30'), ('#241c30', '#7d5d46'), ('#4a3a48', '#b08c68'))
    for p, r in (([(-2.35, -.75), (-2.38, -.1), (-2.30, .5), (-2.42, 1.2)], .034), ([(-2.32, -.4), (-2.15, .1), (-2.05, .55), (-1.92, .95)], .024), ([(-2.38, -.2), (-2.62, .3), (-2.75, .8)], .024), ([(-2.32, .3), (-2.05, .45), (-1.72, .52)], .014), ([(-2.2, 0), (-1.9, .12), (-1.6, .10)], .014), ([(-3.1, -.75), (-3.12, .2), (-3.0, 1.1)], .03)): limb(s, p, r, .006, 2, bark)
    thin = [(x + rn.uniform(-.08, .08), y + rn.uniform(-.08, .08), rn.uniform(-.2, .3), rn.uniform(.10, .19)) for x, y in ((-2.45, 1.25), (-2.25, 1.10), (-2.62, 1.0), (-2.80, .85), (-2.05, .92), (-1.92, .72), (-2.45, .75), (-2.2, .60), (-1.78, .50), (-1.95, .35), (-1.68, .22), (-1.62, .02), (-1.85, .02), (-2.05, .15), (-2.7, .5), (-2.9, .35), (-2.55, .25), (-3.0, 1.15), (-3.2, .9), (-3.3, .6), (-3.1, .3), (-3.35, .1), (-2.75, -.02), (-2.3, -.1), (-1.9, -.18), (-1.6, -.2), (-2.6, -.3), (-3.1, -.3))]
    leaves(s, thin, .068, 1500, DUSKY[:5], 1, .7)
    for x, y in ((.95, .5), (1.5, .7), (2.2, .7)): limb(s, [(x, -.75), (x - .03, -.1), (x + .03, y)], .05, .02, 4, bark)
    crown = []
    for cx, cy, r, n in ((.62, .02, .40, 9), (1.12, .30, .50, 13), (1.75, .42, .55, 14), (2.45, .40, .60, 14), (2.0, -.05, .5, 9)):
        for i in range(n): a = i * 2.4; q = r * math.sqrt((i + .5) / n); crown.append((cx + q * math.cos(a), cy + q * math.sin(a) * .82, rn.uniform(-.3, .3), rn.uniform(.15, .25)))
    leaves(s, crown, .066, 1900, DUSKY[:5], 2, .7)
    bush = [(x, -.34 + .10 * math.sin(x * 2.6 + .6) + .05 * math.sin(x * 6) + rn.uniform(-.07, .07), rn.uniform(-.2, .3), rn.uniform(.15, .24)) for x in np.linspace(-3.5, 2.9, 44)]; s.rect(-3.6, -.85, 6.6, .36, DUSKY[1])
    leaves(s, bush, .062, 1900, DUSKY, 5, .7, .10, ('#d8b85a', '#fff3b8')); leaves(s, [(x, -.62 + .05 * (-1) ** i, .9, rn.uniform(.16, .22)) for i, x in enumerate(np.linspace(-3.5, 2.9, 44))], .066, 1700, DUSKY, 7, .7, .06, ('#d8b85a', '#fff3b8')); return s.done()


def draw():
    """{name: picture} for dusk, the day and the mask"""
    out = {'street': Image.new('RGB', SIZE), 'street_day': Image.new('RGB', SIZE), 'street_mask': Image.new('L', SIZE)}
    for name, fn in (('far', far), ('town', town), ('house', house), ('trees', trees)):
        x, y, w, h = LAYERS[name][5]
        for sheet, im in zip(out.values(), fn()):
            for dy in (0, 3, -3): sheet.paste(im, (x, y + dy))
            sheet.paste(im, (x, y))
    return out


def look(sheet, mask, eye, day, w=1000):
    """The layers as the shader puts them together, through the glass of the window (measurements from room.json)."""
    X0, X1, Y0, Y1 = -1.12, .66, .9, 2.12; h = round(w * (Y1 - Y0) / (X1 - X0)); px, py = np.meshgrid(np.linspace(X0, X1, w), np.linspace(Y1, Y0, h)); d = eye[2] + 1.98; vx, vy = (px - eye[0]) / d, (py - eye[1]) / d; t = np.clip((py + vy * 9 - .57) / 2.9, 0, 1)[..., None]
    low, mid, top = np.array(((250, 156, 128), (196, 146, 168), (104, 138, 176)) if not day else ((222, 236, 240), (150, 200, 232), (92, 164, 224)), float); c = np.where(t < .4, low + (mid - low) * t / .4, mid + (top - mid) * (t - .4) / .6); A = np.dstack([sheet, mask]).astype(float)
    for n in LAYERS:
        x0, x1, y0, y1, z, (sx, sy, sw, sh) = LAYERS[n]; u, v = (px + vx * z - x0) / (x1 - x0), (y1 - LOWER[n] - py - vy * z) / (y1 - y0); u = np.abs((u + 1) % 2 - 1); s = A[(sy + np.clip(v, .002, .998) * sh).astype(int), (sx + np.clip(u, .001, .999) * sw).astype(int)]; a = np.clip(s[..., 3:] / 127, 0, 1); c = c * (1 - a) + s[..., :3] * a
    return Image.fromarray(c.clip(0, 255).astype('uint8'))


if __name__ == '__main__':
    sheets = draw(); page = Image.new('RGB', (2010, 1390))
    for i, name in enumerate(('street', 'street_day')):
        for j, eye in enumerate(((1, 2.53, 7.09), (-.12, 1.6, -.1))): page.paste(look(sheets[name], sheets['street_mask'], eye, i), (i * 1010, j * 700))
    page.save(f'{sys.argv[1]}/look.png'); sheets['street'].resize((1024, 1476)).save(f'{sys.argv[1]}/sheet.png')
