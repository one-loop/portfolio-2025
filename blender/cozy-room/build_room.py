"""Cozy dusk bedroom, laid out from the reference image. Run: Blender -b --factory-startup --python build_room.py
Every object belongs to a group: N/E/S/W/C (walls and ceiling with whatever hangs on them) or 'core'."""
import sys, os, json; HERE_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE_, '..', 'spiderverse-room'))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from lib import *; import lib
use_art(os.path.join(HERE_, 'art')); random.seed(4); R = random.Random(77)
X0, X1, Y0, Y1 = -1.55, 1.55, -2.0, 1.9; ZL, ZR = 3.25, 2.62     # roof slopes down to the right
zt = lambda x: ZL + (ZR - ZL) * (x - X0) / (X1 - X0)
NAVY, INK, CREAM, WHITE = '#232a55', '#191a38', '#ecd9b0', '#e6e0dc'
OAK, WALNUT, DARK = '#c98144', '#8a4c38', '#2a2f58'
TERRA, RED, TEAL, PINK, YELLOW, ORANGE, BLUE, PURPLE = '#c4603f', '#c8323f', '#2b8a96', '#e0607e', '#eec05a', '#e2783c', '#3a56a8', '#57068c'
wd = lambda a: wood(OAK, a); wn = lambda a: wood(WALNUT, a); dk = lambda a: wood(DARK, a)
wallN = mat('#2f55a4', .20, (2, 2, 2)); wallW = mat('#29488e', .20, (2, 2, 2)); wallE = mat('#33539a', .20, (2, 2, 2)); wallS = mat('#345aa6', .20, (2, 2, 2)); warmwall = mat('#d8ae78', .18, (2, 2, 2))
T = .08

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
    return add(bm, image('spines.png'), smooth=False, **k)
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
        with at(x, y, z + t / 2, 0, pi / 2, r.uniform(-.28, .28)):       # lying flat, spine still facing out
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
    r = random.Random(seed)
    for i in range(n):
        a = i * 2.4 + r.uniform(-.3, .3); k = (i + .5) / n; out = size * spread * k ** .6; hh = size * (1.05 - k * .75) * r.uniform(.8, 1.1); p = Vector((x + out * .55 * math.cos(a), y + out * .55 * math.sin(a), z + hh * .72)); l = size * r.uniform(.34, .52)
        if stems and i % 2 == 0: tube([(x, y, z), (x + (p.x - x) * .4, y + (p.y - y) * .4, z + hh * .5), p], .004 + size * .006, mat('#4b7f48'), 4)
        leaf(p, a, r.uniform(-.15, .75), l, l * w, r.choice(pal), r.uniform(.5, 1.2))
        if fl and i % 3 == 0: flower(p + Vector((0, 0, l * .25)), fl, size * .07)
def vine(p, length, seed=0, out=(0, 0), dens=.021, size=.066, fl=None, sway=.02):
    """Hangs from p; out is the initial push away from the wall."""
    r = random.Random(seed); p = Vector(p); path = [p.copy()]; n = max(3, int(length / .05)); q = p + Vector((out[0], out[1], .015)); path.append(q.copy())
    for i in range(n): q = q + Vector((r.uniform(-sway, sway), r.uniform(-sway, sway) * .5, -.05)); path.append(q.copy())
    tube(path[::2] + ([path[-1]] if len(path) % 2 == 0 else []), .0035, mat('#4b7f48'), 4)
    for i in range(int(length / dens)):
        k = r.uniform(.3, len(path) - 1.01); a = path[int(k)].lerp(path[int(k) + 1], k % 1); l = size * r.uniform(.7, 1.25); leaf(a, r.uniform(-pi, 0) if abs(out[1]) > abs(out[0]) else (r.uniform(-1.4, 1.4) + (pi if out[0] < 0 else 0)), r.uniform(-1.1, .3), l, l * .75, r.choice(LEAF))
        if fl and r.random() < .16: flower(a, fl, .022)

def framed(w, h, x, z, img, rim=DARK, y=0, tilt=0, boost=1.8):
    """Picture on the wall in front of the current origin, facing -y."""
    with at(x, y, z, 0, tilt, 0): box((w + .035, .022, h + .035), (0, 0, 0), mat(rim, .1), 0); card(w, h, (0, -.0135, 0), img if not isinstance(img, str) else image(img), depth=.002, boost=boost)
def mug(x, y, z, c=WHITE): lathe([(0, 0), (.032, 0), (.037, .07), (.032, .07), (.029, .012), (0, .012)], (x, y, z), mat(c), seg=14); tube([(x + .034 + .022 * math.sin(a), y, z + .037 + .021 * math.cos(a)) for a in [i * pi / 5 for i in range(6)]], .0045, mat(c), 5)
def bulb(p, r=.017, seg=8): ball(r, p, glow('fairy', '#ffb060', 3), (1, 1, 1.2), seg=seg, emit='fairy__' + lib._group[-1]); fairy.append(Vector(p))
fairy = []

# ============================================================ shell
floor = bricks('floor', '#b06a58', '#8f5350', '#3c2038', (1, 0), 1.3, .13, .006, .37, .30)
box((X1 - X0 + 2 * T, Y1 - Y0 + 2 * T, .08), ((X0 + X1) / 2, (Y0 + Y1) / 2, -.04), floor, 0, boost=1)
box((X1 - X0 + 2 * T + .03, Y1 - Y0 + 2 * T + .03, .09), ((X0 + X1) / 2, (Y0 + Y1) / 2, -.125), mat('#3b2a4c'), 0, boost=.4)
WX0, WX1, WZ0, WZ1 = -1.12, .66, .90, 2.12; SPLIT = .74
def ngon(pts, y, m, **k): prism(pts, T, (0, y, 0), m, boost=.7, **k)
with group('N'):
    ngon([(X0 - T, 0), (WX0, 0), (WX0, zt(WX0)), (X0 - T, zt(X0 - T))], Y1, wallN, oid=3); ngon([(WX0, 0), (WX1, 0), (WX1, WZ0), (WX0, WZ0)], Y1, wallN, oid=3); ngon([(WX0, WZ1), (WX1, WZ1), (WX1, zt(WX1)), (WX0, zt(WX0))], Y1, wallN, oid=3)
    ngon([(WX1, 0), (SPLIT, 0), (SPLIT, zt(SPLIT)), (WX1, zt(WX1))], Y1, wallN, oid=3); ngon([(SPLIT, 0), (X1 + T, 0), (X1 + T, 2.2), (SPLIT, 2.2)], Y1, warmwall, oid=4); ngon([(SPLIT, 2.2), (X1 + T, 2.2), (X1 + T, zt(X1 + T)), (SPLIT, zt(SPLIT))], Y1, wallN, oid=3)
    box((X1 - X0, .02, .10), (0, Y1 - .01, .05), dk('x'), 0)
