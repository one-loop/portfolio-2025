"""Rainy dusk bedroom for the home page, 3.1 x 3.9 m, laid out after the reference image. Run: Blender -b --factory-startup --python build_room.py
Every object belongs to a group: N/E/S/W/C (walls and ceiling with whatever hangs on them) or 'core'.
Pictures come from art/atlas.png (make_art.py); objects are in props.py."""
import sys, os, json; HERE_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE_)
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from props import *; import lib
random.seed(4)
X0, X1, Y0, Y1 = -1.55, 1.55, -2.0, 1.9; ZL, ZR = 3.25, 2.62     # roof slopes down to the right
zt = lambda x: ZL + (ZR - ZL) * (x - X0) / (X1 - X0)
wallN = mat('#2b4e9c', .22, (2, 2, 2)); wallW = mat('#264388', .22, (2, 2, 2)); wallE = mat('#2f4f98', .22, (2, 2, 2)); wallS = mat('#3056a2', .20, (2, 2, 2)); warmwall = mat('#dcb27a', .13, (2, 2, 2))
T = .08; hot = {}      # hot: things that can be clicked -> box and camera
def spot(name, lo, hi, cam=None, look=None): hot[name] = dict(lo=lo, hi=hi, cam=cam, look=look)

# ============================================================ shell
floor = bricks('floor', '#b06a58', '#8b4e4e', '#3a1e38', (1, 0), 1.3, .13, .006, .37, .32)
box((X1 - X0 + 2 * T, Y1 - Y0 + 2 * T, .08), ((X0 + X1) / 2, (Y0 + Y1) / 2, -.04), floor, 0, boost=1)
box((X1 - X0 + 2 * T + .03, Y1 - Y0 + 2 * T + .03, .09), ((X0 + X1) / 2, (Y0 + Y1) / 2, -.125), mat('#3b2a4c'), 0, boost=.4)
WX0, WX1, WZ0, WZ1 = -1.12, .66, .90, 2.12; SPLIT = .74
def ngon(pts, y, m, **k): prism(pts, T, (0, y, 0), m, **{'boost': .7, **k})
with group('N'):
    ngon([(X0 - T, 0), (WX0, 0), (WX0, zt(WX0)), (X0 - T, zt(X0 - T))], Y1, wallN, oid=3); ngon([(WX0, 0), (WX1, 0), (WX1, WZ0), (WX0, WZ0)], Y1, wallN, oid=3); ngon([(WX0, WZ1), (WX1, WZ1), (WX1, zt(WX1)), (WX0, zt(WX0))], Y1, wallN, oid=3)
    ngon([(WX1, 0), (SPLIT, 0), (SPLIT, zt(SPLIT)), (WX1, zt(WX1))], Y1, wallN, oid=3); ngon([(SPLIT, 0), (X1 + T, 0), (X1 + T, 2.2), (SPLIT, 2.2)], Y1, warmwall, oid=4); ngon([(SPLIT, 2.2), (X1 + T, 2.2), (X1 + T, zt(X1 + T)), (SPLIT, zt(SPLIT))], Y1, wallN, oid=3)
    box((X1 - X0, .02, .10), (0, Y1 - .01, .05), dk('x'), 0)
with group('W'): box((T, Y1 - Y0, ZL), (X0 - T / 2, (Y0 + Y1) / 2, ZL / 2), wallW, 0, boost=.6); box((.02, Y1 - Y0, .10), (X0 + .01, (Y0 + Y1) / 2, .05), dk('y'), 0)
with group('E'): box((T, Y1 - Y0, ZR), (X1 + T / 2, (Y0 + Y1) / 2, ZR / 2), wallE, 0, boost=.6); box((.02, Y1 - Y0, .10), (X1 - .01, (Y0 + Y1) / 2, .05), dk('y'), 0)
DX = .66      # middle of the door in the south wall
with group('S'):
    with at(0, Y0, 0, 0, 0, pi):      # local x runs right to left
        zs = lambda x: zt(-x); prism([(-X1 - T, 0), (-X0 + T, 0), (-X0 + T, zs(-X0 + T)), (-X1 - T, zs(-X1 - T))], T, (0, 0, 0), wallS, boost=.7)
        for a, b in ((-X1, -DX - .39), (-DX + .39, -X0)): box((b - a, .02, .10), ((a + b) / 2, -.01, .05), dk('x'), 0)
sl = math.atan2(ZR - ZL, X1 - X0); L_ = math.hypot(X1 - X0 + 2 * T, ZR - ZL)
with group('C'):
    with at(0, (Y0 + Y1) / 2, (ZL + ZR) / 2, 0, -sl, 0):
        KX, KY0, KY1 = .46, -.74, .54; hy = (Y1 - Y0) / 2 + T; roof = mat('#22386e', .2); KC = (KY0 + KY1) / 2      # skylight opening, in roof coordinates
        for x0, x1, y0, y1 in ((-L_ / 2, -KX, -hy, hy), (KX, L_ / 2, -hy, hy), (-KX, KX, -hy, KY0), (-KX, KX, KY1, hy)): box((x1 - x0, y1 - y0, .06), ((x0 + x1) / 2, (y0 + y1) / 2, .03), roof, 0, boost=.5, oid=5)
        fs = mat('#e9dfcf', .10)
        for q in (-1, 1): box((.05, KY1 - KY0 + .10, .15), (q * KX, KC, .035), fs, .005); box((2 * KX + .05, .05, .15), (0, KC + q * (KY1 - KY0) / 2, .035), fs, .005); box((.085, KY1 - KY0 + .20, .016), (q * (KX + .025), KC, -.046), wd('y'), .004); box((2 * KX + .135, .085, .016), (0, KC + q * ((KY1 - KY0) / 2 + .025), -.046), wd('x'), .004)
        box((.032, KY1 - KY0, .045), (0, KC, .070), fs, .004); box((2 * KX, .032, .045), (0, KC, .070), fs, .004)
        card(2 * KX, KY1 - KY0, (0, KC, .100), glow('sky', '#6f6ac0', .9), (pi / 2, 0, 0), emit='sky__C', depth=.002)
        tube([(KX - .03, KC, .03), (KX - .06, KC, .0), (KX - .06, KC - .10, -.015)], .006, mat(BRASS), 6)      # handle
        for y in (-1.2, .9): box((L_ - .1, .08, .07), (0, y, -.035), wn('x'), .006)
        for x in (-1.02, 1.0): box((.09, Y1 - Y0, .09), (x, 0, -.055), wd('y'), .006)

SKY = (0, (Y0 + Y1) / 2 + KC, (ZL + ZR) / 2); spot('skylight', (-.46, SKY[1] - .64, SKY[2] - .14), (.46, SKY[1] + .64, SKY[2] + .16), (0, -1.32, .92), (0, SKY[1] - .02, SKY[2]))

