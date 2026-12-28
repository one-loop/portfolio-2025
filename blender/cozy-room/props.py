"""Reusable furniture and objects for the room. Everything is drawn at the current origin of lib.at()."""
from lib import *; import lib
from lib import _base, _mats, _paint, _stack
R = random.Random(77)
NAVY, INK, CREAM, WHITE = '#232a55', '#191a38', '#ecd9b0', '#e6e0dc'
OAK, WALNUT, DARK, BRASS = '#c98144', '#8a4c38', '#2a2f58', '#d69a3e'
TERRA, RED, TEAL, PINK, YELLOW, ORANGE, BLUE, PURPLE = '#c4603f', '#c8323f', '#2b8a96', '#e0607e', '#eec05a', '#e2783c', '#3a56a8', '#57068c'
wd = lambda a: wood(OAK, a); wn = lambda a: wood(WALNUT, a); dk = lambda a: wood(DARK, a)

# ============================================================ books: one textured box each (12 triangles)
def book(t, d, h, i, **k):
    """Upright book, spine towards -y, standing at the current origin."""
    bm = bmesh.new(); uv = [bm.loops.layers.uv.new(n) for n in ('atlas', 'img')][1]; bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * t, v.co.y * d, (v.co.z + .5) * h))
    u0 = (i % 32) / 32
    for f in bm.faces:
        n = f.normal; spine = n.y < -.5; pages = abs(n.z) > .5 or n.y > .5
        for lp in f.loops:
            c = lp.vert.co; a = c.x / t + .5
            v = (.145 + .855 * c.z / h) if spine else (.035 if pages else .10); lp[uv].uv = (u0 + (a * .96 + .02) / 32 if spine else u0 + (.2 + .6 * a) / 32, v)
    return add(bm, pic('spines'), smooth=False, **k)
