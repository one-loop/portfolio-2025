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
MS_ = .10      # the south wall is painted from here to the east corner, local x runs right to left
with group('S'):
    with at(0, Y0, 0, 0, 0, pi):
        S = lambda pts, m, **k: prism(pts, T, (0, 0, 0), m, **k); zs = lambda x: zt(-x)
        S([(MS_, 0), (-X0 + T, 0), (-X0 + T, zs(-X0 + T)), (MS_, zs(MS_))], wallS, boost=.7); S([(-X1 - T, 0), (MS_, 0), (MS_, zs(MS_)), (-X1 - T, zs(-X1 - T))], pic('mural_n'), img=True, area=(-X1 - T, .02, MS_, .02 + (MS_ + X1 + T) / pic('mural_n').aspect), oid=4, boost=1)
        box((-X0 - MS_, .02, .10), ((MS_ - X0) / 2, -.01, .05), dk('x'), 0)
sl = math.atan2(ZR - ZL, X1 - X0); L_ = math.hypot(X1 - X0 + 2 * T, ZR - ZL)
with group('C'):
    with at(0, (Y0 + Y1) / 2, (ZL + ZR) / 2, 0, -sl, 0):
        box((L_, Y1 - Y0 + 2 * T, .06), (0, 0, .03), mat('#22386e', .2), 0, boost=.5)
        for y in (-1.2, .9): box((L_ - .1, .08, .07), (0, y, -.035), wn('x'), .006)
        for x in (-1.02, 1.0): box((.09, Y1 - Y0, .09), (x, 0, -.055), wd('y'), .006)

# ============================================================ window
fr = mat('#26274a', .1); wc, ww = (WX0 + WX1) / 2, WX1 - WX0
with group('N'):
    for x, w, dd in ((WX0 + .03, .06, .07), (WX1 - .03, .06, .07), (WX0 + .45, .06, .07), (.10, .035, .05), (WX0 + .45 + .43, .03, .05)): box((w, dd, WZ1 - WZ0), (x, Y1 + .02, (WZ0 + WZ1) / 2), fr, .004)
    for z, h in ((WZ0 + .025, .05), (WZ1 - .025, .05)): box((ww, .07, h), (wc, Y1 + .02, z), fr, .004)
    for z in (WZ0 + .31, WZ0 + .62, WZ0 + .92): box((ww - .45, .045, .03), (wc + .225, Y1 + .02, z), fr, .003)
    box((ww + .14, .17, .04), (wc, Y1 - .055, WZ0 - .02), wd('x'), .006); box((ww + .14, .035, .08), (wc, Y1 - .005, WZ1 + .04), wd('x'), .005)
    for x in (WX0 - .035, WX1 + .035): box((.07, .03, WZ1 - WZ0), (x, Y1 - .005, (WZ0 + WZ1) / 2), wd('z'), .005)
    card(ww + .02, WZ1 - WZ0 + .02, (wc, Y1 + T - .008, (WZ0 + WZ1) / 2), glow('city', '#8f6fc0', 1.1), emit='city__N', depth=.002)
    spot('window', (WX0, Y1 - .1, WZ0), (WX1, Y1 + .1, WZ1), (-.12, .10, 1.60), (-.20, 1.9, 1.56))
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
    lz = 2.253; box((X1 - X0 - .02, .24, .035), (0, Y1 - .12, lz - .018), wn('x'), .005)
    for x in (-1.2, -.2, .8): box((.03, .20, .03), (x, Y1 - .10, lz - .053), wn('y'), 0)
    ac = mat('#7f88b4', .12); box((.62, .20, .22), (-.93, Y1 - .115, lz + .11), ac, .02, seg=2); box((.56, .012, .012), (-.93, Y1 - .216, lz + .065), mat(INK), 0); box((.56, .012, .030), (-.93, Y1 - .214, lz + .040), mat('#5f689a'), 0); box((.026, .004, .010), (-.70, Y1 - .216, lz + .17), mat('#7dff9a', 0), 0)
    with at(-.30, Y1 - .11, lz, 0, 0, .06, .86): boombox()
    spot('boombox', (-.52, Y1 - .22, lz), (-.08, Y1, lz + .28))
    with at(.02, Y1 - .13, lz): z = pot(0, 0, 0, .05, .08); bush(0, 0, z, 14, .20, .7, 11)
    vine((-.02, Y1 - .20, 2.33), .30, 21, (0, -.05)); vine((.08, Y1 - .20, 2.33), .20, 22, (0, -.05))
    for i, im in enumerate(('leafprint', 'subway', 'dunes')): framed(.075, .10, .15 + i * .10, lz + .066, im, (WALNUT, INK, CREAM)[i], Y1 - .15 + i * .01)
    z = pot(.46, Y1 - .13, lz, .055, .09, ORANGE); bush(.46, Y1 - .13, z, 12, .22, .8, 12); books(.55, Y1 - .11, lz, .18, .24, .15, 41); z = pot(.82, Y1 - .13, lz, .06, .09); bush(.82, Y1 - .13, z, 12, .20, .8, 13)
    for i, (x, l) in enumerate(((.42, .40), (.50, .62), (.58, 1.02), (.64, .86), (.71, .58), (.88, .30))): vine((x, Y1 - .19, 2.32), l, 50 + i, (0, -.055), .018, .076)
    books(.93, Y1 - .11, lz, .30, .17, .15, 42)
    # headroom gallery: films, the clock and a neon loop
    P = lambda *a, **k: poster(*a, y=Y1 - .002, **k); P(.37, -1.07, 2.775, 'film_runner', tilt=.012); P(.34, -.66, 2.75, 'film_spirited', tilt=-.02); framed(.12, .16, -.36, 2.655, 'leafprint', WALNUT, Y1 - .012)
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
    # lit corner: the car print, small pictures and the brass wall lamp
    P(.35, 1.17, 1.665, 'car_911', tilt=.01); P(.125, .87, 2.05, 'comic1', tilt=-.04); [card(.125, .15, (1.04 + i * .155, Y1 - .006, 2.065 - .012 * i), pic('polaroids', (k / 4 + .004, .01, (k + 1) / 4 - .004, .99)), (0, (-.05, .06, -.03)[i], 0), depth=.0015, boost=1.3) for i, k in enumerate((1, 3, 0))]; P(.095, .84, 1.30, 'notes', tilt=.05, tape=False)
    tube([(.80, Y1, 1.62), (.80, 1.80, 1.66), (.84, 1.72, 1.67), (.90, 1.66, 1.63)], .008, mat(BRASS), 6); cyl(.03, .03, .012, (.80, Y1 - .008, 1.62), mat(BRASS), (pi / 2, 0, 0), 12)
    sc = Vector((.93, 1.63, 1.57)); lathe([(.018, .07), (.03, .06), (.085, -.03), (.079, -.03), (.024, .05)], sc, mat('#e8b04a'), (.35, -.45, 0), 16); ball(.032, sc + Vector((.012, -.012, -.022)), glow('lamps', '#ffe6a8', 5), seg=10, emit='lamps__N'); spot('sconce', (.82, 1.52, 1.47), (1.04, 1.75, 1.69))

