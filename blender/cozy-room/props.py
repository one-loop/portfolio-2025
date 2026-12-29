"""Reusable furniture and objects for the room. Everything is drawn at the current origin of lib.at()."""
from lib import *; import lib
from lib import _base, _mats, _paint, _stack
R = random.Random(77)
NAVY, INK, CREAM, WHITE = '#232a55', '#191a38', '#ecd9b0', '#e6e0dc'
OAK, WALNUT, DARK, BRASS = '#c98144', '#8a4c38', '#2a2f58', '#d69a3e'
TERRA, RED, TEAL, PINK, YELLOW, ORANGE, BLUE, PURPLE = '#c4603f', '#c8323f', '#2b8a96', '#e0607e', '#eec05a', '#e2783c', '#3a56a8', '#57068c'
wd = lambda a: wood(OAK, a); wn = lambda a: wood(WALNUT, a); dk = lambda a: wood(DARK, a)

# ============================================================ books: one textured box each (12 triangles)
_pile, _deal = [], random.Random(5)
def book(t, d, h, _, **k):
    """Upright book, spine towards -y, standing at the current origin. Titles are dealt like cards: all 64 before any comes back."""
    if not _pile: _pile.extend(_deal.sample(range(64), 64))
    i = _pile.pop()
    bm = bmesh.new(); uv = [bm.loops.layers.uv.new(n) for n in ('atlas', 'img')][1]; bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * t, v.co.y * d, (v.co.z + .5) * h))
    u0 = (i % 32) / 32
    for f in bm.faces:
        n = f.normal; spine = n.y < -.5; pages = abs(n.z) > .5 or n.y > .5
        for lp in f.loops:
            c = lp.vert.co; a = c.x / t + .5
            v = (.145 + .855 * c.z / h) if spine else (.035 if pages else .10); lp[uv].uv = (u0 + (a * .96 + .02) / 32 if spine else u0 + (.2 + .6 * a) / 32, v)
    return add(bm, pic('spines' if i < 32 else 'spines2'), smooth=False, **k)
def books(x, y, z, width, maxh=.24, d=.15, seed=0, fill=1.):
    r = random.Random(seed); u = 0
    while u < width * fill - .015:
        t = r.uniform(.020, .046); h = r.uniform(.66, 1) * maxh; tilt = r.uniform(.10, .24) if r.random() < .10 else 0
        if u + t + tilt * h > width: break
        with at(x + u + t / 2 + math.sin(tilt) * h, y + r.uniform(0, .02), z, 0, -tilt, 0): book(t, d, h, r.randrange(32), boost=1.25)
        u += t + .001 + tilt * h
def stack(x, y, z, n, seed=0, s=1.):
    r = random.Random(seed)
    for _ in range(n):
        t = r.uniform(.020, .042); w, d = r.uniform(.20, .26) * s, r.uniform(.14, .18) * s
        with at(x, y, z + t / 2, 0, -pi / 2, r.uniform(-.28, .28)):      # lying flat, cover up, title the right way round
            with at(0, 0, -w / 2): book(t, d, w, r.randrange(32), boost=1.25)
        z += t
    return z

# ============================================================ plants: every leaf is a folded 4-triangle sheet
LEAF = ['#3f8f56', '#2f7a58', '#63a84c', '#8dbb4a', '#2a6a5c']
def leaf(p, yaw, pitch, l, w, c, bend=.8, **k):
    bm = bmesh.new(); f = .16 * w; m = l * .45; drop = -l * bend * .18; end = -l * bend * .55
    if l > .15:   # big leaves get a rounder outline (8 triangles)
        mid = bm.verts.new((l * .48, 0, drop)); ring = [bm.verts.new((l * t, s * w * hw, drop * min(1, t * 2) + (end - drop) * max(0, t - .5) * 2 + f * (1 if hw else 0))) for t, hw, s in ((0, 0, 1), (.16, .34, -1), (.45, .5, -1), (.78, .30, -1), (1, 0, 1), (.78, .30, 1), (.45, .5, 1), (.16, .34, 1))]
        for i in range(8): bm.faces.new([mid, ring[i], ring[(i + 1) % 8]])
        return add(bm, mat(c, .22), local=Matrix.Translation(p) @ Euler((0, -pitch, yaw)).to_matrix().to_4x4(), boost=.8, keep=True, smooth=True, name='leaf', **k)
    v = [bm.verts.new(q) for q in ((0, 0, 0), (m, -w / 2, drop + f), (m, 0, drop), (m, w / 2, drop + f), (l, 0, end))]
    for a in ((0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3)): bm.faces.new([v[i] for i in a])
    return add(bm, mat(c, .22), local=Matrix.Translation(p) @ Euler((0, -pitch, yaw)).to_matrix().to_4x4(), boost=.8, keep=True, smooth=False, name='leaf', **k)
def flower(p, c, s=.02):
    bm = bmesh.new(); ctr = bm.verts.new((0, 0, s * .2)); ring = [bm.verts.new((s * (1 if i % 2 else .55) * math.cos(i * pi / 5), s * (1 if i % 2 else .55) * math.sin(i * pi / 5), s * .5)) for i in range(10)]
    for i in range(10): bm.faces.new([ctr, ring[i], ring[(i + 1) % 10]])
    add(bm, mat(c, .1), local=Matrix.Translation(p) @ Euler((R.uniform(.4, 1.3), 0, R.uniform(-1, 1))).to_matrix().to_4x4(), keep=True, smooth=False)
def pot(x, y, z, r, h, c=TERRA, seg=14):
    lathe([(r * .70, 0), (r * .96, h * .78), (r * 1.10, h * .78), (r * 1.12, h), (r * .94, h), (r * .90, h * .86), (0, h * .86)], (x, y, z), mat(c), seg=seg); return z + h * .86
def bush(x, y, z, n, size, spread=.5, seed=0, pal=LEAF, fl=None, w=.55, stems=True):
    r = random.Random(seed); _bush(x, y, z, n, size, spread, r, pal, fl, w, stems)
def _bush(x, y, z, n, size, spread, r, pal, fl, w, stems):
  with sway(lambda p: (p.z - z) * .8):
    for i in range(n):
        a = i * 2.4 + r.uniform(-.3, .3); k = (i + .5) / n; out = size * spread * k ** .6; hh = size * (1.05 - k * .75) * r.uniform(.8, 1.1); p = Vector((x + out * .55 * math.cos(a), y + out * .55 * math.sin(a), z + hh * .72)); l = size * r.uniform(.34, .52)
        if stems and i % 2 == 0: tube([(x, y, z), (x + (p.x - x) * .4, y + (p.y - y) * .4, z + hh * .5), p], .004 + size * .006, mat('#4b7f48'), 4)
        leaf(p, a, r.uniform(-.15, .75), l, l * w, r.choice(pal), r.uniform(.5, 1.2))
        if fl and i % 3 == 0: flower(p + Vector((0, 0, l * .25)), fl, size * .07)
def vine(p, length, seed=0, out=(0, 0), dens=.021, size=.066, fl=None, jit=.02):
    """Hangs from p; out is the initial push away from the wall."""
    r = random.Random(seed); p = Vector(p); path = [p.copy()]; n = max(3, int(length / .05)); q = p + Vector((out[0], out[1], .015)); path.append(q.copy())
    for i in range(n): q = q + Vector((r.uniform(-jit, jit), r.uniform(-jit, jit) * .5, -.05)); path.append(q.copy())
    with sway(lambda c: (p.z - c.z) * .9): _vine(path, r, length, dens, size, out, fl)
def _vine(path, r, length, dens, size, out, fl):
    tube(path[::2] + ([path[-1]] if len(path) % 2 == 0 else []), .0035, mat('#4b7f48'), 4)
    for i in range(int(length / dens)):
        k = r.uniform(.3, len(path) - 1.01); a = path[int(k)].lerp(path[int(k) + 1], k % 1); l = size * r.uniform(.7, 1.25); leaf(a, r.uniform(-pi, 0) if abs(out[1]) > abs(out[0]) else (r.uniform(-1.4, 1.4) + (pi if out[0] < 0 else 0)), r.uniform(-1.1, .3), l, l * .75, r.choice(LEAF))
        if fl and r.random() < .16: flower(a, fl, .022)

def framed(w, h, x, z, img, rim=DARK, y=0, tilt=0, boost=1.8):
    """Picture on the wall in front of the current origin, facing -y."""
    with at(x, y, z, 0, tilt, 0): box((w + .035, .022, h + .035), (0, 0, 0), mat(rim, .1), 0); card(w, h, (0, -.0135, 0), img if not isinstance(img, str) else pic(img), depth=.002, boost=boost)
def mug(x, y, z, c=WHITE): lathe([(0, 0), (.032, 0), (.037, .07), (.032, .07), (.029, .012), (0, .012)], (x, y, z), mat(c), seg=14); tube([(x + .034 + .022 * math.sin(a), y, z + .037 + .021 * math.cos(a)) for a in [i * pi / 5 for i in range(6)]], .0045, mat(c), 5)
def bulb(p, r=.017, seg=8, to=None): ball(r, p, glow('fairy', '#ffb060', 3), (1, 1, 1.2), seg=seg, emit='fairy__' + lib._group[-1]); (fairy if to is None else to).append(Vector(p))
fairy = []; tiny = []      # where the fairy lights are, and the small ones on the bookcase


def poster(w, x, z, name, y=0, tilt=0, tape=True, boost=1.):
    """Unframed print stuck to the wall with tape."""
    p = pic(name); h = w / p.aspect
    with at(x, y, z, 0, tilt, 0):
        sheet(lambda u, v: ((u - .5) * w, -.004 - .006 * (2 * u - 1) ** 2 * (1 - v) ** 3, (v - .5) * h), 4, 4, p, .002, boost=boost, name='poster')
        if tape: [box((.055, .002, .022), (s * w * .47, -.0075, q * h * .485), mat('#f3e2a8', .05), 0, (0, s * q * .8, 0)) for s in (-1, 1) for q in (-1, 1)]
def gamepad(c):
    m = mat(c, .08); box((.10, .058, .028), (0, 0, .024), m, .012, seg=2, oid=900)
    for s in (-1, 1): ball(.027, (s * .054, -.020, .022), m, (.95, 1.7, .72), (0, 0, s * .32), 10, oid=900); ball(.026, (s * .048, .012, .024), m, (1, 1, .62), seg=10, oid=900); cyl(.010, .010, .016, (s * .022, -.014, .044), mat(INK), seg=8)
    for k, col in enumerate((YELLOW, PINK, TEAL, BLUE)): a = k * pi / 2; box((.009, .009, .006), (.050 + .011 * math.cos(a), .012 + .011 * math.sin(a), .041), mat(col, 0), 0)
    for q in (0, pi / 2): box((.022, .007, .005), (-.050, .012, .041), mat('#8a90b4', 0), 0, (0, 0, q))
def headphones(c=PURPLE):
    tube([(.082 * math.cos(a), 0, .10 + .092 * math.sin(a)) for a in [pi * i / 10 for i in range(11)]], [.008 + .005 * math.sin(pi * i / 10) for i in range(11)], mat(c), 6)
    for q in (-1, 1): cyl(.038, .034, .03, (q * .083, 0, .075), mat(c), (0, q * pi / 2, 0), 14); cyl(.036, .036, .018, (q * .066, 0, .075), mat(INK), (0, pi / 2, 0), 14)
def racket(c, g):
    ox, oz = .098, .128; tube([(ox * math.sin(a), 0, .53 + oz * math.cos(a)) for a in [2 * pi * i / 24 for i in range(24)]], .0085, mat(c, .05), 5, True)
    for i in range(-3, 4): x = i * .027; h = oz * math.sqrt(max(0, 1 - (x / ox) ** 2)); box((.003, .003, 2 * h), (x, 0, .53), mat('#ffffff', 0), 0, oid=NO_INK, boost=4)
    for i in range(-4, 5): zz = i * .028; w = ox * math.sqrt(max(0, 1 - (zz / oz) ** 2)); box((2 * w, .003, .003), (0, 0, .53 + zz), mat('#ffffff', 0), 0, oid=NO_INK, boost=4)
    cyl(.006, .006, .25, (0, 0, .285), mat(INK), seg=6); cyl(.016, .015, .17, (0, 0, .085), mat(g, .2, (3, 3, 30)), seg=8)
def shuttle(c=RED):
    ball(.013, (0, 0, 0), mat(WHITE), seg=8); cyl(.0135, .0135, .006, (0, 0, .008), mat(c), seg=8)
    bm = bmesh.new(); n = 16; a = [bm.verts.new((.012 * math.cos(2 * pi * i / n), .012 * math.sin(2 * pi * i / n), .01)) for i in range(n)]; b = [bm.verts.new(((.034 + .003 * (i % 2)) * math.cos(2 * pi * i / n), (.034 + .003 * (i % 2)) * math.sin(2 * pi * i / n), .072 - .008 * (i % 2))) for i in range(n)]
    for i in range(n): j = (i + 1) % n; bm.faces.new([a[i], a[j], b[j], b[i]])
    thicken(bm, .0015); add(bm, mat('#ffffff', .08), smooth=False)