with group('W'): box((T, Y1 - Y0, ZL), (X0 - T / 2, (Y0 + Y1) / 2, ZL / 2), wallW, 0, boost=.6); box((.02, Y1 - Y0, .10), (X0 + .01, (Y0 + Y1) / 2, .05), dk('y'), 0)
with group('E'): box((T, Y1 - Y0, ZR), (X1 + T / 2, (Y0 + Y1) / 2, ZR / 2), wallE, 0, boost=.6); box((.02, Y1 - Y0, .10), (X1 - .01, (Y0 + Y1) / 2, .05), dk('y'), 0)
with group('S'): ngon([(X0 - T, 0), (X1 + T, 0), (X1 + T, zt(X1 + T)), (X0 - T, zt(X0 - T))], Y0 - T, wallS); box((X1 - X0, .02, .10), (0, Y0 + .01, .05), dk('x'), 0)
sl = math.atan2(ZR - ZL, X1 - X0); L_ = math.hypot(X1 - X0 + 2 * T, ZR - ZL)
with group('C'):
    with at(0, (Y0 + Y1) / 2, (ZL + ZR) / 2, 0, -sl, 0):
        box((L_, Y1 - Y0 + 2 * T, .06), (0, 0, .03), mat('#27407c', .2), 0, boost=.5)
        for y in (-1.2, .9): box((L_ - .1, .08, .07), (0, y, -.035), wn('x'), .006)
        box((.12, Y1 - Y0, .14), (.10, 0, -.10), wd('y'), .008)

# ============================================================ window
fr = mat('#2b2c4e', .1); wc, ww = (WX0 + WX1) / 2, WX1 - WX0
with group('N'):
    for x, w, dd in ((WX0 + .03, .06, .07), (WX1 - .03, .06, .07), (WX0 + .45, .06, .07), (.10, .035, .05), (WX0 + .45 + .43, .03, .05)): box((w, dd, WZ1 - WZ0), (x, Y1 + .02, (WZ0 + WZ1) / 2), fr, .004)
    for z, h in ((WZ0 + .025, .05), (WZ1 - .025, .05)): box((ww, .07, h), (wc, Y1 + .02, z), fr, .004)
    for z in (WZ0 + .31, WZ0 + .62, WZ0 + .92): box((ww - .45, .045, .03), (wc + .225, Y1 + .02, z), fr, .003)
    box((ww + .14, .17, .04), (wc, Y1 - .055, WZ0 - .02), wd('x'), .006); box((ww + .14, .035, .08), (wc, Y1 - .005, WZ1 + .04), wd('x'), .005)
    for x in (WX0 - .035, WX1 + .035): box((.07, .03, WZ1 - WZ0), (x, Y1 - .005, (WZ0 + WZ1) / 2), wd('z'), .005)
    card(ww + .02, WZ1 - WZ0 + .02, (wc, Y1 + T - .008, (WZ0 + WZ1) / 2), glow('city', '#ffffff', 1.3, 'city_dusk.png'), emit='city__N', depth=.002)
    # sill plants, left one climbs the frame
    z = pot(-.98, 1.80, WZ0, .055, .09); bush(-.98, 1.80, z, 14, .22, .6, 1, fl=PINK); 
    r = random.Random(3)
    for k in range(4):
        path = [Vector((-1.02 + k * .05, 1.80, WZ0 + .08))]
        for i in range(9): path.append(path[-1] + Vector((r.uniform(-.045, .055), r.uniform(-.012, .008), .115)))
        tube(path, .005, mat('#6f7a3e'), 4)
        for q in path[1:]:
            for _ in range(4): l = r.uniform(.08, .15); leaf(q + Vector((r.uniform(-.02, .02), -.01, r.uniform(-.05, .05))), r.uniform(-pi, 0), r.uniform(-.2, .8), l, l * .5, r.choice(LEAF[2:4] + LEAF[:1]))
            if r.random() < .3: flower(q + Vector((0, -.03, 0)), PINK, .022)
    z = pot(-.80, 1.80, WZ0, .04, .07); bush(-.80, 1.80, z, 9, .13, .6, 5)

    # -------------------------------------------------------- ledge above the window
    box((X1 - X0 - .02, .24, .035), (0, Y1 - .12, 2.235), wn('x'), .005)
    for x in (-1.2, -.2, .8): box((.03, .20, .03), (x, Y1 - .10, 2.20), wn('y'), 0)
    ac = mat('#7f88b4', .12); box((.80, .20, .27), (-.72, Y1 - .115, 2.40), ac, .02, seg=2); box((.74, .012, .012), (-.72, Y1 - .216, 2.325), mat(INK), 0); box((.74, .012, .035), (-.72, Y1 - .214, 2.295), mat('#5f689a'), 0)
    with at(-.20, Y1 - .13, 2.253): z = pot(0, 0, 0, .05, .08); bush(0, 0, z, 14, .20, .7, 11)
    vine((-.24, Y1 - .20, 2.33), .32, 21, (0, -.05), fl=None); vine((-.14, Y1 - .20, 2.33), .22, 22, (0, -.05))
    for i, im in enumerate(('print_botanic.png', 'print_subway.png', 'comic2.png')): framed(.085, .11, -.04 + i * .125, 2.32, im, WALNUT if i != 1 else INK, Y1 - .15 + i * .01, boost=2)
    z = pot(.36, Y1 - .13, 2.253, .055, .09, ORANGE); bush(.36, Y1 - .13, z, 12, .22, .8, 12)
    books(.46, Y1 - .11, 2.253, .20, .24, .15, 41)
    z = pot(.78, Y1 - .13, 2.253, .06, .09); bush(.78, Y1 - .13, z, 12, .20, .8, 13)
    for i, (x, l) in enumerate(((.42, .42), (.52, .75), (.58, 1.05), (.64, .88), (.71, .60), (.86, .34))): vine((x, Y1 - .19, 2.32), l, 50 + i, (0, -.055), .017, .078)
    books(.90, Y1 - .11, 2.253, .30, .20, .15, 42)
    # headroom gallery
    P = lambda *a, **k: framed(*a, y=Y1 - .012, **k)
    P(.56, .63, -1.10, 2.86, 'print_street.png', INK); P(.36, .46, -.36, 2.80, 'print_cassette.png', CREAM); P(.13, .17, -.70, 2.96, 'print_botanic.png', WALNUT); P(.13, .17, -.70, 2.70, 'print_subway.png', INK); P(.15, .20, .60, 2.70, 'print_subway.png', CREAM, tilt=.03); P(.11, .13, .98, 2.52, 'print_botanic.png', WALNUT)
    # hanging basket
    hb = Vector((.16, 1.66, 2.62)); [tube([hb + Vector((.09 * math.cos(a), .09 * math.sin(a), 0)), hb + Vector((0, 0, .27))], .003, mat(INK), 4) for a in (0, 2.1, 4.2)]; box((.02, .27, .02), (hb.x, 1.78, hb.z + .27), mat(INK), 0)
    lathe([(0, -.09), (.07, -.07), (.10, 0), (.085, 0), (0, -.02)], hb, wn('x'), seg=12); bush(hb.x, hb.y, hb.z - .02, 26, .26, 1.1, 15, fl=PINK); [vine(hb + Vector((.09 * math.cos(a), .09 * math.sin(a), 0)), l, 70 + i, (.03 * math.cos(a), -.03), .024, .05, PINK) for i, (a, l) in enumerate(((3.4, .30), (4.3, .50), (5.1, .42), (5.9, .34)))]
    # lit corner: prints and the brass wall lamp
    P(.34, .34, 1.17, 1.62, 'print_sun.png', CREAM); P(.15, .19, .90, 2.02, 'print_botanic.png', INK); P(.14, .17, 1.14, 2.02, 'comic0.png', WALNUT); P(.14, .17, 1.35, 2.02, 'comic1.png', INK); P(.12, .12, 1.10, 1.30, mat(CREAM, .1), WALNUT, tilt=.04)
    tube([(.80, Y1, 1.62), (.80, 1.80, 1.66), (.84, 1.72, 1.67), (.90, 1.66, 1.63)], .008, mat('#d69a3e'), 6); cyl(.03, .03, .012, (.80, Y1 - .008, 1.62), mat('#d69a3e'), (pi / 2, 0, 0), 12)
    sc = Vector((.93, 1.63, 1.57)); lathe([(.018, .07), (.03, .06), (.085, -.03), (.079, -.03), (.024, .05)], sc, mat('#e8b04a'), (.35, -.45, 0), 14); ball(.032, sc + Vector((.012, -.012, -.022)), glow('lamps', '#ffe6a8', 5), seg=10, emit='lamps__N')