# ============================================================ bed
bx, by, bw, bl = -.78, .86, .96, 1.92
box((bw, bl, .30), (bx, by, .19), wn('y'), .01)
for i in range(2): box((.02, .86, .22), (bx + bw / 2 + .008, by - .46 + i * .92, .20), wd('y'), .008); cyl(.014, .014, .03, (bx + bw / 2 + .03, by - .46 + i * .92, .21), mat(INK), (0, pi / 2, 0), 8)
box((bw + .06, .045, .78), (bx, Y1 - .13, .49), mat(NAVY, .15), .02, seg=2)
box((bw - .02, bl - .06, .20), (bx, by - .02, .44), mat('#e9d6b4', .12), .045, seg=2)
ground = ((6, 6, .1), (0, 0, -.05), (0, 0, 0))
drape(1.34, 1.18, (bx + .20, by - .36, .64), [((bw, bl, .20), (bx, by, .44), (0, 0, 0)), ((bw + .05, bl, .32), (bx, by, .19), (0, 0, 0)), ground], pic('duvet'), (0, 0, .10), res=.05, seed=3, thick=.035, stiff=5, crumple=.10, name='duvet', boost=1.1)
drape(.80, .62, (bx + .10, by + .10, .74), [((bw, bl, .28), (bx, by, .47), (0, 0, 0)), ground], mat('#5470b4', .22), (0, 0, -.3), res=.05, frames=45, seed=9, thick=.022, stiff=3, crumple=.12, name='throw')
for w, h, x, y, z, m, ro, s in ((.52, .38, -1.02, 1.52, .66, CREAM, (.55, .05, .12), 1), (.50, .36, -.60, 1.56, .68, YELLOW, (.70, 0, -.12), 5), (.46, .34, -.98, 1.28, .63, '#f0cf86', (.30, .05, -.2), 3), (.32, .32, -.52, 1.33, .67, '#4a66b0', (.55, .1, -.4), 8), (.30, .26, -.40, 1.60, .70, CREAM, (.8, 0, -.5), 11)): pillow(w, h, .085, (x, y, z), mat(m, .14), ro, s, boost=.9)
CX, CY = -.53, .16; catz = top(CX, CY)
with at(CX, CY, catz + .016, 0, 0, .25, 1.12): cat()
spot('cat', (CX - .22, CY - .20, catz), (CX + .22, CY + .20, catz + .20))
with at(-1.02, .52, top(-1.02, .52) + .005, 0, 0, .5): card(.19, .285, (0, 0, .004), pic('comic2'), (-pi / 2, 0, 0), depth=.006)
# cabinet at the foot of the bed
cx, cy, cz = -.80, -.32, .64; box((.86, .34, cz), (cx, cy, cz / 2), mat(NAVY, .16), .008); box((.90, .37, .028), (cx, cy, cz + .012), wn('x'), .005)
for s in (-1, 1): box((.40, .014, .54), (cx + s * .21, cy - .172, .33), mat('#2d3568', .14), .006); cyl(.010, .010, .02, (cx + s * .04, cy - .186, .38), mat(BRASS), (pi / 2, 0, 0), 8)
card(.13, .088, (cx + .30, cy - .181, .50), pic('hello'), (0, .08, 0), depth=.001, boost=1.4); card(.11, .11, (cx + .17, cy - .181, .27), pic('record2'), (0, -.2, 0), depth=.001); card(.10, .10, (cx + .31, cy - .181, .20), pic('stickers', (.68, .55, .98, .98)), (0, .15, 0), depth=.001, boost=1.4)
ct = cz + .026; z = stack(-.82, cy + .02, ct, 2, 61, 1.1); mug(-.80, cy, z); card(.15, .225, (-.52, cy - .02, ct + .003), pic('comic1'), (-pi / 2, 0, .3), depth=.004, boost=1.3)
salt = Vector((-1.10, cy, ct)); cyl(.06, .055, .03, salt + Vector((0, 0, .015)), wn('x'), seg=12); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.072)
for v in bm.verts: v.co *= 1 + .22 * noise.noise(v.co * 22); v.co.z *= 1.35
add(bm, glow('bedside', '#ff9a5c', 4), local=L(salt + Vector((0, 0, .115))), smooth=False, emit='bedside__core'); spot('salt', (-1.19, cy - .09, ct), (-1.01, cy + .09, ct + .22))