def sneaker(c, accent, side=1):
    """High-top, toe towards -y, sole on z = 0."""
    N = 14; prof = [(-.150, .030, .026), (-.138, .046, .044), (-.105, .054, .058), (-.060, .053, .078), (-.020, .047, .108), (.030, .044, .150), (.075, .043, .165), (.105, .040, .160), (.122, .030, .130)]      # y, half width, height
    def ring(y, w, h, z0=.022): return [(w * math.copysign(abs(math.cos(a)) ** .7, math.cos(a)) * (1 - .30 * max(0, math.sin(a)) * min(1, h / .12)) + side * .008 * math.sin(max(0, -y) * 12), y, z0 + (h - z0) * max(0, math.sin(a)) ** .6) for a in [pi * 2 * i / N for i in range(N)]]
    loft([ring(*p) for p in prof], mat(c, .10));
    out = [(p[1] * 1.10, p[0] * 1.04) for p in prof]; o2 = out + [(-x, y) for x, y in out[::-1]]; bm = bmesh.new(); lo = [bm.verts.new((x + side * .008 * math.sin(max(0, -y) * 12), y, 0)) for x, y in o2]; hi = [bm.verts.new((v.co.x, v.co.y, .030)) for v in lo]; bm.faces.new(lo); bm.faces.new(hi[::-1])
    for i in range(len(lo)): j = (i + 1) % len(lo); bm.faces.new([lo[i], lo[j], hi[j], hi[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); add(bm, mat('#f3efe4', .06), smooth=False)
    ball(.050, (0, -.108, .030), mat('#f3efe4', .06), (.98, .85, .62), seg=12); cyl(.034, .036, .02, (0, .072, .163), mat(INK), seg=12)
    for i in range(5): t = i / 4; box((.058 - .010 * t, .009, .007), (0, -.062 + .080 * t, .086 + .064 * t), mat('#ffffff', 0), .002, (.75, 0, 0))
    for s in (-1, 1): sheet(lambda u, v: (s * (.0530 - .004 * u), -.045 + .135 * u, .052 + .030 * v + .05 * u * (1 - .4 * v)), 4, 1, mat(accent, .05), .004 * s)
def spraycan(c, cap=True):
    cyl(.031, .031, .15, (0, 0, .078), mat('#d9dce8', .06), seg=14, bevel=.004); cyl(.0318, .0318, .095, (0, 0, .078), mat(c, .08), seg=14); cyl(.030, .014, .018, (0, 0, .162), mat('#aeb4cc'), seg=14)
    cyl(.020, .019, .030, (0, 0, .184), mat(c), seg=12) if cap else cyl(.006, .006, .018, (0, 0, .178), mat(WHITE), seg=8)
def sticker(name, x, z, w, tilt=0):
    """A picture cut along its edge (art/stickers.json), on something that faces -y"""
    p = pic(name); h = w / p.aspect; edge = json.load(open(os.path.join(lib.ART, 'stickers.json')))[name]
    with at(x, 0, z, 0, tilt, 0): prism([((a - .5) * w, (b - .5) * h) for a, b in edge], .0016, (0, -.0020, 0), p, img=True, area=(-w / 2, -h / 2, w / 2, h / 2), boost=1.6)
def mushroom(r=.088, h=.215):
    """Amber glass table lamp. Returns where its light is, as a point in the room."""
    lathe([(0, 0), (r * .62, 0), (r * .60, .012), (r * .30, .030), (r * .21, .075), (r * .24, h * .60)], (0, 0, 0), mat('#e0813f', .10), seg=18)
    lathe([(r * .22, h * .55), (r * .96, h * .53), (r, h * .60), (r * .90, h * .78), (r * .60, h * .94), (r * .22, h), (0, h * 1.005)], (0, 0, 0), glow('amber', '#ffa04a', 3), seg=22, emit='amber__' + lib._group[-1]); return lib._stack[-1] @ Vector((0, 0, h * .62))
def orb(r=.055):
    """A small round lamp on a brass foot"""
    lathe([(0, 0), (r * .80, 0), (r * .78, .010), (r * .30, .016), (r * .28, .030)], (0, 0, 0), mat(BRASS), seg=16); ball(r, (0, 0, r + .026), glow('amber', '#ffa04a', 3), seg=16, emit='amber__' + lib._group[-1]); return lib._stack[-1] @ Vector((0, 0, r + .026))
def macintosh():
    """The 1984 compact computer, 24.6 x 34.5 x 27.7 cm, front on y = 0 facing -y. Screen is a separate glowing card."""
    c = '#dccfae'; m = mat(c, .07); dark = mat('#b3a688', .06); w, h, d = .246, .345, .277
    with at(0, 0, h / 2 + .010):
        bezel(w, h, .200, .150, .062, .016, .030, m, oid=950); loft([[(x * w / 2 * s, y, z * h / 2 * s + dz) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, s, dz in ((.030, 1, 0), (.034, .975, 0), (.20, .965, 0), (d, .86, -.006))], m, smooth=False, oid=950)
        sheet(lambda u, v: ((u - .5) * .186, .015 - .006 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2), .062 + (v - .5) * .136), 6, 6, mat('#1a1b20', 0), keep=True); sheet(lambda u, v: ((u - .5) * .1810, .0135 - .006 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2), .062 + (v - .5) * .1209), 8, 8, glow('screen', '#dfe8ff', 1.1), emit='screen__core')
        box((.088, .004, .006), (.058, -.001, -.062), mat(INK, 0), 0); box((.030, .004, .013), (.072, -.0012, -.062), mat(INK, 0), 0)                                  # floppy slot
        for i, q in enumerate(('#5fb85a', '#f2c14a', '#ef8a3a', '#e0484a', '#8a4fa8', '#3a8ad0')): box((.013, .003, .0026), (-.098, -.001, -.054 - i * .0026), mat(q, 0), 0, oid=951)
        box((w - .03, .006, .020), (0, .002, -h / 2 + .012), dark, .002); box((.10, .055, .010), (0, .15, h / 2 * .965 - .003), dark, .003)                                       # handle recess
        for i in range(7): box((.17, .006, .003), (0, .215 + i * .0085, h / 2 * .955 - i * .0052), dark, 0)
        [box((.003, .10, .004), (s * (w / 2 * .968), .12, .10 - i * .012), dark, 0) for s in (-1, 1) for i in range(5)]
        sticker('sticker_claude', -.053, -.046, .052, -.16); sticker('sticker_falcons', -.066, -.103, .050, .10); sticker('sticker_python', -.007, -.084, .045, .12); sticker('sticker_mlh', .063, -.093, .076, -.07)
    box((.20, .20, .012), (0, .14, .006), dark, 0)
def keyboard():
    m = mat('#dccfae', .07); loft([[(-.165, -.073, .0), (.165, -.073, 0), (.165, -.073, .014), (-.165, -.073, .014)], [(-.165, .073, 0), (.165, .073, 0), (.165, .073, .036), (-.165, .073, .036)]], m, smooth=False)
    k = mat('#c6b995', .05)
    for r, (n, x0) in enumerate(((14, 0), (14, .006), (13, .010), (12, .016))):
        kw = (.31 - x0) / n
        for i in range(n): box((kw - .003, .021, .012), (-.155 + x0 + kw * (i + .5), .049 - r * .0255, .035 - r * .0038), k, .002, (.15, 0, 0), oid=960 + r)
    box((.17, .019, .012), (0, -.052, .0205), k, .002, (.15, 0, 0))
def mouse(): box((.060, .098, .030), (0, 0, .017), mat('#dccfae', .07), .009, seg=2, taper=.92); box((.050, .030, .005), (0, .026, .0335), mat('#c6b995'), .001)
def turntable():
    """Spinning record is its own part."""
    box((.44, .35, .075), (0, 0, .055), wn('x'), .008); box((.40, .31, .008), (0, 0, .095), mat(INK, .08), .002); [cyl(.018, .022, .02, (sx * .18, sy * .14, .010), mat(INK), seg=10) for sx in (-1, 1) for sy in (-1, 1)]; cyl(.148, .148, .012, (-.045, 0, .104), mat('#aeb4cc'), seg=28)
    with part('vinyl', (-.045, 0, .113)):
        cyl(.146, .146, .004, (-.045, 0, .113), mat('#15142a', .05), seg=32); [tube([(-.045 + r * math.cos(a), r * math.sin(a), .1152) for a in [2 * pi * i / 28 for i in range(28)]], .0009, mat('#4a4878', 0), 3, True, oid=NO_INK) for r in (.075, .098, .121)]
        bm = bmesh.new(); uv = [bm.loops.layers.uv.new(n) for n in ('atlas', 'img')][1]; f = bm.faces.new([bm.verts.new((-.045 + .05 * math.cos(2 * pi * i / 24), .05 * math.sin(2 * pi * i / 24), .1158)) for i in range(24)])
        for i, lp in enumerate(f.loops): lp[uv].uv = (.5 + .5 * math.cos(2 * pi * i / 24), .5 + .5 * math.sin(2 * pi * i / 24))
        add(bm, pic('record0'), keep=True); cyl(.003, .003, .012, (-.045, 0, .120), mat(WHITE), seg=6)
        box((.05, .012, .0008), (.045, 0, .1156), mat('#8a88c0', 0), 0, oid=NO_INK)
    cyl(.022, .022, .03, (.165, .115, .110), mat('#aeb4cc'), seg=12); [cyl(.010, .010, .012, (.175, -.10 - i * .03, .104), mat(BRASS), seg=8) for i in range(2)]; box((.016, .010, .020), (.149, -.020, .108), mat('#aeb4cc'), .002)      # arm base, buttons, arm rest
    with part('arm', (.165, .115, .124)):      # the website swings it over the record
        cyl(.013, .013, .016, (.165, .115, .131), mat('#d9dce8'), seg=12); tube([(.171, .150, .133), (.165, .115, .133), (.165, -.02, .130), (.125, -.095, .124)], .005, mat('#d9dce8'), 6); cyl(.012, .012, .024, (.1705, .148, .133), mat('#8088a0'), (pi / 2, 0, -.15), 12); box((.022, .034, .010), (.115, -.108, .1235), mat(INK), .002, (0, 0, -.5))
def speaker(h=.34, c=WALNUT):
    box((.20, .19, h), (0, 0, h / 2), wood(c, 'z'), .006); box((.18, .006, h - .02), (0, -.095, h / 2), mat(INK), 0)
    for r, z in ((.070, h * .34), (.034, h * .76)): lathe([(r, 0), (r * .92, .006), (r * .80, .003), (r * .30, -.014 * r / .07), (r * .26, .002), (0, .006)], (0, -.098, z), mat('#565c86'), (pi / 2, 0, 0), 16)
def boombox():
    c = mat('#cfd4e6', .08); box((.50, .13, .24), (0, 0, .13), c, .012); [lathe([(.085, 0), (.080, .008), (.066, .004), (.024, -.012), (.02, .002), (0, .004)], (s * .155, -.066, .115), mat(INK), (pi / 2, 0, 0), 18) for s in (-1, 1)]
    box((.12, .006, .080), (0, -.066, .10), mat(INK), .002); box((.09, .004, .045), (0, -.071, .10), mat(ORANGE), 0); box((.46, .006, .040), (0, -.066, .222), mat('#3a4478'), 0); [box((.028, .012, .012), (-.075 + i * .030, -.068, .165), mat((RED, WHITE, WHITE, WHITE, YELLOW, WHITE)[i]), .002) for i in range(6)]
    tube([(-.22, 0, .24), (-.22, 0, .30), (-.20, 0, .315), (.20, 0, .315), (.22, 0, .30), (.22, 0, .24)], .010, mat(INK), 6); tube([(.23, .05, .25), (.36, .06, .52)], .003, mat('#d9dce8'), 4)
def crate(c=OAK, w=.38, d=.34, h=.30):
    for s in (-1, 1):
        for i in range(3): box((w, .014, h / 3 - .02), (0, s * d / 2, h / 6 + i * h / 3), wood(c, 'x'), .003); box((.014, d, h / 3 - .02), (s * w / 2, 0, h / 6 + i * h / 3), wood(c, 'y'), .003)
    box((w, d, .012), (0, 0, .01), wood(c, 'x'), 0)
def record_sleeve(k, loc, rot=(0, 0, 0), s=.31): 
    with at(*loc, *rot): box((s, .006, s), (0, .004, s / 2), mat(INK), 0); card(s, s, (0, -.0005, s / 2), pic(f'record{k}'), depth=.001)
def backpack(c='#3a5a8a', a=ORANGE):
    m = mat(c, .16); N = 16
    def ring(z, w, d, y=0): return [(w * math.copysign(abs(math.cos(t)) ** .6, math.cos(t)), y + d * math.copysign(abs(math.sin(t)) ** .6, math.sin(t)), z) for t in [2 * pi * i / N for i in range(N)]]
    loft([ring(0, .14, .075), ring(.02, .165, .092), ring(.18, .172, .100), ring(.33, .160, .088), ring(.42, .120, .062, .012), ring(.45, .060, .030, .018)], m); loft([ring(.045, .115, .035, -.105), ring(.06, .125, .046, -.108), ring(.19, .122, .044, -.106), ring(.215, .11, .030, -.10)], mat(a, .14))
    tube([(-.115, -.150, .185), (0, -.158, .190), (.115, -.150, .185)], .004, mat(INK), 5); tube([(-.150, -.06, .30), (-.10, -.082, .385), (0, -.075, .425), (.10, -.082, .385), (.150, -.06, .30)], .005, mat(YELLOW), 5); tube([(-.03, .02, .445), (-.025, .02, .49), (.025, .02, .49), (.03, .02, .445)], .008, mat(INK), 6)
    [tube([(s * .08, .08, .40), (s * .12, .16, .28), (s * .13, .15, .12), (s * .13, .07, .04)], .015, mat(INK), 6) for s in (-1, 1)]; ball(.018, (.09, -.150, .13), mat(RED), seg=8)
def tub(x, y):
    """Open plastic storage tub with a rolled rim."""
    bm = bmesh.new(); ring = lambda w, d, z: [bm.verts.new((x + a * w / 2, y + b * d / 2, z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; R_ = [ring(.29, .25, .002), ring(.31, .27, .285), ring(.335, .295, .285), ring(.335, .295, .312), ring(.295, .255, .312), ring(.275, .235, .02)]
    for a, b in zip(R_, R_[1:]):
        for i in range(4): j = (i + 1) % 4; bm.faces.new([a[i], a[j], b[j], b[i]])
    bm.faces.new(R_[0][::-1]); bm.faces.new(R_[-1]); add(bm, mat('#7884b2'), smooth=False)
def camera(hang=False):
    box((.135, .050, .080), (0, 0, .040), mat('#2a2b44', .08), .006); box((.135, .052, .020), (0, 0, .070), mat('#c9cede', .06), .004); box((.045, .045, .022), (0, 0, .090), mat('#c9cede', .06), .005); cyl(.034, .032, .050, (0, -.045, .040), mat(INK), (pi / 2, 0, 0), 16); cyl(.026, .026, .004, (0, -.071, .040), mat('#5f7fd0', 0), (pi / 2, 0, 0), 14); cyl(.010, .010, .010, (.045, 0, .085), mat(RED), seg=8)
    tube([(-.068, 0, .06), (-.092, -.040, .030), (-.086, -.092, -.016), (-.050, -.104, -.070), (.010, -.106, -.094), (.060, -.104, -.066), (.090, -.092, -.012), (.094, -.040, .032), (.068, 0, .06)] if hang else [(-.068, 0, .06), (-.11, -.03, .02), (-.10, -.12, .006), (.02, -.15, .006), (.12, -.10, .006), (.10, -.02, .03), (.068, 0, .06)], .0055, mat(ORANGE), 5)
def blob(parts, voxel=.007, keep=.32):
    """Melts balls and tubes into one soft body. parts: (centre, radii) or a list of (point, radius)."""
    bm = bmesh.new()
    for p in parts:
        if isinstance(p, tuple): bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1, matrix=Matrix.Translation(p[0]) @ Matrix.Diagonal((*p[1], 1))); continue
        P = [(Vector(q), r) for q, r in p]
        for (q0, r0), (q1, r1) in zip(P, P[1:]):
            n = max(2, int((q1 - q0).length / .008))
            for i in range(n + 1): t = i / n; bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r0 + (r1 - r0) * t, matrix=Matrix.Translation(q0.lerp(q1, t)))
    me = bpy.data.meshes.new('blob'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('blob', me); bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; m = o.modifiers.new('s', 'SMOOTH'); m.factor = .6; m.iterations = 7; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = keep
    bpy.context.view_layer.update(); out = bmesh.new(); out.from_mesh(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()); bpy.data.objects.remove(o); bmesh.ops.triangulate(out, faces=out.faces); return out
def smoothpath(pts, n=6):
    P = [Vector(p) for p in pts]; P = [P[0]] + P + [P[-1]]; out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]): out += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in [i / n for i in range(n)]]
    return out + [P[-1]]