# ============================================================ window
fr = mat('#f4f1e8', .03); wc, ww = (WX0 + WX1) / 2, WX1 - WX0; MU = .45      # white frame: a plain pane on each side, a grid of eight between them
with group('N'):
    for x, w, dd in ((WX0 + .03, .06, .066), (WX1 - .03, .06, .066), (WX0 + MU, .06, .062), (WX1 - MU, .06, .062), (wc, .035, .05)): box((w, dd, WZ1 - WZ0), (x, Y1 + .02, (WZ0 + WZ1) / 2), fr, .004, boost=1.2)
    for z, h in ((WZ0 + .025, .05), (WZ1 - .025, .05)): box((ww, .07, h), (wc, Y1 + .02, z), fr, .004, boost=1.2)
    for i in (1, 2, 3): box((ww - 2 * MU, .045, .03), (wc, Y1 + .02, WZ0 + .05 + i * (WZ1 - WZ0 - .10) / 4), fr, .003, boost=1.2)
    box((ww + .14, .17, .04), (wc, Y1 - .055, WZ0 - .02), fr, .006, boost=1.2); box((ww + .14, .035, .08), (wc, Y1 - .005, WZ1 + .04), fr, .005, boost=1.2)
    for x in (WX0 - .035, WX1 + .035): box((.07, .03, WZ1 - WZ0), (x, Y1 - .005, (WZ0 + WZ1) / 2), fr, .005, boost=1.2)
    with at(wc, Y1 - .046, WZ1 + .035): blind(ww + .02, .235)
    card(ww + .02, WZ1 - WZ0 + .02, (wc, Y1 + T - .008, (WZ0 + WZ1) / 2), glow('city', '#8f6fc0', 1.1), emit='city__N', depth=.002)
    spot('window', (WX0, Y1 - .1, WZ0), (WX1, Y1 + .1, WZ1), (-.12, .10, 1.60), (-.20, 1.9, 1.56))
    AL = Vector((-.545, 1.822, WZ0))      # behind the pillows
    with at(*AL): alarmclock()
    spot('alarm', tuple(AL - Vector((.055, .03, 0))), tuple(AL + Vector((.055, .03, .135))))
    # sill plants, the left one climbs the frame
    z = pot(-.98, 1.80, WZ0, .055, .09); bush(-.98, 1.80, z, 14, .22, .6, 1, fl=PINK); r = random.Random(3)
    for k in range(4):
        path = [Vector((-1.02 + k * .05, 1.80, WZ0 + .08))]
        for i in range(9): path.append(path[-1] + Vector((r.uniform(-.045, .055), r.uniform(-.012, .008), .115)))
        with sway(lambda p: .16 * min(1, (p.z - WZ0) / .5)):
            tube(path, .005, mat('#6f7a3e'), 4)
            for q in path[1:]:
                for _ in range(4): l = r.uniform(.08, .15); leaf(q + Vector((r.uniform(-.02, .02), -.01, r.uniform(-.05, .05))), r.uniform(-pi, 0), r.uniform(-.2, .8), l, l * .5, r.choice(LEAF[2:4] + LEAF[:1]))
                if r.random() < .3: flower(q + Vector((0, -.03, 0)), PINK, .022)
    z = pot(-.80, 1.80, WZ0, .04, .07, CREAM); bush(-.80, 1.80, z, 9, .13, .6, 5)
    # -------------------------------------------------------- ledge above the window
    lz = 2.253; box((X1 + 1.285, .24, .035), ((X1 - 1.295) / 2, Y1 - .12, lz - .018), wn('x'), .005)      # from the bookcase to the east wall
    for x in (-1.24, -.2, .8): box((.03, .20, .016), (x, Y1 - .10, lz - .0435), wn('y'), 0)
    ac = mat('#7f88b4', .12); box((.62, .20, .22), (-.93, Y1 - .115, lz + .11), ac, .02, seg=2); box((.56, .012, .012), (-.93, Y1 - .216, lz + .078), mat(INK), 0); box((.565, .004, .038), (-.93, Y1 - .2165, lz + .044), mat(INK, 0), 0)
    with part('vent', (-.93, Y1 - .222, lz + .061)): box((.555, .006, .034), (-.93, Y1 - .2235, lz + .044), mat('#a3abd2', .06), .001)      # opens while it runs
    box((.030, .006, .011), (-.70, Y1 - .217, lz + .17), glow('acled', '#7dff9a', 1.5), 0, emit='acled__N'); spot('ac', (-1.245, Y1 - .25, lz), (-.615, Y1, lz + .225))
    with at(-.30, Y1 - .11, lz, 0, 0, .06, .86): boombox()
    spot('boombox', (-.52, Y1 - .22, lz), (-.08, Y1, lz + .28))
    with at(.02, Y1 - .13, lz): z = pot(0, 0, 0, .05, .08); bush(0, 0, z, 14, .20, .7, 11)
    vine((-.02, Y1 - .215, 2.33), .30, 21, (0, -.06)); vine((.08, Y1 - .215, 2.33), .20, 22, (0, -.06))
    with at(.255, Y1 - .145, lz, 0, 0, -.22, 1.12): tuktuk()
    spot('tuktuk', (.135, Y1 - .22, lz), (.375, Y1 - .06, lz + .17))
    z = pot(.46, Y1 - .13, lz, .055, .09, ORANGE); bush(.46, Y1 - .13, z, 12, .22, .8, 12); books(.55, Y1 - .11, lz, .18, .24, .15, 41); z = pot(.82, Y1 - .13, lz, .06, .09); bush(.82, Y1 - .13, z, 12, .20, .8, 13)
    for i, (x, l) in enumerate(((.42, .40), (.50, .62), (.58, 1.02), (.64, .86), (.71, .34), (.88, .30))): vine((x, Y1 - .215, 2.32), l, 50 + i, (0, -.06), .018, .076)
    books(.93, Y1 - .11, lz, .30, .17, .15, 42)
    # headroom gallery: films, the clock and a neon loop
    P = lambda *a, **k: poster(*a, y=Y1 - .002, **k); P(.37, -1.07, 2.757, 'film_runner', tilt=.012); P(.34, -.66, 2.75, 'film_spirited', tilt=-.02); framed(.12, .16, -.36, 2.655, 'leafprint', WALNUT, Y1 - .012)
    kx, kz, kr = -.33, 2.875, .098; cyl(kr * 1.15, kr * 1.15, .035, (kx, Y1 - .018, kz), mat(RED), (pi / 2, 0, 0), 28, .008); cyl(kr, kr, .004, (kx, Y1 - .037, kz), mat('#fbf3df', .04), (pi / 2, 0, 0), 28); [box((.005 if i % 3 else .008, .002, .011 if i % 3 else .020), (kx + .84 * kr * math.sin(i * pi / 6), Y1 - .040, kz + .84 * kr * math.cos(i * pi / 6)), mat(INK, 0), 0, (0, i * pi / 6, 0)) for i in range(12)]
    for nme, l, w, y in (('hour', .054, .011, .043), ('minute', .080, .007, .046)):
        with part(nme, (kx, Y1 - y, kz)): box((w, .002, l), (kx, Y1 - y, kz + l / 2 - .010), mat(INK, 0), 0)
    cyl(.008, .008, .012, (kx, Y1 - .046, kz), mat(RED), (pi / 2, 0, 0), 10); spot('clock', (kx - .13, Y1 - .06, kz - .13), (kx + .13, Y1, kz + .13))
    nz, nx = 2.655, .09; loop = [(nx + .27 * math.cos(a), Y1 - .035, nz + .20 * math.sin(a) * math.cos(a)) for a in [2 * pi * i / 44 for i in range(44)]]; tube(loop, .0105, glow('neon', '#ff4fa0', 6), 7, True, emit='neon__N'); [cyl(.004, .004, .03, (nx + s * .20, Y1 - .02, nz + .08 * q), mat(INK), (pi / 2, 0, 0), 5) for s in (-1, 1) for q in (-1, 1)]
    spot('neon', (nx - .30, Y1 - .06, nz - .12), (nx + .30, Y1, nz + .12))
    with at(1.17, Y1 - .012, 2.485, 0, .03, 0, .66): prism([(-.46, -.17), (.46, 0), (-.46, .17)], .006, (0, 0, 0), pic('pennant'), img=True, boost=1.3)
    # hanging basket
    hb = Vector((.68, 1.60, 2.44)); [tube([hb + Vector((.09 * math.cos(a), .09 * math.sin(a), 0)), hb + Vector((0, 0, .33))], .003, mat(INK), 4) for a in (0, 2.1, 4.2)]; box((.02, .32, .02), (hb.x, 1.75, hb.z + .32), mat(INK), 0)
    lathe([(0, -.09), (.07, -.07), (.10, 0), (.085, 0), (0, -.02)], hb, wn('x'), seg=12); bush(hb.x, hb.y, hb.z - .02, 24, .24, 1.1, 15, fl=PINK); [vine(hb + Vector((.09 * math.cos(a), .09 * math.sin(a), 0)), l, 70 + i, (.03 * math.cos(a), -.03), .024, .05, PINK) for i, (a, l) in enumerate(((3.4, .26), (4.3, .42), (5.1, .36), (5.9, .30)))]
    # lit corner: the corkboard of projects, small pictures and the brass wall lamp
    P(.125, .815, 2.06, 'comic1', tilt=-.04); [card(.125, .15, (.955 + i * .150, Y1 - .006, 2.065 - .012 * i), pic('polaroids', (k / 4 + .004, .01, (k + 1) / 4 - .004, .99)), (0, (-.05, .06, -.03, .045)[i], 0), depth=.0015, boost=1.3) for i, k in enumerate((1, 3, 0, 2))]
    for i, c in enumerate((RED, YELLOW, TEAL, '#e0607e')):      # a pin holds each of them
        q = (.955 + i * .150 + (-.05, .06, -.03, .045)[i] * .066, 2.065 - .012 * i + .064); cyl(.0022, .0022, .012, (q[0], Y1 - .012, q[1]), mat('#d9dce8', 0), (pi / 2, 0, 0), 6); cyl(.0040, .0062, .009, (q[0], Y1 - .0165, q[1]), mat(c, 0), (pi / 2, 0, 0), 10, boost=2); ball(.0066, (q[0], Y1 - .0215, q[1]), mat(c, 0), (1, .55, 1), seg=10, boost=2)
    BX_, BZ_ = 1.165, 1.655; P(.25, 1.335, 1.140, 'car_911', tilt=-.02)
    with at(BX_, Y1 - .001, BZ_):
        for n_, (x_, z_, w_, h_) in corkboard().items(): spot('card_' + n_, (BX_ + x_ - w_ / 2, Y1 - .035, BZ_ + z_ - h_ / 2), (BX_ + x_ + w_ / 2, Y1 - .005, BZ_ + z_ + h_ / 2))
    spot('board', (BX_ - .21, Y1 - .04, BZ_ - .30), (BX_ + .21, Y1, BZ_ + .30), (BX_ - .215, Y1 - .98, BZ_ + .05), (BX_, Y1, BZ_ + .025))
    CAL = (.925, 1.145)      # over the Macintosh and the fan
    with at(CAL[0], Y1 - .001, CAL[1]): wallcalendar()
    for n_, x_, c_ in (('maths', .808, '#c8323f'), ('physics', .894, '#2f5fc8')):      # highest mark in the world, twice
        with at(x_, Y1 - .001, 1.905, 0, .03 if n_ == 'maths' else -.02, 0): medal('medal_' + n_, c_)
        spot('medal_' + n_, (x_ - .042, Y1 - .03, 1.705), (x_ + .042, Y1, 1.915))
    tube([(.80, Y1, 1.62), (.80, 1.80, 1.66), (.80, 1.72, 1.67), (.82, 1.66, 1.63)], .008, mat(BRASS), 6); cyl(.03, .03, .012, (.80, Y1 - .008, 1.62), mat(BRASS), (pi / 2, 0, 0), 12)
    sc = Vector((.835, 1.63, 1.57)); lathe([(.018, .07), (.03, .06), (.075, -.03), (.069, -.03), (.024, .05)], sc, mat('#e8b04a'), (.35, -.45, 0), 16); ball(.032, sc + Vector((.012, -.012, -.022)), glow('lamps', '#ffe6a8', 5), seg=10, emit='lamps__N'); spot('sconce', (.74, 1.52, 1.47), (.94, 1.75, 1.69))