# ============================================================ desk
dx0, dx1, dy0, dy1, dz = -.22, 1.24, 1.17, 1.84, .74; dc, dm = (dx0 + dx1) / 2, (dy0 + dy1) / 2
box((dx1 - dx0, dy1 - dy0, .035), (dc, dm, dz - .017), wd('x'), .006, boost=1.2); box((dx1 - dx0 - .06, .02, .11), (dc, dy0 + .04, dz - .09), wood('#b5652f', 'x'), .004); cyl(.011, .011, .025, (dc - .25, dy0 + .02, dz - .09), mat(INK), (pi / 2, 0, 0), 8)
for x in (dx0 + .025, dx0 + .40, dx1 - .025): box((.03, dy1 - dy0 - .06, dz - .035), (x, dm, (dz - .035) / 2), wn('z'), .003)
box((.36, .58, .022), (dx0 + .21, dm, .36), wn('x'), 0); stack(dx0 + .21, dy0 + .16, .371, 7, 63, .95); stack(dx0 + .22, dy0 + .42, .371, 5, 64)
lathe([(0, 0), (.105, 0), (.135, .23), (.145, .23), (.145, .255), (.12, .255), (.10, .03), (0, .03)], (dx0 + .21, dy0 + .13, 0), mat('#c8584c'), seg=16); [ball(.045, (dx0 + .16 + i * .05, dy0 + .11 + .03 * (i % 2), .25 + .012 * i), mat(WHITE, .1), seg=6, smooth=False) for i in range(3)]
for i, (c, h) in enumerate((('#d07a68', .34), ('#b8635c', .30), (WHITE, .24))): box((.075, .24, h), (.30 + i * .085, 1.48, h / 2), mat(c), .004)
# Macintosh, turned slightly to the room
MX, MY, MS = .52, 1.43, 1.20
with at(MX, MY, dz, 0, 0, -.10, MS):
    macintosh(); poster(.042, -.078, .066, 'notes', 0, .06, False)
    with at(.02, .13, .345): stack(0, 0, .008, 2, 71, .55)
    c_ = lib._stack[-1] @ Vector((0, 0, .345 / 2 + .010 + .062)); f_ = lib._stack[-1] @ Vector((0, -.40, .345 / 2 + .074)); spot('mac', (MX - .17, MY - .02, dz), (MX + .17, MY + .33, dz + .43), tuple(f_), tuple(c_))
