"""Another view from the window: a hillside at dusk. A big house with glowing windows, a town going down the slope below it, and the lights of
a city under dark hills, with a tree close to the glass on the left. Drawn with the tools of street.py, twice (dusk and a sunny day), and used in the
same way. The houses are solids standing at an angle (Solid), so their walls, roofs and windows turn away as they should.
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
    'near': (-2.75, .25, -.30, 2.90, 1.8, (0, 2958, 1024, 1092)),
}
SIZE = (2048, 4050)
LOWER = {'far': .38, 'town': .22, 'house': 0, 'trees': 0, 'near': 0}      # hung this much lower, so that the crossbar of the window is not in front of the skyline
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


class On:
    """Draws on a wall or a roof: takes places measured along it and hands them to the sheet where they are seen"""
    def __init__(s, sheet, at): s.sheet, s.at = sheet, at
    def poly(s, pts, *a, **k): s.sheet.poly([s.at(*p) for p in pts], *a, **k)
    def line(s, pts, *a, **k): s.sheet.line([s.at(*p) for p in pts], *a, **k)
    rect, disc = Sheet.rect, Sheet.disc


class Solid:
    """A house seen from (EX, EY), D in front of the sheet. u runs along its front, v back into it and y up; turn is how far its right end is
    turned away from us, in degrees. (x, y) is where the front corner at u = 0 is on the sheet."""
    def __init__(s, sheet, eye, x, y, turn):
        s.sheet, s.eye, s.x, s.y = sheet, eye, x, y; s.c, s.s = math.cos(math.radians(turn)), math.sin(math.radians(turn))

    def at(s, u, y, v=0):
        ex, ey, d = s.eye; x, z = s.x + u * s.c - v * s.s, u * s.s + v * s.c; k = d / (d + z); return ex + (x - ex) * k, ey + (s.y + y - ey) * k

    def seen(s, pts): p = [s.at(*q) for q in pts]; return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) > 0
    def face(s, pts, c, ink=0, snow=0):
        if s.seen(pts): s.sheet.poly([s.at(*q) for q in pts], c, ink, snow); return True
    def front(s, out=0): return On(s.sheet, lambda u, y: s.at(u, y, -out))
    def end(s, u=0): return On(s.sheet, lambda v, y: s.at(u, y, v))      # v runs from the front to the back

    def block(s, u0, u1, y0, y1, v0, v1, c, dark, ink=1, snow=0):
        """A box: chimneys, bays and sills"""
        s.face([(u1, y0, v0), (u1, y0, v1), (u1, y1, v1), (u1, y1, v0)], dark, ink); s.face([(u0, y0, v1), (u0, y0, v0), (u0, y1, v0), (u0, y1, v1)], dark, ink)
        s.face([(u0, y0, v0), (u1, y0, v0), (u1, y1, v0), (u0, y1, v0)], c, ink); s.face([(u0, y1, v0), (u1, y1, v0), (u1, y1, v1), (u0, y1, v1)], c, ink, snow)

    def roof(s, u0, u1, d, h, rise, c, dark, light, seed, over=.10, hips=(0, 0), step=.055, wide=.085, ink=1.2, sw=.8):
        """The slope towards us, and the one behind it when it shows. h is the height of the walls"""
        p = rise / (d / 2); a, b, l, m = (u0 - over, h - over * p, -over), (u1 + over, h - over * p, -over), (u1 + over * .6 - hips[1], h + rise, d / 2), (u0 - over * .6 + hips[0], h + rise, d / 2)
        s.face([(b[0], b[1], d + over), (a[0], a[1], d + over), m, l], dark, ink, .9)
        if s.face([a, b, l, m], c, ink, .9):
            n = math.hypot(d / 2 + over, rise + over * p); q = lambda x, t: tuple(i + (j - i) * t / n for i, j in zip((a[0] + (b[0] - a[0]) * x, a[1], a[2]), (m[0] + (l[0] - m[0]) * x, m[1], m[2])))
            w = b[0] - a[0]; tiles(On(s.sheet, lambda x, t: s.at(*q(x / w, t))), (0, 0), (w, 0), (w, n), (0, n), dark, light, seed, step, wide, sw)
            line = lambda i, j, c, w: s.sheet.line([s.at(*i), s.at(*j)], c, w, .9); line(a, b, dark, ink * 3); line(m, l, light, ink * 1.8); line(a, m, dark, ink * 1.8); line(b, l, light, ink * 1.5)


TOWN_EYE = (0, 1.35, 7.5)


def home(s, x, y, turn, w, d, h, rise, roof, wall, away, seed, lit=(None,), end=(None,), skylight=False, chimney=True):
    """A house of the town. lit: the windows along its front, end: those in the gable that shows. away: 0 near to 1 far, for the haze"""
    k = lambda c: tint(c, away * .55); ink = 1.2 * (1 - away * .7); r = k(roof); dark, light = tint(r, .45, INK), tint(r, .13, ('#ffd6be', '#ffd6be')); b = Solid(s, TOWN_EYE, x, y, turn); a, z = k(wall), tint(k(wall), .24, ('#1c2036', '#5a5560'))
    for u, order in ((0, (d, 0)), (w, (0, d))):
        if b.face([(u, 0, order[0]), (u, 0, order[1]), (u, h, order[1]), (u, h + rise, d / 2), (u, h, order[0])], a, ink):
            e = b.end(u); n = len(end); q = min(.13, d * .17)
            for i, l in enumerate(end): pane(e, d * (i + .5) / n - q / 2, h * .42, q, min(q * 1.35, h * .45), l)
            if d > .6: pane(e, d / 2 - .05, h + rise * .24, .10, .13, end[0])
    if b.face([(0, 0, 0), (w, 0, 0), (w, h, 0), (0, h, 0)], z, ink):
        for i, l in enumerate(lit): pane(b.front(), w * (i + .5) / len(lit) - .06, h * .35, .12, min(.17, h * .5), l)
    if chimney: u = w * (.3 if seed % 2 else .72); c, g = k(('#5a5f7c', '#c9b8a6')), k(('#464a66', '#a89786')); top = h + rise + .08 + .14 * (1 - away); b.block(u, u + .10, h + rise * .6, top, d * .5, d * .5 + .10, c, g, ink * .8)
    b.roof(0, w, d, h, rise, r, dark, light, seed, .07, ink=ink, wide=.08)
    if chimney: b.block(u, u + .10, h + rise * .74, top, d * .34, d * .34 + .10, c, g, ink * .8); b.block(u - .015, u + .115, top, top + .03, d * .34 - .015, d * .34 + .115, k(('#2d2435', '#8a5b4c')), k(('#2d2435', '#8a5b4c')), ink * .7, 1)
    if skylight:
        at = lambda t: (h + rise * t, d / 2 * t); u = w * .42; y0, v0 = at(.30); y1, v1 = at(.74)
        b.face([(u, y0, v1), (u, y0, v0), (u, y0 + .15, v0), (u, y1, v1)], z, 1); b.block(u, u + .24, y0, y0 + .15, v0, v0 + .01, k(('#8494ac', '#efe8da')), z, 1); pane(b.front(-v0), u + .035, y0 + .025, .17, .10, None, n=1)
        b.face([(u - .02, y0 + .15, v0 - .04), (u + .26, y0 + .15, v0 - .04), (u + .26, y1 + .03, v1), (u - .02, y1 + .03, v1)], ('#8fa0b4', '#d9b8a2'), 1, .9)


ROOFS = [('#3a2937', '#a5604a'), ('#43303a', '#b9705a'), ('#322b40', '#8c5a50'), ('#4b3440', '#c4805f')]
WALLS = [('#5f7694', '#efe7d6'), ('#6d7d96', '#f2dcc0'), ('#536a8a', '#dfe3e0'), ('#75829a', '#f6efe2')]


DUSKY = [('#101a2b', '#1f4a36'), ('#162838', '#2a6340'), ('#1e3a46', '#418648'), ('#2b5050', '#68a950'), ('#456e58', '#9ac75a'), ('#7f8c54', '#d6e384')]


def town():
    """Roofs going down the slope, smaller and paler with distance, with trees between them"""
    s = Sheet('town', ('#26334d', '#8fa79a'), LAYERS); rn = random.Random(12)
    s.poly([(-5.7, .28), (4.7, .30), (4.7, -2), (-5.7, -2)], ('#25324b', '#8fa88f'))
    pick = lambda l: rn.choice(l)
    for row, (y, w, away, n) in enumerate(((.20, .30, 1, 34), (.03, .38, .85, 28), (-.18, .50, .68, 21), (-.46, .64, .48, 16))):
        for i in range(n):
            x = -5.6 + 10.2 * (i + rn.uniform(-.25, .25)) / n; q = w * rn.uniform(.85, 1.15)
            home(s, x, y - .1 + rn.uniform(-.05, .05), pick((22, 28, 48, 56, 62, -24, -34)), q * 1.3, q * .85, .12 + q * .22, q * .42, pick(ROOFS), pick(WALLS), away, row * 40 + i, [pick((0, 1, 2, None, None)) for _ in range(2)], [pick((0, 1, None)) for _ in range(2)], False, rn.random() < .4)
        leaves(s, [(rn.uniform(-5.6, 4.6), y - .05 + rn.uniform(-.06, .04), 0, rn.uniform(.07, .13) * (1 + .3 * row)) for _ in range(16)], .055, 1500, [tint(c, away * .5) for c in DUSKY[:5]], 30 + row, .4)
    # the houses closest to us: the white one shows its corner, the dark roof in front of it turns away to the right like the big house
    home(s, 1.75, -1.0, 30, 1.5, 1.1, .50, .52, ROOFS[0], WALLS[2], .22, 7, (None, 0, 1), (0, None)); home(s, -3.9, -1.0, 24, 1.8, 1.2, .5, .6, ROOFS[1], WALLS[0], .22, 6, (0, None, 2), (None, 1), True)
    home(s, .46, -.98, 50, 1.45, 1.05, .70, .52, ROOFS[1], ('#93a3ba', '#fdf8ec'), .10, 11, (None, 0, None), (0, 1))
    leaves(s, [(x + rn.uniform(-.1, .1), y, 0, r) for x, y, r in ((1.75, -.40, .28), (2.05, -.28, .28), (2.3, -.45, .30), (1.75, -.75, .34), (-1.9, -.5, .28), (-2.2, -.7, .3), (3.4, -.5, .4), (3.8, -.3, .4), (-4.6, -.5, .45), (-5.1, -.35, .45))], .070, 1700, DUSKY, 3, .6)
    home(s, -3.1, -1.95, 52, 1.5, 1.1, .8, .56, ROOFS[3], WALLS[3], .05, 13, (None, 0), (0, None)); home(s, -1.60, -1.80, 23, 2.15, 1.7, .66, .92, ROOFS[2], WALLS[2], .05, 9, (1, None, 0, None), (None, 0), True); home(s, .82, -1.98, 23, 1.35, 1.2, .66, .60, ROOFS[0], WALLS[1], .05, 8, (0, 2, None), (None, 1)); home(s, 2.5, -1.95, -28, 1.6, 1.2, .8, .6, ROOFS[1], WALLS[0], .05, 15, (2, None, 0), (0, None))
    leaves(s, [(x, -1.66 + .14 * math.sin(x * 2.1) + rn.uniform(-.12, .12), rn.uniform(-.2, .3), rn.uniform(.26, .38)) for x in np.linspace(-5.6, 4.6, 34)], .080, 1300, DUSKY, 4, .6)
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


FRAME, SILL = ('#2a1c2a', '#5a4030'), ('#513548', '#8f6a4c')


def small(b, u, y, w, h, l, out=0):
    """A window with a sill in the front wall of a solid"""
    s = b.front(out); s.rect(u - .035, y - .035, w + .07, h + .07, FRAME, 1.1); s.rect(u, y, w, h, GLOW[l] if l is not None else DARK)
    if l is not None: s.poly([(u, y), (u + w, y), (u + w, y + h * .55), (u, y + h * .4)], ('#ffcf7a', '#c9dfe2'))
    n = max(2, round(w / .17))
    for i in range(1, n if w > .2 else 1): s.rect(u + w * i / n - .008, y, .016, h, FRAME)
    if h > .3: s.rect(u, y + h * .68, w, .018, FRAME)
    b.block(u - .055, u + w + .055, y - .07, y - .035, -out - .07, -out, SILL, FRAME, .8, 1)


def house():
    """The big house on the left turns away to the right, its neighbour on the right turns the other way"""
    s = Sheet('house', ('#33425c', '#d9d6ca'), LAYERS); rn = random.Random(2); eye = (-.1, 1.95, 6.3)
    wall, shade, pale, line = ('#58708f', '#ece6d6'), ('#465a79', '#d3ccbd'), ('#6d93a0', '#f6f2e6'), ('#3a4a68', '#c4bcae'); roof, dark, light = ('#2b2130', '#8a5142'), ('#1a1422', '#693c33'), ('#453240', '#a96b55'); eave = ('#2d3a56', '#b5ab9b')
    b = Solid(s, eye, -.38, 0, 30); f = b.front(); L, E, D, RISE = -4.6, 1.14, 2.5, 1.0      # u = 0 is its right corner
    f.rect(L, -1.6, -L, E + 1.6, wall, 1.4); f.rect(L, -1.6, 2.15, E + 1.6, shade); f.rect(-.42, -1.6, .42, E + 1.6, ('#61809a', '#f1ecdf')); f.rect(-2.45, -1.6, .72, 1.6, ('#50668a', '#dfd9ca'))
    for _ in range(300): u, y = rn.uniform(L + .1, -.05), rn.uniform(-1.4, 1.0); f.line([(u, y), (u + rn.uniform(-.01, .01), y - rn.uniform(.04, .14))], tint(wall, rn.uniform(.1, .3), rn.choice((pale, ('#394a68', '#c4bcae')))), 1.4)      # brush marks
    for u in (-2.45, -1.73): f.line([(u, -1.6), (u, E)], line, 1.3)
    # the bay with the tall windows stands out a little
    B = .16; b.block(-1.40, -.42, -1.6, E + .1, -B, 0, wall, shade, 1.2); g = b.front(B)
    for y, h, c in ((-1.6, .92, pale), (.0, .24, ('#64879c', '#f3eee2'))): g.rect(-1.40, y, .98, h, c)
    big(g, -1.24, .29, .66, .56, 0, 1); big(g, -1.24, -.62, .66, .56, 2, 2); g.rect(-1.17, -1.6, .52, .72, ('#4a2a36', '#8a4a3e'), 1.2); [g.line([(-1.17 + .065 * i, -1.6), (-1.17 + .065 * i, -.88)], ('#2e1a26', '#693630'), 1.2) for i in range(1, 8)]
    for u, y, w, h, l in ((-1.70, .58, .17, .21, 1), (-2.10, .64, .22, .14, 1), (-2.72, .58, .16, .18, 0), (-3.45, .26, .46, .52, 0), (-1.70, -.40, .17, .24, 1), (-2.32, -.36, .40, .48, None), (-3.45, -.55, .46, .52, 2), (-1.80, -1.02, .30, .36, 1)): small(b, u, y, w, h, l)
    b.face([(L, E - .13, 0), (0, E - .13, 0), (0, E + .02, 0), (L, E + .02, 0)], eave); b.face([(-1.40, E - .10, -B), (-.42, E - .10, -B), (-.42, E + .02, -B), (-1.40, E + .02, -B)], eave)
    b.roof(L, 0, D, E, RISE, roof, dark, light, 3, .24, (0, .55), .065, .11, 1.6, 1)
    # the dormer: its left side shows, and its small roof runs back into the big one
    p = RISE / (D / 2); on = lambda v: E + p * v; back = lambda y: (y - E) / p; u0, u1, v0 = -1.76, -1.08, .26; y0 = on(v0); y1, y2 = y0 + .36, y0 + .72; um = (u0 + u1) / 2; o = .09
    b.block(-.98, -.74, on(.80), 2.56, .80, 1.02, ('#5a6884', '#e3dccc'), ('#424d6b', '#c0b6a6'), 1.4); b.block(-1.01, -.71, 2.56, 2.67, .77, 1.05, ('#1f1826', '#6b4a40'), ('#17121d', '#563a32'), 1.2, 1)
    b.face([(u0, y1, back(y1)), (u0, y0, v0), (u0, y1, v0)], ('#1c1522', '#5c382f'), 1.2); q = b.front(-v0); q.poly([(u0, y0), (u1, y0), (u1, y1), (um, y2 - .03), (u0, y1)], ('#30242f', '#8a5545'), 1.3)
    for i in range(1, 6): t = i / 6; q.line([(u0 + (um - u0) * t, y1 + (y2 - y1 - .03) * t), (u1 - (u1 - um) * t, y1 + (y2 - y1 - .03) * t)], dark, 1)
    q.rect(u0 + .06, y0 + .05, .56, .30, ('#1c1420', '#4f362c'), 1); q.rect(u0 + .09, y0 + .08, .23, .24, GLOW[1]); q.poly([(u0 + .09, y0 + .08), (u0 + .32, y0 + .08), (u0 + .32, y0 + .19), (u0 + .09, y0 + .23)], ('#ffcf7a', '#c9dfe2')); q.rect(u0 + .35, y0 + .08, .24, .24, DARK); b.block(u0 - .03, u1 + .03, y0 - .02, y0 + .03, v0 - .07, v0, SILL, FRAME, .9, 1)
    w = um - u0; low = y1 - o * (y2 - y1) / w; left = [(u0 - o, low, back(low)), (u0 - o, low, v0 - o), (um, y2, v0 - o), (um, y2, back(y2))]; right = [(u1 + o, low, v0 - o), (u1 + o, low, back(low)), (um, y2, back(y2)), (um, y2, v0 - o)]
    b.face(right, ('#3a2937', '#96604c'), 1.3, 1); b.face(left, ('#5b3e4e', '#bd8068'), 1.4, 1)
    if b.seen(left):
        for i in range(1, 6): t = i / 6; m = lambda i, j: tuple(x + (z - x) * t for x, z in zip(i, j)); s.line([b.at(*m(left[1], left[2])), b.at(*m(left[0], left[3]))], ('#3f2b3a', '#96604c'), 1, None)
    s.line([b.at(u0 - o, low, v0 - o), b.at(um, y2, v0 - o), b.at(u1 + o, low, v0 - o)], ('#1d1524', '#5c382f'), 4, 1)
    a = lambda u, y: b.at(u, y, 1.2); s.line([a(-2.5, 2.1), a(-2.5, 2.75)], INK, 2); [s.line([a(-2.5 - w, y), a(-2.5 + w, y)], INK, 1.4) for y, w in ((2.68, .12), (2.60, .08), (2.40, .05))]
    # the neighbour
    n = Solid(s, eye, 1.62, 0, -30); g = n.front(); g.rect(0, -1.6, 2.6, 2.44, ('#61789a', '#efe4d2'), 1.4); g.rect(0, -1.6, .10, 2.44, ('#7389a4', '#fbf4e6'))
    for u, y, w, l in ((.20, .16, .17, 0), (.58, .16, .36, 1), (1.25, .16, .36, None), (.24, -.54, .36, 2), (.95, -.54, .36, 0)): small(n, u, y, w, .42, l)
    g.rect(0, .72, 2.6, .12, eave); n.roof(0, 2.6, 2.4, .84, 1.12, ('#4a3341', '#a5604a'), ('#2c1f2c', '#7a4337'), ('#6a4a58', '#c07e63'), 5, .24, (.35, 0), .065, .11, 1.6, 1)
    p = 1.12 / 1.2; v0 = .34; y0 = .84 + p * v0; n.face([(.78, y0, v0 + .3), (.78, y0, v0), (.78, y0 + .3, v0), (.78, y0 + .3, v0 + .32)], ('#465271', '#c9c0b0'), 1.1); n.block(.78, 1.10, y0, y0 + .28, v0, v0 + .01, ('#5a6c8a', '#e8dfcf'), ('#465271', '#c9c0b0'), 1.2); n.front(-v0).rect(.84, y0 + .05, .20, .18, DARK, .9)
    n.face([(.72, y0 + .27, v0 - .07), (1.16, y0 + .27, v0 - .07), (1.16, y0 + .44, v0 + .47), (.72, y0 + .44, v0 + .47)], ('#6a4a58', '#c07e63'), 1.2, 1); return s.done()


def trees():
    """A full tree on the right, and flowering bushes along the garden"""
    s = Sheet('trees', DUSKY[1], LAYERS); rn = random.Random(6); bark = (('#120f1f', '#4f3b30'), ('#241c30', '#7d5d46'), ('#4a3a48', '#b08c68'))
    for x, y in ((.95, .5), (1.5, .7), (2.2, .7)): limb(s, [(x, -.75), (x - .03, -.1), (x + .03, y)], .05, .02, 4, bark)
    crown = []
    for cx, cy, r, n in ((.62, .02, .40, 9), (1.12, .30, .50, 13), (1.75, .42, .55, 14), (2.45, .40, .60, 14), (2.0, -.05, .5, 9)):
        for i in range(n): a = i * 2.4; q = r * math.sqrt((i + .5) / n); crown.append((cx + q * math.cos(a), cy + q * math.sin(a) * .82, rn.uniform(-.3, .3), rn.uniform(.15, .25)))
    leaves(s, crown, .066, 1900, DUSKY[:5], 2, .7)
    bush = [(x, -.34 + .10 * math.sin(x * 2.6 + .6) + .05 * math.sin(x * 6) + rn.uniform(-.07, .07), rn.uniform(-.2, .3), rn.uniform(.15, .24)) for x in np.linspace(-3.5, 2.9, 44)]; s.rect(-3.6, -.85, 6.6, .36, DUSKY[1])
    leaves(s, bush, .062, 1900, DUSKY, 5, .7, .10, ('#d8b85a', '#fff3b8')); leaves(s, [(x, -.62 + .05 * (-1) ** i, .9, rn.uniform(.16, .22)) for i, x in enumerate(np.linspace(-3.5, 2.9, 44))], .066, 1700, DUSKY, 7, .7, .06, ('#d8b85a', '#fff3b8')); return s.done()


def near():
    """The tree close to the glass, over the left side: a trunk at the edge, boughs that reach in, and gaps to look through"""
    s = Sheet('near', DUSKY[1], LAYERS); rn = random.Random(9); bark = (('#120f1f', '#4f3b30'), ('#2a2336', '#7d5d46'), ('#6d5058', '#b08c68'))
    trunk = [(-1.02, -.5), (-1.06, .15), (-1.17, .75), (-1.36, 1.35), (-1.46, 2.0), (-1.62, 2.9)]
    limbs = [([(-1.40, 1.50), (-1.24, 1.92), (-.96, 2.20), (-.62, 2.32), (-.26, 2.28)], .042, .007), ([(-1.46, 2.0), (-1.28, 2.36), (-.90, 2.58), (-.40, 2.66), (.0, 2.60)], .034, .008), ([(-1.16, .70), (-1.44, 1.05), (-1.80, 1.22), (-2.3, 1.25)], .040, .010), ([(-1.36, 1.35), (-1.70, 1.72), (-2.2, 1.85)], .036, .010), ([(-1.07, .18), (-1.32, .48), (-1.68, .60), (-2.1, .55)], .034, .008), ([(-1.05, .02), (-.94, .16), (-.84, .20)], .012, .004), ([(-1.33, 1.25), (-1.22, 1.52), (-1.02, 1.70), (-.78, 1.74)], .022, .005), ([(-1.14, .82), (-1.08, 1.02), (-.98, 1.12)], .012, .004)]
    front = [(x + rn.uniform(-.03, .03), y + rn.uniform(-.03, .03), rn.uniform(.05, .4), r) for x, y, r in ((-.80, 1.74, .10), (-.94, 1.72, .13), (-1.10, 1.66, .14), (-1.02, 1.86, .12), (-1.22, 1.56, .13), (-1.00, 1.12, .09), (-1.12, 1.16, .11), (-.50, 2.10, .12), (-.72, 2.12, .13), (-.90, 2.02, .12), (-.34, 2.28, .11), (-.52, 2.24, .13), (-.70, 2.36, .15), (-.88, 2.18, .15), (-1.06, 2.24, .17), (-1.20, 2.02, .15), (-.10, 2.58, .14), (-.36, 2.64, .16), (-.64, 2.64, .18), (-.92, 2.62, .19), (-1.22, 2.50, .20), (-1.44, 1.10, .16), (-1.62, 1.22, .18), (-1.56, .96, .14), (-1.80, 1.12, .18), (-1.60, 1.72, .17), (-1.78, 1.82, .18), (-1.52, 1.52, .13), (-1.34, .56, .14), (-1.50, .50, .15), (-1.70, .62, .17), (-1.42, .34, .13), (-.86, .20, .09), (-.96, .10, .10), (-1.24, .08, .13), (-1.40, .02, .15), (-1.60, .22, .15))]
    back = [(x, y, rn.uniform(-.6, -.1), rn.uniform(.16, .25)) for x, y in ((-2.0, 2.6), (-1.7, 2.5), (-2.3, 2.3), (-2.6, 2.6), (-2.7, 2.1), (-2.4, 1.9), (-2.05, 2.05), (-1.9, 1.7), (-2.3, 1.55), (-2.65, 1.65), (-2.5, 1.25), (-2.1, 1.3), (-1.9, 1.05), (-2.3, .95), (-2.7, .9), (-2.5, .6), (-2.1, .65), (-1.85, .45), (-2.2, .3), (-2.6, .25), (-2.0, .05), (-2.4, -.05), (-1.75, -.1), (-1.62, 2.2), (-1.5, 2.65), (-1.15, 2.76), (-.8, 2.80), (-.45, 2.82), (-.1, 2.78), (-2.75, -.1), (-1.4, -.18), (-1.15, -.2), (-1.66, .82), (-1.40, 1.86))]
    IN = .15; trunk = [(x + IN, y) for x, y in trunk]; limbs = [([(x + IN, y) for x, y in p], a, b) for p, a, b in limbs]; front, back = ([(x + IN, *c) for x, *c in l] for l in (front, back))      # further in, past the ivy inside the window
    tones = [DUSKY[0], ('#1b3345', '#2a6340'), ('#26504f', '#418648'), ('#3a6b58', '#68a950'), ('#5f8a5e', '#9ac75a')]; leaves(s, back, .080, 2500, tones, 11, .7)
    for i, (p, a, b) in enumerate(limbs): limb(s, p, a, b, i + 2, bark)
    limb(s, trunk, .088, .034, 1, bark)
    for x, y, _, r in front:
        at = min((q for p, *_ in limbs for q in p[1:]), key=lambda q: math.dist(q, (x, y)))
        if .07 < math.dist(at, (x, y)) < .5: limb(s, [at, ((at[0] + x) / 2 + rn.uniform(-.03, .03), (at[1] + y) / 2 + .03), (x, y - r * .2)], .008, .003, 0, bark)
    leaves(s, front, .080, 2500, [*tones, ('#b3b468', '#d6e384')], 12, .7); return s.done()


def draw():
    """{name: picture} for dusk, the day and the mask"""
    out = {'street': Image.new('RGB', SIZE), 'street_day': Image.new('RGB', SIZE), 'street_mask': Image.new('L', SIZE)}
    for name, fn in (('far', far), ('town', town), ('house', house), ('trees', trees), ('near', near)):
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
        x0, x1, y0, y1, z, (sx, sy, sw, sh) = LAYERS[n]; u, v = (px + vx * z - x0) / (x1 - x0), (y1 - LOWER[n] - py - vy * z) / (y1 - y0); beyond = (u > 1) & (n == 'near'); u = np.abs((u + 1) % 2 - 1); s = A[(sy + np.clip(v, .002, .998) * sh).astype(int), (sx + np.clip(u, .001, .999) * sw).astype(int)]; a = np.clip(s[..., 3:] / 127, 0, 1) * ~beyond[..., None]; c = c * (1 - a) + s[..., :3] * a
    return Image.fromarray(c.clip(0, 255).astype('uint8'))


if __name__ == '__main__':
    sheets = draw(); page = Image.new('RGB', (2010, 1390))
    for i, name in enumerate(('street', 'street_day')):
        for j, eye in enumerate(((1, 2.53, 7.09), (-.12, 1.6, -.1))): page.paste(look(sheets[name], sheets['street_mask'], eye, i), (i * 1010, j * 700))
    page.save(f'{sys.argv[1]}/look.png'); sheets['street'].resize((1024, 2025)).save(f'{sys.argv[1]}/sheet.png')