# ============================================================ bed
bx, by, bw, bl = -.78, .86, .96, 1.92
box((bw, bl, .30), (bx, by, .19), wn('y'), .01)
for i in range(2): box((.02, .86, .22), (bx + bw / 2 + .008, by - .46 + i * .92, .20), wd('y'), .008); cyl(.014, .014, .03, (bx + bw / 2 + .03, by - .46 + i * .92, .21), mat(INK), (0, pi / 2, 0), 8)
box((bw + .06, .045, .78), (bx, Y1 - .13, .49), mat(NAVY, .15), .02, seg=2)
box((bw - .02, bl - .06, .20), (bx, by - .02, .44), mat('#e9d6b4', .12), .045, seg=2)
drape(1.34, 1.18, (bx + .20, by - .36, .64), [((bw, bl, .20), (bx, by, .44), (0, 0, 0)), ((bw + .05, bl, .32), (bx, by, .19), (0, 0, 0)), ((5, 5, .1), (0, 0, -.05), (0, 0, 0))], image('duvet_blue.png'), (0, 0, .10), res=.05, seed=3, thick=.035, stiff=5, crumple=.10, name='duvet', boost=1.1)
drape(.80, .62, (bx + .10, by + .10, .74), [((bw, bl, .28), (bx, by, .47), (0, 0, 0)), ((5, 5, .1), (0, 0, -.05), (0, 0, 0))], mat('#5470b4', .22), (0, 0, -.3), res=.05, frames=45, seed=9, thick=.022, stiff=3, crumple=.12, name='throw')
for w, h, x, y, z, m, ro, s in ((.52, .38, -1.02, 1.52, .66, CREAM, (.55, .05, .12), 1), (.50, .36, -.60, 1.56, .68, YELLOW, (.70, 0, -.12), 5), (.46, .34, -.98, 1.28, .63, '#f0cf86', (.30, .05, -.2), 3), (.32, .32, -.52, 1.33, .67, '#4a66b0', (.55, .1, -.4), 8), (.30, .26, -.40, 1.60, .70, CREAM, (.8, 0, -.5), 11)): pillow(w, h, .085, (x, y, z), mat(m, .14), ro, s, boost=.9)
# a small sleepy plush cat
with at(-.42, 1.10, .70, 0, 0, -.9, 1.05): g = mat('#8f97c4'); ball(.075, (0, 0, .03), g, (1.25, .9, .75), seg=12); ball(.052, (.085, -.01, .055), g, seg=12); [cyl(.020, .002, .035, (.090, s * .030 - .01, .105), g, seg=5) for s in (-1, 1)]; tube([(-.08, 0, .03), (-.13, .04, .02), (-.11, .10, .02), (-.05, .11, .02)], .013, g, 6)
# cabinet at the foot of the bed
cx, cy, cz = -.80, -.32, .70; box((.86, .34, cz), (cx, cy, cz / 2), mat(NAVY, .16), .008); box((.90, .37, .028), (cx, cy, cz + .012), wn('x'), .005)
for s in (-1, 1): box((.40, .014, .58), (cx + s * .21, cy - .172, .36), mat('#2d3568', .14), .006); cyl(.010, .010, .02, (cx + s * .04, cy - .186, .40), mat('#d69a3e'), (pi / 2, 0, 0), 8)
ct = cz + .026; z = stack(-.58, cy, ct, 2, 61, 1.15); mug(-.60, cy, z); stack(-.86, cy + .04, ct, 1, 62, 1.1)
salt = Vector((-1.10, cy, ct)); cyl(.06, .055, .03, salt + Vector((0, 0, .015)), wn('x'), seg=12); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.072)
for v in bm.verts: v.co *= 1 + .22 * noise.noise(v.co * 22); v.co.z *= 1.35
add(bm, glow('bedside', '#ff9a5c', 4), local=L(salt + Vector((0, 0, .115))), smooth=False, emit='bedside__core')