# ============================================================ bed
bx, by, bw, bl = -.78, .86, .96, 1.92
box((bw, bl, .30), (bx, by, .19), wn('y'), .01)
for i in range(2): 
    box((.02, .86, .22), (bx + bw / 2 + .008, by - .46 + i * .92, .20), wd('y'), .008)
    with at(bx + bw / 2 + .018, by - .46 + i * .92, .21, 0, 0, pi / 2): knob()
headboard = box((bw + .06, .045, .755), (bx, Y1 - .046, .4775), mat(NAVY, .15), .02, seg=2)
box((bw - .02, bl - .06, .20), (bx, by - .02, .44), mat('#e9d6b4', .12), .045, seg=2)
ground = ((6, 6, .1), (0, 0, -.05), (0, 0, 0))
duvet = drape(1.34, 1.18, (bx + .20, by - .36, .66), [((bw, bl, .20), (bx, by, .44), (0, 0, 0)), ((bw + .07, bl, .32), (bx, by, .19), (0, 0, 0)), ((.92, .37, .67), (-.80, -.271, .335), (0, 0, 0)), ground], pic('duvet'), (0, 0, .10), res=.05, seed=3, frames=70, thick=.026, gap=.024, stiff=1.5, crumple=.08, name='duvet', boost=1.1)
throw = drape(.86, .60, (bx + .13, by - .02, .72), [ground], mat('#5470b4', .22), (0, 0, -.22), res=.04, frames=80, seed=9, thick=.016, gap=.014, crumple=.05, name='throw', on=(-1.30, .15, .10, 1.72), limp=True)
for w, h, x, y, z, m, ro, s in ((.47, .36, -1.03, 1.655, .645, CREAM, (.98, .02, .05), 1), (.46, .35, -.54, 1.66, .645, YELLOW, (1.02, 0, -.06), 5), (.44, .32, -1.00, 1.475, .600, '#f0cf86', (.58, .03, -.12), 3), (.31, .30, -.55, 1.470, .605, '#4a66b0', (.66, .05, -.25), 8)):      # sunk into the mattress and into each other, which nobody sees; only what would come out below or behind is pushed back
    settle(pillow(w, h, .080, (x, y, z), mat(m, .14), ro, s, boost=.9), [headboard], .002)
CX, CY = -.60, .27; lie = rest(CX, CY, .30, .30, -.72); catz = sum(top(CX + .035 * i, CY + .035 * j, 1.2) for i in range(-3, 4) for j in range(-3, 4)) / 49 - .012; before = list(objs)      # the bed gives way under the cat
with at(CX, CY, catz, lie[3] * .5, lie[4] * .5, lie[5], .94): cat(); nestle([duvet, throw], [o for o in objs if o not in before]); hot['zzz'] = dict(c=tuple(lib._stack[-1] @ Vector((.12, 0, .21))))
spot('cat', (CX - .21, CY - .22, catz - .02), (CX + .22, CY + .20, catz + .17))
lying = min(((x, y, rz) for x in [-1.16 + .01 * i for i in range(16)] for y in [.10 + .02 * i for i in range(30)] for rz in (.1, .2, .35, .5, -.15, -.3) if rest(x, y, .20, .295, rz, 9)[2] < .5435), key=lambda q: (q[0] + 1.08) ** 2 + (q[1] - .42) ** 2 + .01 * abs(q[2] - .35)); print('comic at', lying)      # flat on the sheet, clear of the duvet
with at(lying[0], lying[1], .541, 0, 0, lying[2]): card(.19, .285, (0, 0, .004), pic('comic2'), (-pi / 2, 0, 0), depth=.006)
# cabinet at the foot of the bed
cx, cy, cz = -.80, -.272, .64; box((.86, .34, cz), (cx, cy, cz / 2), mat(NAVY, .16), .008); box((.90, .37, .028), (cx, cy, cz + .012), wn('x'), .005)
for s in (-1, 1): box((.40, .014, .54), (cx + s * .21, cy - .172, .33), mat('#2d3568', .14), .006)
for s in (-1, 1):
    with at(cx + s * .036, cy - .179, .40): knob()
card(.13, .088, (cx + .30, cy - .181, .50), pic('hello'), (0, .08, 0), depth=.001, boost=1.4); card(.11, .11, (cx + .17, cy - .181, .27), pic('record2'), (0, -.2, 0), depth=.001); card(.10, .10, (cx + .31, cy - .181, .20), pic('stickers', (.68, .55, .98, .98)), (0, .15, 0), depth=.001, boost=1.4)
ct = cz + .026; z = stack(-.475, cy + .015, ct, 2, 61, .92); card(.15, .225, (-.475, cy + .010, z + .0046), pic('comic3'), (-pi / 2, 0, .3), depth=.004, boost=1.3)
with at(-.885, cy - .085, ct, 0, 0, .30, .98): dallah()
salt = Vector((-.795, cy + .075, ct)); cyl(.06, .055, .03, salt + Vector((0, 0, .015)), wn('x'), seg=12); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.072)
for v in bm.verts: v.co *= 1 + .22 * noise.noise(v.co * 22); v.co.z *= 1.35
add(bm, glow('bedside', '#ff9a5c', 4), local=L(salt + Vector((0, 0, .115))), smooth=False, emit='bedside__core'); spot('salt', (-.875, cy - .005, ct), (-.715, cy + .155, ct + .22))

with at(-.705, cy - .105, ct, 0, 0, .28): cardgame()
# globe (the map itself is drawn by the website so it can spin)
GX, GY, GR = -1.085, cy + .02, .125; GC = Vector((GX, GY, ct + .205)); tl = math.radians(23.4)
lathe([(0, 0), (.080, 0), (.076, .016), (.026, .026), (.014, .036), (.012, .060), (0, .062)], (GX, GY, ct), wn('x'), seg=20); arc = [GC + Vector(((GR + .016) * math.sin(a + tl), 0, (GR + .016) * math.cos(a + tl))) for a in [pi * i / 14 for i in range(15)]]; tube(arc, .0055, mat(BRASS), 6); [cyl(.009, .009, .02, GC + Vector((s * (GR + .010) * math.sin(tl), 0, s * (GR + .010) * math.cos(tl))), mat(BRASS), (0, tl, 0), 8) for s in (-1, 1)]
gl = ball(GR, GC, mat('#2f7ac8'), seg=32); objs.remove(gl); gl['proxy'] = 1; hot['globeBall'] = dict(c=tuple(GC), r=GR, tilt=tl); spot('globe', (GX - .14, GY - .14, ct), (GX + .15, GY + .14, ct + .35), (GX + .34, GY - .73, ct + .44), (GX, GY, ct + .20))

# ============================================================ desk
dx0, dx1, dy0, dy1, dz = -.22, 1.24, 1.17, 1.84, .74; dc, dm = (dx0 + dx1) / 2, (dy0 + dy1) / 2
box((dx1 - dx0, dy1 - dy0, .035), (dc, dm, dz - .017), wd('x'), .006, boost=1.2)
dh, dw = .122, (dx1 - dx0 - .406 - .012 - .016) / 2      # three drawers under the top: a narrow one over the shelves and two over the legs
box((dx1 - dx0 - .05, .56, .010), (dc, dm + .010, dz - .035 - dh - .009), wn('x'), 0); box((dx1 - dx0 - .05, .010, dh + .004), (dc, dy0 + .040, dz - .035 - dh / 2 - .002), mat(INK, .1), 0)
for x, w in ((dx0 + .2055, .387), (dx0 + .406 + dw / 2, dw), (dx0 + .406 + .008 + dw * 1.5, dw)):
    with at(x, dy0 + .030, dz - .035 - dh / 2 - .003): drawer(w, dh, wood('#c4733a', 'x'), wood('#b5652f', 'x'))