def decal(tree, path, width, look, m, lift=.0016, across=4, taper=None, **k):
    """A painted stroke with round ends, laid onto a surface along the direction look."""
    path = smoothpath(path, 7); look = Vector(look).normalized(); n = len(path); L_ = [0]
    for a, b in zip(path, path[1:]): L_.append(L_[-1] + (b - a).length)
    bm = bmesh.new(); rows = []
    for i, p in enumerate(path):
        t = (path[min(n - 1, i + 1)] - path[max(0, i - 1)]).normalized(); side = t.cross(look).normalized(); e = min(L_[i], L_[-1] - L_[i]) / (width / 2); w = width / 2 * (taper(i / (n - 1)) if taper else math.sqrt(max(.02, 1 - (1 - min(1, e)) ** 2))); row = []
        for j in range(across + 1):
            q = p + side * w * (2 * j / across - 1); hit = tree.ray_cast(q - look * .3, look)
            row.append(bm.verts.new(hit[0] + hit[1] * lift) if hit[0] else None)
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for j in range(across):
            f = (a[j], a[j + 1], b[j + 1], b[j])
            if all(f): bm.faces.new(f)
    bm.normal_update()
    if sum((f.normal.dot(look) * f.calc_area() for f in bm.faces)) > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return add(bm, m, keep=True, **k)
def fade(name, c1, c2, a, b):
    """Paint that runs from colour c1 at point a to c2 at point b."""
    if ('f', name) not in _mats:
        m, nt, bs = _base(name); N, L_ = nt.nodes, nt.links; a, b = (_stack[-1] @ Vector(q) for q in (a, b)); d = b - a; g = N.new('ShaderNodeNewGeometry'); s = N.new('ShaderNodeVectorMath'); s.operation = 'SUBTRACT'; s.inputs[1].default_value = a; t = N.new('ShaderNodeVectorMath'); t.operation = 'DOT_PRODUCT'; t.inputs[1].default_value = d / d.length_squared
        r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = hexc(c1); r.color_ramp.elements[1].color = hexc(c2); L_.new(g.outputs['Position'], s.inputs[0]); L_.new(s.outputs[0], t.inputs[0]); L_.new(t.outputs['Value'], r.inputs[0]); _paint(nt, r.outputs[0], bs, .06, (5, 5, 5)); _mats[('f', name)] = m
    return _mats[('f', name)]
def cat():
    """Ginger tabby asleep in a ball: round back, chin on the tail, which comes round the -y side to the front. Face towards +x."""
    from mathutils.bvhtree import BVHTree
    fur = fade('fur', '#cc4c14', '#fb9428', (-.17, 0, 0), (.13, 0, .09)); st, cr, pk = mat('#c23a10', .03), mat('#fff0d2', .02), mat('#ef6a50', .03); q = dict(oid=970); down = (0, 0, -1)
    body = blob([((-.050, .004, .078), (.128, .132, .084)), ((-.012, -.080, .060), (.096, .078, .064)), ((-.010, .080, .058), (.086, .068, .062)), ((.050, 0, .070), (.080, .092, .068)), ((.096, 0, .070), (.080, .092, .064)), ((.128, 0, .056), (.058, .074, .045)),
        *[[((.082, s * .040 + u, .112), .014), ((.081, s * .043 + u * .74, .142), .0125), ((.079, s * .045 + u * .22, .170), .0105)] for s in (-1, 1) for u in (-.028, -.014, 0, .014, .028)]], voxel=.0055, keep=.17)      # the ears melt into the head
    path = smoothpath([(-.130, -.070, .046), (-.104, -.130, .038), (-.034, -.166, .033), (.052, -.160, .030), (.124, -.122, .029), (.170, -.064, .028), (.186, .006, .027), (.174, .062, .027)], 5); tr = [.034 - .007 * min(1, i / 12) for i in range(len(path))]
    tail = blob([[(p, r) for p, r in zip(path, tr)]], voxel=.0055, keep=.18); tree, tt = BVHTree.FromBMesh(body), BVHTree.FromBMesh(tail)
    with breathe(lambda p: .04 + max(0, p.z - .03) / .13 * math.exp(-((p.x + .06) / .12) ** 2)):
        add(body, fur, name='cat', boost=1.7, **q)
        for x, y0, y1 in ((-.132, .064, -.064), (-.080, .086, -.086), (-.026, .078, -.078)): decal(tree, [(x + .022 * math.sin(pi * t), y0 + (y1 - y0) * t, 0) for t in [i / 6 for i in range(7)]], .026, down, st, across=6, boost=1.4, **q)
    add(tail, fur, name='cat', boost=1.5, oid=971)
    for i in range(6, len(path) - 3, 5):      # tail rings
        p, t = path[i], (path[i + 1] - path[i - 1]).normalized(); n = Vector((-t.y, t.x, 0)); decal(tt, [p + n * tr[i] * .88 * u - t * .006 * (1 - u * u) for u in (-1, -.6, 0, .6, 1)], .017, down, st, .0013, boost=2, oid=971)
    for x, y in ((.138, .092), (.088, -.112)): ball(.0235, (x, y, .0235), cr, (1.15, 1.04, .98), seg=16, boost=1.4, oid=973 if y > 0 else 974)      # one front and one back paw peek out
    face = Vector((-.72, 0, -.69))
    for s in (-1, 1):
        decal(tree, [(.146, s * .040, .106), (.146, s * .060, .101), (.140, s * .078, .096)], .033, face, pk, .0010, across=6, boost=3, **q)
        decal(tree, [Vector((.138, s * .041, .110)) + Vector((0, 1, 0)) * u * .0175 + Vector((-.69, 0, .72)) * (.0165 * abs(u) ** 2.2 - .009) for u in (-1, -.75, -.4, 0, .4, .75, 1)], .0082, face, mat('#16030c', 0), .0024, across=5, boost=3, **q)
        decal(tree, [(.12, s * .042, .134), (.12, s * .043, .146), (.12, s * .044, .159)], .022, (-1, 0, -.12), mat('#f0694a', .02), .0026, across=6, boost=3, **q)
    ball(.0125, (.186, 0, .052), mat('#ff8f9c', .02), (.9, 1.15, .75), seg=12, boost=3, oid=972)      # tongue, and no nose