# ============================================================ desk
dx0, dx1, dy0, dy1, dz = -.22, 1.24, 1.17, 1.84, .74; dc, dm = (dx0 + dx1) / 2, (dy0 + dy1) / 2
box((dx1 - dx0, dy1 - dy0, .035), (dc, dm, dz - .017), wd('x'), .006, boost=1.2); box((dx1 - dx0 - .06, .02, .11), (dc, dy0 + .04, dz - .09), wood('#b5652f', 'x'), .004); cyl(.011, .011, .025, (dc - .25, dy0 + .02, dz - .09), mat(INK), (pi / 2, 0, 0), 8)
for x in (dx0 + .025, dx0 + .40, dx1 - .025): box((.03, dy1 - dy0 - .06, dz - .035), (x, dm, (dz - .035) / 2), wn('z'), .003)
box((.36, .58, .022), (dx0 + .21, dm, .36), wn('x'), 0); stack(dx0 + .21, dy0 + .16, .371, 7, 63, .95); stack(dx0 + .22, dy0 + .42, .371, 5, 64)
lathe([(0, 0), (.105, 0), (.135, .23), (.145, .23), (.145, .255), (.12, .255), (.10, .03), (0, .03)], (dx0 + .21, dy0 + .13, 0), mat('#c8584c'), seg=16); [box((.12, .16, .02), (dx0 + .21 + i * .03, dy0 + .13, .235 + i * .01), mat(c), 0, (.5, .1 * i, i)) for i, c in enumerate((WHITE, BLUE))]
for i, (c, h) in enumerate((('#d07a68', .34), ('#b8635c', .30), (WHITE, .24))): box((.075, .24, h), (.30 + i * .085, 1.48, h / 2), mat(c), .004)
# on the desk
z = pot(-.06, 1.62, dz, .055, .085, '#d7b59a'); bush(-.06, 1.62, z, 30, .20, .9, 31, LEAF[2:4] + LEAF[:1], fl=YELLOW); stack(.12, 1.52, dz, 4, 65, .85); mug(-.10, 1.32, dz)
framed(.17, .20, -.10, dz + .15, 'comic2.png', WALNUT, 1.77, boost=2)
box((.13, .04, .10), (.27, 1.58, dz + .05), mat(WHITE), .008); box((.10, .004, .065), (.27, 1.559, dz + .053), mat(INK), 0); 
z = pot(.24, 1.76, dz, .032, .06, PINK); bush(.24, 1.76, z, 8, .12, .6, 33)
framed(.15, .36, .52, dz + .215, 'print_subway.png', CREAM, 1.74, boost=2)
tube([(.36, 1.72, dz + .01), (.36, 1.72, dz + .33), (.34, 1.68, dz + .45), (.29, 1.60, dz + .51), (.23, 1.52, dz + .50), (.20, 1.47, dz + .46)], .009, mat(INK), 6); lathe([(0, 0), (.065, 0), (.06, .016), (0, .02)], (.36, 1.72, dz), mat(INK), seg=14)
dl = Vector((.185, 1.445, dz + .42)); lathe([(.014, .06), (.026, .055), (.062, -.03), (.057, -.03), (.02, .045)], dl, mat('#2c3158'), (.45, .35, 0), 14); ball(.026, dl + Vector((-.004, -.012, -.02)), glow('lamps', '#ffe6a8', 5), seg=10, emit='lamps__core')
for i in range(3): box((.15, .21, .002), (.30 + i * .03, 1.33 + i * .012, dz + .001 + i * .002), mat((CREAM, WHITE, '#cfd8ea')[i], .05), 0, (0, 0, .3 - i * .35))
lathe([(0, 0), (.030, 0), (.030, .085), (.026, .085), (.026, .01), (0, .01)], (.40, 1.50, dz), mat(TEAL), seg=12); [tube([(.40, 1.50, dz + .02), (.40 + .028 * math.cos(i * 1.3), 1.50 + .028 * math.sin(i * 1.3), dz + .15 + .01 * i)], .0035, mat(c), 4) for i, c in enumerate((RED, YELLOW, INK, ORANGE))]
with at(.74, 1.44, dz, 0, 0, -.10):
    al = mat('#5a5f8a'); box((.31, .21, .014), (0, 0, .009), al, .004); box((.27, .095, .002), (0, .03, .017), mat(INK), 0); box((.09, .055, .002), (0, -.065, .017), mat('#7a80a8'), 0)
    with at(0, .105, .015, -.28): box((.31, .009, .205), (0, 0, .1025), al, .003); card(.288, .18, (0, -.0052, .105), glow('screen', '#ffffff', 1.2, 'screen_laptop.png'), depth=.0004, emit='screen__core')
with at(.98, 1.62, dz): [box((.012, .22, .24), (i * .075, 0, .12), wd('z'), .002) for i in range(4)]; box((.24, .22, .012), (.1125, 0, .006), wd('x'), 0)
for i in range(3): books(.992 + i * .075, 1.62, dz + .012, .058, .26, .18, 90 + i)
framed(.13, .16, 1.17, dz + .10, 'poster_nyc.png', TEAL, 1.44, boost=2.2)
def gamepad(x, y, z, c, rz=0):
    with at(x, y, z, 0, 0, rz):
        m = mat(c, .08); box((.10, .058, .028), (0, 0, .024), m, .012, seg=2, oid=900)
        for s in (-1, 1): ball(.027, (s * .054, -.020, .022), m, (.95, 1.7, .72), (0, 0, s * .32), 10, oid=900); ball(.026, (s * .048, .012, .024), m, (1, 1, .62), seg=10, oid=900); cyl(.010, .010, .016, (s * .022, -.014, .044), mat(INK), seg=8)
        for k, col in enumerate((YELLOW, PINK, TEAL, BLUE)): a = k * pi / 2; box((.009, .009, .006), (.050 + .011 * math.cos(a), .012 + .011 * math.sin(a), .041), mat(col, 0), 0)