def books(x, y, z, width, maxh=.24, d=.15, seed=0, fill=1.):
    r = random.Random(seed); u = 0
    while u < width * fill - .015:
        t = r.uniform(.020, .046); h = r.uniform(.66, 1) * maxh; tilt = r.uniform(.10, .24) if r.random() < .10 else 0
        if u + t + tilt * h > width: break
        with at(x + u + t / 2 + (tilt * h * .5), y + r.uniform(0, .02), z, 0, -tilt, 0): book(t, d, h, r.randrange(32), boost=1.25)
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
def bulb(p, r=.017, seg=8): ball(r, p, glow('fairy', '#ffb060', 3), (1, 1, 1.2), seg=seg, emit='fairy__' + lib._group[-1]); fairy.append(Vector(p))
fairy = []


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
    cyl(.022, .022, .03, (.165, .115, .110), mat('#aeb4cc'), seg=12); tube([(.165, .115, .130), (.165, -.02, .128), (.125, -.095, .122)], .005, mat('#d9dce8'), 6); box((.022, .034, .012), (.115, -.108, .121), mat(INK), .002, (0, 0, -.5)); [cyl(.010, .010, .012, (.175, -.10 - i * .03, .104), mat(BRASS), seg=8) for i in range(2)]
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
def camera():
    box((.135, .050, .080), (0, 0, .040), mat('#2a2b44', .08), .006); box((.135, .052, .020), (0, 0, .070), mat('#c9cede', .06), .004); box((.045, .045, .022), (0, 0, .090), mat('#c9cede', .06), .005); cyl(.034, .032, .050, (0, -.045, .040), mat(INK), (pi / 2, 0, 0), 16); cyl(.026, .026, .004, (0, -.071, .040), mat('#5f7fd0', 0), (pi / 2, 0, 0), 14); cyl(.010, .010, .010, (.045, 0, .085), mat(RED), seg=8)
    tube([(-.068, 0, .06), (-.11, -.03, .02), (-.10, -.12, .006), (.02, -.15, .006), (.12, -.10, .006), (.10, -.02, .03), (.068, 0, .06)], .0055, mat(ORANGE), 5)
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
def decal(tree, path, width, look, m, lift=.0016, across=4, **k):
    """A painted stroke with round ends, laid onto a surface along the direction look."""
    path = smoothpath(path, 7); look = Vector(look).normalized(); n = len(path); L_ = [0]
    for a, b in zip(path, path[1:]): L_.append(L_[-1] + (b - a).length)
    bm = bmesh.new(); rows = []
    for i, p in enumerate(path):
        t = (path[min(n - 1, i + 1)] - path[max(0, i - 1)]).normalized(); side = t.cross(look).normalized(); e = min(L_[i], L_[-1] - L_[i]) / (width / 2); w = width / 2 * math.sqrt(max(.02, 1 - (1 - min(1, e)) ** 2)); row = []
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
    """Ginger tabby flat out on its belly, head towards +x, tail curled round to -y."""
    from mathutils.bvhtree import BVHTree
    fur = fade('fur', '#d2521a', '#f7a040', (-.14, 0, 0), (.13, 0, .06)); st, cr, pk = mat('#b8360e', .04), mat('#ffe9c8', .03), mat('#ee6f58', .03)
    tail = smoothpath([(-.125, 0, .044), (-.200, .012, .036), (-.268, -.018, .027), (-.302, -.086, .024), (-.286, -.158, .023), (-.236, -.206, .023), (-.186, -.226, .023)], 5); tr = [.030 - .008 * min(1, i / 9) for i in range(len(tail))]
    body = blob([((-.080, 0, .070), (.092, .098, .070)), ((-.010, 0, .070), (.100, .092, .070)), ((.055, 0, .064), (.085, .084, .064)), ((.118, 0, .066), (.072, .086, .064)), ((.150, 0, .044), (.046, .056, .040)), ((-.090, -.070, .046), (.058, .040, .046)), ((-.090, .070, .046), (.058, .040, .046)),
        [((-.090, -.088, .028), .028), ((-.066, -.132, .022), .022), ((-.052, -.142, .021), .021)], [((-.090, .088, .028), .028), ((-.084, .134, .022), .022), ((-.070, .146, .021), .021)],
        [((.060, -.060, .028), .026), ((.116, -.098, .022), .022), ((.146, -.108, .021), .021)], [((.060, .060, .028), .026), ((.122, .096, .022), .022), ((.160, .102, .021), .021)], [(p, r) for p, r in zip(tail, tr)]], keep=.25)
    tree = BVHTree.FromBMesh(body); q = dict(oid=970); down = (0, 0, -1)
    with breathe(lambda p: .04 + max(0, p.z - .03) / .13 * math.exp(-((p.x + .02) / .12) ** 2)):
        add(body, fur, name='cat', boost=1.5, **q)
        for x, y0, y1, b in ((-.098, .058, -.066, .016), (-.048, .066, -.074, .018), (.002, .058, -.062, .016)): decal(tree, [(x - b + b * 1.6 * math.sin(pi * t) - b * .5 * t, y0 + (y1 - y0) * t, 0) for t in [i / 6 for i in range(7)]], .030, down, st, across=6, **q)
        for i in range(5, len(tail) - 2, 4):      # tail rings
            p, t = tail[i], (tail[i + 1] - tail[i - 1]).normalized(); n = Vector((-t.y, t.x, 0)); decal(tree, [p + n * tr[i] * .84 * u for u in (-1, -.5, 0, .5, 1)], .021, down, st, .0014, boost=2, **q)
    for x, y, r in ((-.046, -.147, .0215), (-.064, .152, .0215), (.156, -.110, .0205), (.170, .104, .0205)): ball(r, (x, y, .0205), cr, (1.12, 1, .96), seg=14, **q)
    face = Vector((-.80, 0, -.60))
    for s in (-1, 1):
        decal(tree, [(.150, s * .024, .088), (.158, s * .036, .079), (.158, s * .049, .076)], .0115, face, mat('#4a1018', 0), .0022, boost=3, **q)
        decal(tree, [(.150, s * .056, .056), (.150, s * .068, .056)], .028, face, pk, .0012, across=6, boost=3, **q)
        with at(.092, s * .056, .110, 0, .16, s * .34, 1.32):      # ears: a rounded triangle with a pink inside
            o = [(.030 * math.cos(t) * (1 - .58 * max(0, math.sin(t)) ** 1.6), .046 * math.sin(t) if math.sin(t) > 0 else .014 * math.sin(t)) for t in [2 * pi * i / 22 for i in range(22)]]
            with at(0, 0, 0, -s * .20, 0, pi / 2): prism(o, .017, (0, -.0085, 0), mat('#f9a640', .04), bevel=.0025, oid=971); prism([(x * .50, z * .54 + .008) for x, z in o], .002, (0, -.0098, 0), mat('#e0553c', .03), oid=970)
    ball(.0085, (.1935, 0, .058), mat('#b8342c', .02), (.7, 1.3, .8), seg=10, boost=3, **q); ball(.013, (.190, -.006, .026), mat('#ff8fa0', .02), (1.1, 1, .55), seg=10, boost=3, oid=972)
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
def mask():
    """Raksha mask, .22 x .30 m, on the wall behind the origin, facing -y."""
    red, grn, yel, wht, blk, blu = mat('#e2432c', .06), mat('#1f9a6a', .05), mat('#ffc83a', .05), mat('#fbf4e4', .03), mat('#201830', .02), mat('#2f6fd0', .05)
    ball(.082, (0, -.004, 0), red, (1, .62, 1.12), seg=24, oid=987, boost=1.6)
    for s in (-1, 1):
        ball(.028, (s * .040, -.046, -.026), mat('#f26a38', .04), (1.1, .7, .9), seg=14, oid=987); ball(.026, (s * .034, -.045, .022), yel, (1.08, .55, 1), seg=14, oid=988); ball(.0215, (s * .034, -.052, .022), wht, (1, .7, 1), seg=14, oid=989); ball(.0095, (s * .034, -.0655, .020), blk, (1, .5, 1), seg=10, oid=990)
        tube([(s * .008, -.056, .044), (s * .030, -.056, .058), (s * .058, -.044, .054), (s * .072, -.030, .036)], [.005, .009, .008, .004], grn, 8); cyl(.004, .0006, .030, (s * .030, -.054, -.058), wht, (.10, s * .15, 0), 8, oid=993)
        ball(.034, (s * .094, .0, .006), grn, (.62, .30, 1.05), seg=14, oid=991); ball(.018, (s * .096, -.010, .004), yel, (.7, .4, 1.1), seg=10, oid=992); ball(.013, (s * .098, -.004, -.044), blu, seg=10); ball(.008, (s * .098, -.004, -.062), yel, seg=8)
    ball(.017, (0, -.062, -.006), red, (1.25, .9, .85), seg=12); tube([(-.050, -.044, -.036), (-.026, -.058, -.048), (.026, -.058, -.048), (.050, -.044, -.036)], .013, blk, 8, oid=994)
    [box((.0085, .006, .010), (-.036 + i * .0103, -.066 + .0052 * abs(i - 3.5) ** 1.4 * .28, -.041 + abs(i - 3.5) * .0014), wht, .001, oid=993) for i in range(8)]; ball(.014, (0, -.062, -.066), mat('#ff7f8e', .02), (1, .5, 1.3), seg=10)
    tube([(.080 * math.cos(a), -.034 * math.sin(a) - .010, .070 + .012 * math.sin(a)) for a in [pi * i / 10 for i in range(11)]], .008, yel, 8); [ball(.0055, (.078 * math.cos(a), -.034 * math.sin(a) - .019, .070 + .012 * math.sin(a)), (blu, mat('#e2432c', .06))[i % 2], seg=8) for i, a in enumerate([pi * (i + 1) / 8 for i in range(7)])]
    for i, (x, h, t) in enumerate(((0, .098, 0), (-.034, .082, -.30), (.034, .082, .30), (-.064, .058, -.62), (.064, .058, .62))):      # cobras rising from the crown
        c = (grn, blu, blu, grn, grn)[i]
        with at(x, -.006 - .004 * (i == 0), .074, 0, t, 0): tube([(0, .004, 0), (0, -.004, h * .5), (0, .0, h * .8)], [.010, .008, .008], c, 8); ball(.020, (0, -.003, h * .78), c, (1.05, .38, 1.35), seg=12); ball(.012, (0, -.009, h * .74), yel, (.8, .3, 1.5), seg=10); ball(.0095, (0, -.014, h + .010), c, (.9, 1.2, .75), seg=10); [ball(.0028, (s * .005, -.023, h + .013), mat('#fff3b8', 0), seg=6) for s in (-1, 1)]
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
    for s in (-1, 1): box((.022, .008, .19), (s * .12, -.012, .33), mat(INK), 0); box((.022, .05, .008), (s * .12, .006, .425), mat(INK), 0)
    rim = mat('#f0672c', .04); C = Vector((0, -.135, 0)); tube([C + Vector((.094 * math.cos(a), .094 * math.sin(a), 0)) for a in [2 * pi * i / 24 for i in range(24)]], .0062, rim, 6, True); box((.09, .024, .012), (0, -.034, 0), rim, .002)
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