with at(MX + .02, MY - .155, dz, 0, 0, .03, 1.05): keyboard()
with at(MX + .275, MY - .14, dz, 0, 0, -.2, 1.05): mouse()
tube([(MX + .275, MY - .09, dz + .02), (MX + .28, MY + .02, dz + .006), (MX + .21, MY + .14, dz + .006)], .003, mat('#b3a688'), 4)
# globe (the map itself is drawn by the website so it can spin)
GX, GY, GR = 1.02, 1.53, .125; GC = Vector((GX, GY, dz + .205)); tl = math.radians(23.4)
lathe([(0, 0), (.080, 0), (.076, .016), (.026, .026), (.014, .036), (.012, .060), (0, .062)], (GX, GY, dz), wn('x'), seg=20); arc = [GC + Vector(((GR + .016) * math.sin(a + tl), 0, (GR + .016) * math.cos(a + tl))) for a in [pi * i / 14 for i in range(15)]]; tube(arc, .0055, mat(BRASS), 6); [cyl(.009, .009, .02, GC + Vector((s * (GR + .010) * math.sin(tl), 0, s * (GR + .010) * math.cos(tl))), mat(BRASS), (0, tl, 0), 8) for s in (-1, 1)]
gl = ball(GR, GC, mat('#2f7ac8'), seg=32); objs.remove(gl); gl['proxy'] = 1; hot['globeBall'] = dict(c=tuple(GC), r=GR, tilt=tl); spot('globe', (GX - .14, GY - .14, dz), (GX + .15, GY + .14, dz + .35), (GX - .02, GY - .80, dz + .32), (GX, GY, dz + .20))
# lamp and the rest of the desk
tube([(.20, 1.75, dz + .01), (.20, 1.75, dz + .36), (.18, 1.71, dz + .47), (.14, 1.62, dz + .52), (.09, 1.53, dz + .50), (.07, 1.48, dz + .46)], .009, mat(INK), 6); lathe([(0, 0), (.065, 0), (.06, .016), (0, .02)], (.20, 1.75, dz), mat(INK), seg=14)
dl = Vector((.06, 1.45, dz + .42)); lathe([(.014, .06), (.026, .055), (.066, -.03), (.061, -.03), (.02, .045)], dl, mat('#c8323f'), (.40, .30, 0), 16); ball(.027, dl + Vector((-.004, -.012, -.02)), glow('lamps', '#ffe6a8', 5), seg=10, emit='lamps__core'); spot('desklamp', (-.03, 1.36, dz + .35), (.24, 1.79, dz + .54))
z = pot(-.10, 1.64, dz, .055, .085, '#d7b59a'); bush(-.10, 1.64, z, 28, .20, .9, 31, LEAF[2:4] + LEAF[:1], fl=YELLOW); stack(.10, 1.68, dz, 3, 65, .72)
mug(.25, 1.36, dz, TEAL); hot['steam'] = dict(c=(.25, 1.36, dz + .07))
with at(.04, 1.315, dz + .002, 0, 0, .12): card(.33, .22, (0, 0, .004), pic('sketch'), (-pi / 2, 0, 0), depth=.008, boost=1.3); box((.34, .23, .004), (0, 0, .001), mat(INK), 0); cyl(.005, .005, .15, (.08, -.03, .014), mat(YELLOW), (pi / 2, 0, .9), 6)
with at(1.12, 1.27, dz, 0, 0, -.35, .9): camera()
lathe([(0, 0), (.030, 0), (.030, .085), (.026, .085), (.026, .01), (0, .01)], (.80, 1.72, dz), mat(TEAL), seg=12); [tube([(.80, 1.72, dz + .02), (.80 + .028 * math.cos(i * 1.3), 1.72 + .028 * math.sin(i * 1.3), dz + .15 + .01 * i)], .0035, mat(c), 4) for i, c in enumerate((RED, YELLOW, INK, ORANGE))]
box((.09, .09, .010), (-.14, 1.27, dz + .005), mat(YELLOW, .05), 0, (0, 0, -.2))
tube([(dx1 - .02, dy0 + .02, dz - .10), (dx1 - .02, dy0 - .05, dz - .10), (dx1 - .02, dy0 - .06, dz - .08)], .006, mat(INK), 5)
with at(dx1 - .02, dy0 - .035, dz - .275, 0, 0, 0, .95): headphones()
# chair: bent-wood seat and back on an office base
with at(.80, .74, 0, 0, 0, .42):
    b = mat(INK, .1); wdc = wood('#dc9550', 'x')
    for i in range(5): a = i * 2 * pi / 5 + .3; box((.24, .038, .03), (.12 * math.cos(a), .12 * math.sin(a), .075), mat('#b9a7a8'), 0, (0, .08, a)); cyl(.025, .025, .03, (.235 * math.cos(a), .235 * math.sin(a), .026), b, (pi / 2, 0, a), 10)
    cyl(.022, .022, .30, (0, 0, .24), b, seg=10); box((.18, .20, .025), (0, 0, .40), b, 0)
    sheet(lambda u, v: ((u - .5) * .43 * (1 - .10 * (2 * v - 1) ** 2), (v - .5) * .42, .425 + .05 * (2 * u - 1) ** 2 * .5 + .02 * (v < .15)), 8, 5, wdc, .018)
    sheet(lambda u, v: ((u - .5) * .42 * (1 - .12 * (2 * v - 1) ** 4), -.215 + .06 * (2 * u - 1) ** 2, .62 + .24 * v), 8, 4, wdc, .016)
    for s in (-1, 1): tube([(s * .10, -.05, .40), (s * .13, -.20, .42), (s * .14, -.215, .55), (s * .14, -.215, .80)], .011, b, 6)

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
                    if k == 2: framed(.12, .15, xx, .095, 'leafprint', WALNUT, -.03, boost=2)
                    if k == 3: q = pot(xx, -.04, 0, .05, .08, ORANGE); bush(xx, -.04, q, 10, .16, .8, 202 + n); vine((xx, -.11, .10), .34, 203 + n, (0, -.05), size=.05)
    with at(X0 + d / 2 + .003, y0 - .015, 0): poster(.19, 0, 2.30, 'cassette', tilt=.03); poster(.165, .005, 1.92, 'comic0', tilt=-.05); poster(.17, -.005, 1.64, 'hello', tilt=.07, tape=False); poster(.17, 0, 1.36, 'leafprint', tilt=-.03)
    with at(xs, y1 - .16, h, 0, 0, pi / 2): q = pot(0, 0, 0, .06, .09); bush(0, 0, q, 12, .20, .8, 210)
    with at(xs, y0 + .3, h, 0, 0, pi / 2): stack(0, 0, 0, 3, 211); 
    for i, (yy, l) in enumerate(((1.60, .7), (1.45, .45), (.02, .60), (.12, .38))): vine((X0 + d + .01, yy, h + .02), l, 220 + i, (.04, 0), size=.072)
    with at(X0, 0, 0, 0, 0, pi / 2):      # travel posters, sport and games between the shelves
        P = lambda *a, **k: poster(*a, y=-.002, **k)
        for i, (n_, t_) in enumerate((('city_paris', .012), ('city_istanbul', -.02), ('city_sf', .015), ('city_ad', -.01))): P(.40, -.35 - i * .43, 2.62 - .02 * (i % 2), n_, tilt=t_)
        P(.38, -.35, 1.95, 'smash', tilt=-.02); P(.38, -.78, 1.93, 'game_ring', tilt=.015); P(.36, -.35, 1.34, 'goal', tilt=.02); framed(.15, .20, -.74, 1.42, 'subway', INK); P(.14, -.72, 1.12, 'dunes', tilt=-.05)
        spot('cities', (X0, -1.88, 2.30), (X0 + .03, -.14, 2.94), (.62, -1.02, 2.10), (X0, -1.0, 2.34))
    # ladder shelf
    ly = -1.36
    for s in (-1, 1): tube([(X0 + .03, ly + s * .27, 1.86), (X0 + .47, ly + s * .27, 0)], .018, wd('z'), 6); box((.03, .03, 1.86), (X0 + .03, ly + s * .27, .93), wd('z'), 0)
    for i, z in enumerate((.32, .74, 1.14, 1.52)):
        dp = .44 - z * .19; box((dp, .54, .022), (X0 + .02 + dp / 2, ly, z), wd('y'), .003)
        with at(X0 + .03 + dp / 2, ly - .25, z + .011, 0, 0, pi / 2):
            if i == 0: books(0, .02, 0, .30, .26, .18, 301); framed(.13, .18, .40, .10, 'leafprint', INK, -.05, boost=2)
            if i == 1: q = pot(.12, -.04, 0, .055, .09); bush(.12, -.04, q, 12, .24, .7, 302, w=.32); stack(.36, 0, 0, 4, 303, .9)
            if i == 2: stack(.13, 0, 0, 5, 304, .9); books(.27, .02, 0, .22, .23, .15, 305)
            if i == 3: q = pot(.12, 0, 0, .05, .08, ORANGE); bush(.12, 0, q, 12, .18, .8, 306); books(.24, .01, 0, .25, .21, .13, 307)
    vine((X0 + .30, ly + .12, 1.55), .50, 310, (.04, 0), size=.06)