gamepad(.98, 1.28, dz, WHITE, .5)
def headphones(x, y, z, rz=0, s=1, c=PURPLE, **kw):
    with at(x, y, z, 0, 0, rz, s):
        tube([(.082 * math.cos(a), 0, .10 + .092 * math.sin(a)) for a in [pi * i / 10 for i in range(11)]], [.008 + .005 * math.sin(pi * i / 10) for i in range(11)], mat(c), 6)
        for q in (-1, 1): cyl(.038, .034, .03, (q * .083, 0, .075), mat(c), (0, q * pi / 2, 0), 14); cyl(.036, .036, .018, (q * .066, 0, .075), mat(INK), (0, pi / 2, 0), 14)
tube([(dx1 - .02, dy0 + .02, dz - .10), (dx1 - .02, dy0 - .05, dz - .10), (dx1 - .02, dy0 - .06, dz - .08)], .006, mat(INK), 5); headphones(dx1 - .02, dy0 - .035, dz - .275, 0, .95)

# chair: bent-wood seat and back on an office base
with at(.62, .80, 0, 0, 0, .28):
    b = mat(INK, .1); wdc = wood('#dc9550', 'x')
    for i in range(5): a = i * 2 * pi / 5 + .3; box((.24, .038, .03), (.12 * math.cos(a), .12 * math.sin(a), .075), mat('#b9a7a8'), 0, (0, .08, a)); cyl(.025, .025, .03, (.235 * math.cos(a), .235 * math.sin(a), .026), b, (pi / 2, 0, a), 10)
    cyl(.022, .022, .30, (0, 0, .24), b, seg=10); box((.18, .20, .025), (0, 0, .40), b, 0)
    sheet(lambda u, v: ((u - .5) * .43 * (1 - .10 * (2 * v - 1) ** 2), (v - .5) * .42, .425 + .05 * (2 * u - 1) ** 2 * .5 + .02 * (v < .15)), 8, 5, wdc, .018)
    sheet(lambda u, v: ((u - .5) * .42 * (1 - .12 * (2 * v - 1) ** 4), -.215 + .06 * (2 * u - 1) ** 2, .66 + .25 * v), 8, 4, wdc, .016)
    for s in (-1, 1): tube([(s * .10, -.05, .40), (s * .13, -.20, .42), (s * .14, -.215, .55), (s * .14, -.215, .84)], .011, b, 6)

# ============================================================ west wall: a wall of books
with group('W'):
    y0, y1, d, h = -.06, 1.86, .245, 2.98; xs = X0 + d / 2 + .003; lv = [.06, .42, .78, 1.12, 1.46, 1.80, 2.16, 2.54]
    for y in (y0, (y0 + y1) / 2, y1): box((d, .026, h), (xs, y, h / 2), wd('z'), .003)
    for z in lv + [h - .013]: box((d, y1 - y0, .024), (xs, (y0 + y1) / 2, z), wd('y'), .003)
    box((.01, y1 - y0, h), (X0 + .006, (y0 + y1) / 2, h / 2), mat('#2b2550', .2), 0, boost=.5); bay = (y1 - y0) / 2; n = 0
    for b in (0, 1):
        for i, z in enumerate(lv[2:]):
            ya = y0 + b * bay + .022; n += 1; gap = i in (2, 4) if b else i in (1, 3, 5)
            with at(xs - .01, ya, z + .012, 0, 0, pi / 2):
                books(0, 0, 0, bay - .05 - (.26 if gap else 0), .27 if i > 3 else .25, .17, 100 + n)
                if gap:
                    xx = bay - .16; k = (i + b * 2) % 4
                    if k == 0: q = pot(xx, -.02, 0, .05, .08); bush(xx, -.02, q, 12, .17, .8, 200 + n)
                    if k == 1: stack(xx, 0, 0, 4, 201 + n, .85)
                    if k == 2: framed(.12, .15, xx, .095, 'print_botanic.png', WALNUT, -.03, boost=2)
                    if k == 3: q = pot(xx, -.04, 0, .05, .08, ORANGE); bush(xx, -.04, q, 10, .16, .8, 202 + n); vine((xx, -.11, .10), .34, 203 + n, (0, -.05), size=.05)
    with at(xs, y1 - .16, h, 0, 0, pi / 2): q = pot(0, 0, 0, .06, .09); bush(0, 0, q, 12, .20, .8, 210)
    with at(xs, y0 + .3, h, 0, 0, pi / 2): stack(0, 0, 0, 3, 211); 
    for i, (yy, l) in enumerate(((1.60, .7), (1.45, .45), (.02, .60), (.12, .38))): vine((X0 + d + .01, yy, h + .02), l, 220 + i, (.04, 0), size=.072)
    # gallery in front of the shelves
    with at(X0, 0, 0, 0, 0, pi / 2):
        P = lambda *a, **k: framed(*a, y=-.012, **k)
        P(.44, .58, -.62, 2.50, 'print_cassette.png', CREAM); P(.28, .36, -1.10, 2.62, 'print_botanic.png', WALNUT); P(.40, .60, -.62, 1.72, 'poster_smash.png', INK); P(.26, .34, -1.12, 2.10, 'print_subway.png', CREAM)
        box((1.2, .16, .025), (-1.0, -.08, 2.08 - .25 + .28), wd('x'), .003) if False else None
    # ladder shelf
    lx, ly = -1.30, -1.32
    for s in (-1, 1): tube([(X0 + .03, ly + s * .27, 1.86), (X0 + .47, ly + s * .27, 0)], .018, wd('z'), 6); box((.03, .03, 1.86), (X0 + .03, ly + s * .27, .93), wd('z'), 0)
    for i, z in enumerate((.32, .74, 1.14, 1.52)):
        dp = .44 - z * .19; box((dp, .54, .022), (X0 + .02 + dp / 2, ly, z), wd('y'), .003)
        with at(X0 + .03 + dp / 2, ly - .25, z + .011, 0, 0, pi / 2):
            if i == 0: books(0, .02, 0, .30, .26, .18, 301); framed(.13, .18, .40, .10, 'print_botanic.png', INK, -.05, boost=2)
            if i == 1: q = pot(.12, -.04, 0, .055, .09); bush(.12, -.04, q, 12, .24, .7, 302, w=.32); stack(.36, 0, 0, 4, 303, .9)
            if i == 2: stack(.13, 0, 0, 5, 304, .9); books(.27, .02, 0, .22, .23, .15, 305)
            if i == 3: q = pot(.12, 0, 0, .05, .08, ORANGE); bush(.12, 0, q, 12, .18, .8, 306); books(.24, .01, 0, .25, .21, .13, 307)
    vine((X0 + .30, ly + .12, 1.55), .50, 310, (.04, 0), size=.06)