for x in (dx0 + .025, dx0 + .40, dx1 - .025): box((.03, dy1 - dy0 - .06, dz - .035), (x, dm, (dz - .035) / 2), wn('z'), .003)
box((.36, .58, .022), (dx0 + .21, dm, .36), wn('x'), 0); stack(dx0 + .21, dy0 + .16, .371, 4, 63, .95); stack(dx0 + .22, dy0 + .42, .371, 3, 64)
with at(dx0 + .21, dm - .29, 0): wastebin()      # half under the shelf
for i, (x, y) in enumerate(((.47, .92), (.21, 1.03), (.44, .74), (.30, .72))): crumple(.036, (x, y, .034), 40 + i, (WHITE, '#f3e6bd', WHITE, '#cfd9f6')[i])
for i, (c, h) in enumerate((('#d07a68', .34), ('#b8635c', .30), (WHITE, .24))): box((.075, .24, h), (.30 + i * .085, 1.48, h / 2), mat(c), .004)
# Macintosh, turned slightly to the room
MX, MY, MS = .52, 1.42, 1.20
with at(MX, MY, dz, 0, 0, -.10, MS):
    macintosh()
    with at(-.1212, .085, 0, 0, 0, -pi / 2): poster(.042, 0, .235, 'notes', 0, .06, False)      # on the side
    with at(.02, .13, .345): stack(0, 0, .008, 2, 71, .55)
    c_ = lib._stack[-1] @ Vector((0, 0, .345 / 2 + .010 + .062)); f_ = lib._stack[-1] @ Vector((0, -.43, .345 / 2 + .0255)); s_ = lib._stack[-1] @ Vector((0, 0, .345 / 2 + .0235)); spot('mac', (MX - .17, MY - .02, dz), (MX + .17, MY + .33, dz + .43), tuple(f_), tuple(s_))      # a little below the screen, so the stickers show
with at(MX + .02, MY - .155, dz, 0, 0, .03, 1.05): keyboard()
with at(MX + .275, MY - .14, dz, 0, 0, -.2, 1.05): mouse()
tube([(MX + .275, MY - .09, dz + .02), (MX + .28, MY + .02, dz + .006), (MX + .21, MY + .14, dz + .006)], .003, mat('#b3a688'), 4)
# fan with paper strips
with at(1.02, 1.55, dz, 0, 0, -.34, 1.06): blow = tablefan(); hot['breeze'] = dict(c=tuple(blow[0]), to=[blow[1].x, blow[1].z, -blow[1].y])      # where the strips are tied and which way they fly, the latter as the website counts
spot('fan', (.89, 1.38, dz), (1.15, 1.64, dz + .35))
# lamp and the rest of the desk
tube([(.20, 1.75, dz + .01), (.20, 1.75, dz + .36), (.18, 1.71, dz + .47), (.14, 1.62, dz + .52), (.09, 1.53, dz + .50), (.07, 1.48, dz + .46)], .009, mat(INK), 6); lathe([(0, 0), (.065, 0), (.06, .016), (0, .02)], (.20, 1.75, dz), mat(INK), seg=14)
dl = Vector((.06, 1.45, dz + .42)); lathe([(.014, .06), (.026, .055), (.066, -.03), (.061, -.03), (.02, .045)], dl, mat('#c8323f'), (.40, .30, 0), 16); ball(.027, dl + Vector((-.004, -.012, -.02)), glow('lamps', '#ffe6a8', 5), seg=10, emit='lamps__core'); spot('desklamp', (-.03, 1.36, dz + .35), (.24, 1.79, dz + .54))
z = pot(-.10, 1.64, dz, .055, .085, '#d7b59a'); bush(-.10, 1.64, z, 28, .20, .9, 31, LEAF[2:4] + LEAF[:1], fl=YELLOW); stack(.045, 1.725, dz, 3, 65, .66)
mug(.265, 1.375, dz, TEAL); hot['steam'] = dict(c=(.265, 1.375, dz + .07))
with at(.055, 1.245, dz): breadboard()
spot('circuit', (-.12, 1.20, dz), (.19, 1.30, dz + .06))
with at(.02, 1.445, dz + .002, 0, 0, .10, .92): card(.33, .22, (0, 0, .004), pic('sketch'), (-pi / 2, 0, 0), depth=.008, boost=1.3); box((.34, .23, .004), (0, 0, .001), mat(INK), 0); cyl(.005, .005, .15, (.08, -.03, .014), mat(YELLOW), (pi / 2, 0, .9), 6)
with at(1.10, 1.20, dz + .036, -pi / 2 - .13, 0, -.45, .95): headphones()
lathe([(0, 0), (.030, 0), (.030, .085), (.026, .085), (.026, .01), (0, .01)], (.80, 1.72, dz), mat(TEAL), seg=12); [tube([(.80, 1.72, dz + .02), (.80 + .028 * math.cos(i * 1.3), 1.72 + .028 * math.sin(i * 1.3), dz + .15 + .01 * i)], .0035, mat(c), 4) for i, c in enumerate((RED, YELLOW, INK, ORANGE))]
# chair: bent-wood seat and back on an office base
with at(.80, .74, 0, 0, 0, .42):
    b = mat(INK, .1); wdc = wood('#dc9550', 'x')
    for i in range(5): a = i * 2 * pi / 5 + .3; box((.24, .038, .03), (.12 * math.cos(a), .12 * math.sin(a), .075), mat('#b9a7a8'), 0, (0, .08, a)); cyl(.025, .025, .03, (.235 * math.cos(a), .235 * math.sin(a), .026), b, (pi / 2, 0, a), 10)
    cyl(.022, .022, .30, (0, 0, .24), b, seg=10); box((.18, .20, .025), (0, 0, .40), b, 0)
    sheet(lambda u, v: ((u - .5) * .43 * (1 - .10 * (2 * v - 1) ** 2), (v - .5) * .42, .425 + .05 * (2 * u - 1) ** 2 * .5 + .02 * (v < .15)), 8, 5, wdc, .018)
    sheet(lambda u, v: ((u - .5) * .42 * (1 - .12 * (2 * v - 1) ** 4), -.215 + .06 * (2 * u - 1) ** 2, .62 + .24 * v), 8, 4, wdc, .016)
    for s in (-1, 1): tube([(s * .10, -.05, .40), (s * .13, -.20, .42), (s * .14, -.215, .55), (s * .14, -.215, .80)], .011, b, 6)

# ============================================================ west wall: a wall of books
def lava_at(x):
    with at(x, -.015, 0): return lavalamp()