def lowtop(kind, side=1):
    """A low trainer, toe towards -y, sole on z = 0, 28 cm long. kind: 'samba' (black, white stripes, gum sole) or 'force' (all white, thick sole)."""
    from mathutils.bvhtree import BVHTree
    force = kind == 'force'; N = 16; up = .034 if force else .020; fat = 1.06 if force else .95; c = mat('#f7f5ef', .04) if force else mat('#1d1c26', .08); mark = mat('#b9c0d2', .03) if force else mat('#fbf8f0', .02); lace = mat('#ffffff', 0); id_ = dict(oid=987 if force else 988)
    prof = [(-.141, .024, .024), (-.130, .040, .038), (-.104, .049, .048), (-.064, .049, .058), (-.022, .045, .076), (.022, .041, .088), (.066, .040, .087), (.104, .038, .094), (.126, .025, .082)]      # y, half width, height above the sole
    bend = lambda y: side * .007 * math.sin(max(0, -y) * 12)
    ring = lambda y, w, h: [(fat * w * math.copysign(abs(math.cos(a)) ** .7, math.cos(a)) * (1 - .34 * max(0, math.sin(a)) * min(1, h / .08)) + bend(y), y, up - .004 + h * max(0, math.sin(a)) ** .62) for a in [pi * 2 * i / N for i in range(N)]]
    bm = bmesh.new(); V = [[bm.verts.new(p) for p in ring(*q)] for q in prof]
    for a, b in zip(V, V[1:]):
        for i in range(N): j = (i + 1) % N; bm.faces.new([a[i], a[j], b[j], b[i]])
    bm.faces.new(V[0][::-1]); bm.faces.new(V[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); tree = BVHTree.FromBMesh(bm); add(bm, c, boost=1.6, **id_)
    out = [(p[1] * fat * 1.09, p[0] * 1.035) for p in prof]; o2 = out + [(-x, y) for x, y in out[::-1]]
    def slab(z0, z1, m, k): loft([[(x * k + bend(y), y * (1 + (k - 1) * .4), z) for x, y in o2] for z in (z0, z1)], m, smooth=False, boost=1.3)
    if force: slab(0, .010, mat('#e6e8ee', .03), .97); slab(.010, up, mat('#fbfaf6', .03), 1.0)
    else: slab(0, up, mat('#b8763a', .08), 1.0)
    ball(1, (0, .070, up + .083), mat('#2b2a3a' if not force else '#d5dae6', .05), (.0265 * fat, .044, .012), seg=14, boost=1.2); tube([(.0285 * fat * math.cos(a), .070 + .047 * math.sin(a), up + .087 + .005 * math.sin(a)) for a in [2 * pi * i / 16 for i in range(16)]], .0052, c, 6, True)      # opening
    box((.036, .036, .007), (0, .014, up + .090), c if force else mat('#fbf8f0', .03), .003, (.62, 0, 0), boost=1.3)      # tongue
    down = (0, 0, -1)
    if force: [ball(.0024, (x + bend(-.095), y, tree.ray_cast(Vector((x, y, .3)), Vector(down))[0].z), mat('#aab2c6', 0), (1, 1, .4), seg=6, oid=NO_INK) for x in (-.014, 0, .014) for y in (-.105, -.092)]
    else: decal(tree, [(bend(-.12), -.122, 0), (bend(-.09), -.092, 0), (bend(-.06), -.066, 0)], .046, down, mat('#c9c0ae', .08), .0014, across=6, boost=2)      # suede toe
    for i in range(5): t = i / 4; y = -.052 + .058 * t; decal(tree, [(-.017 - .003 * t, y, 0), (0, y - .002, 0), (.017 + .003 * t, y, 0)], .0062, down, lace, .0036, across=2, boost=2, oid=NO_INK)
    for s in (-1, 1):
        look = (-s, 0, 0)
        if force: decal(tree, [(0, -.052, up + .036), (0, -.044, up + .020), (0, -.018, up + .015), (0, .030, up + .031), (0, .088, up + .056)], .024, look, mark, .0016, across=4, boost=2.4, taper=lambda t: .10 + .95 * math.sin(pi * min(1, t * 1.02) ** .62))      # the swoosh
        else: [decal(tree, [(0, y0, up + .008), (0, y0 + .017, up + .056)], .0085, look, mark, .0014, across=3, boost=2.4) for y0 in (-.036, -.017, .002)]      # three stripes
    decal(tree, [(-.012, .2, up + .050), (.012, .2, up + .050)], .026, (0, -1, 0), mark if force else mat('#fbf8f0', .02), .0014, across=4, boost=2)
def f1car():
    """Formula 1 car on a plinth, scale 1:20, 27 cm long, nose towards +x. Red, so it stands out from the blue wall."""
    body, dk_, yel, wh = mat('#e3222f', .04), mat('#15151f', .06), mat('#ffc72c', .03), mat('#f8f5ee', .02)
    box((.310, .120, .014), (0, 0, .007), wood(WALNUT, 'x'), .003); box((.050, .012, .0012), (.100, -.0605, .007), mat(BRASS), 0, (pi / 2, 0, 0))
    with at(0, 0, .014):
        oval = lambda x, w, z0, z1, n=12: [(x, w * math.copysign(abs(math.cos(a)) ** .8, math.cos(a)), (z0 + z1) / 2 + (z1 - z0) / 2 * math.copysign(abs(math.sin(a)) ** .8, math.sin(a))) for a in [2 * pi * i / n + pi / n for i in range(n)]]
        prism([(-.108, -.030), (-.108, .030), (-.080, .040), (.030, .040), (.052, .022), (.052, -.022), (.030, -.040), (-.080, -.040)], .004, (0, 0, .0105), dk_, (-pi / 2, 0, 0), boost=1.3)      # floor
        loft([oval(.128, .0055, .013, .020), oval(.100, .0095, .013, .027), oval(.060, .0135, .011, .035), oval(.030, .0165, .010, .040), oval(.008, .0175, .010, .041)], body, boost=2.5)      # nose
        loft([oval(.1285, .0060, .0125, .0205), oval(.112, .0088, .0125, .0250)], yel, boost=2.5)
        loft([oval(-.014, .0165, .010, .041), oval(-.024, .0150, .010, .058), oval(-.050, .0125, .010, .054), oval(-.085, .0080, .012, .040), oval(-.114, .0050, .014, .028)], body, boost=2.5)      # engine cover
        box((.024, .031, .026), (-.003, 0, .024), body, .003, boost=2); box((.017, .020, .002), (.000, 0, .0378), dk_, 0)      # cockpit
        ball(.0088, (-.004, 0, .0450), yel, seg=12, boost=2.5); box((.007, .0145, .0040), (.0028, 0, .0458), dk_, .001, boost=2); box((.006, .012, .008), (-.0215, 0, .0560), dk_, .001)      # helmet and air intake
        tube([(.020, 0, .040), (.017, 0, .0535), (.010, .0105, .0550), (-.006, .0150, .0545), (-.020, .0135, .0510)], .0018, dk_, 6); tube([(.017, 0, .0535), (.010, -.0105, .0550), (-.006, -.0150, .0545), (-.020, -.0135, .0510)], .0018, dk_, 6)      # halo
        prism([(-.040, .052), (-.100, .036), (-.106, .050), (-.066, .056)], .0016, (0, -.0008, 0), body, boost=1.6)
        for s in (-1, 1):
            loft([[(x, s * y, z) for y, z in ((.012, .013), (o, .013), (o, z1), (.012, z1 + .003))] for x, o, z1 in ((.022, .030, .029), (.010, .037, .033), (-.030, .035, .031), (-.066, .024, .023), (-.090, .015, .018))], body, boost=2)      # side pods
            box((.0015, .018, .012), (.0222, s * .023, .022), dk_, 0); box((.040, .0008, .0050), (-.010, s * .0368, .0245), wh, 0, (0, 0, s * -.035), boost=2); box((.030, .0008, .0060), (-.064, s * .0112, .037), yel, 0, (0, .35, s * .16), boost=2)
            for x, r, w in ((.086, .0180, .0150), (-.094, .0185, .0200)):
                y = s * (.050 - w / 2); cyl(r, r, w, (x, y, r), mat('#1a1a22', .05), (pi / 2, 0, 0), 22, .0022, boost=1.6); cyl(r * .60, r * .60, .0012, (x, y + s * w / 2, r), mat('#50566a', .04), (pi / 2, 0, 0), 16, boost=2); tube([(x + r * .74 * math.cos(a), y + s * (w / 2 + .0004), r + r * .74 * math.sin(a)) for a in [2 * pi * i / 20 for i in range(20)]], .0009, wh, 4, True, oid=NO_INK, boost=2); cyl(.0032, .0032, .003, (x, y + s * w / 2, r), mat(BRASS), (pi / 2, 0, 0), 8)
                for dx, z0, z1 in ((.014, .030, .026), (-.012, .030, .026), (.012, .016, .012), (-.012, .016, .012)): tube([(x + dx, s * .009, z0), (x, s * (.050 - w), z1)], .0011, dk_, 4)
            box((.034, .0016, .017), (.128, s * .0480, .0130), body, 0, boost=1.6); box((.030, .0016, .030), (-.127, s * .0360, .0490), body, 0, boost=1.6); box((.020, .0004, .008), (-.127, s * .0370, .0540), wh, 0, boost=2)      # wing ends
            box((.004, .0040, .0055), (.024, s * .0245, .0430), body, .001); tube([(.018, s * .015, .037), (.024, s * .0240, .042)], .0008, dk_, 4)      # mirrors
        for x, z, w, r, m in ((.134, .0070, .020, .05, dk_), (.123, .0105, .012, -.18, body), (.115, .0145, .010, -.32, yel)): box((w, .096, .0018), (x, 0, z), m, 0, (0, -r, 0), boost=1.6)
        for x, z, w, r, m in ((-.122, .0560, .020, .22, body), (-.134, .0625, .012, .55, yel), (-.124, .0330, .014, .15, dk_)): box((w, .072, .0020), (x, 0, z), m, 0, (0, r, 0), boost=1.6)
        box((.006, .003, .036), (-.120, 0, .038), dk_, 0); box((.003, .006, .006), (-.117, 0, .020), wh, 0)
def mirror(w=.38, h=1.12):
    """Arched wall mirror in a thin brass frame, facing -y. The glass is a mesh of its own: the website draws the reflection live."""
    r = w / 2; arch = lambda k: [(-r - k, -h / 2 - k), (r + k, -h / 2 - k)] + [((r + k) * math.cos(a), h / 2 - r + (r + k) * math.sin(a)) for a in [pi * i / 16 for i in range(17)]]
    bm = bmesh.new(); bm.faces.new([bm.verts.new((x, -.019, z)) for x, z in arch(0)]); add(bm, glow('mirror', '#8f9fd8', .5), smooth=False, keep=True, emit='mirror__S', oid=989)
    prism(arch(.010), .010, (0, -.0105, 0), mat(BRASS, .08), oid=990); tube([(x, -.014, z) for x, z in arch(.006)], .0085, mat(BRASS), 6, True, oid=990)
def _cloth(rings, m, n=44, seed=0, **k):
    """A hanging tube of cloth from rings (x, y, z, half width, half depth, fold depth, squareness), widest across x. The back is pressed flat against the wall."""
    out = []
    for x, y, z, w, d, f, q in rings:
        r = []
        for i in range(n):
            a = 2 * pi * i / n; c, s_ = math.cos(a), math.sin(a); px = math.copysign(abs(c) ** q, c) * w; py = math.copysign(abs(s_) ** .8, s_) * d
            u = px + .035 * noise.noise(Vector((z * 2.6, seed, 1.3))); fold = .55 * math.cos(u * 74 + seed + 1.3 * noise.noise(Vector((z * 3.1, seed * 1.7, 0)))) + 1.1 * noise.noise(Vector((u * 15, z * 2.4, seed))); k_ = 1 + .35 * f / max(w, .02) * fold
            r.append((x + px * k_, min(-.010, y + py + (-f * fold if s_ < 0 else f * .3 * fold)), z + .10 * f * fold))
        out.append(r)
    return loft(out, m, **k)
def _sleeve(path, m, seed=0, bend=.45, **k):
    """A sleeve along (x, y, z, radius) points, creased most where the elbow is."""
    P_ = [Vector(p[:3]) for p in path]; N_ = 26; n = 16; out = []
    for i in range(N_ + 1):
        t = i / N_ * (len(P_) - 1); a = min(int(t), len(P_) - 2); f = t - a; f_ = f * f * (3 - 2 * f); c = P_[a].lerp(P_[a + 1], f); r = path[a][3] + (path[a + 1][3] - path[a][3]) * f_
        t0 = (P_[a] - P_[max(a - 1, 0)]) if a else P_[1] - P_[0]; t1 = P_[a + 1] - P_[a]; d = t0.normalized().lerp(t1.normalized(), min(1, .5 + f)).normalized(); s_ = Vector((0, 1, 0)).cross(d).normalized(); u = d.cross(s_).normalized(); g = i / N_; e = .10 + .9 * math.exp(-((g - bend) / .20) ** 2)
        out.append([tuple(c + (s_ * math.cos(b) + u * math.sin(b) * .84) * r * (1 + e * .12 * math.cos(g * 46 + 1.7 * math.sin(b + seed) + seed) + .16 * noise.noise(Vector((math.cos(b) * 1.6, math.sin(b) * 1.6 + seed, g * 5))))) for b in [2 * pi * j / n for j in range(n)]])
    return loft(out, m, **k)
def _ribbed(x, y, z, w, d, h, m, n=40, tilt=0, **k):
    """Knitted band: a short ring with fine ribs."""
    ring = lambda q, zz: [(x + q * w * math.cos(a) * g, min(-.008, y + q * d * math.sin(a) * g), zz + tilt * math.cos(a)) for i in range(n) for a in [2 * pi * i / n] for g in [1 + .03 * (i % 2)]]
    return loft([ring(.90, z), ring(1, z - h * .12), ring(1, z - h * .88), ring(.90, z - h)], m, smooth=False, **k)
LETTERS = {'N': (((0, 0), (.24, 0), (.24, .52), (.70, 0), (1, 0), (1, 1), (.76, 1), (.76, .46), (.30, 1), (0, 1)),), 'Y': (((.37, 0), (.63, 0), (.63, .40), (1, 1), (.72, 1), (.5, .62), (.28, 1), (0, 1), (.37, .40)),),
           'U': (((.18, 0), (.82, 0), (1, .18), (1, 1), (.74, 1), (.74, .26), (.68, .20), (.32, .20), (.26, .26), (.26, 1), (0, 1), (0, .18)),),
           'S': (((.14, 0), (.86, 0), (1, .14), (1, .46), (.86, .60), (.27, .60), (.27, .80), (.73, .80), (.73, .70), (1, .70), (1, .86), (.86, 1), (.14, 1), (0, .86), (0, .54), (.14, .40), (.73, .40), (.73, .20), (.27, .20), (.27, .30), (0, .30), (0, .14)),)}
def letters(text, x, z, h, on, m, lift=.004, gap=.16, **k):
    """Block letters centred on x with their foot at z."""
    w = h * .86; x -= (len(text) * w + (len(text) - 1) * gap * h) / 2
    for i, c in enumerate(text): [onto([(x + i * (w + gap * h) + px * w, z + pz * h) for px, pz in s_], on, m, lift, **k) for s_ in LETTERS[c]]
def varsity(c='#b23a3c', c2='#f0e2c4', c3='#2b2f55'):
    """Letterman jacket on a wooden hanger. Origin at the peg it hangs from, facing -y with the wall at y = 0."""
    m, sl, rib, st = mat(c, .22, (8, 8, 1.6)), mat(c2, .16, (7, 7, 2)), mat(c3, .10), mat(c2, .05); y = -.070
    tube([(.0, -.045, .010), (.011, -.047, .014), (.019, -.052, .004), (.014, -.058, -.012), (.0, -.062, -.026), (0, -.066, -.090)], .0030, mat('#8d93ad', 0), 6)
    tube([(-.118, y, -.152), (-.06, y, -.122), (0, y, -.082), (.06, y, -.122), (.118, y, -.152)], .0095, wood('#c98746', 'x'), 8)
    body = _cloth([(0, y, z, w, d, f, q) for z, w, d, f, q in ((-.086, .050, .034, 0, 1), (-.096, .074, .040, .001, .95), (-.112, .112, .046, .002, .9), (-.134, .146, .050, .003, .85), (-.165, .164, .053, .004, .8), (-.21, .166, .055, .005, .78), (-.27, .163, .055, .006, .78), (-.34, .162, .054, .008, .78), (-.41, .163, .053, .009, .78), (-.48, .165, .053, .010, .78), (-.54, .166, .052, .011, .78), (-.585, .160, .049, .008, .8), (-.605, .150, .044, .004, .85))], m, seed=3, boost=1.6)
    _ribbed(0, y, -.598, .155, .047, .062, rib, 52, boost=1.5); [_ribbed(0, y, z, .1575, .0490, .007, st, 52, boost=1.5) for z in (-.614, -.634)]
    collar = [(.066 * math.cos(a), y - .004 - .040 * math.sin(a), -.080 - .030 * max(0, math.sin(a)) ** 1.5) for a in [2 * pi * i / 22 for i in range(22)]]; tube(collar, .0145, rib, 8, True, boost=1.5); tube([(p[0] * 1.06, p[1] - .0125 * max(0, -(p[1] - y) / .044), p[2] - .003) for p in collar], .0045, st, 5, True)
    sheet(lambda u, v: ((u - .5) * .108, y - .010 - .020 * math.sin(pi * u) * (1 - v), -.098 + .022 * v), 6, 2, mat('#2a1c33', 0), oid=1201)
    arms = []
    for s in (-1, 1):
        arms.append(_sleeve([(s * .098, y, -.146, .012), (s * .130, y, -.158, .036), (s * .166, y - .003, -.205, .048), (s * .188, y - .012, -.330, .045), (s * .182, y - .026, -.460, .041), (s * .168, y - .040, -.560, .036)], sl, seed=s * 2.1 + 3, boost=1.5)); _ribbed(s * .1665, y - .042, -.556, .033, .029, .052, rib, 22, boost=1.4); _ribbed(s * .1665, y - .042, -.576, .0345, .0305, .008, st, 22)
    onto([(-.013, -.592), (.013, -.592), (.013, -.128), (-.013, -.128)], [body], mat('#9c3035', .12), .003, boost=1.5); tree = lib._solid(body)[0]; W = lib._stack[-1]
    for i in range(7):
        z = -.150 - i * .070; h = tree.ray_cast(W @ Vector((.002, -1, z)), W.to_3x3() @ Vector((0, 1, 0)))
        if h[0] is not None: cyl(.0062, .0052, .004, (.002, h[3] / W.to_scale()[0] - 1 - .0055, z), st, (pi / 2, 0, 0), 10, boost=1.5)
    for s in (-1, 1): onto([(s * .058, -.480), (s * .074, -.474), (s * .098, -.395), (s * .082, -.401)][::s], [body], st, .003, boost=1.3)
    letters('S', .074, -.285, .078, [body], st, .006, boost=2.2); letters('S', .074, -.2775, .063, [body], mat(c3, .05), .0085, boost=2)
def hoodie(c='#7d3fc4', c2='#5f2aa0', c3='#f4ecff'):
    """Sweatshirt hung up by its hood. Origin at the peg, facing -y with the wall at y = 0."""
    m, rib, st = mat(c, .22, (8, 8, 1.6)), mat(c2, .12), mat(c3, .04); y = -.066
    hood = _cloth([(x, yy, z, w, d, f, 1) for x, yy, z, w, d, f in ((0, -.040, .012, .012, .012, 0), (.001, -.046, .000, .034, .024, .002), (.002, -.052, -.030, .058, .036, .004), (.003, -.058, -.075, .080, .047, .005), (.002, -.062, -.125, .092, .054, .005), (0, -.064, -.170, .092, .055, .004), (0, -.064, -.205, .080, .050, .003), (0, y, -.235, .070, .044, .001))], m, 36, 5, boost=1.5)
    face = [(.050 * math.sin(a) * (1 - .30 * math.cos(a)) + .002, -.118 + .078 * math.cos(a)) for a in [2 * pi * i / 24 for i in range(24)]]; onto(face, [hood], mat('#2f1558', .10), .002, boost=1.3)
    tree = lib._solid(hood)[0]; W = lib._stack[-1]; k = W.to_scale()[0]; at_ = lambda x, z, t: -1 + (t.ray_cast(W @ Vector((x, -1, z)), W.to_3x3() @ Vector((0, 1, 0)))[3] or .95) / k
    tube([(x * 1.04, at_(x, z, tree) - .003, z) for x, z in face], .0078, m, 7, True, boost=1.5)
    body = _cloth([(0, y, z, w, d, f, q) for z, w, d, f, q in ((-.205, .060, .040, 0, 1), (-.222, .092, .046, .002, .95), (-.246, .122, .050, .004, .9), (-.278, .144, .052, .005, .85), (-.325, .154, .053, .006, .8), (-.38, .155, .053, .007, .78), (-.44, .156, .053, .008, .78), (-.50, .158, .052, .009, .78), (-.56, .161, .052, .010, .78), (-.62, .164, .052, .011, .78), (-.68, .165, .051, .012, .78), (-.725, .158, .048, .009, .8), (-.745, .146, .043, .004, .85))], m, seed=8, boost=1.6)
    _ribbed(0, y, -.738, .151, .046, .058, rib, 52, boost=1.5)
    for s in (-1, 1): _sleeve([(s * .082, y, -.262, .012), (s * .114, y, -.278, .036), (s * .152, y - .003, -.338, .047), (s * .176, y - .010, -.470, .044), (s * .172, y - .024, -.600, .040), (s * .158, y - .038, -.700, .036)], m, seed=s * 1.4 + 6, bend=.5, boost=1.5); _ribbed(s * .1565, y - .040, -.696, .032, .028, .055, rib, 22, boost=1.4)
    onto([(-.108, -.715), (.108, -.715), (.108, -.655), (.070, -.560), (-.070, -.560), (-.108, -.655)], [body], mat(c, .16, (6, 6, 3)), .009, boost=1.5)
    letters('NYU', 0, -.455, .066, [body], st, .004, boost=2.4)
    bt = lib._solid(body)[0]
    for s, l in ((-1, .150), (1, .120)):
        p = [(s * .026, at_(s * .026, -.196, tree) - .006, -.196), (s * .030, min(at_(s * .030, -.23, bt), at_(s * .03, -.215, tree)) - .008, -.226)] + [(s * (.031 + .004 * math.sin(i * 1.9)), at_(s * .032, -.226 - l * i / 4, bt) - .007, -.226 - l * i / 4) for i in range(1, 5)]
        tube(p, .0030, st, 6, boost=1.4); ball(.0052, p[-1], st, (1, 1, 1.5), seg=8, boost=1.4)
def switch():
    """Light switch, facing -y. The rocker is a part of its own."""
    box((.080, .007, .120), (0, -.0035, 0), mat('#f6f1e4', .03), .003, boost=2.5); box((.044, .003, .072), (0, -.0078, 0), mat('#cfc8b8', .03), .001, boost=2)
    with part('rocker', (0, -.0075, 0)): box((.037, .009, .064), (0, -.0105, 0), mat('#fffdf6', .02), .002, boost=2.5); ball(.0035, (0, -.0152, .021), mat('#ff9a4a', 0), (1, .4, 1), seg=8, boost=3)
def blind(w, drop, n=7):
    """Slatted wooden shutter, let down a little way from its rail. Top edge at the origin, facing -y."""
    m = wood('#c98746', 'x'); box((w, .050, .042), (0, 0, -.021), wood('#b5702f', 'x'), .005, boost=1.2)
    for i in range(n): box((w - .02, .038, .0045), (0, 0, -.052 - (drop - .075) * i / (n - 1)), m, 0, (.50, 0, 0), boost=1.1, oid=991 + i % 2)
    box((w - .02, .036, .016), (0, 0, -drop), wood('#b5702f', 'x'), .004)
    for x in (-w * .36, 0, w * .36): [tube([(x, y, -.040), (x, y, -drop)], .0016, mat('#f3ead4', 0), 4, oid=NO_INK) for y in (-.019, .019)]
    for x, l in ((w / 2 - .055, .30), (w / 2 - .075, .24)): tube([(x, -.027, -.03), (x, -.027, -drop - l)], .0020, mat('#f3ead4', 0), 4); cyl(.005, .008, .028, (x, -.027, -drop - l - .012), wood('#b5702f', 'z'), seg=8)
def dallah():
    """Brass coffee pot with a beak, .21 m tall, spout towards +x, and two small cups."""
    b = mat('#e0a63f', .10); hi = mat('#a86c26', .08)
    lathe([(0, 0), (.044, 0), (.050, .008), (.056, .030), (.052, .058), (.032, .088), (.024, .104), (.027, .122), (.036, .138), (.038, .143), (.031, .148), (.012, .168), (.006, .176), (.009, .184), (.0055, .192), (.003, .206), (0, .208)], (0, 0, 0), b, seg=22, boost=1.6, oid=977)
    for r, z in ((.0565, .034), (.0265, .104), (.0385, .142)): tube([(r * math.cos(a), r * math.sin(a), z) for a in [2 * pi * i / 22 for i in range(22)]], .0022, hi, 4, True, oid=978)
    tube([(.022, 0, .098), (.050, 0, .118), (.072, 0, .134), (.094, 0, .138), (.106, 0, .128)], [.015, .013, .010, .0075, .004], b, 8, boost=1.5, oid=979); tube([(-.034, 0, .136), (-.066, 0, .140), (-.082, 0, .112), (-.072, 0, .070), (-.050, 0, .046)], [.006, .007, .007, .006, .005], hi, 6)
    for x, y in ((.098, -.034), (.062, -.080)): lathe([(0, 0), (.012, 0), (.021, .026), (.018, .026), (.010, .006), (0, .006)], (x, y, 0), mat('#f6f1e6', .04), seg=12, boost=1.4); tube([(x + .0192 * math.cos(a), y + .0192 * math.sin(a), .020) for a in [2 * pi * i / 12 for i in range(12)]], .0014, mat('#c8323f', 0), 4, True)
def tuktuk():
    """Three-wheeler from Colombo, .20 m long, front towards +x, wheels on z = 0."""
    red, yel, blk = mat('#d8282f', .06), mat('#ffc83a', .05), mat('#1c1b2c', .04); w = .092
    prism([(-.096, .026), (-.096, .066), (-.080, .072), (-.030, .072), (-.026, .034), (.034, .034), (.046, .040), (.060, .066), (.074, .066), (.092, .036), (.090, .024), (.030, .020), (-.060, .020)], w, (0, -w / 2, 0), red, bevel=.004, boost=1.8, oid=981)
    for s in (-1, 1): box((.056, .0016, .007), (-.062, s * (w / 2 + .0006), .058), yel, 0, oid=982); box((.120, .0016, .005), (-.002, s * (w / 2 + .0006), .027), yel, 0, oid=982); [tube([(x0, s * .041, .066), (x1, s * .041, .122)], .0022, blk, 5) for x0, x1 in ((-.088, -.084), (-.030, -.030), (.066, .046))]; tube([(-.084, s * .043, .086), (-.030, s * .043, .086)], .0016, mat(BRASS), 4)
    prism([(-.098, .110), (-.094, .128), (-.070, .138), (.010, .140), (.044, .134), (.060, .120), (.054, .118), (.036, .126), (.0, .131), (-.070, .129), (-.088, .118), (-.090, .070), (-.097, .070)], w + .008, (0, -w / 2 - .004, 0), blk, bevel=.003, boost=1.6, oid=983)      # hood
    for s in (-1, 1): tube([(-.096, s * (w / 2 + .005), .114), (-.070, s * (w / 2 + .005), .134), (.010, s * (w / 2 + .005), .1365), (.058, s * (w / 2 + .005), .121)], .0024, yel, 5)
    prism([(.067, .070), (.049, .118), (.051, .119), (.069, .071)], .078, (0, -.039, 0), mat('#a9d8ee', .02), boost=1.4); box((.030, .074, .012), (-.052, 0, .078), mat('#7a3a2c', .1), .003); box((.008, .074, .032), (-.076, 0, .096), mat('#7a3a2c', .1), .003); box((.022, .030, .010), (.014, 0, .064), mat('#7a3a2c', .1), .003); tube([(.056, -.022, .084), (.050, 0, .078), (.056, .022, .084)], .0022, blk, 5)
    for x, y in ((-.062, -.044), (-.062, .044), (.074, 0)): cyl(.0205, .0205, .013, (x, y, .0205), blk, (pi / 2, 0, 0), 16, .003, oid=984); cyl(.010, .010, .0145, (x, y, .0205), mat('#d9dce8', .03), (pi / 2, 0, 0), 12, oid=985)
    prism([(.052, .034), (.060, .046), (.078, .050), (.094, .044), (.100, .030), (.094, .034), (.078, .042), (.062, .038)], .022, (0, -.011, 0), red, bevel=.002, oid=986); [ball(.0065, (.086, s * .026, .050), mat('#fff3b8', 0), seg=8) for s in (-1, 1)]; ball(.0075, (.090, 0, .058), mat('#fff3b8', 0), seg=8); box((.0016, .034, .009), (.0935, 0, .070 - .046), mat('#ffd84a', 0), 0)
def corkboard(w=.41, h=.585):
    """Board on the wall behind the origin, facing -y. Returns project -> (x, z, width, height)."""
    card(w, h, (0, -.010, 0), pic('cork'), depth=.010, boost=1.2); r = .016
    for q in (-1, 1): box((r, .022, h + r), (q * w / 2, -.011, 0), wood('#7d4a30', 'z'), .003); box((w + r, .022, r), (0, -.011, q * h / 2), wood('#7d4a30', 'x'), .003)
    P = {'adventrip': (-.095, .212, .172, -.03), 'fieldnotes': (.097, .206, .168, .04), 'redlookit': (.094, .068, .174, -.03), 'lotus': (-.098, .074, .166, .05), 'unlearning': (-.096, -.068, .174, -.02), 'worldle': (.096, -.072, .168, .03), 'room': (-.146, -.196, .086, .05), 'agent': (-.048, -.226, .082, -.07), 'focus': (.052, -.198, .084, .04), 'paper': (.148, -.228, .082, -.05)}
    out = {}; pins_ = {}
    for i, (n, (x, z, cw, t)) in enumerate(P.items()):
        p = pic('pin_' + n); ch = cw / p.aspect; y = -.0125 - .0014 * (i % 3); out[n] = (x, z, cw, ch)
        with at(x, y, z, 0, t, 0): sheet(lambda u, v: ((u - .5) * cw, -.007 * max(0, .45 - v) ** 1.6 * (1 + .6 * u), (v - .5) * ch), 3, 3, p, .001, boost=2.2, name='pin', oid=1000 + i); q = Vector((0, -.010, ch * .47)); c = mat((RED, YELLOW, TEAL, BLUE)[i % 4], 0); ball(.0045, q, c, seg=8, boost=4); cyl(.0024, .0034, .007, q + Vector((0, .005, 0)), c, (pi / 2, 0, 0), 6, boost=4); pins_[n] = Vector((x, y - .006, z + ch * .47))
    tube([pins_[a].lerp(pins_[b], t) + Vector((0, -.001, -.010 * math.sin(pi * t))) for a, b in (('adventrip', 'fieldnotes'), ('fieldnotes', 'lotus'), ('lotus', 'worldle')) for t in [i / 6 for i in range(7)]], .0013, mat('#e0303c', 0), 4, oid=NO_INK, boost=4)      # string between ideas
    return out
def breadboard():
    """A circuit somebody stopped halfway: board .165 x .055 m, small controller to its left. The red light is its own glowing piece."""
    box((.165, .055, .009), (0, 0, .0045), mat('#efece2', .02), .001, boost=2); card(.163, .053, (0, 0, .0093), pic('breadboard'), (-pi / 2, 0, 0), depth=.0004, boost=2.4, oid=NO_INK); t = .0095
    for x, l in ((-.030, .024), (.034, .017)): box((l, .0085, .005), (x, 0, t + .0035), mat('#1c1b2c', .03), .0006, boost=4); [box((.0012, .0120, .003), (x - l / 2 + .003 + i * .0054, 0, t + .0015), mat('#c9cede', 0), 0, oid=NO_INK) for i in range(int(l / .0054))]
    ball(.0042, (.062, .011, t + .012), glow('led', '#ff4030', 6), (1, 1, 1.35), seg=10, emit='led__core'); [cyl(.0005, .0005, .009, (.062 + s * .0015, .011, t + .0045), mat('#c9cede', 0), seg=4, oid=NO_INK) for s in (-1, 1)]; cyl(.0046, .0046, .0018, (.062, .011, t + .0078), mat('#a83024', 0), seg=10)
    for x, c in ((.050, '#4fc07a'), (.074, '#ffd34a')): ball(.0040, (x, .011, t + .009), mat(c, 0), (1, 1, 1.35), seg=8, boost=4)
    for x, y, a in ((.012, .012, 0), (.056, -.011, .2), (-.060, .012, pi / 2)):
        with at(x, y, t + .004, 0, 0, a): cyl(.0021, .0021, .008, (0, 0, 0), mat('#d9b98a', 0), (0, pi / 2, 0), 8, boost=4); tube([(-.009, 0, -.004), (-.0085, 0, 0), (.0085, 0, 0), (.009, 0, -.004)], .0005, mat('#c9cede', 0), 4, oid=NO_INK); [cyl(.0023, .0023, .001, (q, 0, 0), mat(c, 0), (0, pi / 2, 0), 8, boost=4) for q, c in ((-.002, RED), (0, INK), (.002, ORANGE))]
    with at(-.128, .004, 0, 0, 0, .22): box((.068, .050, .0025), (0, 0, .006), mat('#1b7f94', .04), .0006, boost=4); box((.013, .012, .011), (-.030, .012, .013), mat('#c9cede', .03), .001, boost=3); box((.012, .010, .009), (-.031, -.014, .012), mat('#1c1b2c', .02), .001); box((.012, .012, .003), (.012, -.004, .009), mat('#1c1b2c', .02), 0); [box((.052, .003, .008), (.006, q * .022, .011), mat('#1c1b2c', .02), 0, boost=4) for q in (-1, 1)]; [ball(.0016, (.024, -.012 + i * .007, .009), mat(c, 0), seg=6, boost=4) for i, c in enumerate(('#6fe08a', '#ffd34a'))]
    for i, (c, a, b, up) in enumerate(((RED, (-.110, .026, .013), (-.052, .019, t), .040), (INK, (-.122, .024, .013), (-.044, .022, t), .050), (YELLOW, (-.104, -.018, .013), (-.030, -.014, t), .034), ('#3fae6a', (-.116, -.020, .013), (.016, -.012, t), .046), (ORANGE, (-.012, .010, t), (.030, .012, t), .022), (BLUE, (.030, -.012, t), (.050, .008, t), .026))): a, b = Vector(a), Vector(b); tube(smoothpath([a, a + Vector((.002, 0, .012)), a.lerp(b, .5) + Vector((0, (-1) ** i * .006, up)), b + Vector((-.002, 0, .012)), b], 4), .0016, mat(c, 0), 5, boost=4)
    tube(smoothpath([(.068, -.020, t), (.072, -.022, .024), (.092, -.034, .020), (.108, -.044, .004), (.128, -.036, .003)], 4), .0016, mat(PINK, 0), 5, boost=4); tube(smoothpath([(.058, .021, t), (.064, .026, .026), (.092, .036, .016), (.112, .026, .003), (.130, .034, .003)], 4), .0016, mat(TEAL, 0), 5, boost=4)      # two wires going nowhere yet
    tube(smoothpath([(-.160, .010, .014), (-.182, .008, .010), (-.196, .030, .004), (-.176, .066, .003), (-.196, .110, .003)], 4), .0024, mat('#d9dce8', .03), 6, boost=4)
def suitcase(): box((.52, .17, .36), (0, 0, .20), mat(WALNUT, .15), .022, seg=2); card(.50, .34, (0, -.0865, .20), pic('stickers'), depth=.001); [box((.030, .176, .366), (x, 0, .20), mat('#d9a05a'), .003) for x in (-.262, .262)]; tube([(-.06, 0, .385), (-.055, 0, .415), (.055, 0, .415), (.06, 0, .385)], .009, mat(INK), 6); [box((.03, .012, .03), (x, -.088, .345), mat(BRASS), .003) for x in (-.15, .15)]
def pizza(): box((.34, .34, .035), (0, 0, .018), mat('#d9b384', .08), 0); 
def beanbag(c):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=1)
    for v in bm.verts:
        x, y, z = v.co; a = math.atan2(y, x); q = (z + 1) / 2; r = (1 - q ** 2.4 * .62) * (1 + .035 * math.cos(a * 6) * (1 - q)); back = max(0, y) * q; v.co = Vector((x * .43 * r, y * .42 * r + back * .10, .02 + .40 * q ** .8 + back * .28 - .10 * math.exp(-((x * x + (y + .15) ** 2) / .14)) * (z > 0)))
        v.co += v.normal * .016 * noise.noise(v.co * 6)
    add(bm, mat(c, .18)); 