# ============================================================ east wall: dark shelf, wall shelves, lanterns
with group('E'):
    ex, ey0, ey1, eh, ed = X1 - .165, -1.22, -.42, 1.92, .31; em = (ey0 + ey1) / 2
    for y in (ey0, ey1): box((ed, .026, eh), (ex, y, eh / 2), dk('z'), .003)
    el = [.06, .44, .80, 1.16, 1.52]; [box((ed, ey1 - ey0, .024), (ex, em, z), dk('y'), .003) for z in el]; box((ed + .03, ey1 - ey0 + .05, .03), (ex, em, eh), wd('y'), .004); box((.01, ey1 - ey0, eh), (X1 - .006, em, eh / 2), mat(INK), 0, boost=.5)
    for i, z in enumerate(el):
        with at(ex, ey1 - .02, z + .012, 0, 0, -pi / 2):
            if i == 0: box((.32, .24, .24), (.19, 0, .12), mat('#46548e'), .01); books(.38, 0, 0, .36, .28, .2, 400)
            if i == 1: books(0, 0, 0, .46, .28, .2, 401); stack(.62, 0, 0, 5, 402)
            if i == 2: stack(.15, 0, 0, 5, 403); books(.32, 0, 0, .42, .27, .2, 404)
            if i == 3: books(0, 0, 0, .30, .27, .2, 405); box((.26, .22, .19), (.52, 0, .095), mat('#7b4a62'), .01)
            if i == 4: books(0, 0, 0, .74, .30, .2, 406)
    z = stack(ex - .02, ey0 + .20, eh + .015, 3, 410, 1.1); box((.27, .34, .15), (ex, ey1 - .26, eh + .09), mat('#8a7a94'), .008); q = pot(ex, ey1 - .26, eh + .165, .125, .20, '#7680b4', 16)
    r = random.Random(12)
    for i in range(20): a = i * 2.4; k = (i + 1) / 20; p = Vector((ex - .03 + .10 * k * math.cos(a), ey1 - .26 + .20 * k * math.sin(a), q + .05 + .20 * (1 - k))); l = r.uniform(.20, .32); tube([(ex, ey1 - .26, q), p], .006, mat('#4b7f48'), 4); leaf(p, a if math.cos(a) < .35 else pi - a, r.uniform(-.2, .35), l, l * .72, r.choice(LEAF[:2] + LEAF[3:4]), 1.1)
    # low cabinet with a globe and records
    box((.27, .95, .82), (X1 - .137, .64, .41), wn('y'), .008); [box((.014, .45, .36), (X1 - .279, .64 + s * .235, .22 + t * .38), wd('y'), .006) for s in (-1, 1) for t in (0, 1)]
    with at(X1 - .14, 1.10, .822, 0, 0, -pi / 2): stack(.13, 0, 0, 6, 420); books(.27, .02, 0, .22, .26, .18, 421)
    gx, gy, gz = X1 - .14, .30, .82; lathe([(0, 0), (.065, 0), (.06, .016), (.014, .03), (.012, .05), (0, .05)], (gx, gy, gz), wn('x'), seg=14); tube([(gx, gy + .118 * math.cos(a), gz + .17 + .118 * math.sin(a)) for a in [-pi * .5 + pi * i / 9 + .35 for i in range(10)]], .005, mat('#d69a3e'), 5)
    bm = bmesh.new(); uv = [bm.loops.layers.uv.new(n) for n in ('atlas', 'img')][1]; U, V_ = 18, 10; pts = [[bm.verts.new((.105 * math.sin(pi * j / V_) * math.cos(2 * pi * i / U), .105 * math.sin(pi * j / V_) * math.sin(2 * pi * i / U), -.105 * math.cos(pi * j / V_))) for j in range(V_ + 1)] for i in range(U + 1)]
    for i in range(U):
        for j in range(V_):
            idx = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; f = bm.faces.new([pts[a][b] for a, b in idx])
            for lp, (a, b) in zip(f.loops, idx): lp[uv].uv = (a / U, b / V_)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); add(bm, image('globe.png'), local=L((gx, gy, gz + .17), (0, .3, .6)), boost=2)
    # stepped wall shelves
    for i, (z, a, b) in enumerate(((1.36, .35, 1.75), (1.72, .55, 1.80), (2.08, .30, 1.70))):
        box((.17, b - a, .024), (X1 - .085, (a + b) / 2, z), wd('y'), .003)
        with at(X1 - .085, b - .02, z + .012, 0, 0, -pi / 2):
            w = b - a
            if i == 0: books(0, .01, 0, .42, .25, .13, 430); stack(.58, 0, 0, 5, 431, .8); q = pot(.82, 0, 0, .05, .08); bush(.82, 0, q, 12, .19, .8, 432); framed(.13, .17, 1.05, .10, 'comic1.png', INK, -.02, boost=2)
            if i == 1: stack(.13, 0, 0, 4, 433, .8); q = pot(.36, 0, 0, .05, .08, ORANGE); bush(.36, 0, q, 12, .18, .8, 434); books(.50, .01, 0, .36, .24, .13, 435); books(.98, .01, 0, .22, .22, .13, 436)
            if i == 2: books(0, .01, 0, .50, .27, .13, 437); q = pot(.64, 0, 0, .055, .09); bush(.64, 0, q, 14, .2, .8, 438); books(.78, .01, 0, .40, .25, .13, 439)
    for i, (y, z, l, f) in enumerate(((1.38, 1.80, .42, None), (.98, 2.17, .62, PINK), (1.08, 2.17, .85, PINK), (.90, 2.17, .40, None), (.86, 1.45, .40, None), (.34, 2.10, .55, None), (1.68, 2.10, .60, None))): vine((X1 - .165, y, z), l, 440 + i, (-.045, 0), size=.072, fl=f)
    for y, z in ((1.50, 1.98), (.62, 1.98), (1.20, 1.26)):    # paper lanterns under the shelves
        tube([(X1 - .13, y, z + .10), (X1 - .13, y, z + .04)], .002, mat(INK), 3); box((.055, .055, .010), (X1 - .13, y, z + .042), mat(INK), 0); box((.055, .055, .010), (X1 - .13, y, z - .042), mat(INK), 0); box((.046, .046, .075), (X1 - .13, y, z), glow('fairy', '#ffb060', 3), 0, emit='fairy__E'); fairy.append(Vector((X1 - .19, y, z)))
    with at(X1, 0, 0, 0, 0, -pi / 2): P = lambda *a, **k: framed(*a, y=-.012, **k); P(.34, .48, .06, 1.86, 'poster_nyc.png', INK); P(.24, .32, .06, 1.38, 'print_botanic.png', WALNUT); P(.42, .56, 1.60, 1.70, 'poster_goal.png', INK)