z = pot(-1.10, -.80, 0, .18, .26, '#b9583f', 18); bush(-1.10, -.80, z - .02, 60, .56, 1.0, 81, LEAF + ['#c2c85a'], fl='#dfe4ff', w=.68)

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
    with sway(lambda p: (p.z - q) * .7):
        for i in range(20): a = i * 2.4; k = (i + 1) / 20; p = Vector((ex - .03 + .10 * k * math.cos(a), ey1 - .26 + .20 * k * math.sin(a), q + .05 + .20 * (1 - k))); l = r.uniform(.20, .32); tube([(ex, ey1 - .26, q), p], .006, mat('#4b7f48'), 4); leaf(p, a if math.cos(a) < .35 else pi - a, r.uniform(-.2, .35), l, l * .72, r.choice(LEAF[:2] + LEAF[3:4]), 1.1)
    with at(ex, ey0 - .014, 0): poster(.25, 0, 1.52, 'spider', tilt=.03); poster(.17, -.02, 1.22, 'hello', tilt=-.10, tape=False)
    for x, y, c, g, t in ((ex - .055, ey0 - .13, PINK, WHITE, -.10), (ex + .055, ey0 - .17, YELLOW, INK, .09)):      # rackets lean on the end of the shelf
        with at(x, y, 0, -.13, t, 0, 1.18): racket(c, g)
    # low cabinet with the record player
    with group('core'):      # stays when the wall goes, like the record player on it
        kd = .36; kc = X1 - kd / 2 - .003; box((kd, .97, .78), (kc, .64, .39), wn('y'), .008); box((kd + .02, .99, .02), (kc, .64, .79), wd('y'), .004); [box((.014, .46, .35), (X1 - kd - .008, .64 + s * .24, .20 + t * .37), wd('y'), .006) for s in (-1, 1) for t in (0, 1)]; [cyl(.010, .010, .02, (X1 - kd - .02, .64 + s * .06, .20 + t * .37), mat(BRASS), (0, pi / 2, 0), 8) for s in (-1, 1) for t in (0, 1)]
        record_sleeve(1, (X1 - .075, .66, .80), (-.14, 0, -pi / 2), .29); record_sleeve(0, (X1 - .055, .34, .80), (-.14, 0, -pi / 2), .29)
    # stepped wall shelves
    for i, (z, a, b) in enumerate(((1.36, .35, 1.75), (1.72, .55, 1.80), (2.08, .30, 1.70))):
        box((.17, b - a, .024), (X1 - .085, (a + b) / 2, z), wd('y'), .003)
        with at(X1 - .085, b - .02, z + .012, 0, 0, -pi / 2):
            w = b - a
            if i == 0: books(0, .01, 0, .42, .25, .13, 430); stack(.58, 0, 0, 5, 431, .8); q = pot(.82, 0, 0, .05, .08); bush(.82, 0, q, 12, .19, .8, 432); framed(.13, .17, 1.05, .10, 'comic1', INK, -.02, boost=2)
            if i == 1: stack(.13, 0, 0, 4, 433, .8); q = pot(.36, 0, 0, .05, .08, ORANGE); bush(.36, 0, q, 12, .18, .8, 434); books(.50, .01, 0, .36, .24, .13, 435); books(.98, .01, 0, .22, .22, .13, 436)
            if i == 2: books(0, .01, 0, .50, .27, .13, 437); q = pot(.64, 0, 0, .055, .09); bush(.64, 0, q, 14, .2, .8, 438); books(.78, .01, 0, .40, .25, .13, 439)
    for i, (y, z, l, f) in enumerate(((1.38, 1.80, .42, None), (.98, 2.17, .62, PINK), (1.08, 2.17, .85, PINK), (.90, 2.17, .40, None), (.86, 1.45, .40, None), (.34, 2.10, .55, None), (1.68, 2.10, .60, None))): vine((X1 - .165, y, z), l, 440 + i, (-.045, 0), size=.072, fl=f)
    for y, z in ((1.50, 1.98), (.62, 1.98), (1.20, 1.26)):    # paper lanterns under the shelves
        tube([(X1 - .13, y, z + .10), (X1 - .13, y, z + .04)], .002, mat(INK), 3); box((.055, .055, .010), (X1 - .13, y, z + .042), mat(INK), 0); box((.055, .055, .010), (X1 - .13, y, z - .042), mat(INK), 0); box((.046, .046, .075), (X1 - .13, y, z), glow('fairy', '#ffb060', 3), 0, emit='fairy__E'); fairy.append(Vector((X1 - .19, y, z)))
    with at(X1, 0, 0, 0, 0, -pi / 2):
        P = lambda *a, **k: poster(*a, y=-.002, **k); P(.34, .06, 1.90, 'film_leap', tilt=.015); P(.30, .10, 1.36, 'film_interstellar', tilt=-.02)
        # door to the hallway in the front corner, with a car print above
        with at(1.62, 0, 0):
            box((.64, .04, 1.96), (0, -.015, .98), mat('#c9a27a', .12), .006); [box((.23, .012, h), (s * .145, -.040, z), mat('#b98d68', .12), .008) for s in (-1, 1) for h, z in ((.68, .50), (.84, 1.38))]
            for s in (-1, 1): box((.055, .05, 2.02), (s * .348, -.018, 1.01), wn('z'), .004)
            box((.75, .05, .06), (0, -.018, 2.02), wn('x'), .004); ball(.024, (-.25, -.075, .98), mat(BRASS), seg=10); P(.30, .05, 2.345, 'car_skyline', tilt=-.015)