def cord(pts, r, m, n=4, seg=5):
    """Cable through all points, rounded between them."""
    P = [Vector(p) for p in pts]; P = [P[0]] + P + [P[-1]]; out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for i in range(n): t = i / n; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    tube(out + [P[-1]], r, m, seg)
def tv():
    """Silver 14 inch tube set with a tape slot, around 2000. Front on y = 0 facing -y, .44 x .41 x .34 m."""
    c, dark = mat('#a3a9c4', .06), mat('#4a5078', .10); w, h = .44, .40
    with at(0, 0, h / 2 + .012):
        bezel(w, h, .335, .262, .050, .026, .05, c, oid=955); loft([[(x * w / 2 * s, y, z * h / 2 * q + dz) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, s, q, dz in ((.05, .985, .985, 0), (.13, .97, .96, 0), (.20, .74, .74, -.03), (.33, .56, .58, -.05), (.34, .52, .54, -.05))], dark, smooth=False, oid=956)
        sheet(lambda u, v: ((u - .5) * .325, .026 - .018 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2), .050 + (v - .5) * .252), 6, 6, mat('#15162a', 0), keep=True); sheet(lambda u, v: ((u - .5) * .312, .0235 - .018 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2), .050 + (v - .5) * .238), 10, 8, glow('tv', '#7fc79a', 1.1), emit='tv__core')
        for s in (-1, 1):
            for i in range(9): box((.024, .003, .005), (s * .194, -.0005, .135 - i * .014), mat('#4a5078', 0), 0, oid=957)
        box((.19, .004, .026), (-.03, -.001, -.118), mat(INK), .001); box((.165, .004, .012), (-.03, -.003, -.114), mat('#5f668c', 0), 0)
        for i in range(5): box((.017, .008, .009), (-.095 + i * .024, -.003, -.158), mat('#5f668c', .05), .002, oid=958)
        cyl(.013, .013, .010, (.176, -.003, -.118), mat('#5f668c', .05), (pi / 2, 0, 0), 14); ball(.0038, (.176, -.003, -.150), mat('#ff5a4a', 0), seg=6)
        for i, q in enumerate((YELLOW, WHITE, RED)): cyl(.0065, .0065, .006, (.050 + i * .021, -.001, -.158), mat(INK), (pi / 2, 0, 0), 10); cyl(.0055, .0045, .024, (.050 + i * .021, -.014, -.158), mat(q, 0), (pi / 2, 0, 0), 8)
    [box((.05, .20, .014), (s * .15, .13, .007), mat(INK), 0) for s in (-1, 1)]