# ============================================================ south wall: door, wardrobe, sports corner
with group('S'):
    with at(0, Y0, 0, 0, 0, pi):   # facing +y; local x runs right to left
        P = lambda *a, **k: framed(*a, y=-.012, **k)
        box((.82, .04, 2.02), (-.72, -.015, 1.01), mat('#c9a27a', .12), .006); [box((.30, .012, h), (-.72 + s * .19, -.040, z), mat('#b98d68', .12), .008) for s in (-1, 1) for h, z in ((.70, .52), (.86, 1.42))]
        for x in (-1.16, -.28): box((.07, .05, 2.08), (x, -.018, 1.04), wn('z'), .004)
        box((.95, .05, .07), (-.72, -.018, 2.075), wn('x'), .004); ball(.026, (-.40, -.075, 1.0), mat('#d69a3e'), seg=10)
        with at(-.72, -.02, 2.34): prism([(-.42, -.16), (.42, 0), (-.42, .16)], .006, (0, 0, 0), image('pennant.png'), img=True, boost=2)
        # wardrobe
        box((.80, .36, 2.05), (1.08, -.185, 1.025), dk('z'), .008); [box((.375, .016, 1.90), (1.08 + s * .195, -.372, 1.05), wood('#3a4478', 'z'), .006) for s in (-1, 1)]; [cyl(.007, .007, .14, (1.08 + s * .03, -.395, 1.05), mat('#d69a3e'), seg=8) for s in (-1, 1)]
        box((.40, .28, .20), (.94, -.18, 2.16), mat('#7b4a62'), .01); stack(1.32, -.18, 2.055, 4, 500)
        # hooks with jackets
        box((.50, .025, .07), (.20, -.012, 1.74), wd('x'), .004)
        for i, (x, c, l) in enumerate(((.04, '#b8463f', .78), (.34, '#4b7a64', .70))): cyl(.008, .008, .05, (x, -.045, 1.74), mat(INK), (pi / 2, 0, 0), 6); prism([(-.05, 0), (-.15, -.07), (-.19, -.46), (-.13, -.47), (-.115, -.22), (-.13, -l), (.13, -l), (.115, -.22), (.13, -.47), (.19, -.46), (.15, -.07), (.05, 0)], .06, (x, -.10, 1.74), mat(c, .24, (8, 8, 1.5)), bevel=.012)
        P(.30, .40, .20, 2.18, 'print_street.png', INK)
        def racket(c, g):
            ox, oz = .098, .128; tube([(ox * math.sin(a), 0, .53 + oz * math.cos(a)) for a in [2 * pi * i / 24 for i in range(24)]], .0065, mat(c, .05), 5, True)
            for i in range(-4, 5): x = i * .021; h = oz * math.sqrt(max(0, 1 - (x / ox) ** 2)); box((.0024, .0024, 2 * h), (x, 0, .53), mat(WHITE, 0), 0, oid=NO_INK, boost=4)
            for i in range(-5, 6): zz = i * .0225; w = ox * math.sqrt(max(0, 1 - (zz / oz) ** 2)); box((2 * w, .0024, .0024), (0, 0, .53 + zz), mat(WHITE, 0), 0, oid=NO_INK, boost=4)
            cyl(.0048, .0048, .25, (0, 0, .285), mat(INK), seg=6); cyl(.0145, .0135, .17, (0, 0, .085), mat(g, .2, (3, 3, 30)), seg=8)
        for c, g, t, o in ((PINK, WHITE, .42, -.03), (YELLOW, INK, -.42, -.055)):
            with at(.56, o, 1.36, 0, t, 0, 1.1):
                with at(0, 0, -.38): racket(c, g)

# ============================================================ floor
with at(.34, -.42, .008, 0, 0, .03): sheet(lambda u, v: ((u - .5) * 1.08, (v - .5) * 1.60, .004 * math.sin(u * 9) * math.sin(v * 11)), 6, 8, image('rug_red.png'), .008, name='rug', boost=1.5)
z = pot(-.86, -1.02, 0, .19, .27, '#b9583f', 18); bush(-.86, -1.02, z - .02, 62, .58, 1.0, 81, LEAF + ['#c2c85a'], fl='#dfe4ff', w=.68)
stack(-.12, .28, 0, 4, 82, 1.1); stack(.02, -.10, .0, 2, 83, 1.1)
with at(-.38, -1.42, .012, 0, 0, .5): stack(0, 0, 0, 1, 84, 1.3); card(.21, .28, (0, 0, .046), image('comic0.png'), (-pi / 2, 0, .1), boost=2, depth=.004)
gamepad(.30, -.98, .02, INK, .7); tube([(.33, -.94, .03), (.50, -.80, .025), (.80, -.86, .02), (1.02, -.4, .012), (1.10, .3, .010), (1.2, 1.2, .012)], .004, mat(INK), 4)
# stool with books, closed laptop
sx, sy = .98, .10
for i in range(4): a = pi / 4 + i * pi / 2; tube([(sx + .10 * math.cos(a), sy + .10 * math.sin(a), .58), (sx + .19 * math.cos(a), sy + .19 * math.sin(a), 0)], .014, dk('z'), 6)
box((.32, .32, .035), (sx, sy, .595), wd('x'), .012); z = stack(sx, sy, .612, 3, 85, 1.15); box((.31, .22, .018), (sx, sy, z + .009), mat('#c9b8b0'), .006, (0, 0, .12))
# waste bin / storage tub, football, shuttle tube
box((.30, .26, .34), (.98, -1.02, .17), mat('#6d78a6'), .02, taper=1.10); box((.34, .30, .03), (.98, -1.02, .345), mat('#8f9ac6'), .008); [box((.03, .20, .24), (.90 + i * .05, -1.02, .30), mat(c), 0, (.1, .1 * i - .1, 0)) for i, c in enumerate((RED, INK, YELLOW, TEAL))]
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); bmesh.ops.bevel(bm, geom=bm.verts[:], offset=1.05146 / 3, segments=1, affect='VERTICES', profile=.5); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3)
for five, c in ((True, INK), (False, WHITE)):
    b2 = bmesh.new()
    for f in bm.faces:
        if (len(f.verts) == 5) != five: continue
        cen = f.calc_center_median(); vs = [v.co.copy() for v in f.verts]; c0 = b2.verts.new(cen.normalized() * .108); m1 = [b2.verts.new(cen.lerp(v, .55).normalized() * .1075) for v in vs]; m2 = [b2.verts.new(cen.lerp(v, .97).normalized() * .1055) for v in vs]; n_ = len(vs)
        for i in range(n_): j = (i + 1) % n_; b2.faces.new([c0, m1[i], m1[j]]); b2.faces.new([m1[i], m2[i], m2[j], m1[j]])
    bmesh.ops.recalc_face_normals(b2, faces=b2.faces); add(b2, mat(c, .08), local=L((.45, -1.55, .108), (.5, .3, .8)), oid=880 + five)