with at(kc, .44, .80, 0, 0, -pi / 2, .92): turntable()
spot('turntable', (kc - .17, .23, .80), (kc + .17, .65, .95), (.72, .02, 1.42), (kc, .50, .90))
with at(kc + .03, 1.00, .80, 0, 0, -pi / 2 - .15, .84): speaker()

# ============================================================ south wall: painted bricks, wardrobe, jackets
with group('S'):
    with at(0, Y0, 0, 0, 0, pi):   # facing +y; local x runs right to left
        P = lambda *a, **k: poster(*a, y=-.002, **k); q0 = 1.13
        box((.78, .36, 2.05), (q0, -.185, 1.025), dk('z'), .008); [box((.365, .016, 1.90), (q0 + s * .19, -.372, 1.05), wood('#3a4478', 'z'), .006) for s in (-1, 1)]; [cyl(.007, .007, .14, (q0 + s * .03, -.395, 1.05), mat(BRASS), seg=8) for s in (-1, 1)]
        box((.40, .28, .20), (q0 - .14, -.18, 2.16), mat('#7b4a62'), .01); stack(q0 + .24, -.18, 2.055, 4, 500)
        with at(q0 - .19, -.383, 0): P(.25, 0, 1.48, 'city_colombo', tilt=.02)
        box((.48, .025, .07), (.42, -.012, 1.70), wd('x'), .004)
        for i, (x, c, l) in enumerate(((.29, '#b8463f', .78), (.54, '#1f6b5e', .70))): cyl(.008, .008, .05, (x, -.045, 1.70), mat(INK), (pi / 2, 0, 0), 6); prism([(-.05, 0), (-.15, -.07), (-.19, -.46), (-.13, -.47), (-.115, -.22), (-.13, -l), (.13, -l), (.115, -.22), (.13, -.47), (.19, -.46), (.15, -.07), (.05, 0)], .06, (x, -.10 - .012 * i, 1.70), mat(c, .24, (8, 8, 1.5)), bevel=.012)
        P(.40, .42, 2.26, 'city_ny', tilt=.015)
spot('mural', (-MS_, Y0 - .02, .9), (X1, Y0 + .02, 2.5), (-.30, .95, 1.62), (.66, Y0, 1.52))