def ps2():
    """The big ribbed black console lying flat, front facing -y, 30 x 18 x 8 cm."""
    c, d = mat('#23243c', .05), mat('#14152a', .03); w = .301
    box((w, .182, .043), (0, 0, .0565), c, .002, oid=961); box((w - .012, .168, .030), (0, .004, .019), d, .002, oid=962)
    for i in range(4): box((w + .001, .184, .0022), (0, 0, .042 + i * .0095), mat('#4b4f78', 0), 0, oid=963)
    for s in (-1, 1): box((w - .02, .010, .006), (0, s * .06, .003), mat(INK), 0)
    box((.150, .004, .017), (-.030, -.0915, .064), d, .001); box((.012, .003, .010), (.128, -.0925, .066), mat('#6fe08a', 0), 0); box((.012, .003, .008), (.128, -.0925, .052), mat('#6f8cff', 0), 0); box((.022, .003, .010), (.082, -.0925, .064), mat('#5f86ff', 0), 0)
    for x in (-.105, -.052): box((.040, .004, .014), (x, -.081, .013), mat('#6a6f98', .03), .001); box((.036, .004, .006), (x, -.081, .027), mat('#3c4064', 0), 0)
    box((.05, .006, .012), (.115, -.079, .018), mat('#3c4064', 0), .001)