bm.free(); ball(.104, (.45, -1.55, .108), mat('#4a4264'), seg=14, oid=882)
cyl(.034, .034, .38, (-.02, -1.72, .034), mat(TEAL), (pi / 2, 0, 1.2), 12); cyl(.036, .036, .03, (-.02 + .18 * math.sin(1.2), -1.72 - .18 * math.cos(1.2), .034), mat(WHITE), (pi / 2, 0, 1.2), 12)
# slippers by the bed
for i in (0, 1):
    with at(-.10 + i * .12, .62, 0, 0, 0, .1 - i * .25): ball(.05, (0, 0, .012), mat('#d98f86'), (.85, 2.1, .30), seg=10); sheet(lambda u, v: (.043 * math.cos(pi * u), .02 + v * .07, .012 + .05 * math.sin(pi * u) * (1 - .3 * v)), 6, 2, mat('#e9b3a4'), .006)

# ============================================================ fairy lights along the walls
def garland(a, b, sags, depth, n, grp):
    a, b = Vector(a), Vector(b)
    with group(grp):
        path = [a.lerp(b, i / (sags * 6)) - Vector((0, 0, depth * abs(math.sin(pi * i / 6)))) for i in range(sags * 6 + 1)]; tube(path, .003, mat(INK), 4)
        for i in range(n): k = (i + .5) / n * (len(path) - 1); bulb(path[int(k)].lerp(path[min(len(path) - 1, int(k) + 1)], k % 1) - Vector((0, 0, .025)))
garland((X0 + .06, Y1 - .04, ZL - .10), (X1 - .04, Y1 - .04, ZR - .06), 4, .07, 13, 'N'); garland((X1 - .03, Y1 - .05, ZR - .06), (X1 - .03, Y0 + .1, ZR - .06), 4, .09, 13, 'E'); garland((X1 - .05, Y0 + .04, ZR - .06), (X0 + .9, Y0 + .04, ZL - .24), 3, .08, 9, 'S')

# ============================================================ lights
def light(name, kind, loc, energy, color, grp_, size=.1, aim=None, sy=None, cone=2.):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = color
    if kind == 'AREA': l.shape = 'RECTANGLE'; l.size = size; l.size_y = sy or size
    else: l.shadow_soft_size = size
    if kind == 'SPOT': l.spot_size = cone; l.spot_blend = .6
    o = bpy.data.objects.new(name, l); o.location = loc; o['group'] = grp_; bpy.context.scene.collection.objects.link(o)
    if aim: o.rotation_euler = Vector(aim).to_track_quat('-Z', 'Y').to_euler()
Wn = (1, 1, 1)
light('dusk', 'AREA', (wc, Y1 - .03, (WZ0 + WZ1) / 2), 26, (.66, .52, 1), 'base', ww - .1, (0, -1, -.12), WZ1 - WZ0 - .1); light('glowband', 'AREA', (wc, Y1 - .03, WZ0 + .3), 9, (1, .48, .40), 'base', ww - .1, (.1, -1, -.35), .4)
light('viewer', 'AREA', (.1, Y0 + .25, 2.3), 17, (.36, .46, 1), 'base', 1.8, (0, 1, -.45), 1.0)
light('sconce', 'SPOT', sc + Vector((.03, -.04, -.05)), 36, Wn, 'lamps', .03, (.12, -.10, -1), cone=2.6); light('sconce2', 'POINT', sc + Vector((.03, -.07, -.06)), 7, Wn, 'lamps', .04)
light('gooseneck', 'SPOT', dl + Vector((-.01, -.03, -.05)), 26, Wn, 'lamps', .03, (-.55, -.25, -1), cone=2.7); light('gooseneck2', 'POINT', dl + Vector((-.03, -.05, -.06)), 5, Wn, 'lamps', .04)
for i, p in enumerate(fairy): light(f'f{i}', 'POINT', p + Vector((-.05 if p.x > 1.4 else 0, -.05 if p.y > 1.7 else (.05 if p.y < -1.8 else 0), -.01)), .75, Wn, 'fairy', .025)
light('salt', 'POINT', salt + Vector((0, 0, .115)), 7, Wn, 'bedside', .07); light('hearth', 'POINT', (-.1, -.6, 1.5), 9, Wn, 'bedside', .3)   # soft bounce so the front of the room feels lived in
w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam
bpy.context.scene['walls'] = json.dumps({'N': [0, 1, Y1], 'E': [1, 0, X1], 'S': [0, -1, -Y0], 'W': [-1, 0, -X0], 'C': [ZL, (ZR - ZL) / (X1 - X0), X0]})
for k, v in emissive.items():
    for o in v: o['emit'] = k
tris = {}
for o in objs: tris[o['grp']] = tris.get(o['grp'], 0) + sum(len(p.vertices) - 2 for p in o.data.polygons)
print('@@ objects', len(objs), 'tris', sum(tris.values()), tris); print('@@ heaviest', [(o.name, len(o.data.polygons)) for o in sorted(objs, key=lambda o: -len(o.data.polygons))[:6]])
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE_, 'room.blend'))