with group('W'):
    y0, y1, d, h = -.06, 1.86, .245, 2.98; xs = X0 + d / 2 + .003; lv = [.06, .42, .78, 1.12, 1.46, 1.80, 2.16, 2.54]
    for y in (y0, (y0 + y1) / 2, y1): box((d, .026, h), (xs, y, h / 2), wd('z'), .003)
    for z in lv + [h - .013]:
        for b in (0, 1): box((d - .004, (y1 - y0) / 2 - .026, .024), (xs - .002, y0 + (b + .5) * (y1 - y0) / 2, z), wd('y'), .003)      # between the uprights
    for z in lv[:2]:      # drawers in the two lowest rows
        for b in (0, 1):
            with at(xs + d / 2 - .020, y0 + (b + .5) * (y1 - y0) / 2, z + .180, 0, 0, pi / 2): drawer((y1 - y0) / 2 - .034, .326, wood('#b9733c', 'y'), wood('#c98144', 'y'), .16)
    box((.01, y1 - y0, h), (X0 + .006, (y0 + y1) / 2, h / 2), mat('#2b2550', .2), 0, boost=.5); bay = (y1 - y0) / 2; n = 0
    for b in (0, 1):
        for i, z in enumerate(lv[2:]):
            ya = y0 + b * bay + .022; n += 1; gap = i in (2, 4) if b else i in (1, 3, 5)
            with at(xs - .01, ya, z + .012, 0, 0, pi / 2):
                books(0, 0, 0, bay - .05 - (.26 if gap else 0), .27 if i > 3 else .25, .17, 100 + n)
                if gap:
                    xx = bay - .16; k = (i + b * 2) % 4
                    if k == 0: q = pot(xx, -.02, 0, .05, .08); bush(xx, -.02, q, 12, .17, .8, 200 + n)
                    if (b, i) == (0, 1): reading = lava_at(xx)
                    elif k == 1: stack(xx, 0, 0, 4, 201 + n, .85)
                    if k == 2: framed(.12, .15, xx, .096, 'leafprint', WALNUT, -.03, boost=2)
                    if k == 3: q = pot(xx, -.04, 0, .05, .08, ORANGE); bush(xx, -.04, q, 10, .16, .8, 202 + n); vine((xx, -.11, .10), .34, 203 + n, (0, -.05), size=.05)
    with at(X0 + d / 2 + .003, y0 - .015, 0): poster(.19, 0, 2.30, 'cassette', tilt=.03); poster(.165, .005, 1.92, 'comic0', tilt=-.05); poster(.17, -.005, 1.64, 'hello', tilt=.07, tape=False); poster(.17, 0, 1.36, 'leafprint', tilt=-.03)
    with at(xs, y1 - .16, h, 0, 0, pi / 2): q = pot(0, 0, 0, .06, .09); bush(0, 0, q, 12, .20, .8, 210)
    with at(xs, y0 + .3, h, 0, 0, pi / 2): stack(0, 0, 0, 3, 211); 
    for i, (yy, l) in enumerate(((1.60, .7), (1.45, .45), (.02, .60), (.12, .38))): vine((X0 + d + .025, yy, h + .02), l, 220 + i, (.04, 0), size=.072)
    with at(X0, 0, 0, 0, 0, pi / 2):      # travel posters, sport and games between the shelves
        P = lambda *a, **k: poster(*a, y=-.002, **k)
        for i, (n_, t_) in enumerate((('city_paris', .012), ('city_istanbul', -.02), ('city_sf', .015), ('city_ad', -.01))): P(.40, -.35 - i * .43, 2.62 - .02 * (i % 2), n_, tilt=t_)
        P(.38, -.35, 1.95, 'smash', tilt=-.02); P(.38, -.78, 1.93, 'game_ring', tilt=.015); P(.36, -.35, 1.34, 'goal', tilt=.02)
        framed(.15, .20, -.74, 1.42, 'subway', INK, -.012); P(.14, -.72, 1.12, 'dunes', tilt=-.05)
        spot('polaroids', (.885, Y1 - .03, 1.945), (1.475, Y1 + .02, 2.155), (1.12, Y1 - .84, 2.05), (1.165, Y1, 2.040))
        spot('cities', (X0, -1.88, 2.30), (X0 + .03, -.14, 2.94), (.62, -1.02, 2.10), (X0, -1.0, 2.34))
    # ladder shelf
    ly = -1.315
    for s in (-1, 1): tube([(X0 + .03, ly + s * .27, 1.86), (X0 + .47, ly + s * .27, 0)], .018, wd('z'), 6); box((.03, .03, 1.86), (X0 + .03, ly + s * .27, .93), wd('z'), 0)
    for i, z in enumerate((.32, .74, 1.14, 1.52)):
        dp = .44 - z * .19; box((dp, .54, .022), (X0 + .02 + dp / 2, ly, z), wd('y'), .003)
        with at(X0 + .03 + dp / 2, ly - .25, z + .011, 0, 0, pi / 2):
            if i == 0: books(0, .02, 0, .30, .26, .18, 301); framed(.13, .18, .40, .109, 'leafprint', INK, -.05, boost=2)
            if i == 1: q = pot(.12, -.04, 0, .055, .09); bush(.12, -.04, q, 12, .24, .7, 302, w=.32)
            if i == 1:
                with at(.375, -.02, 0): amber = mushroom()
            if i == 2: stack(.13, 0, 0, 5, 304, .9); books(.27, .02, 0, .22, .23, .15, 305)
            if i == 3: q = pot(.12, 0, 0, .05, .08, ORANGE); bush(.12, 0, q, 12, .18, .8, 306); books(.24, .01, 0, .25, .21, .13, 307)
    for l, s, o in ((.26, 310, (.088, -.022)), (.20, 313, (.080, .040))): vine((X0 + .106, ly - .13, 1.603), l, s, o, size=.052, jit=.010)      # out of the pot on the top shelf and over its edge

z = pot(-1.07, -.80, 0, .17, .26, '#b9583f', 18); bush(-1.07, -.80, z - .02, 60, .52, .95, 81, LEAF + ['#c2c85a'], fl='#dfe4ff', w=.68)

# ============================================================ east wall: dark shelf, wall shelves, lanterns
with group('E'):
    ex, ey0, ey1, eh, ed = X1 - .127, -1.26, -.46, 1.92, .24; em = (ey0 + ey1) / 2
    for y in (ey0, ey1): box((ed, .026, eh), (ex, y, eh / 2), dk('z'), .003)
    el = [.06, .44, .80, 1.16, 1.52]; [box((ed, ey1 - ey0, .024), (ex, em, z), dk('y'), .003) for z in el]; box((ed + .03, ey1 - ey0 + .05, .03), (ex, em, eh), wd('y'), .004); box((.01, ey1 - ey0, eh), (X1 - .006, em, eh / 2), mat(INK), 0, boost=.5)
    for i, z in enumerate(el):
        with at(ex, ey1 - .02, z + .012, 0, 0, -pi / 2):
            if i == 0: box((.32, .20, .24), (.19, 0, .12), mat('#46548e'), .01); books(.38, 0, 0, .36, .28, .18, 400)
            if i == 1: books(0, 0, 0, .46, .28, .18, 401); stack(.62, 0, 0, 5, 402)
            if i == 2: stack(.15, 0, 0, 5, 403); books(.32, 0, 0, .42, .27, .18, 404)
            if i == 3: books(0, 0, 0, .30, .27, .18, 405); box((.26, .19, .19), (.52, 0, .095), mat('#7b4a62'), .01)
            if i == 4: books(0, 0, 0, .74, .30, .18, 406)
    z = stack(ex - .02, ey0 + .20, eh + .015, 3, 410, 1.1); box((.22, .34, .15), (ex, ey1 - .26, eh + .09), mat('#8a7a94'), .008); q = pot(ex, ey1 - .26, eh + .165, .108, .19, '#7680b4', 16)
    r = random.Random(12)
    with sway(lambda p: (p.z - q) * .7):
        for i in range(20): a = i * 2.4; k = (i + 1) / 20; p = Vector((ex - .03 + .10 * k * math.cos(a), ey1 - .26 + .20 * k * math.sin(a), q + .05 + .20 * (1 - k))); l = r.uniform(.20, .32); tube([(ex, ey1 - .26, q), p], .006, mat('#4b7f48'), 4); leaf(p, a if math.cos(a) < .35 else pi - a, r.uniform(-.2, .35), l, l * .72, r.choice(LEAF[:2] + LEAF[3:4]), 1.1)
    with at(ex, ey0 - .014, 0): poster(.21, 0, 1.36, 'spider', tilt=.03); poster(.16, -.01, 1.08, 'hello', tilt=-.10, tape=False)
    for x, y, c, g, t in ((ex - .17, ey0 - .115, PINK, WHITE, -.07), (ex - .045, ey0 - .165, YELLOW, INK, .05)):      # rackets lean on the end of the shelf
        with at(x, y, 0, -.13, t, 0, 1.18): racket(c, g)
    # low cabinet with the record player
    with group('core'):      # stays when the wall goes, like the record player on it
        kd, k0, k1 = .44, -.43, 1.085; kc = X1 - kd / 2 - .003; km = (k0 + k1) / 2; kf = X1 - kd - .003; w3 = .50      # drawers, and an open part under the television
        box((kd, k1 - k0 - w3, .78), (kc, (k0 + k1 - w3) / 2, .39), wn('y'), .008); box((kd + .02, k1 - k0 + .02, .02), (kc, km, .79), wd('y'), .004)
        for y in (k0 + .257, k0 + .757):
            for z in (.20, .57):
                with at(kf + .002, y, z, 0, 0, -pi / 2): drawer(.475, .35, wd('y'))
        box((kd, .025, .78), (kc, k1 - .0125, .39), wn('z'), .004); box((.012, w3, .76), (X1 - .010, k1 - w3 / 2, .39), mat('#2b2550', .1), 0, boost=.6)
        for z in (.05, .42): box((kd - .02, w3 - .03, .022), (kc, k1 - w3 / 2, z), wd('y'), .003)
        with at(kc - .06, k1 - .04, 0, 0, 0, -pi / 2):      # games below the television
            r = random.Random(77); u = 0
            while u < .25: t = r.uniform(.014, .017); box((t, .135, .19), (u + t / 2, r.uniform(-.004, .006), .527), mat(r.choice(('#2f4fb0', '#c8323f', '#1f8a7c', '#e0a030', '#23243c', '#d9dce8', '#6a45c8', '#2a7ac0')), .05), .001, boost=1.3); u += t + .001
            for i, c in enumerate(('#2f4fb0', '#e0584c', '#d9dce8', '#23243c')): box((.17, .135, .015), (.362, -.01 + .006 * (i % 2), .439 + i * .0155), mat(c, .05), .001, (0, 0, (.1, -.12, .05, .2)[i]))
            stack(.115, 0, .062, 6, 481, .86); box((.18, .24, .17), (.352, 0, .147), mat('#7b4a62', .1), .008)
        record_sleeve(1, (X1 - .055, -.10, .80), (-.10, 0, -pi / 2), .29); record_sleeve(0, (X1 - .040, .26, .80), (-.10, 0, -pi / 2), .29)
    # stepped wall shelves
    for i, (z, a, b) in enumerate(((1.36, .35, 1.75), (1.72, .55, 1.80), (2.08, .30, 1.64))):
        box((.17, b - a, .024), (X1 - .085, (a + b) / 2, z), wd('y'), .003)
        with at(X1 - .085, b - .02, z + .012, 0, 0, -pi / 2):
            w = b - a
            if i == 0: books(0, 0, 0, .42, .25, .13, 430); stack(.58, 0, 0, 5, 431, .8); q = pot(.79, 0, 0, .05, .08); bush(.79, 0, q, 12, .17, .8, 432, w=.24)
            if i == 0:
                with at(1.192, -.004, 0, 0, 0, 0, 1.08): f1car()
                box((.076, .076, .052), (.930, .012, .026), wood(WALNUT, 'x'), .003)      # a block, so the cube shows over the car
                with at(.930, .012, .052, 0, 0, .55): rubik(); q = lib._stack[-1].translation; spot('cube', tuple(q - Vector((.045, .045, .05))), tuple(q + Vector((.045, .045, .062))))
            if i == 1:
                q = stack(.13, 0, 0, 4, 433, .8)
                with at(.13, .012, q, 0, 0, .14, .86): camera(True)
            if i == 1: q = pot(.36, 0, 0, .05, .08, ORANGE); bush(.36, 0, q, 12, .18, .8, 434); books(.50, 0, 0, .36, .24, .13, 435); books(.98, 0, 0, .22, .22, .13, 436)
            if i == 2: books(0, 0, 0, .50, .27, .13, 437); q = pot(.64, 0, 0, .055, .09); bush(.64, 0, q, 14, .2, .8, 438); books(.78, 0, 0, .40, .25, .13, 439)
    for i, (y, z, l, f) in enumerate(((1.38, 1.80, .42, None), (.98, 2.17, .62, PINK), (1.08, 2.17, .85, PINK), (.90, 2.17, .40, None), (1.24, 1.45, .34, None), (.34, 2.10, .55, None), (1.30, 2.10, .40, None))): vine((X1 - .165, y, z), l, 440 + i, (-.045, 0), size=.072, fl=f)
    for y, z in ((1.50, 1.98), (.62, 1.98), (1.20, 1.26)):    # paper lanterns under the shelves
        tube([(X1 - .13, y, z + .10), (X1 - .13, y, z + .04)], .002, mat(INK), 3); box((.055, .055, .010), (X1 - .13, y, z + .042), mat(INK), 0); box((.055, .055, .010), (X1 - .13, y, z - .042), mat(INK), 0); box((.046, .046, .075), (X1 - .13, y, z), glow('fairy', '#ffb060', 3), 0, emit='fairy__E'); fairy.append(Vector((X1 - .19, y, z)))
    with at(X1, 0, 0, 0, 0, -pi / 2):
        P = lambda *a, **k: poster(*a, y=-.002, **k); P(.34, .06, 1.90, 'film_leap', tilt=.015); P(.30, .10, 1.36, 'film_interstellar', tilt=-.02)