def crumple(r, loc, seed=0, c=WHITE):
    """A page scrunched into a ball."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    for v in bm.verts: q = v.co / r; v.co *= 1 + .34 * noise.noise(q * 1.9 + Vector((seed * 3.1, seed, 0))) + .20 * noise.noise(q * 4.5 + Vector((0, seed * 2.3, seed)))
    add(bm, mat(c, .08), local=L(loc, (seed, seed * 2, 0)), smooth=False, name='paper')
def wastebin(c='#e0584c', r0=.088, r1=.122, h=.27):
    """Wire basket, overflowing with paper."""
    m = mat(c, .05); R = lambda z: r0 + (r1 - r0) * z / h; n = 18
    for s in (-1, 1):
        for i in range(n): a = 2 * pi * i / n; tube([(R(z) * math.cos(a + s * z * 2.6), R(z) * math.sin(a + s * z * 2.6), z) for z in (.01, h * .33, h * .66, h)], .0024, m, 3, oid=966)
    for z, t in ((.008, .005), (h * .5, .003), (h, .007)): tube([(R(z) * math.cos(a), R(z) * math.sin(a), z) for a in [2 * pi * i / 24 for i in range(24)]], t, m, 5, True, oid=967)
    cyl(r0, r0, .006, (0, 0, .006), m, seg=20)
    for i in range(16): a = i * 2.4; k = i // 5; q = .052 if i % 5 else 0; crumple(.044, (q * math.cos(a), q * math.sin(a), .055 + k * .072 + .010 * (i % 3)), i, (WHITE, WHITE, '#f3e6bd', '#cfd9f6')[i % 4])
def hoop():
    """Mini basketball hoop that hangs over the top of a door. Origin on the door, rim centre at (0, -.135, 0)."""
    box((.40, .012, .28), (0, -.022, .115), mat('#f4f1ea', .04), .003); e = mat('#e0483e', 0)
    for x, z, w, h in ((0, .247, .37, .012), (0, -.012, .37, .012), (-.179, .1175, .012, .27), (.179, .1175, .012, .27), (0, .142, .15, .009), (0, .042, .15, .009), (-.0705, .092, .009, .109), (.0705, .092, .009, .109)): box((w, .002, h), (x, -.029, z), e, 0, oid=968)
    for s in (-1, 1): box((.022, .008, .205), (s * .12, -.012, .3375), mat(INK), 0); box((.022, .05, .003), (s * .12, .006, .4405), mat(INK), 0)
    rim = mat('#f0672c', .04); C = Vector((0, -.135, 0)); tube([C + Vector((.094 * math.cos(a), .094 * math.sin(a), 0)) for a in [2 * pi * i / 24 for i in range(24)]], .0062, rim, 6, True); box((.09, .024, .012), (0, -.034, 0), rim, .002)
    with part('net', C):
        for s in (-1, 1):
            for i in range(10): a = 2 * pi * i / 10; tube([C + Vector((q * math.cos(a + s * t), q * math.sin(a + s * t), z)) for q, t, z in ((.093, 0, -.004), (.076, .31, -.045), (.062, .63, -.085), (.054, .94, -.125))], .0023, mat('#ffffff', 0), 3, oid=969)
def basketball(r=.062):
    ball(r, (0, 0, 0), mat('#ef7a32', .08), seg=22, oid=972); k = r * 1.004; cs = [(math.cos(a), math.sin(a)) for a in [2 * pi * i / 28 for i in range(28)]]
    for f in (lambda x, y: (x, y, 0), lambda x, y: (x, 0, y)): tube([Vector(f(x, y)) * k for x, y in cs], .0016, mat(INK, 0), 4, True, oid=973)
    for s in (-1, 1): tube([Vector((s * (.52 + .30 * y * y), y * .88, x * .85)).normalized() * k for x, y in cs], .0016, mat(INK, 0), 4, True, oid=973)
def basket(h=.46, r0=.160, r1=.205):
    """Woven laundry basket with a cloth liner and clothes on top."""
    n = 13; prof = [(0, 0), (r0, 0)]
    for i in range(n): z = h * i / n; r = r0 + (r1 - r0) * i / n; prof += [(r + .009, z + h / n * .5), (r + .001, z + h / n * .98)]
    lathe(prof + [(r1 - .012, h), (r1 - .03, h - .10), (0, h - .10)], (0, 0, 0), mat('#d8a868', .30, (9, 9, 60)), seg=26, oid=975)
    for i in range(13): a = 2 * pi * i / 13; tube([((r0 + (r1 - r0) * t + .008) * math.cos(a), (r0 + (r1 - r0) * t + .008) * math.sin(a), h * t) for t in (.02, .5, .98)], .0055, mat('#b98448', .2), 4, oid=976)
    tube([((r1 + .004) * math.cos(a), (r1 + .004) * math.sin(a), h) for a in [2 * pi * i / 26 for i in range(26)]], .013, mat('#b98448', .25), 6, True)
    lathe([(r1 + .017, h - .075), (r1 + .021, h - .01), (r1 + .008, h + .017), (r1 - .018, h + .008), (r1 - .03, h - .06)], (0, 0, 0), mat('#f3ead6', .10), seg=26)
    for s in (-1, 1): tube([(s * (r1 + .02), .05, h - .11), (s * (r1 + .045), .03, h - .125), (s * (r1 + .045), -.03, h - .125), (s * (r1 + .02), -.05, h - .11)], .008, mat('#b98448'), 6)
    for i, (x, y, z, r, c) in enumerate(((-.07, .05, .02, .105, '#5470b4'), (.07, .07, .015, .095, '#f2c14a'), (.02, -.07, .02, .105, '#e9e4da'), (-.09, -.06, .01, .085, '#1f8a7c'), (.10, -.04, .01, .085, '#e0584c'), (0, .02, .055, .10, '#f0e6d2'))):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=12, radius=r)
        for v in bm.verts: v.co *= 1 + .42 * noise.noise(v.co * 11 + Vector((i * 5, 0, 0))); v.co.z *= .62
        add(bm, mat(c, .16), local=L((x, y, h + z - .02), (0, 0, i)), name='laundry')
def floorlamp(h=1.80):
    """Drum shade on a brass pole. The shade itself glows; returns the height of its centre."""
    cyl(.135, .125, .022, (0, 0, .011), mat(INK, .08), seg=26, bevel=.004); cyl(.020, .012, .05, (0, 0, .045), mat(BRASS), seg=12); tube([(0, 0, .03), (0, 0, h + .10)], .0095, mat(BRASS), 8); ball(.016, (0, 0, h + .148), mat(BRASS), seg=8); tube([(0, 0, h + .09), (0, 0, h + .145)], .004, mat(BRASS), 5)
    lathe([(.178, h - .125), (.142, h + .125)], (0, 0, 0), glow('shade', '#ffcf80', 2.2), seg=28, emit='shade__core')
    for r, z in ((.1785, h - .125), (.1425, h + .125)): tube([(r * math.cos(a), r * math.sin(a), z) for a in [2 * pi * i / 28 for i in range(28)]], .0052, mat('#b0603a'), 5, True)
    for a in (0, 2.1, 4.2): tube([(0, 0, h + .10), (.142 * math.cos(a), .142 * math.sin(a), h + .122)], .003, mat(BRASS), 4)
    tube([(.05, -.03, h - .10), (.05, -.03, h - .22)], .0016, mat(BRASS), 4); ball(.007, (.05, -.03, h - .225), mat(BRASS), seg=6)
    return h
def football(r=.108):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); bmesh.ops.bevel(bm, geom=bm.verts[:], offset=1.05146 / 3, segments=1, affect='VERTICES', profile=.5); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3)
    for five, c in ((True, INK), (False, '#f4f0ea')):
        b2 = bmesh.new()
        for f in bm.faces:
            if (len(f.verts) == 5) != five: continue
            cen = f.calc_center_median(); vs = [v.co.copy() for v in f.verts]; c0 = b2.verts.new(cen.normalized() * r); m1 = [b2.verts.new(cen.lerp(v, .55).normalized() * r * .995) for v in vs]; m2 = [b2.verts.new(cen.lerp(v, .97).normalized() * r * .977) for v in vs]; n_ = len(vs)
            for i in range(n_): j = (i + 1) % n_; b2.faces.new([c0, m1[i], m1[j]]); b2.faces.new([m1[i], m2[i], m2[j], m1[j]])
        bmesh.ops.recalc_face_normals(b2, faces=b2.faces); add(b2, mat(c, .08), local=L((0, 0, 0), (.5, .3, .8)), oid=880 + five)
    bm.free(); ball(r * .963, (0, 0, 0), mat('#4a4264'), seg=14, oid=882)
def tablefan(c='#7fccb8', c2='#ffcf5c'):
    """Small desk fan, .32 m tall, blowing towards -y. The blades turn on the website, and the paper strips are modelled straight out in the wind (src/ComicRoom/Fan.js bends them)."""
    body, wire = mat(c, .08), mat('#eef1f8', .02); H = .205
    lathe([(0, 0), (.066, 0), (.068, .006), (.062, .016), (.030, .024), (.014, .034), (.011, .050), (.011, H - .030), (0, H - .030)], (0, 0, 0), body, seg=24, boost=1.4, oid=991); cyl(.0085, .0085, .008, (.022, -.044, .020), mat(RED, 0), (.25, 0, 0), 12, .0015, boost=1.6); cyl(.0060, .0060, .006, (-.020, -.046, .019), mat(CREAM, 0), (.25, 0, 0), 10, boost=1.6)
    with at(0, 0, H, -.10, 0, 0):      # looks up a little
        lathe([(0, -.030), (.026, -.030), (.034, -.022), (.036, 0), (.033, .024), (.020, .036), (0, .039)], (0, .048, 0), body, (-pi / 2, 0, 0), 20, boost=1.4, oid=991); cyl(.012, .013, .05, (0, .040, -.030), body, seg=12, oid=991)
        rim = [(.108 * math.cos(a), .108 * math.sin(a)) for a in [2 * pi * i / 32 for i in range(32)]]; tube([(x, -.012, z) for x, z in rim], .0038, body, 6, True, boost=1.4, oid=992)
        for side, prof in ((-1, ((.018, -.050), (.062, -.047), (.094, -.034), (.108, -.012))), (1, ((.030, .022), (.066, .019), (.096, .008), (.108, -.012)))):
            for i in range(18 if side < 0 else 12): a = 2 * pi * (i + .5) / (18 if side < 0 else 12); tube([(r * math.cos(a), y, r * math.sin(a)) for r, y in prof], .0011, wire, 4, boost=1.6, oid=993)
            r, y = prof[1]; tube([(r * math.cos(a), y, r * math.sin(a)) for a in [2 * pi * i / 24 for i in range(24)]], .0011, wire, 4, True, boost=1.6, oid=993)
        cyl(.021, .019, .006, (0, -.052, 0), body, (pi / 2, 0, 0), 18, .0015, boost=1.4); cyl(.0085, .0085, .003, (0, -.0562, 0), mat(c2, 0), (pi / 2, 0, 0), 12, boost=1.6)
        with part('blades', (0, -.012, 0)):
            cyl(.019, .017, .024, (0, -.014, 0), mat('#ff9a4a', .04), (pi / 2, 0, 0), 16, .003, boost=1.6, oid=994)
            for k in range(3): sheet(lambda u, v: ((.014 + .080 * u) * math.cos(2.094 * k + (v - .5) * (1.05 + .35 * math.sin(pi * u)) + .25 * u), -.012 + (v - .5) * (.026 - .008 * u), (.014 + .080 * u) * math.sin(2.094 * k + (v - .5) * (1.05 + .35 * math.sin(pi * u)) + .25 * u)), 5, 5, mat(c2, .05), .0016, boost=1.6, oid=995)
        tie = Vector((0, -.0545, .004)); hot = [lib._stack[-1] @ tie, lib._stack[-1].to_3x3() @ Vector((0, -1, 0))]
        for i, (x, l, k) in enumerate(((-.060, .125, PINK), (-.030, .150, TEAL), (0, .135, WHITE), (.030, .155, RED), (.060, .120, '#8f6be0'))):
            y0 = -.0485 - (.006 if abs(x) < .025 else 0); ball(.0032, (x, y0, tie.z), mat(k, 0), seg=6, boost=1.6)
            with part('strips', tie): sheet(lambda u, v: (x + (.5 - u) * .0115, tie.y - v * l, tie.z), 1, 9, mat(k, .03), boost=1.8, keep=True, smooth=False, oid=1100 + i, name='strip')
    return hot
def airliner():
    """Display model of a passenger jet on a stand, .40 m long, nose towards +x."""
    white, grey, tail = mat('#f6f4ee', .04), mat('#c9d0e4', .06), mat('#e2443f', .05)
    lathe([(0, 0), (.046, 0), (.046, .010), (.040, .016), (0, .016)], (0, 0, 0), wn('x'), seg=24); box((.034, .0015, .010), (0, -.0462, .006), mat(BRASS, 0), 0); tube([(-.006, 0, .014), (-.006, 0, .060), (.002, 0, .118)], .0042, mat(BRASS), 8)
    with at(0, 0, .138, 0, -.13, 0):
        lathe([(0, -.200), (.005, -.198), (.011, -.170), (.0190, -.125), (.0235, -.080), (.0240, 0), (.0240, .115), (.0225, .145), (.0170, .172), (.0085, .192), (0, .200)], (0, 0, 0), white, (0, pi / 2, 0), 20, boost=1.3, oid=1201)
        for s in (-1, 1):
            box((.225, .0016, .0050), (.022, s * .0236, .0068), mat(INK, 0), 0, oid=1202); box((.250, .0016, .0065), (.012, s * .0236, -.0040), tail, 0, oid=1203); box((.016, .012, .0075), (.1655, s * .0095, .0135), mat(INK, 0), .002, (0, .42, s * -.35), oid=1202)
            with at(0, 0, -.012, s * .09, 0, 0): prism([(.052, 0), (-.046, 0), (-.050, .070), (-.098, .185), (-.074, .185)], .0055, (0, 0, s * .00275), grey, (-s * pi / 2, 0, 0), .0012, boost=1.2, oid=1204); prism([(-.074, 0), (-.098, 0), (-.112, .026), (-.100, .026)], .003, (0, s * .185 - .0015, .001), tail, oid=1205)
            with at(0, 0, .008, s * .10, 0, 0): prism([(-.146, 0), (-.182, 0), (-.206, .072), (-.190, .072)], .004, (0, 0, s * .002), grey, (-s * pi / 2, 0, 0), .001, boost=1.2, oid=1206)
            cyl(.0125, .0105, .046, (.018, s * .072, -.022), mat('#3f6fc4', .05), (0, -pi / 2, 0), 14, .0015, boost=1.4, oid=1207); cyl(.0095, .0095, .002, (.0405, s * .072, -.022), mat(INK, 0), (0, pi / 2, 0), 12, oid=1202); box((.030, .004, .014), (.004, s * .072, -.012), grey, .001, oid=1204)
        prism([(-.128, .016), (-.186, .012), (-.214, .088), (-.188, .088)], .0045, (0, -.00225, 0), tail, bevel=.001, boost=1.3, oid=1208); prism([(-.1665, .048), (-.1995, .048), (-.2055, .064), (-.1758, .064)], .0052, (0, -.0026, 0), mat(YELLOW, 0), boost=1.3, oid=1209)
def lavalamp():
    """Lava lamp, .28 m tall. The wax moves on the website (lavaFragment in shaders.js). Returns where its light is."""
    m = mat('#c9ccda', .06)
    lathe([(0, 0), (.043, 0), (.045, .005), (.033, .038), (.027, .058), (.0335, .084), (.031, .086), (0, .086)], (0, 0, 0), m, seg=22, boost=1.6, oid=1201)
    lathe([(.0305, .084), (.0350, .110), (.0345, .130), (.0290, .185), (.0225, .236)], (0, 0, 0), glow('lava', '#ff6a3a', 3), seg=26, emit='lava__' + lib._group[-1])
    lathe([(.0235, .233), (.0245, .238), (.0175, .272), (.0155, .276), (0, .277)], (0, 0, 0), m, seg=22, boost=1.6, oid=1201); return lib._stack[-1] @ Vector((0, 0, .16))
def pennyboard(c='#ff7d3b', w='#2fc4b8', l=.56):
    """Small plastic cruiser standing on its tail: wheels towards -y, nose up."""
    half = lambda v: .074 * max(.012, 1 - abs(2 * v - 1) ** 3.4) ** .5; even = lambda v: .5 - .5 * math.cos(pi * v)      # closer steps at the round ends
    bend = lambda v: .034 * max(0, (.20 - v) / .20) ** 1.7 + .012 * max(0, (v - .86) / .14) ** 1.7
    sheet(lambda u, v: ((2 * u - 1) * half(even(v)), bend(even(v)) + .004 * (2 * u - 1) ** 2, even(v) * l), 8, 24, mat(c, .07), .010, boost=1.6, oid=1202)
    metal, wheel = mat('#dfe3ee', .06), mat(w, .06)
    for z, s in ((.150, 1), (.430, -1)):
        box((.050, .010, .072), (0, -.005, z), metal, .002, boost=1.5); [cyl(.0032, .0032, .003, (x, -.0115, z + q), mat(INK, 0), (pi / 2, 0, 0), 6) for x in (-.018, .018) for q in (-.028, .028)]
        loft([[(x * a, y, z + s * dz + q * b) for x, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, a, b, dz in ((-.010, .018, .024, 0), (-.030, .020, .011, .006), (-.042, .014, .009, .010))], metal, boost=1.4); cyl(.0085, .0085, .094, (0, -.042, z + s * .010), metal, (0, pi / 2, 0), 10, boost=1.4)
        for q in (-1, 1): cyl(.0285, .0285, .040, (q * .068, -.042, z + s * .010), wheel, (0, pi / 2, 0), 20, .007, boost=1.6, oid=1203); cyl(.0105, .0105, .003, (q * .0885, -.042, z + s * .010), mat('#fff4dc', 0), (0, pi / 2, 0), 12, boost=1.6)
def rubik(s=.057, seed=7):
    """A cube somebody gave up on"""
    box((s, s, s), (0, 0, s / 2), mat('#15151d', .04), .003, boost=2); C = ['#f7f4ea', '#ffd22e', '#e3262e', '#ff8a1f', '#1f6fd6', '#22a350']; pool = [c for c in C for _ in range(9)]; random.Random(seed).shuffle(pool); k = s / 3; t = k * .84
    for q, (rx, rz) in enumerate(((0, 0), (0, pi / 2), (0, pi), (0, -pi / 2), (-pi / 2, 0))):
        with at(0, 0, s / 2, rx, 0, rz): [box((t, .0012, t), ((i - 1) * k, -s / 2 - .0004, (j - 1) * k), mat(C[q] if i == j == 1 else pool[q * 9 + i * 3 + j], .02), 0, boost=3) for i in range(3) for j in range(3)]
def cardgame():
    """The pack lying down, with a few cards slipped out of it"""
    box((.064, .091, .021), (0, 0, .0106), mat('#e3262e', .04), .001, boost=2); card(.062, .089, (0, 0, .0220), pic('uno_box'), (-pi / 2, 0, 0), depth=.0008, boost=2.6)
    for i, (k, x, y, a) in enumerate(((0, .066, -.030, -.35), (3, .080, .002, -.80), (2, .068, .030, -1.25), (1, .046, -.052, .10))): card(.056, .084, (x, y, .0010 + .0011 * i), pic('uno_cards', (k / 4 + .003, .01, (k + 1) / 4 - .003, .99)), (-pi / 2, 0, a), depth=.0008, boost=2.6)
def medal(face, c1, c2='#fff4dc'):
    """Gold medal hanging from a nail, facing -y with the wall at y = 0. The nail is the origin, the medal hangs .15 below."""
    r = .034; cz = -.152; ball(.0052, (0, -.012, .002), mat(BRASS), seg=8, boost=2); cyl(.002, .002, .012, (0, -.006, .002), mat(BRASS), (pi / 2, 0, 0), 6)
    for q in (-1, 1):      # the ribbon opens a little under the nail and comes together at the ring
        with at(0, -.0045 - .0018 * (q > 0), 0): [prism([(q * (.001 + a), .004), (q * (.001 + b), .004), (q * (.004 + b * .8 + .003), -.055), (q * (b - .010), cz + r + .010), (q * (a - .010), cz + r + .010), (q * (.004 + a * .8 + .003), -.055)], .0012, (0, 0, 0), mat(c, .05), boost=2) for a, b, c in ((0, .007, c1), (.007, .012, c2), (.012, .019, c1))]
    tube([(.0085 * math.cos(a), -.0055, cz + r + .006 + .0085 * math.sin(a)) for a in [2 * pi * i / 14 for i in range(14)]], .0016, mat(BRASS), 5, True, boost=2)
    cyl(r, r, .005, (0, -.0045, cz), mat('#e8ae38', .05), (pi / 2, 0, 0), 32, .0014, boost=2, oid=1210); prism([((r - .0022) * math.cos(a), (r - .0022) * math.sin(a)) for a in [2 * pi * i / 32 for i in range(32)]], .001, (0, -.0080, cz), pic(face), img=True, boost=3, oid=1210); return Vector((0, 0, cz))
def wallcalendar(w=.26):
    """Spiral calendar on a nail, facing -y. The front page is a part of its own: the website prints the current month on it."""
    h = w / pic('calendar').aspect; box((w - .004, .005, h - .004), (.001, -.0030, -.002), mat('#e9dfc6', .05), 0, boost=1.4); n = 13
    with part('calendar', (0, -.008, 0)): sheet(lambda u, v: ((u - .5) * w, -.0068 - .010 * (1 - v) ** 3 * (1 + .5 * u), (v - .5) * h), 3, 6, pic('calendar'), .0010, boost=2.2, name='page')
    for i in range(n): x = (i / (n - 1) - .5) * (w - .030); tube([(x + .0012 * math.sin(a), -.006 - .0072 * math.cos(a), h / 2 + .0005 + .0085 * math.sin(a)) for a in [2 * pi * k / 8 for k in range(8)]], .0013, mat('#23243c', 0), 4, True, boost=1.5, oid=NO_INK)
    top_ = Vector((0, -.008, h / 2 + .046)); ball(.0045, top_ + Vector((0, -.003, 0)), mat(RED, 0), seg=8, boost=2); cyl(.0018, .0018, .010, top_ + Vector((0, .003, 0)), mat(BRASS), (pi / 2, 0, 0), 6); tube([(-.030, -.006, h / 2 + .008), top_, (.030, -.006, h / 2 + .008)], .0011, mat('#23243c', 0), 4); return h
def alarmclock(c='#ff6a55'):
    """Twin bell alarm clock, 13 cm tall, facing -y. Hands and bells move on the website."""
    r, cz = .043, .055; m, metal = mat(c, .06), mat(BRASS, .06)
    cyl(r, r, .034, (0, 0, cz), m, (pi / 2, 0, 0), 30, .005, boost=2, oid=1220); cyl(r - .006, r - .006, .003, (0, -.0170, cz), mat('#fffaf0', .02), (pi / 2, 0, 0), 30, boost=2.6)
    for s in (-1, 1): tube([(s * .022, 0, cz - .033), (s * .034, -.002, 0.004)], .0042, metal, 6, boost=1.6); ball(.0052, (s * .034, -.002, .0052), metal, seg=8, boost=1.6)
    for i in range(12): a = i * pi / 6; box((.0022 if i % 3 else .0034, .0012, .0040 if i % 3 else .0072), (.0310 * math.sin(a), -.0190, cz + .0310 * math.cos(a)), mat(INK, 0), 0, (0, a, 0), boost=2.6, oid=NO_INK)
    for n, l, w, y in (('alarmhour', .021, .0042, .0202), ('alarmminute', .029, .0028, .0216)):
        with part(n, (0, -y, cz)): box((w, .0010, l), (0, -y, cz + l / 2 - .004), mat(INK, 0), 0, boost=2.6)
    cyl(.0034, .0034, .003, (0, -.0220, cz), mat(RED, 0), (pi / 2, 0, 0), 10, boost=2)
    with part('bells', (0, 0, cz + .030)):
        for s in (-1, 1):
            with at(s * .026, 0, cz + .040, 0, s * .52, 0): lathe([(.0205, 0), (.0195, .008), (.0130, .0165), (.0040, .0195), (0, .0197)], (0, 0, 0), metal, seg=18, boost=2); cyl(.0202, .0202, .0015, (0, 0, .0007), metal, seg=18); ball(.0032, (0, 0, .0208), m, seg=8, boost=2); cyl(.0022, .0022, .012, (0, 0, -.005), metal, seg=6)
        cyl(.0016, .0016, .026, (0, 0, cz + .054), metal, seg=6); box((.014, .007, .006), (0, 0, cz + .067), m, .0012, boost=2)
def wallsocket():
    """British double socket, as used in Abu Dhabi and Colombo, facing -y"""
    p, d = mat('#f6f1e4', .03), mat(INK, 0); box((.150, .010, .088), (0, -.005, 0), p, .003, boost=2)
    for s in (-1, 1): box((.0055, .001, .0110), (s * .037, -.0102, .012), d, 0, boost=2); [box((.0100, .001, .0050), (s * .037 + q * .0110, -.0102, -.012), d, 0, boost=2) for q in (-1, 1)]; box((.012, .005, .020), (s * .009, -.0110, .020), mat('#fffdf6', .02), .001, boost=2); box((.007, .0008, .0025), (s * .009, -.0139, .026), mat(RED, 0), 0, boost=2)
def ukplug(m):
    """Plug lying in a socket that faces up. The cable leaves towards +y. Returns that point in the room."""
    prism([(-.0230, -.0190), (.0230, -.0190), (.0230, .0060), (.0110, .0220), (-.0110, .0220), (-.0230, .0060)], .0250, (0, 0, .0255), m, (-pi / 2, 0, 0), .0035, boost=1.6); cyl(.0050, .0036, .016, (0, .0290, .0130), m, (-pi / 2, 0, 0), 8, boost=1.5); return lib._stack[-1] @ Vector((0, .034, .0130))
def extension(n=5, pitch=.066):
    """Extension lead lying along x, sockets up. Returns the places of the sockets and where its own cable starts (left end)."""
    l = n * pitch + .050; box((l, .064, .034), (0, 0, .017), mat('#f1ebdc', .04), .005, seg=2, boost=1.6); x0 = -l / 2 + .050 + pitch / 2
    for i in range(n): x = x0 + i * pitch; box((.052, .052, .0012), (x, 0, .0343), mat('#d9d2c0', .03), .0002, boost=1.6); [box((w, d_, .001), (x + u, v, .0351), mat(INK, 0), 0, boost=2) for u, v, w, d_ in ((0, -.012, .0055, .0110), (-.011, .010, .010, .0050), (.011, .010, .010, .0050))]
    box((.024, .017, .006), (-l / 2 + .025, 0, .0365), mat('#ff4a3d', 0), .001, boost=2); return [Vector((x0 + i * pitch, 0, .0352)) for i in range(n)], Vector((-l / 2, 0, .017))
def pull(w=.12, m=None):
    """Bar handle on two feet, screwed to a front at y = 0 and standing out towards -y"""
    m = m or mat(BRASS, .08); [cyl(.0085, .0085, .003, (s * w / 2, -.0015, 0), m, (pi / 2, 0, 0), 12, boost=1.5, oid=1230) for s in (-1, 1)]
    tube([(-w / 2, -.001, 0), (-w / 2, -.017, 0), (-w / 2 + .006, -.0235, 0), (w / 2 - .006, -.0235, 0), (w / 2, -.017, 0), (w / 2, -.001, 0)], .0048, m, 8, boost=1.5, oid=1230)
def knob(m=None, s=1.):
    """Turned knob on a front at y = 0, standing out towards -y"""
    lathe([(0, 0), (.0115 * s, 0), (.0115 * s, .0025 * s), (.0050 * s, .0045 * s), (.0045 * s, .0120 * s), (.0120 * s, .0165 * s), (.0132 * s, .0215 * s), (.0095 * s, .0265 * s), (0, .0280 * s)], (0, 0, 0), m or mat(BRASS, .08), (pi / 2, 0, 0), 16, boost=1.5, oid=1231)
def drawer(w, h, m, inner=None, handle=.12):
    """Drawer front, .016 thick, its back at y = 0 and facing -y, with a raised panel and a handle in the middle of it"""
    box((w, .016, h), (0, -.008, 0), m, .003, boost=1.3); box((w - .044, .006, h - .040), (0, -.0175, 0), inner or m, .0025, boost=1.3)
    with at(0, -.0205, 0): pull(handle) if handle else knob()