# ============================================================ floor
with at(.32, -.46, .008, 0, 0, .03): sheet(lambda u, v: ((u - .5) * 1.18, (v - .5) * 1.57, .004 * math.sin(u * 9) * math.sin(v * 11)), 6, 8, pic('rug'), .008, name='rug', boost=1.5)
stack(-.10, .52, 0, 4, 82, 1.0); stack(.02, -.06, .016, 2, 83, 1.0); stack(-.60, -.78, 0, 3, 86, 1.1)
with at(-.42, -1.34, .004, 0, 0, .5): z = stack(0, 0, 0, 1, 84, 1.3); card(.21, .315, (0, 0, z + .004), pic('comic0'), (-pi / 2, 0, .1), boost=1.3, depth=.004)
with at(.44, -.94, .018, 0, 0, .55): gamepad(INK)
with at(.12, -1.08, .018, 0, 0, -.25): gamepad(WHITE)
tube([(.46, -.90, .03), (.62, -.74, .024), (.90, -.80, .012), (1.02, -.40, .010), (1.12, .10, .010), (1.14, 1.1, .012), (1.10, 1.62, .012)], .004, mat(INK), 5)
card(.18, .27, (.66, -.30, .022), pic('comic1'), (-pi / 2, 0, -.5), depth=.005, boost=1.3)
with at(-.13, .06, 0, .06, 0, 1.25, .86): backpack()
# stool with books
sx, sy = .97, .06
for i in range(4): a = pi / 4 + i * pi / 2; tube([(sx + .10 * math.cos(a), sy + .10 * math.sin(a), .50), (sx + .18 * math.cos(a), sy + .18 * math.sin(a), 0)], .014, dk('z'), 6)
box((.31, .31, .035), (sx, sy, .515), wd('x'), .012); z = stack(sx, sy, .532, 3, 85, 1.1)
with at(sx, sy, z, 0, 0, .5): gamepad('#c9cede') if False else mug(0, 0, 0, YELLOW)
# storage tub, ball, trainers and the rest of the mess
box((.30, .26, .30), (.99, -1.02, .15), mat('#6d78a6'), .02, taper=1.10); box((.34, .30, .03), (.99, -1.02, .305), mat('#8f9ac6'), .008); [box((.03, .20, .22), (.91 + i * .05, -1.02, .27), mat(c), 0, (.1, .1 * i - .1, 0)) for i, c in enumerate((RED, INK, YELLOW, TEAL))]
with part('ball', (.62, -1.52, .115)):
    with at(.62, -1.52, .115): football()
spot('ball', (.50, -1.64, 0), (.74, -1.40, .24))
for s, (x, y, rz) in zip((-1, 1), ((-.22, -1.66, .5), (-.06, -1.60, .95))):
    with at(x, y, 0, 0, 0, rz, 1.05): sneaker('#d8303f', INK, s)
spot('sneakers', (-.36, -1.80, 0), (.08, -1.46, .2))
with at(.82, -.62, .05, pi / 2 + .2, 0, .8): shuttle()
with at(.30, -1.44, .038, pi / 2 + .2, 0, 2.2): shuttle(TEAL)
cyl(.034, .034, .38, (1.10, -1.42, .034), mat(TEAL), (pi / 2, 0, .5), 12); cyl(.036, .036, .03, (1.10 + .19 * math.sin(.5), -1.42 - .19 * math.cos(.5), .034), mat(WHITE), (pi / 2, 0, .5), 12)
with at(1.16, -1.84, 0): spraycan(PINK)
with at(1.05, -1.78, 0): spraycan('#35c4e0', False)
with at(.86, -1.82, .034, pi / 2, 0, 1.0): spraycan(YELLOW)
for i in (0, 1):
    with at(-.10 + i * .12, .80, 0, 0, 0, .1 - i * .25): ball(.05, (0, 0, .012), mat('#d98f86'), (.85, 2.1, .30), seg=10); sheet(lambda u, v: (.043 * math.cos(pi * u), .02 + v * .07, .012 + .05 * math.sin(pi * u) * (1 - .3 * v)), 6, 2, mat('#e9b3a4'), .006)
drape(.50, .40, (-.62, -1.68, .18), [((.12, .10, .08), (-.62, -1.66, .04), (0, 0, .4)), ground], mat('#6a45c8', .2, (6, 6, 2)), (0, 0, .5), res=.045, frames=40, seed=21, thick=.014, stiff=1, crumple=.10, name='shirt')
for x, y in ((.20, 1.02), (.34, .86), (.16, .74)): ball(.032, (x, y, .03), mat(WHITE, .1), seg=6, smooth=False)
# paper planes on threads
for x, y, z, rz, s in ((-.42, .10, 2.30, .7, 1.), (-.12, -.30, 2.46, 1.6, .8), (-.70, -.45, 2.50, .1, .7)):
    with group('C'), sway(lambda p: .10):
        tube([(x, y, zt(x)), (x, y, z)], .0015, mat('#cfd4ee', 0), 3); bm = bmesh.new(); v = [bm.verts.new(q) for q in ((0, -.13, .02), (-.075, .09, .035), (-.012, .09, .035), (0, .09, 0), (.012, .09, .035), (.075, .09, .035))]
        for f in ((0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 5, 4)): bm.faces.new([v[i] for i in f])
        add(bm, mat('#ffffff', .04), local=Matrix.Translation((x, y, z)) @ Euler((.12, .2, rz)).to_matrix().to_4x4() @ Matrix.Scale(s, 4), keep=True, smooth=False)