with at(kc - .045, .0, .80, 0, 0, -pi / 2, .92): turntable()
hot['notes'] = dict(c=(kc - .06, .02, .98))
spot('turntable', (kc - .23, -.20, .80), (kc + .14, .20, .95), (.60, -.46, 1.42), (kc - .02, .04, .90))
with at(kc + .02, -.32, .80, 0, 0, -pi / 2 - .1, .84): speaker()
# television turned to the middle of the room, with the console and both controllers plugged in
VX, VY, VA = 1.258, .715, math.radians(-36); PX, PY = kf + .115, .365
with at(VX, VY, .80, 0, 0, VA, .96):
    tv(); box((.135, .19, .015), (.03, .068, .4145), mat('#2f4fb0', .05), .001, (0, 0, 1.3)); box((.135, .19, .015), (.035, .070, .4300), mat('#e0584c', .05), .001, (0, 0, 1.75))
    vq = lib._stack[-1]; tv_back = vq @ Vector((.03, .322, .100)); av = [vq @ Vector((.050 + i * .021, -.024, .212 - .158)) for i in range(3)]; vc, vf = vq @ Vector((.0, 0, .235)), vq @ Vector((.02, -1.02, .37)); spot('tv', (VX - .18, VY - .14, .80), (X1 - .02, VY + .34, 1.23), tuple(vf), tuple(vc))
with at(PX, PY, .80, 0, 0, -pi / 2 + .06): ps2(); ps2_back = lib._stack[-1] @ Vector((.10, .091, .030))
spot('ps2', (PX - .10, PY - .16, .80), (PX + .10, PY + .16, .89))
for i, q in enumerate(av): cord([q, q + Vector((-.030, -.018, -.004)), (VX + .010 - .010 * i, .615 - .006 * i, .806), (PX + .03 + .004 * i, .560, .806), (PX + .02, PY + .165 + .004 * i, .815), (PX + .07, PY + .145, .83)], .0026, mat((YELLOW, WHITE, RED)[i], 0))

# ============================================================ south wall: wardrobe, jackets, door
with group('S'):
    with at(0, Y0, 0, 0, 0, pi):   # facing +y; local x runs right to left
        P = lambda *a, **k: poster(*a, y=-.002, **k); q0 = 1.13
        box((.78, .36, 2.05), (q0, -.185, 1.025), dk('z'), .008); [box((.365, .016, 1.90), (q0 + s * .19, -.372, 1.05), wood('#3a4478', 'z'), .006) for s in (-1, 1)]; [cyl(.007, .007, .14, (q0 + s * .03, -.395, 1.05), mat(BRASS), seg=8) for s in (-1, 1)]
        box((.38, .28, .20), (q0 + .195, -.18, 2.15), mat('#7b4a62'), .01); stack(q0 + .195, -.18, 2.25, 4, 500)
        with at(q0 - .246, -.268, 2.05, 0, 0, pi + .60, 1.18): airliner()
        with at(q0 - .19, -.383, 0): P(.25, 0, 1.48, 'city_colombo', tilt=.02)
        box((.62, .025, .07), (.328, -.012, 1.70), wd('x'), .004)
        for x in (.125, .530): cyl(.008, .008, .05, (x, -.045, 1.70), mat(INK), (pi / 2, 0, 0), 8); ball(.011, (x, -.072, 1.70), mat(INK), seg=8)
        with at(.125, 0, 1.70): varsity()
        with at(.530, 0, 1.70): hoodie()
        P(.40, .31, 2.26, 'city_ny', tilt=.015)
        before = list(objs)
        with at(.60, -.170, .006, -.15, 0, -.95): pennyboard()      # stands on its tail and leans on the side of the wardrobe
        board = [o for o in objs if o not in before]; lean(board, (-1, 0, 0), .001); spot('penny', *(tuple(f(v.co[i] for o in board for v in o.data.vertices) for i in range(3)) for f in (min, max)))
with group('S'):
    with at(DX, Y0, 0, 0, 0, pi):      # door to the hallway with a mini hoop, and a car print above
        box((.66, .04, 2.004), (0, -.015, 1.002), mat('#c9a27a', .12), .006)
        for h, z in ((.60, .44), (.945, 1.3725)):
            for q in (-1, 1): box((.235, .010, h), (q * .148, -.037, z), mat('#b98d68', .12), .008); box((.185, .010, h - .05), (q * .148, -.042, z), mat('#cfa980', .12), .006)
        for q in (-1, 1): box((.06, .055, 2.04), (q * .360, -.020, 1.02), wn('z'), .004)
        box((.78, .055, .065), (0, -.020, 2.04), wn('x'), .004); box((.035, .006, .13), (.272, -.038, .98), mat(BRASS), .002); cyl(.010, .010, .05, (.272, -.06, 1.0), mat(BRASS), (pi / 2, 0, 0), 8); ball(.026, (.272, -.088, 1.0), mat(BRASS), seg=12)
        for z in (.30, 1.05, 1.80): box((.012, .008, .08), (-.327, -.040, z), mat(BRASS), 0)
        with at(0, -.035, 1.565): hoop()
        poster(.33, .02, 2.40, 'car_skyline', y=-.002, tilt=-.015); poster(.105, -.15, .98, 'hello', y=-.048, tilt=.06, tape=False)
spot('jet', (-1.12, Y0 + .02, 2.05), (-.68, Y0 + .42, 2.34))
RIM = Vector((DX, Y0 + .17, 1.565)); hot['rim'] = dict(c=tuple(RIM)); spot('hoop', (DX - .21, Y0 + .03, 1.42), (DX + .21, Y0 + .28, 1.84), (.12, .62, 1.38), (DX, Y0, 1.22))

