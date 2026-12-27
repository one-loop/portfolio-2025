"""Reusable furniture and objects for the room. Everything is drawn at the current origin of lib.at()."""
from lib import *; import lib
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
def cat():
    """Tabby asleep in a curl, nose towards -y."""
    o, cr, st = '#e39244', '#f7e3c0', '#b9622c'; m = mat(o, .12)
    with breathe(lambda p: p.z / .16):
        ball(.135, (0, .02, .072), m, (1.18, .98, .60), seg=20, oid=970); ball(.075, (.085, .055, .070), m, (1, 1.05, .80), seg=14, oid=970); [tube([(x + .10 * math.sin(t) * .35, .02 + .118 * math.sin(t) * (1 - abs(x) * 1.6), .078 + .080 * math.cos(t) * (1 - abs(x) * 1.4)) for t in [-.95 + i * .32 for i in range(7)]], .0068, mat(st), 5) for x in (-.075, -.025, .030, .08)]
    ball(.062, (-.095, -.082, .060), m, (1.06, .95, .86), seg=16, oid=971); ball(.026, (-.108, -.132, .046), mat(cr), (1.15, .8, .75), seg=10, oid=971); ball(.007, (-.110, -.154, .053), mat('#c25a6a'), seg=6)
    for s in (-1, 1): cyl(.024, .003, .042, (-.095 + s * .034, -.066, .118), m, (0, s * .18, 0), 5, oid=971); tube([(-.101 + s * .027 + q * .011, -.1355 + abs(q) * .002, .068 - .005 * (1 - q * q)) for q in (-1, -.5, 0, .5, 1)], .0024, mat(INK, 0), 4); ball(.024, (-.035 + s * .035 - .02, -.130, .020), mat(cr), (1, 1.35, .75), seg=10)
    [tube([(-.095 + q * .018, -.105, .113 - abs(q) * .003), (-.095 + q * .015, -.080, .116)], .004, mat(st), 4) for q in (-1, 0, 1)]
    tube([(.13, .08, .035), (.185, .0, .028), (.155, -.085, .026), (.07, -.128, .026), (.0, -.150, .026)], [.024, .024, .022, .020, .012], m, 8)
def suitcase(): box((.52, .17, .36), (0, 0, .20), mat(WALNUT, .15), .022, seg=2); card(.50, .34, (0, -.0865, .20), pic('stickers'), depth=.001); [box((.030, .176, .366), (x, 0, .20), mat('#d9a05a'), .003) for x in (-.262, .262)]; tube([(-.06, 0, .385), (-.055, 0, .415), (.055, 0, .415), (.06, 0, .385)], .009, mat(INK), 6); [box((.03, .012, .03), (x, -.088, .345), mat(BRASS), .003) for x in (-.15, .15)]
def pizza(): box((.34, .34, .035), (0, 0, .018), mat('#d9b384', .08), 0); 
def beanbag(c):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=1)
    for v in bm.verts:
        x, y, z = v.co; a = math.atan2(y, x); q = (z + 1) / 2; r = (1 - q ** 2.4 * .62) * (1 + .035 * math.cos(a * 6) * (1 - q)); back = max(0, y) * q; v.co = Vector((x * .43 * r, y * .42 * r + back * .10, .02 + .40 * q ** .8 + back * .28 - .10 * math.exp(-((x * x + (y + .15) ** 2) / .14)) * (z > 0)))
        v.co += v.normal * .016 * noise.noise(v.co * 6)
    add(bm, mat(c, .18)); 
def tv():
    """Small tube television, front on y = 0 facing -y."""
    c = mat('#b8483f', .10); w, h = .46, .38
    with at(0, 0, h / 2 + .02):
        bezel(w, h, .325, .262, .022, .030, .05, c, oid=955); loft([[(x * w / 2 * s, y, z * h / 2 * s) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, s in ((.05, 1), (.17, .97), (.30, .60), (.34, .55))], c, smooth=False, oid=955); sheet(lambda u, v: ((u - .5) * .312, .029 - .020 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2), .022 + (v - .5) * .248), 8, 8, glow('tv', '#ffcf80', 1.2), emit='tv__core')
        [cyl(.017, .015, .018, (.196, -.006, .10 - i * .05), mat(CREAM), (pi / 2, 0, 0), 12) for i in range(2)]; [box((.032, .003, .004), (.196, -.001, -.02 - i * .012), mat(INK), 0) for i in range(6)]; box((.10, .004, .012), (-.10, -.001, -.152), mat(CREAM), 0)
    [tube([(0, .17, h + .015), (s * .16, .19, h + .27)], .0035, mat('#d9dce8'), 4) for s in (-1, 1)]; ball(.028, (0, .17, h + .015), mat(INK), (1.3, 1, .7), seg=10); [box((.05, .20, .02), (s * .15, .14, .010), mat(INK), 0) for s in (-1, 1)]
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