# ============================================================ fairy lights
def garland(a, b, sags, depth, n, grp):
    a, b = Vector(a), Vector(b)
    with group(grp):
        path = [a.lerp(b, i / (sags * 6)) - Vector((0, 0, depth * abs(math.sin(pi * i / 6)))) for i in range(sags * 6 + 1)]; tube(path, .003, mat(INK), 4)
        for i in range(n): k = (i + .5) / n * (len(path) - 1); bulb(path[int(k)].lerp(path[min(len(path) - 1, int(k) + 1)], k % 1) - Vector((0, 0, .025)))
garland((X0 + .06, Y1 - .04, ZL - .10), (X1 - .04, Y1 - .04, ZR - .06), 4, .07, 14, 'N'); garland((X1 - .03, Y1 - .05, ZR - .06), (X1 - .03, Y0 + .1, ZR - .06), 4, .09, 13, 'E'); garland((X1 - .05, Y0 + .04, ZR - .06), (X0 + .3, Y0 + .04, ZL - .24), 4, .08, 11, 'S'); garland((X0 + .04, -.12, ZL - .10), (X0 + .04, Y0 + .1, ZL - .10), 3, .09, 8, 'W')

# ============================================================ lights: each group is baked on its own and coloured by the website
def light(name, kind, loc, energy, color, grp_, size=.1, aim=None, sy=None, cone=2.):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = color
    if kind == 'AREA': l.shape = 'RECTANGLE'; l.size = size; l.size_y = sy or size
    else: l.shadow_soft_size = size
    if kind == 'SPOT': l.spot_size = cone; l.spot_blend = .6
    o = bpy.data.objects.new(name, l); o.location = loc; o['group'] = grp_; bpy.context.scene.collection.objects.link(o)
    if aim: o.rotation_euler = Vector(aim).to_track_quat('-Z', 'Y').to_euler()
Wn = (1, 1, 1)
light('dusk', 'AREA', (wc, Y1 - .03, (WZ0 + WZ1) / 2), 26, (.62, .52, 1), 'base', ww - .1, (0, -1, -.12), WZ1 - WZ0 - .1); light('glowband', 'AREA', (wc, Y1 - .03, WZ0 + .3), 10, (1, .46, .46), 'base', ww - .1, (.1, -1, -.35), .4)
light('viewer', 'AREA', (.1, Y0 + .25, 2.3), 17, Wn, 'fill', 1.8, (0, 1, -.45), 1.0)
light('sconce', 'SPOT', sc + Vector((.03, -.04, -.05)), 36, Wn, 'lamps', .03, (.12, -.10, -1), cone=2.6); light('sconce2', 'POINT', sc + Vector((.03, -.07, -.06)), 7, Wn, 'lamps', .04)
light('gooseneck', 'SPOT', dl + Vector((-.01, -.03, -.05)), 22, Wn, 'lamps', .03, (.05, -.20, -1), cone=2.7); light('gooseneck2', 'POINT', dl + Vector((-.02, -.05, -.07)), 5, Wn, 'lamps', .04)
for i, p in enumerate(fairy): light(f'f{i}', 'POINT', p + Vector((-.05 if p.x > 1.4 else (.05 if p.x < -1.4 else 0), -.05 if p.y > 1.7 else (.05 if p.y < -1.8 else 0), -.01)), .75, Wn, 'fairy', .025)
light('salt', 'POINT', salt + Vector((0, 0, .115)), 7, Wn, 'bedside', .07); light('hearth', 'POINT', (-.1, -.6, 1.5), 9, Wn, 'bedside', .3)   # soft bounce so the front of the room feels lived in
[light(f'neon{i}', 'POINT', (nx + (i - 1) * .18, Y1 - .07, nz), 3.2, Wn, 'neon', .06) for i in range(3)]
light('screen', 'AREA', Vector(c_) + Vector((0, -.05, 0)), 2.6, Wn, 'screen', .20, (-.10, -1, -.10), .14)
w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam
bpy.context.scene['walls'] = json.dumps({'N': [0, 1, Y1], 'E': [1, 0, X1], 'S': [0, -1, -Y0], 'W': [-1, 0, -X0], 'C': [ZL, (ZR - ZL) / (X1 - X0), X0, X1]})
bpy.context.scene['spots'] = json.dumps({'spots': hot, 'pivots': lib.pivots, 'window': [WX0, WX1, WZ0, WZ1]})
for k, v in emissive.items():
    for o in v: o['emit'] = k
tris = {}
for o in objs: tris[o['grp']] = tris.get(o['grp'], 0) + sum(len(p.vertices) - 2 for p in o.data.polygons)
big = {}
for o in objs: big[o.name.split('.')[0]] = big.get(o.name.split('.')[0], 0) + sum(len(p.vertices) - 2 for p in o.data.polygons)
print('@@ objects', len(objs), 'tris', sum(tris.values()), tris, 'cat', round(catz, 2)); print('@@ by name', sorted(big.items(), key=lambda t: -t[1])[:8], [(o.name, len(o.data.polygons)) for o in sorted(objs, key=lambda o: -len(o.data.polygons))[:5]])
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE_, 'room.blend'))