# ============================================================ floor
with at(.32, -.46, .008, 0, 0, .03): sheet(lambda u, v: ((u - .5) * 1.18, (v - .5) * 1.57, .004 * math.sin(u * 9) * math.sin(v * 11)), 6, 8, pic('rug'), .008, name='rug', boost=1.5)
stack(.115, .60, 0, 4, 82, 1.0); stack(-.12, -.50, .018, 2, 83, 1.0); stack(-.60, -.78, 0, 3, 86, 1.1)
with at(-.56, -1.20, .002, 0, 0, .5): z = stack(0, 0, 0, 1, 84, 1.3); card(.21, .315, (0, 0, z + .004), pic('comic0'), (-pi / 2, 0, .1), boost=1.3, depth=.004)
with at(.45, -.62, .018, 0, 0, .55): gamepad(INK)
with at(.12, -.80, .018, 0, 0, -.25): gamepad('#aeb4cc')
black = mat('#1b1c30', 0); fx = PX - .10      # cables: console, over the edge of the cabinet, across the floor
cord([(fx + .02, PY + .052, .815), (fx - .02, PY + .055, .812), (kf - .022, PY + .06, .775), (kf - .026, PY + .05, .45), (kf - .030, PY + .06, .08), (kf - .10, PY + .07, .012), (.82, .37, .014), (.62, .28, .024), (.53, .02, .024), (.60, -.18, .024), (.44, -.36, .024), (.40, -.50, .026), (.432, -.592, .042)], .0042, black, 5)
cord([(fx + .02, PY + .105, .815), (fx - .02, PY + .11, .812), (kf - .022, PY + .125, .775), (kf - .024, PY + .13, .42), (kf - .032, PY + .12, .06), (kf - .12, PY + .12, .010), (.78, .44, .009), (.48, .36, .018), (.24, .20, .024), (.30, -.10, .024), (.12, -.30, .024), (.20, -.52, .024), (.128, -.770, .042)], .0042, black, 5)
# electricity: a socket on the wall and an extension lead under the right end of the desk
PWX, PWY = .985, 1.775
with group('N'):
    with at(1.10, Y1 - .001, .33): wallsocket()
    with at(1.137, Y1 - .0115, .330, pi / 2, 0, 0): wire = ukplug(mat('#f1ebdc', .04))      # cable down
with at(PWX, PWY, 0): holes, tail = extension(); W_ = lib._stack[-1].copy(); tail = W_ @ tail
ends = []
for i, c in enumerate(('#c8323f', '#d8caa4', '#565d86', '#1b1c30')):      # desk lamp, Macintosh, television, console
    with at(*(W_ @ holes[i])): ends.append(ukplug(mat(c, .04)))
back = Y1 - .032; low = .010
cord([wire, wire + Vector((0, -.004, -.05)), (1.165, back, .16), (1.12, back - .004, .070), (.95, back - .006, .046), (.80, back - .012, .030), (.745, 1.825, low + .004), (.758, 1.785, .014), tail], .0040, mat('#f1ebdc', .04))
cord([(.212, 1.812, dz + .008), (.232, 1.836, dz + .006), (.245, 1.853, dz - .012), (.25, back, .52), (.30, back, .24), (.45, back - .004, .085), (.65, back - .010, .060), (ends[0].x - .03, back - .010, .052), ends[0] + Vector((0, .018, 0)), ends[0]], .0036, mat('#c8323f', .04))
cord([(.565, 1.748, dz + .045), (.575, 1.790, dz + .025), (.590, 1.835, dz + .008), (.600, 1.853, dz - .012), (.61, back - .002, .50), (.66, back - .002, .22), (.80, back - .012, .11), (ends[1].x - .02, back - .014, .075), ends[1] + Vector((0, .018, .002)), ends[1]], .0036, mat('#d8caa4', .04))
cord([tv_back, tv_back + Vector((.022, .030, -.030)), (1.488, 1.050, .815), (1.494, 1.097, .809), (1.496, 1.106, .775), (1.496, 1.106, .45), (1.490, 1.125, .08), (1.470, 1.22, low), (1.440, 1.50, low), (1.390, 1.80, low), (1.29, back - .010, low), (1.18, back - .014, low), (ends[2].x + .03, back - .012, .030), ends[2] + Vector((0, .018, 0)), ends[2]], .0038, mat('#565d86', .04))
cord([ps2_back, ps2_back + Vector((.040, .004, -.012)), (1.440, .500, .805), (1.533, .600, .805), (1.536, .900, .805), (1.532, 1.050, .806), (1.528, 1.096, .808), (1.525, 1.106, .775), (1.524, 1.106, .45), (1.520, 1.120, .07), (1.505, 1.23, low), (1.480, 1.52, low), (1.420, 1.835, low), (1.29, back - .001, low), (1.20, back - .002, low), (ends[3].x + .03, back - .002, .034), ends[3] + Vector((0, .020, .004)), ends[3]], .0038, mat('#1b1c30', .04))
card(.18, .27, (.66, -.30, .022), pic('comic3'), (-pi / 2, 0, -.5), depth=.005, boost=1.3)
before = list(objs)
with at(.12, .10, .024, -.26, 0, pi / 2 + .12, .86): backpack()
lean([o for o in objs if o not in before], (-1, 0, 0), .015)      # against the bed
# stool with books
sx, sy = .86, .05
for i in range(4): a = pi / 4 + i * pi / 2; tube([(sx + .10 * math.cos(a), sy + .10 * math.sin(a), .50), (sx + .18 * math.cos(a), sy + .18 * math.sin(a), 0)], .014, dk('z'), 6)
box((.31, .31, .035), (sx, sy, .515), wd('x'), .012); z = stack(sx, sy, .532, 3, 85, 1.1)
with at(sx, sy, z, 0, 0, .5): gamepad('#c9cede') if False else mug(0, 0, 0, YELLOW)
# storage tub, ball, trainers and the rest of the mess
tub(1.095, -1.03); [box((.03, .19, .22), (1.015 + i * .05, -1.03, .20), mat(c), 0, (.06, .07 * i - .1, 0)) for i, c in enumerate((RED, INK, YELLOW, TEAL))]
with part('ball', (.62, -1.38, .115)):
    with at(.62, -1.38, .115): football()
spot('ball', (.50, -1.50, 0), (.74, -1.26, .24))
for s, (x, y, rz) in zip((-1, 1), ((.14, -1.64, .5), (.31, -1.57, .95))):
    with at(x, y, 0, 0, 0, rz, 1.05): sneaker('#d8303f', INK, s)
for i, (k, x, y, a, s) in enumerate((('samba', -1.335, -1.515, .04, 1), ('samba', -1.325, -1.395, -.04, -1), ('force', -1.325, -1.255, .05, 1), ('force', -1.295, -1.122, -.06, -1))):      # under the ladder shelf
    with at(x + .05, y, 0, 0, 0, pi / 2 + a, .98): lowtop(k, s)
spot('sneakers', (.0, -1.80, 0), (.46, -1.42, .2))
with at(.82, -.62, .055, pi / 2 + .2, 0, .8): shuttle()
with at(.05, -1.33, .056, pi / 2 + .2, 0, 2.2): shuttle(TEAL)
cyl(.034, .034, .38, (1.10, -1.42, .034), mat(TEAL), (pi / 2, 0, .5), 12); cyl(.036, .036, .03, (1.10 + .19 * math.sin(.5), -1.42 - .19 * math.cos(.5), .034), mat(WHITE), (pi / 2, 0, .5), 12)
# corner lamp, mini basketball, laundry
LX, LY = 1.362, -1.812
with at(LX, LY, 0): lh = floorlamp()
with group('S'):
    with at(1.290, Y0, 1.10, 0, 0, pi): mirror(.36, 1.06)      # between the door and the lamp
    with at(.180, Y0, 1.16, 0, 0, pi, 1.15): switch()      # for the fairy lights, on the handle side of the door
spot('fairyswitch', (.115, Y0, 1.07), (.245, Y0 + .04, 1.25))
spot('floorlamp', (LX - .19, LY - .19, lh - .24), (LX + .19, LY + .19, lh + .16))
with part('hoopball', (.99, -1.68, .063)):
    with at(.99, -1.68, .063, .5, .3, .4): basketball()
spot('hoopball', (.91, -1.76, 0), (1.07, -1.60, .14))
BX, BY = -.300, -1.735
with at(BX, BY, 0, 0, 0, .4): basket()
for i in (0, 1):
    with at(.04 + i * .12, .83, .002, 0, 0, .1 - i * .25): ball(.05, (0, 0, .012), mat('#d98f86'), (.85, 2.1, .30), seg=10); sheet(lambda u, v: (.043 * math.cos(pi * u), .02 + v * .07, .012 + .05 * math.sin(pi * u) * (1 - .3 * v)), 6, 2, mat('#e9b3a4'), .006)
drape(.46, .40, (BX + .13, BY + .12, .66), [((.29, .29, .47), (BX, BY, .235), (0, 0, .4)), ((.29, .29, .47), (BX, BY, .235), (0, 0, 1.18)), ((.20, .20, .10), (BX, BY, .50), (0, 0, 0)), ground], mat('#6a45c8', .2, (6, 6, 2)), (0, 0, .5), res=.036, frames=36, seed=21, thick=.012, stiff=1, crumple=.08, name='shirt')
tube([(BX + 0.060, BY + 0.175, 0.475), (BX + 0.072, BY + 0.205, 0.503), (BX + 0.087, BY + 0.243, 0.496), (BX + 0.094, BY + 0.262, 0.44), (BX + 0.098, BY + 0.264, 0.34), (BX + 0.110, BY + 0.268, 0.29), (BX + 0.140, BY + 0.294, 0.272)], [.016, .018, .020, .024, .026, .028, .018], mat('#f4f1ea', .1), 8)      # sock
# paper planes on threads
for i, (x, y, z, tilt, s) in enumerate(((-.62, .28, 2.34, (.55, .25, .7), 1.25), (-.70, -.45, 2.50, (.60, -.22, .15), 1.05), (.60, -.98, 2.36, (.15, -.60, 1.6), 1.1))):      # banked so their wings show from the front; the website swings them when somebody pulls
    with group('C'):
        with part(f'string{i}', (x, y, zt(x))): tube([(x, y, zt(x)), (x, y, z)], .0015, mat('#cfd4ee', 0), 3)
        with part(f'plane{i}', (x, y, z)):
            bm = bmesh.new(); v = [bm.verts.new(q) for q in ((0, -.13, .02), (-.075, .09, .035), (-.012, .09, .035), (0, .09, 0), (.012, .09, .035), (.075, .09, .035))]
            for f in ((0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 5, 4)): bm.faces.new([v[k] for k in f])
            add(bm, mat('#ffffff', .04), local=Matrix.Translation((x, y, z)) @ Euler(tilt).to_matrix().to_4x4() @ Matrix.Scale(s, 4), keep=True, smooth=False)

for n_, p, r, a, b in (('mushroom', amber, .11, .14, .11), ('lava', reading, .055, .16, .12)): spot(n_, tuple(p - Vector((r, r, a))), tuple(p + Vector((r, r, b))))

# ============================================================ fairy lights
def garland(a, b, sags, depth, n, grp):
    a, b = Vector(a), Vector(b)
    with group(grp):
        path = [a.lerp(b, i / (sags * 6)) - Vector((0, 0, depth * abs(math.sin(pi * i / 6)))) for i in range(sags * 6 + 1)]; tube(path, .003, mat(INK), 4)
        for i in range(n): k = (i + .5) / n * (len(path) - 1); bulb(path[int(k)].lerp(path[min(len(path) - 1, int(k) + 1)], k % 1) - Vector((0, 0, .025)))
garland((X0 + .06, Y1 - .075, ZL - .10), (X1 - .04, Y1 - .075, ZR - .06), 4, .07, 14, 'N'); garland((X1 - .03, Y1 - .05, ZR - .06), (X1 - .03, Y0 + .1, ZR - .06), 4, .09, 13, 'E'); garland((X1 - .05, Y0 + .04, ZR - .06), (X0 + .3, Y0 + .04, ZL - .24), 4, .08, 11, 'S'); garland((X0 + .04, -.12, ZL - .10), (X0 + .04, Y0 + .1, ZL - .10), 3, .09, 8, 'W')

with group('W'):      # tiny lights along two shelves of the bookcase
    for z in (2.150, 1.450):
        a, b = Vector((X0 + .262, -.03, z)), Vector((X0 + .262, 1.80, z)); path = [a.lerp(b, i / 30) - Vector((0, 0, .055 * abs(math.sin(pi * i / 6)))) for i in range(31)]; tube(path, .002, mat(INK), 4)
        for i in range(14): k = (i + .5) / 14 * 30; bulb(path[int(k)].lerp(path[int(k) + 1], k % 1) - Vector((0, 0, .014)), .011, 6, tiny)

# ============================================================ lights: each group is baked on its own and coloured by the website
def light(name, kind, loc, energy, color, grp_, size=.1, aim=None, sy=None, cone=2.):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = color
    if kind == 'SUN': l.angle = size
    elif kind == 'AREA': l.shape = 'RECTANGLE'; l.size = size; l.size_y = sy or size
    else: l.shadow_soft_size = size
    if kind == 'SPOT': l.spot_size = cone; l.spot_blend = .6
    o = bpy.data.objects.new(name, l); o.location = loc; o['group'] = grp_; bpy.context.scene.collection.objects.link(o)
    if aim: o.rotation_euler = Vector(aim).to_track_quat('-Z', 'Y').to_euler()
Wn = (1, 1, 1)
light('dusk', 'AREA', (wc, Y1 - .03, (WZ0 + WZ1) / 2), 26, (.62, .52, 1), 'base', ww - .1, (0, -1, -.12), WZ1 - WZ0 - .1); light('glowband', 'AREA', (wc, Y1 - .03, WZ0 + .3), 10, (1, .46, .46), 'base', ww - .1, (.1, -1, -.35), .4)
light('viewer', 'AREA', (.1, Y0 + .25, 2.3), 15, Wn, 'fill', 1.8, (0, 1, -.45), 1.0)
light('sconce', 'SPOT', sc + Vector((.03, -.04, -.05)), 15, Wn, 'lamps', .03, (.12, -.10, -1), cone=2.6); light('sconce2', 'POINT', sc + Vector((.03, -.07, -.06)), 3, Wn, 'lamps', .04)
light('gooseneck', 'SPOT', dl + Vector((-.01, -.03, -.05)), 15, Wn, 'lamps', .03, (.05, -.20, -1), cone=2.7); light('gooseneck2', 'POINT', dl + Vector((-.02, -.05, -.07)), 3, Wn, 'lamps', .04)
for i, p in enumerate(fairy): light(f'f{i}', 'POINT', p + Vector((-.05 if p.x > 1.4 else (.05 if p.x < -1.4 else 0), -.05 if p.y > 1.7 else (.05 if p.y < -1.8 else 0), -.01)), .75, Wn, 'fairy', .025)
light('moon', 'SPOT', (-.95, .45, 6.6), 5200, (.66, .70, 1), 'base', .10, (.10 + .95, -.42 - .45, -6.6), cone=.62); light('skyglow', 'AREA', (0, SKY[1], SKY[2] + .02), 7, (.55, .52, 1), 'base', .8, (0, 0, -1), 1.1)
light('floorlamp', 'POINT', (LX, LY, lh - .02), 8, Wn, 'lamps', .12); light('floorlamp_down', 'SPOT', (LX, LY, lh + .02), 34, Wn, 'lamps', .08, (-.16, .22, -1), cone=2.1); light('floorlamp_up', 'SPOT', (LX, LY, lh - .02), 16, Wn, 'lamps', .08, (0, 0, 1), cone=1.9); light('tube', 'AREA', vc + (vq.to_3x3() @ Vector((0, -.05, 0))), 3.2, Wn, 'tv', .26, tuple(vq.to_3x3() @ Vector((0, -1, -.12))), .20)
light('salt', 'POINT', salt + Vector((0, 0, .115)), 9, Wn, 'bedside', .07); light('hearth', 'POINT', (-.1, -.6, 1.5), 4, Wn, 'bedside', .3)   # soft bounce so the front of the room feels lived in
light('mushroom', 'POINT', amber, 7, Wn, 'bedside', .07); light('orb', 'POINT', reading + Vector((.06, 0, 0)), 3.2, Wn, 'bedside', .05)      # in front of the books, so it reaches the bed
for i, p in enumerate(tiny): light(f't{i}', 'POINT', p + Vector((.03, 0, 0)), .16, Wn, 'fairy', .02)
[light(f'neon{i}', 'POINT', (nx + (i - 1) * .18, Y1 - .07, nz), 3.2, Wn, 'neon', .06) for i in range(3)]
light('screen', 'AREA', Vector(c_) + Vector((0, -.05, 0)), 2.6, Wn, 'screen', .20, (-.10, -1, -.10), .14)
# midday: sun through the window and the skylight, with blue sky around it (the afternoon and early morning are in bake_sun.py)
light('sun', 'SUN', (0, 4, 5), 9., (1, .74, .42), 'day', .012, (-.05, -1, -.70)); light('daysky', 'AREA', (wc, Y1 - .03, (WZ0 + WZ1) / 2), 24, (.80, .88, 1), 'day', ww - .1, (0, -1, -.15), WZ1 - WZ0 - .1); light('dayroof', 'AREA', (0, SKY[1], SKY[2] + .02), 10, (.80, .88, 1), 'day', .8, (0, 0, -1), 1.1)
w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam
bpy.context.scene['walls'] = json.dumps({'N': [0, 1, Y1], 'E': [1, 0, X1], 'S': [0, -1, -Y0], 'W': [-1, 0, -X0], 'C': [ZL, (ZR - ZL) / (X1 - X0), X0, X1]})
bpy.context.scene['spots'] = json.dumps({'spots': hot, 'pivots': lib.pivots, 'window': [WX0, WX1, WZ0, WZ1]})
for k, v in emissive.items():
    for o in v: o['emit'] = k
tidy_leaves((X0, Y0, 0), (X1, Y1, 9))
flat = [o.name for o in objs if any(p.area < 1e-11 for p in o.data.polygons)]; assert not flat, f'faces without area, which crash the packing of the bake: {flat}'
tris = {}
for o in objs: tris[o['grp']] = tris.get(o['grp'], 0) + sum(len(p.vertices) - 2 for p in o.data.polygons)
big = {}
for o in objs: big[o.name.split('.')[0]] = big.get(o.name.split('.')[0], 0) + sum(len(p.vertices) - 2 for p in o.data.polygons)
print('@@ objects', len(objs), 'tris', sum(tris.values()), tris, 'cat', round(catz, 2)); print('@@ by name', sorted(big.items(), key=lambda t: -t[1])[:8], [(o.name, len(o.data.polygons)) for o in sorted(objs, key=lambda o: -len(o.data.polygons))[:5]])
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE_, 'room.blend'))
