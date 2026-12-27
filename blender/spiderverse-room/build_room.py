"""Builds the NYC bedroom. Run: Blender -b --python build_room.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from lib import *
random.seed(21)
X0, X1, Y0, Y1, H = -2.4, 2.6, -1.9, 1.9, 2.7     # room interior
INK, CREAM, WHITE = '#1b1436', '#f3e3c3', '#efe9e2'
WOOD, DARKWOOD, HONEY = '#c47a3c', '#6b3a2c', '#e0a04e'
TEAL, PINK, YELLOW, PURPLE, ORANGE, BLUE = '#1f9aa3', '#ee3f7c', '#f6c244', '#57068c', '#f2743a', '#3252c4'
BOOKS = [PINK, YELLOW, TEAL, ORANGE, BLUE, '#7b3fb8', CREAM, '#2b2350', '#d8344b', '#3fae74', WHITE, '#f29bb0']

# ============================================================ shell
floor = bricks('floor', '#b5683a', '#8f4a30', '#3a1c2c', (0, 1), 1.15, .125, .006, .37, .28)
brick = bricks('brick', '#a8483c', '#8a3440', '#4c2840', (0, 2), .235, .078, .010, .5, .30)
brickL = bricks('brickL', '#a8483c', '#8a3440', '#4c2840', (1, 2), .235, .078, .010, .5, .30)
plaster = mat('#4d9a9c', .16, (1.6, 1.6, 1.6)); trim = mat('#ece0cc', .1); slab = mat('#5a3550')
T = .14
box((X1 - X0 + T, Y1 - Y0 + T, .10), ((X0 + X1 - T) / 2, (Y0 + Y1 + T) / 2, -.05), floor, 0, oid=1, boost=.9)
box((X1 - X0 + T + .04, Y1 - Y0 + T + .04, .12), ((X0 + X1 - T) / 2, (Y0 + Y1 + T) / 2, -.165), slab, .01, oid=2, boost=.4)
WX0, WX1, WZ0, WZ1 = -.75, .45, .92, 2.25         # window opening
yb = Y1 + T / 2
for x0, x1, z0, z1 in ((X0 - T, WX0, 0, H), (WX1, X1, 0, H), (WX0, WX1, 0, WZ0), (WX0, WX1, WZ1, H)):
    box((x1 - x0, T, z1 - z0), ((x0 + x1) / 2, yb, (z0 + z1) / 2), brick, 0, oid=3, boost=.8)
CY0, CY1, CZ = -1.72, -.78, 2.08                  # closet opening
xl = X0 - T / 2
for y0, y1, z0, z1 in ((Y0, CY0, 0, H), (CY1, Y1, 0, H), (CY0, CY1, CZ, H)):
    box((T, y1 - y0, z1 - z0), (xl, (y0 + y1) / 2, (z0 + z1) / 2), plaster, 0, oid=4, boost=.6)
box((X1 - X0 + T, T + .03, .05), ((X0 + X1 - T) / 2, yb, H + .025), trim, .01, boost=.4); box((T + .03, Y1 - Y0, .05), (xl, 0, H + .025), trim, .01, boost=.4)
box((X1 - X0, .025, .14), ((X0 + X1) / 2, Y1 - .012, .07), trim, .006); box((.025, Y1 - CY1, .14), (X0 + .012, (Y1 + CY1) / 2, .07), trim, .006)
box((.03, Y1 - Y0, .07), (X0 + .015, 0, H - .06), trim, .01, boost=.5)

# closet recess -------------------------------------------------
cin = mat('#3b2f62', .2); cd = .58
box((.04, CY1 - CY0 + .08, CZ + .04), (X0 - cd, (CY0 + CY1) / 2, CZ / 2), cin, 0, oid=5, boost=.6)
for y in (CY0 - .02, CY1 + .02): box((cd - T + .02, .04, CZ + .04), (X0 - T - (cd - T) / 2, y, CZ / 2), cin, 0, oid=5, boost=.6)
box((cd, CY1 - CY0 + .08, .04), (X0 - cd / 2 - .02, (CY0 + CY1) / 2, CZ + .02), cin, 0, oid=5, boost=.4)
box((cd, CY1 - CY0 + .08, .22), (X0 - cd / 2 - .02, (CY0 + CY1) / 2, -.112), slab, .01, oid=2, boost=.4)
for y in (CY0 - .035, CY1 + .035): box((.03, .07, CZ + .07), (X0 + .012, y, (CZ + .07) / 2), trim, .008)
box((.034, CY1 - CY0 + .16, .08), (X0 + .014, (CY0 + CY1) / 2, CZ + .04), trim, .008)
box((.42, CY1 - CY0, .025), (X0 - .33, (CY0 + CY1) / 2, 1.78), wood(HONEY, 'y'))
cyl(.012, .012, CY1 - CY0, (X0 - .27, (CY0 + CY1) / 2, 1.68), mat('#b9b6c9'), (pi / 2, 0, 0), 10)
def shirt(y, c, length, w=.36):
    pts = [(-.07, 0), (-w / 2, -.05), (-w / 2 - .05, -.30), (-w / 2 + .03, -.32), (-w / 2 + .05, -.18), (-w / 2 + .035, -length), (w / 2 - .035, -length), (w / 2 - .05, -.18), (w / 2 - .03, -.32), (w / 2 + .05, -.30), (w / 2, -.05), (.07, 0), (0, -.035)]
    prism(pts, .045, (X0 - .27, y, 1.62), mat(c, .22, (8, 8, 1.5)), (0, 0, random.uniform(-.10, .10)), .012)
    tube([(X0 - .27, y, 1.60), (X0 - .27, y, 1.66), (X0 - .255, y, 1.695), (X0 - .27, y, 1.705)], .004, mat('#c9c6d6'), 6)
for i, (c, l) in enumerate(((PINK, .62), ('#2b2350', .78), (YELLOW, .58), (WHITE, .64), (PURPLE, .7), (TEAL, .6), ('#d8344b', .74), ('#8fb4d9', .62))): shirt(CY0 + .11 + i * .102, c, l)
for y, c, s in ((-1.55, ORANGE, .24), (-1.24, CREAM, .30), (-.94, BLUE, .22)): box((.32, .26, s * .8), (X0 - .3, y, 1.795 + s * .4), mat(c), .01)
for i, c in enumerate((WHITE, '#d8344b', '#2b2350')): box((.33, .22, .13), (X0 - .28, -1.55 + (i % 2) * .02, .065 + i * .132), mat(c), .008); box((.34, .23, .03), (X0 - .28, -1.55 + (i % 2) * .02, .122 + i * .132), mat(ORANGE if i != 1 else CREAM), .006)

# window ---------------------------------------------------------
wc = (WX0 + WX1) / 2; ww = WX1 - WX0; wh = WZ1 - WZ0; frame = mat('#f0e6d6', .08)
for x in (WX0 - .045, WX1 + .045): box((.10, .035, wh + .1), (x, Y1 - .015, (WZ0 + WZ1) / 2 + .02), frame)
box((ww + .30, .05, .12), (wc, Y1 - .02, WZ1 + .07), frame); box((ww + .28, .20, .045), (wc, Y1 - .04, WZ0 - .015), frame, .012); box((ww + .2, .03, .08), (wc, Y1 - .012, WZ0 - .08), frame)
def sash(z0, z1, y):
    for x in (WX0 + .025, WX1 - .025): box((.05, .035, z1 - z0), (x, y, (z0 + z1) / 2), frame, .005)
    for z in (z0 + .025, z1 - .025): box((ww, .035, .05), (wc, y, z), frame, .005)
    box((.022, .02, z1 - z0), (wc, y, (z0 + z1) / 2), frame, .003)
zm = (WZ0 + WZ1) / 2; sash(WZ0 + .01, zm + .02, Y1 + .045); sash(zm - .02, WZ1, Y1 + .085)
box((ww - .05, .012, .24), (wc, Y1 + .012, WZ1 - .12), mat('#f7cf62', .08), .003); cyl(.03, .03, ww - .04, (wc, Y1 + .015, WZ1 - .02), mat('#e8b84c'), (0, pi / 2, 0), 12); cyl(.007, .007, ww - .05, (wc, Y1 + .01, WZ1 - .245), mat(CREAM), (0, pi / 2, 0), 8)
tube([(wc, Y1, WZ1 - .24), (wc + .004, Y1 - .004, WZ1 - .39)], .003, mat(CREAM), 5); ball(.013, (wc + .004, Y1 - .004, WZ1 - .40), mat(ORANGE), seg=10)
card(ww + .5, wh + .5, (wc, Y1 + T + .10, zm), glow('city', '#ffffff', 1.1, 'city_day.png'), emit='city')

# radiator, pipe ------------------------------------------------
rad = mat('#d9d2cf', .14); 
for i in range(9):
    x = -.52 + i * .092; box((.066, .13, .56), (x, 1.77, .39), rad, .028, seg=2); box((.05, .10, .05), (x, 1.77, .10), rad, .01)
for z in (.17, .61): cyl(.022, .022, .80, (-.152, 1.77, z), rad, (0, pi / 2, 0), 10)
tube([(.28, 1.77, .17), (.34, 1.77, .17), (.36, 1.77, .14), (.36, 1.77, 0)], .016, rad, 8); cyl(.032, .032, .04, (.33, 1.77, .19), mat('#d8344b'), seg=12)
cyl(.045, .045, H, (.62, 1.835, H / 2), mat('#c9bfb8', .2), seg=16)
for z in (.35, 1.45, 2.5): cyl(.058, .058, .05, (.62, 1.835, z), mat('#a89aa0'), seg=16)

# ============================================================ bed
bx = -1.79; by = .70; bw, bl = 1.08, 2.08; bwood = wood('#9a5230', 'x'); bwoody = wood('#9a5230', 'y')
for s in (-1, 1): box((.045, bl, .17), (bx + s * (bw / 2 + .01), by, .27), bwoody)
box((bw + .10, .05, .80), (bx, by + bl / 2 + .03, .42), bwood, .015); box((bw + .10, .05, .44), (bx, by - bl / 2 - .02, .24), bwood, .015)
for sx in (-1, 1):
    for sy, h in ((1, .86), (-1, .50)): box((.075, .075, h), (bx + sx * (bw / 2 + .02), by + sy * (bl / 2 + .02), h / 2), bwood, .014)
box((bw - .02, bl - .04, .22), (bx, by, .43), mat(WHITE, .1), .05, seg=3)
drape(1.36, 1.50, (bx + .19, by - .26, .66), [((bw, bl, .24), (bx, by, .43), (0, 0, 0)), ((bw + .09, bl, .20), (bx, by, .265), (0, 0, 0)), ((6, 4, .1), (0, 0, -.05), (0, 0, 0)), ((bw + .1, .07, .5), (bx, by - bl / 2 - .02, .24), (0, 0, 0))], image('duvet.png'), seed=3, thick=.03, stiff=10, crumple=.05, name='duvet', boost=1.3)
pillow(.62, .42, .10, (bx - .05, 1.47, .66), mat(CREAM, .1), (.42, 0, .06), 1); pillow(.50, .38, .10, (bx + .22, 1.30, .68), mat(PINK), (.35, .1, -.35), 5); pillow(.34, .34, .09, (bx - .28, 1.22, .68), mat(YELLOW), (.5, 0, .4), 9)
for i, (x, c) in enumerate(((-1.62, ORANGE), (-2.0, TEAL))): box((.34, .42, .15), (x, -.05 + .5 * i, .085), mat(c), .012)
# open comic and headphones dropped on the bed
with at(bx + .22, .33, .60, .02, -.02, .5):
    card(.17, .24, (-.086, 0, .012), image('comic1.png'), (-pi / 2, 0, 0), boost=2.2)
    card(.17, .24, (.086, 0, .012), mat(CREAM), (-pi / 2, 0, 0))

# ============================================================ milk crates
def crate(x, y, z, c, rz=0, w=.36, d=.36, h=.30):
    m = mat(c, .12)
    with at(x, y, z, 0, 0, rz):
        box((w - .02, d - .02, .015), (0, 0, .01), m, .003)
        for ax, (a, b) in enumerate(((w, d), (d, w))):
            for s in (-1, 1):
                with at(0, 0, 0, 0, 0, ax * pi / 2):
                    yy = s * (b / 2 - .009)
                    for zz, t in ((.02, .035), (h - .025, .05), (h * .36, .02), (h * .66, .02)): box((a, .018, t), (0, yy, zz), m, .003, oid=int(abs(x * 977 + y * 131 + z * 57)) + 50)
                    for i in range(7): box((.018 if 0 < i < 6 else .034, .018, h - .02), ((i / 6 - .5) * (a - .02), yy, h / 2), m, .003, oid=int(abs(x * 977 + y * 131 + z * 57)) + 50)
crate(-.96, 1.67, 0, TEAL); crate(-.955, 1.665, .305, PINK, .06)
box((.38, .38, .015), (-.955, 1.665, .615), wood(HONEY, 'x'), .004)
lathe([(0, 0), (.055, 0), (.055, .012), (.018, .03), (.018, .13), (.03, .14)], (-.99, 1.70, .622), mat('#2b2350')); ball(.085, (-.99, 1.70, .84), glow('warm', '#ffd9a0', 3), seg=24, emit='bulbs')
lathe([(0, .0), (.032, 0), (.036, .085), (.031, .085), (.028, .01), (0, .01)], (-.86, 1.60, .622), mat(BLUE), seg=18); tube([(-.826 + .026 * math.sin(a), 1.60, .664 + .024 * math.cos(a)) for a in [i * pi / 7 for i in range(8)]], .005, mat(BLUE), 6)

# ============================================================ helpers for clutter
def book_row(x, y, z, width, maxh=.25, depth=.17, lean=True, seed=0):
    r = random.Random(seed); u = 0
    while u < width - .02:
        t = r.uniform(.018, .045); h = r.uniform(.62, 1) * maxh; c = r.choice(BOOKS)
        if u + t > width: break
        tilt = r.uniform(.10, .22) if lean and r.random() < .13 else 0
        with at(x + u + t / 2 + tilt * h * .35, y + r.uniform(0, .015), z, 0, -tilt, 0):
            box((t, depth, h), (0, 0, h / 2), mat(c), .003, boost=1.3); box((t * .7, .006, h * .10), (0, -depth / 2, h * r.uniform(.6, .8)), mat(r.choice([CREAM, YELLOW, INK])), 0); box((t * .72, .006, .008), (0, -depth / 2, h * .15), mat(CREAM), 0)
        u += t + .002 + tilt * h * .8
def book_stack(x, y, z, n, seed=0, s=1):
    r = random.Random(seed)
    for _ in range(n):
        t = r.uniform(.018, .04); w, d = r.uniform(.15, .19) * s, r.uniform(.21, .26) * s; a = r.uniform(-.35, .35)
        with at(x, y, z, 0, 0, a): c = mat(r.choice(BOOKS)); box((w, d, t), (0, 0, t / 2), c, .003); box((w - .008, d + .002, t * .66), (.006, 0, t / 2), mat(CREAM), 0)
        z += t
    return z
def pot(x, y, z, r, h, c): lathe([(0, 0), (r * .72, 0), (r * .98, h * .8), (r * 1.08, h * .8), (r * 1.1, h), (r * .92, h), (r * .88, h * .85), (0, h * .85)], (x, y, z), mat(c)); return z + h * .85
def leaf(p, yaw, pitch, l, w, c, notches=0, bend=.9):
    """A bent leaf; notches cut monstera-style gaps."""
    bm = bmesh.new(); n = 16; rows = []
    for i in range(n + 1):
        t = i / n; half = w / 2 * (math.sin(pi * min(1, t ** .62)) ** .8 if 0 < t < 1 else 0.02)
        if notches and .15 < t < .9 and int(t * n) % 3 == 0: half *= .42
        x = l * math.sin(bend * t) / bend; z = -l * (1 - math.cos(bend * t)) / bend; rows.append([bm.verts.new((x, s * half, z + abs(s) * half * .28)) for s in (-1, 0, 1)])
    for a, b in zip(rows, rows[1:]):
        for k in (0, 1): bm.faces.new([a[k], b[k], b[k + 1], a[k + 1]])
    thicken(bm, .003); return add(bm, mat(c, .2), local=Matrix.Translation(p) @ Euler((0, -pitch, yaw)).to_matrix().to_4x4(), boost=.9)
GREENS = ['#2f9e5b', '#1f7a56', '#58b34e', '#23906e']

# big monstera beside the window
px, py = .47, 1.45; pz = pot(px, py, 0, .16, .27, ORANGE); r = random.Random(5)
for i in range(11):
    a = i * 2.4 + .4; reach = r.uniform(.10, .27); hgt = r.uniform(.35, .92); ex, ey = px + math.cos(a) * reach, min(1.72, py + math.sin(a) * reach); ez = pz + hgt
    tube([(px, py, pz - .02), (px + (ex - px) * .25, py + (ey - py) * .25, pz + hgt * .55), (ex, ey, ez)], .007, mat('#3f8a4a'), 6)
    leaf((ex, ey, ez), a if ey < 1.6 else -pi / 2 + r.uniform(-.8, .8), r.uniform(.1, .6), r.uniform(.24, .34), r.uniform(.22, .30), r.choice(GREENS), 1, 1.0)
# sill plants
for x, c in ((-.56, PINK), (.26, YELLOW)):
    z = pot(x, 1.84, WZ0 + .008, .05, .085, c)
    for i in range(8): leaf((x, 1.84, z - .01), i * 2.4, 1.15 + .03 * i, .13 + .012 * i, .028, GREENS[i % 4], 0, .5)

# ============================================================ desk
dx, dy, dz = 1.36, 1.51, .74; dw, dd = 1.42, .70; dwx = wood(HONEY, 'x'); dwz = wood('#c98338', 'z')
box((dw, dd, .04), (dx, dy, dz - .02), dwx, .008, boost=1.2)
for sx in (-1, 1): 
    for sy in (-1, 1): box((.055, .055, dz - .04), (dx + sx * (dw / 2 - .05), dy + sy * (dd / 2 - .05), (dz - .04) / 2), dwz, .008)
box((.38, dd - .10, .46), (dx + dw / 2 - .25, dy, dz - .28), wood('#b8702f', 'x'), .008)
for i in range(3): box((.35, .02, .135), (dx + dw / 2 - .25, dy - dd / 2 + .045, dz - .125 - i * .15), dwx, .006); box((.09, .02, .018), (dx + dw / 2 - .25, dy - dd / 2 + .025, dz - .125 - i * .15), mat(INK), .005)
# monitor
mx, my = 1.34, 1.70; blk = mat('#2a2348', .12)
box((.70, .035, .42), (mx, my, dz + .36), blk, .012, boost=1.1); card(.665, .374, (mx, my - .0185, dz + .366), glow('screen', '#ffffff', 1.6, 'screen_main.png'), depth=.0005, emit='screen')
box((.06, .03, .20), (mx, my + .03, dz + .14), blk); box((.24, .17, .015), (mx, my, dz + .008), blk, .006)
for i, (x, z, c) in enumerate(((mx - .31, .185, YELLOW), (mx - .255, .182, PINK))): box((.05, .004, .05), (x, my - .021, dz + z), mat(c, .05), 0, (0, .08 * (-1) ** i, 0))
# mat, keyboard, mouse
box((.78, .30, .004), (mx, 1.35, dz + .002), mat('#4b2a86', .2), .002)
with at(mx - .10, 1.36, dz + .004, .05, 0, .03):
    box((.40, .135, .018), (0, 0, .010), mat('#2a2348'), .006)
    r = random.Random(2)
    for row in range(5):
        x = -.19; 
        while x < .185:
            w = .024 if not (row == 0 and -.08 < x < .06) else .13
            box((w - .004, .021, .010), (x + w / 2, -.052 + row * .026, .023), mat(PINK if r.random() < .08 else TEAL if r.random() < .06 else '#e9e0ee', .05), .003, boost=1.5, oid=NO_INK); x += w
ball(.032, (mx + .20, 1.35, dz + .008), mat(WHITE), (.95, 1.5, .85), seg=16)
# speakers
for x in (mx - .47, mx + .47):
    with at(x, 1.71, dz, 0, 0, .18 if x < mx else -.18):
        box((.13, .14, .23), (0, 0, .115), wood('#8a4630', 'z'), .008)
        for z, rr in ((.08, .048), (.175, .026)): cyl(rr, rr, .012, (0, -.072, z), mat(INK), (pi / 2, 0, 0), 20); cyl(rr * .68, rr * .3, .012, (0, -.076, z), mat(YELLOW), (pi / 2, 0, 0), 16)
# laptop, half open on papers
with at(1.86, 1.34, dz, 0, 0, -.42):
    box((.31, .21, .014), (0, 0, .010), mat('#b9b6c9'), .005); box((.26, .09, .002), (0, .035, .0175), mat(INK), 0); box((.09, .055, .002), (0, -.06, .0175), mat('#a29fb6'), 0)
    with at(0, .105, .016, -.30): box((.31, .010, .205), (0, 0, .1025), mat('#b9b6c9'), .004); card(.288, .18, (0, -.0056, .105), glow('laptop', '#ffffff', 1.4, 'screen_laptop.png'), depth=.0004, emit='laptop')
r = random.Random(8)
for i in range(6): box((.15, .21, .0015), (.86 + r.uniform(-.06, .08), 1.36 + r.uniform(-.06, .07), dz + .001 + i * .0016), mat(random.choice([CREAM, WHITE, '#cfe3ea']), .04), 0, (0, 0, r.uniform(-.6, .6)))
# articulated desk lamp
lm = mat(PINK, .1); lb = (.79, 1.72, dz); j1 = Vector((.79, 1.72, dz + .05)); j2 = Vector((.72, 1.70, dz + .36)); j3 = Vector((.92, 1.56, dz + .58))
lathe([(0, 0), (.075, 0), (.075, .018), (.03, .035), (0, .035)], lb, lm); 
for a, b in ((j1, j2), (j2, j3)):
    for o in (-.012, .012): tube([a + Vector((0, o, 0)), b + Vector((0, o, 0))], .006, lm, 8)
for j in (j1, j2, j3): ball(.02, j, mat(INK), seg=12)
lathe([(.02, .10), (.028, .10), (.034, .06), (.085, -.045), (.080, -.045), (.03, .05), (.02, .06)], j3 + Vector((.03, -.03, -.045)), lm, (.35, -.30, 0)); ball(.030, j3 + Vector((.035, -.04, -.06)), glow('lampbulb', '#ffe2b0', 6), seg=14, emit='lamp')
# mug, pencil cup, gamepad, coffee cup
lathe([(0, 0), (.036, 0), (.04, .09), (.035, .09), (.032, .01), (0, .01)], (1.04, 1.27, dz), mat(YELLOW)); tube([(1.04 - .036 - .026 * math.sin(a), 1.27, dz + .045 + .026 * math.cos(a)) for a in [i * pi / 7 for i in range(8)]], .005, mat(YELLOW), 6)
lathe([(0, 0), (.034, 0), (.034, .095), (.030, .095), (.030, .01), (0, .01)], (1.98, 1.66, dz), mat(TEAL)); r = random.Random(4)
for i in range(6): a = i * 1.05; tube([(1.98 + .012 * math.cos(a), 1.66 + .012 * math.sin(a), dz + .015), (1.98 + .034 * math.cos(a), 1.66 + .034 * math.sin(a), dz + .15 + r.uniform(0, .04))], .004, mat(r.choice([PINK, YELLOW, ORANGE, BLUE])), 6)
def gamepad(x, y, z, c, rz=0, rx=0):
    with at(x, y, z, rx, 0, rz):
        m = mat(c, .08); box((.105, .062, .032), (0, 0, .026), m, .015, seg=3, oid=int(x * 100) + 900)
        for s in (-1, 1): ball(.030, (s * .056, -.022, .024), m, (.95, 1.75, .72), (0, 0, s * .32), 16, oid=int(x * 100) + 900); ball(.028, (s * .050, .012, .026), m, (1, 1, .62), seg=16, oid=int(x * 100) + 900); box((.034, .012, .012), (s * .042, .036, .028), mat(INK), .004)
        for s in (-1, 1): cyl(.0085, .0085, .018, (s * .023, -.016, .046), mat(INK), seg=12); cyl(.012, .012, .006, (s * .023, -.016, .056), mat(INK), seg=14)
        for k, col in enumerate((YELLOW, PINK, '#3fae74', BLUE)): a = k * pi / 2; cyl(.0055, .0055, .007, (.052 + .012 * math.cos(a), .012 + .012 * math.sin(a), .046), mat(col, 0), seg=10)
        for a in (0, pi / 2): box((.026, .008, .007), (-.052, .012, .045), mat(INK), .002, (0, 0, a))
gamepad(1.62, 1.26, dz, WHITE, -.4)
# PC tower
with at(.93, 1.58, 0): box((.20, .42, .43), (0, 0, .225), blk, .01); box((.15, .01, .36), (0, -.212, .225), mat('#3b2f62'), .004); [cyl(.058, .058, .012, (0, -.216, z), mat(c), (pi / 2, 0, 0), 20) for z, c in ((.14, TEAL), (.29, PINK))]
# waste bin with crumpled paper
lathe([(0, 0), (.10, 0), (.13, .28), (.122, .28), (.094, .01), (0, .01)], (2.18, 1.05, 0), mat(BLUE)); r = random.Random(6)
def crumple(x, y, z, s, c=WHITE):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=s)
    for v in bm.verts: v.co *= 1 + .45 * noise.noise(v.co * (1.9 / s) + Vector((x * 9, y * 7, 0)))
    add(bm, mat(c, .06), local=L((x, y, z)), smooth=False)
for x, y, z in ((2.15, 1.03, .27), (2.23, 1.08, .28), (2.19, .99, .30), (2.02, .82, .035), (2.33, .78, .035), (1.72, .55, .035)): crumple(x, y, z, .04)

# shelf above the desk -------------------------------------------
sz = 1.60; box((1.36, .22, .03), (1.42, 1.79, sz), dwx, .006)
for x in (.86, 1.96): box((.025, .18, .025), (x, 1.80, sz - .028), mat(INK), .003); box((.025, .025, .15), (x, 1.885, sz - .09), mat(INK), .003)
book_row(.78, 1.80, sz + .015, .42, .24, seed=1); z = book_stack(1.62, 1.79, sz + .015, 4, 3)
for i, p in enumerate(('comic0.png', 'comic2.png')): card(.15, .21, (1.33 + i * .115, 1.83 - i * .02, sz + .122), image(p), (.13 * (-1), 0, 0), boost=2)
# trophy + shuttle on the shelf
lathe([(0, 0), (.045, 0), (.045, .03), (.014, .045), (.012, .08), (.05, .12), (.06, .19), (.054, .19), (.04, .125), (0, .10)], (1.98, 1.79, sz + .015), mat(YELLOW, .12), seg=20); 
for s in (-1, 1): tube([(1.98 + s * (.048 + .028 * math.sin(a)), 1.79, sz + .16 + .032 * math.cos(a)) for a in [i * pi / 6 for i in range(7)]], .005, mat(YELLOW, .12), 6)
def shuttle(x, y, z, rot):
    with at(x, y, z, *rot):
        ball(.013, (0, 0, .010), mat('#f2d9a8'), (1, 1, .9), seg=12); cyl(.0135, .0135, .006, (0, 0, .016), mat('#d8344b'), seg=14)
        for i in range(12):
            a = i * pi / 6; bm = bmesh.new(); vs = [bm.verts.new(p) for p in ((-.003, .011, .018), (.003, .011, .018), (.011, .033, .082), (0, .034, .087), (-.011, .033, .082))]; bm.faces.new(vs); thicken(bm, .0012); add(bm, mat(WHITE, .05), local=Matrix.Rotation(a, 4, 'Z'), smooth=False, oid=771)
        tube([(.020 * math.cos(a), .020 * math.sin(a), .044) for a in [i * pi / 8 for i in range(16)]], .0012, mat('#d8344b'), 5, True)
with at(1.62, 1.77, z + .034, s=1.35): shuttle(0, 0, 0, (0, 1.95, .5))
# polaroids clipped under the shelf
tube([(.80 + i * .124, 1.885, sz - .045 - .05 * math.sin(pi * i / 10)) for i in range(11)], .002, mat(CREAM), 5); r = random.Random(12)
for i in range(6): x = .92 + i * .19; a = r.uniform(-.1, .1); zz = sz - .145 - .02 * math.sin(pi * i / 5); box((.085, .004, .10), (x, 1.884, zz), mat(WHITE, .04), 0, (0, a, 0), boost=1.5); box((.068, .004, .066), (x, 1.8815, zz + .010), mat(r.choice([TEAL, PINK, ORANGE, BLUE, '#7b3fb8']), .4, (14, 14, 14)), 0, (0, a, 0), boost=2)
for x, zz, c in ((1.83, 1.22, YELLOW), (1.92, 1.20, PINK), (1.85, 1.12, TEAL), (1.94, 1.10, YELLOW)): box((.072, .004, .072), (x, 1.894, zz), mat(c, .05), 0, (0, r.uniform(-.12, .12), 0), boost=1.3)
card(.42, .63, (1.13, 1.892, 2.17), image('poster_code.png'), (0, .015, 0), boost=2); card(.42, .63, (1.66, 1.892, 2.17), image('poster_smash.png'), (0, -.02, 0), boost=2)

# ============================================================ bookcase
kx, kw, kd, kh = 2.33, .52, .30, 2.02; kwz = wood('#b5642f', 'z'); ky = Y1 - kd / 2 - .005
for s in (-1, 1): box((.028, kd, kh), (kx + s * (kw / 2 - .014), ky, kh / 2), kwz, .005)
box((kw, .014, kh), (kx, Y1 - .012, kh / 2), wood('#7d3f2c', 'z'), 0); lv = [.05, .42, .79, 1.14, 1.50, kh - .015]
for z in lv: box((kw - .03, kd - .01, .026), (kx, ky, z), wood('#b5642f', 'x'), .004)
for i, (w, s) in enumerate(((.44, 31), (.27, 32), (.44, 33), (.25, 34))): book_row(kx - .225, ky - .02, lv[i] + .013, w, .29 if i != 2 else .26, .19, seed=s)
book_stack(kx + .12, ky - .03, lv[1] + .013, 5, 8); crx = kx - .02
for i, c in enumerate(('comic2.png', 'comic0.png')): card(.15, .21, (kx + .10 + i * .04, ky - .02 - i * .03, lv[3] + .12), image(c), (-.12, 0, .1), boost=1.8)
def ringed(x, y, z, rr, c): lathe([(0, 0), (rr * .8, 0), (rr, rr * .5), (rr * .7, rr * 1.7), (rr * .35, rr * 2.1), (rr * .42, rr * 2.4), (rr * .3, rr * 2.4), (0, rr * 1.8)], (x, y, z), mat(c), seg=18)
ringed(kx + .08, ky - .03, lv[4] + .013, .055, TEAL); ringed(kx + .18, ky - .05, lv[4] + .013, .038, ORANGE)
# headphones on a stand (top open shelf)
def headphones(x, y, z, rz=0, s=1, c=PURPLE):
    with at(x, y, z, 0, 0, rz, s):
        tube([(.082 * math.cos(a), 0, .10 + .092 * math.sin(a)) for a in [pi * i / 16 for i in range(17)]], [.008 + .005 * math.sin(pi * i / 16) for i in range(17)], mat(c), 10)
        for q in (-1, 1): cyl(.038, .034, .03, (q * .083, 0, .075), mat(c), (0, q * pi / 2, 0), 20, .006); cyl(.036, .036, .018, (q * .066, 0, .075), mat(INK), (0, pi / 2, 0), 20, .006); cyl(.02, .02, .004, (q * .100, 0, .075), mat(YELLOW), (0, pi / 2, 0), 16)
cyl(.05, .05, .012, (kx - .11, ky - .03, lv[4] + .02), mat(INK), seg=18); cyl(.009, .009, .24, (kx - .11, ky - .03, lv[4] + .14), mat(INK), seg=10); cyl(.014, .014, .05, (kx - .11, ky - .03, lv[4] + .262), mat(INK), (pi / 2, 0, 0), 10); headphones(kx - .11, ky - .03, lv[4] + .078, 0, 1.0)
# globe on top
gx, gy, gz = kx - .08, ky - .01, kh; lathe([(0, 0), (.085, 0), (.08, .02), (.02, .04), (.015, .07), (0, .07)], (gx, gy, gz), mat('#7d3f2c')); 
tube([(gx + .158 * math.cos(a), gy, gz + .225 + .158 * math.sin(a)) for a in [-pi * .5 + pi * i / 14 + .35 for i in range(15)]], .007, mat(YELLOW), 8)
bm = bmesh.new(); uv = [bm.loops.layers.uv.new(n) for n in ('atlas', 'img')][1]; U, V_ = 32, 16; pts = [[bm.verts.new((.14 * math.sin(pi * j / V_) * math.cos(2 * pi * i / U), .14 * math.sin(pi * j / V_) * math.sin(2 * pi * i / U), -.14 * math.cos(pi * j / V_))) for j in range(V_ + 1)] for i in range(U + 1)]
for i in range(U):
    for j in range(V_):
        idx = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; f = bm.faces.new([pts[a][b] for a, b in idx])
        for lp, (a, b) in zip(f.loops, idx): lp[uv].uv = (a / U, b / V_)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); add(bm, image('globe.png'), local=L((gx, gy, gz + .225), (0, .35, 1.9)), boost=2)
# trailing pothos
z = pot(kx + .16, ky - .02, kh, .06, .10, CREAM); r = random.Random(14)
for k in range(5):
    a = -pi / 2 + (k - 2) * .42; p = Vector((kx + .16, ky - .02, z)); path = [p.copy()]
    for i in range(9 + k % 3 * 2): out = .042 if i < 5 else .004; p = p + Vector((math.cos(a) * out + r.uniform(-.01, .01), math.sin(a) * out, .02 if i < 2 else -.045)); path.append(p.copy())
    tube(path, .003, mat('#3f8a4a'), 5)
    for q in path[1:]: leaf(q, a + r.uniform(-1.1, 1.1), r.uniform(-.5, .3), .075, .062, r.choice(GREENS), 0, .8)

# ============================================================ chair with a hoodie thrown over it
with at(1.12, .62, 0, 0, 0, .55):
    ch = mat('#5b3fd0', .16); base = mat(INK, .1)
    for i in range(5):
        a = i * 2 * pi / 5 + .3; box((.28, .045, .035), (.14 * math.cos(a), .14 * math.sin(a), .085), base, .01, (0, .08, a)); cyl(.028, .028, .035, (.275 * math.cos(a), .275 * math.sin(a), .03), base, (pi / 2, 0, a), 14)
    cyl(.028, .028, .30, (0, 0, .24), base, seg=14); box((.20, .24, .03), (0, 0, .40), base); box((.47, .46, .085), (0, 0, .455), ch, .038, seg=3, taper=1.04)
    tube([(0, -.18, .39), (0, -.27, .40), (0, -.30, .50), (0, -.285, .72)], .018, base, 8)
    sheet(lambda u, v: ((u - .5) * .44 * (1 - .22 * (2 * v - 1) ** 4), -.255 - .05 * math.cos((u - .5) * 2.4) - .04 * v + .035, .58 + .44 * v), 10, 10, ch, .055, name='back')
    drape(.62, .78, (0, -.29, 1.16), [((.46, .10, .46), (0, -.285, .79), (0, 0, 0)), ((.47, .46, .09), (0, 0, .455), (0, 0, 0))], mat('#1f8f6a', .2), (0, 0, .2), res=.028, frames=48, seed=8, stiff=2, thick=.014, name='hoodie')

# ============================================================ left wall
def wallcard(w, h, y, z, m, tilt=0, **k): card(w, h, (X0 + .008, y, z), m, (0, tilt, pi / 2), **k)
wallcard(.50, .75, .02, 1.72, image('poster_nyc.png'), .02, boost=2); wallcard(.46, .69, .60, 1.66, image('poster_vinyl.png'), -.03, boost=2); wallcard(.46, .69, 1.16, 1.75, image('poster_goal.png'), .025, boost=2)
r = random.Random(17)
for y, z in ((-.24, 2.13), (.28, 2.13), (.36, 1.33), (.84, 1.33), (.92, 1.44), (1.40, 1.44)): box((.006, .06, .022), (X0 + .014, y, z), mat(r.choice([YELLOW, PINK, CREAM]), .04), 0, (r.uniform(-.6, .6), 0, 0))
with at(X0 + .012, .72, 2.32, 0, 0, pi / 2): prism([(-.42, -.19), (.44, 0), (-.42, .19)], .008, (0, 0, 0), image('pennant.png'), (0, .06, 0), img=True, boost=2.2)
with at(X0 + .012, 1.62, 1.35, 0, 0, pi / 2): [box((.085, .004, .10), (0, -.002, i * .13), mat(WHITE, .04), 0, (0, .06 * (-1) ** i, 0), boost=1.4) for i in range(3)]; [box((.068, .004, .066), (0, -.005, i * .13 + .01), mat(c, .4, (14, 14, 14)), 0, (0, .06 * (-1) ** i, 0), boost=2) for i, c in enumerate((ORANGE, TEAL, PINK))]
# badminton rackets hung crossed between closet and bed
def racket(c, grip):
    rx_, rz_ = .098, .128; oval = lambda k: [(k * rx_ * math.sin(a), 0, .53 + k * rz_ * math.cos(a) * (1 + .06 * math.cos(a))) for a in [2 * pi * i / 40 for i in range(40)]]
    tube(oval(1), .0065, mat(c, .05), 8, True)
    st = mat(WHITE, 0)
    for i in range(-6, 7):
        x = i * .0145; h = rz_ * math.sqrt(max(0, 1 - (x / rx_) ** 2)); box((.0022, .0022, 2 * h), (x, 0, .534), st, 0, oid=NO_INK, boost=5)
    for i in range(-8, 9):
        zz = i * .0145; w = rx_ * math.sqrt(max(0, 1 - (zz / rz_) ** 2)); box((2 * w, .0022, .0022), (0, 0, .534 + zz), st, 0, oid=NO_INK, boost=5)
    cyl(.0045, .0045, .25, (0, 0, .285), mat(INK), seg=10); cyl(.011, .006, .03, (0, 0, .165), mat(c), seg=12); cyl(.0145, .0135, .16, (0, 0, .08), mat(grip, .2, (3, 3, 30)), seg=10)
for c, g, t, o in ((PINK, WHITE, .42, .03), (YELLOW, INK, -.42, .055)):
    with at(X0 + o, -.42, 1.72, 0, 0, pi / 2):
        with at(0, 0, .28, 0, t, 0, 1.12):
            with at(0, 0, -.38): racket(c, g)

# caps on hooks above the window
def cap(x, c, b):
    with at(x, 1.83, 2.44, .30, 0, random.uniform(-.25, .25)):
        lathe([(.088, 0), (.090, .03), (.078, .072), (.045, .098), (0, .105)], (0, 0, 0), mat(c), seg=20); ball(.010, (0, 0, .105), mat(b), seg=8)
        sheet(lambda u, v: (.082 * math.sin((u - .5) * 2.5) * (1 + .12 * v), -.055 - .055 * math.cos((u - .5) * 2.5) * .5 - v * .085 * math.cos((u - .5) * 2.6), .008 - .025 * v + .012 * math.cos((u - .5) * 3)), 10, 4, mat(b), .005)
for x, c, b in ((-.58, '#d8344b', INK), (-.15, PURPLE, WHITE), (.27, TEAL, ORANGE)): cap(x, c, b)

# ============================================================ floor clutter
rug = lambda u, v: ((u - .5) * 1.95, (v - .5) * 1.30, .012 + .012 * noise.noise(Vector((u * 5, v * 5, 1))) + (.09 * max(0, (u - .88) / .12) ** 2 * max(0, (v * -1 + .30) / .30)))
with at(.0, -.72, 0, 0, 0, -.10): sheet(rug, 40, 28, image('rug.png'), .012, name='rug', boost=1.2)
# football: truncated icosahedron, inflated
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); bmesh.ops.bevel(bm, geom=bm.verts[:], offset=1.05146 / 3, segments=1, affect='VERTICES', profile=.5); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3)
pent = [f for f in bm.faces if len(f.verts) == 5]; print('@@ ball faces', len(bm.faces), 'pent', len(pent))
def panels(sel, c):
    b2 = bmesh.new()
    for f in sel:
        cen = f.calc_center_median(); vs = [v.co.copy() for v in f.verts]; n = len(vs); R = 4
        for i in range(n):
            a, b = cen.lerp(vs[i], .965), cen.lerp(vs[(i + 1) % n], .965); g = {}
            for p in range(R + 1):
                for q in range(R + 1 - p): d_ = cen + (a - cen) * p / R + (b - cen) * q / R; edge = (p + q) / R; g[p, q] = b2.verts.new(d_.normalized() * .112 * (1 - .022 * edge ** 6))
            for p in range(R):
                for q in range(R - p):
                    b2.faces.new([g[p, q], g[p + 1, q], g[p, q + 1]])
                    if p + q < R - 1: b2.faces.new([g[p + 1, q], g[p + 1, q + 1], g[p, q + 1]])
    bmesh.ops.remove_doubles(b2, verts=b2.verts, dist=1e-4); bmesh.ops.recalc_face_normals(b2, faces=b2.faces); add(b2, mat(c, .08), local=L((1.02, -1.02, .112), (.5, .3, .8)), oid=880 if c == WHITE else 881)
panels(pent, INK); panels([f for f in bm.faces if len(f.verts) == 6], WHITE); bm.free(); ball(.1085, (1.02, -1.02, .112), mat('#4a4264'), seg=24, oid=882)
gamepad(.10, -.52, .024, INK, .7); tube([(.13, -.48, .035), (.25, -.36, .028), (.42, -.42, .026), (.50, -.62, .026), (.68, -.60, .026), (.80, -.42, .012), (.93, -.10, .008), (.95, .6, .006), (.93, 1.34, .02)], .0045, mat(INK), 6)
for x, y, a, p in ((-.42, -.62, .5, 'comic0.png'), (-.30, -.86, -.35, 'comic2.png')): card(.19, .27, (x, y, .034 if p == 'comic0.png' else .040), image(p), (-pi / 2, 0, a), boost=2)
z = book_stack(-.94, .10, 0, 6, 41, 1.15); lathe([(0, 0), (.085, .03), (.10, .07), (.095, .07), (.078, .035), (0, .012)], (-.94, .10, z), mat(CREAM)); tube([(-.93, .11, z + .03), (-.86, .19, z + .085), (-.81, .24, z + .11)], .005, mat('#b9b6c9'), 6)
# laundry basket (crate) overflowing with clothes, by the closet
crate(-1.72, -1.28, 0, ORANGE, .15, .46, .38, .34)
with at(-1.72, -1.28, 0, 0, 0, .15):
    cols = [((.47, .39, .33), (0, 0, .165), (0, 0, 0)), ((.26, .22, .16), (-.03, .02, .36), (.2, .1, .3)), ((3, 3, .1), (0, 0, -.05), (0, 0, 0))]
    drape(.50, .56, (.08, -.05, .53), cols, mat('#d8344b', .2), (0, 0, .5), res=.03, frames=45, seed=2, stiff=1.5, thick=.012, crumple=.07)
    drape(.44, .54, (-.10, .05, .56), [((.49, .41, .35), (0, 0, .175), (0, 0, 0)), ((.29, .25, .18), (-.03, .02, .37), (.2, .1, .3)), cols[2]], mat('#8fb4d9', .2), (0, 0, -.4), res=.03, frames=45, seed=5, stiff=1.5, thick=.012, crumple=.07)
drape(.50, .60, (-.98, -1.25, .22), [((4, 4, .1), (0, -1, -.05), (0, 0, 0)), ((.16, .13, .10), (-1.0, -1.23, .05), (0, 0, .5)), ((.08, .2, .06), (-.85, -1.32, .03), (0, 0, 1))], mat(PURPLE, .2), (0, 0, .7), res=.028, frames=45, seed=12, stiff=1.2, thick=.012, crumple=.06, name='tee')
# vinyl crate and shuttle tube on the open side
crate(2.25, .30, 0, YELLOW, -.12)
with at(2.25, .30, 0, 0, 0, -.12):
    r = random.Random(23)
    for i in range(12): box((.30, .008, .30), (r.uniform(-.006, .006), -.14 + i * .023, .185 + r.uniform(0, .012)), mat(BOOKS[i % 12], .25, (7, 7, 7)), .001, (-.10 + r.uniform(-.03, .03), 0, 0))
cyl(.036, .036, .40, (.42, -1.45, .036), mat(TEAL), (pi / 2, 0, 1.1), 20); cyl(.038, .038, .03, (.42 + .19 * math.sin(1.1), -1.45 - .19 * math.cos(1.1), .036), mat(WHITE), (pi / 2, 0, 1.1), 20)
with at(.80, -1.48, .036, s=1.25): shuttle(0, 0, 0, (0, 1.95, -.4))
with at(-.10, -1.55, .036, s=1.25): shuttle(0, 0, 0, (0, 1.95, 2.4))
# power strip and cables by the desk
box((.24, .05, .035), (1.40, 1.78, .018), mat(WHITE), .006); tube([(1.40, 1.78, .03), (1.42, 1.62, .012), (1.60, 1.55, .008), (1.55, 1.75, .3), (1.36, 1.84, .70)], .005, mat(INK), 6)

# ============================================================ string lights
bulbs = []
def garland(a, b, sags, depth, n):
    a, b = Vector(a), Vector(b); path = []
    for i in range(sags * 10 + 1): t = i / (sags * 10); p = a.lerp(b, t); p.z -= depth * math.sin(pi * (t * sags % 1 if i < sags * 10 else 0)); path.append(p)
    tube(path, .0035, mat(INK), 5)
    for i in range(n): p = path[int((i + .5) / n * (len(path) - 1))]; cyl(.009, .009, .022, p - Vector((0, 0, .010)), mat(INK), seg=8); ball(.021, p - Vector((0, 0, .038)), glow('warm', '#ffd9a0', 3), (1, 1, 1.2), seg=12, emit='bulbs'); bulbs.append(p - Vector((0, 0, .038)))
garland((X0 + .05, -1.85, 2.58), (X0 + .05, 1.84, 2.56), 4, .12, 12); garland((X0 + .08, 1.85, 2.57), (X1 - .02, 1.85, 2.58), 5, .10, 15)

# ============================================================ lights (grouped so each can be baked alone)
def light(name, kind, loc, energy, color, group, size=.1, rot=(0, 0, 0), **k):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = color
    if kind == 'AREA': l.size = size; l.shape = 'RECTANGLE'; l.size_y = k.get('sy', size)
    elif kind == 'SUN': l.angle = math.radians(size)
    else: l.shadow_soft_size = size
    if kind == 'SPOT': l.spot_size = k['cone']; l.spot_blend = .5
    o = bpy.data.objects.new(name, l); o.location = loc; o.rotation_euler = rot; o['group'] = group; bpy.context.scene.collection.objects.link(o); return o
sun = Vector((-.34, -1, -.70)); light('sun', 'SUN', (0, 4, 4), 9, (1, .80, .50), 'day', 1.2, sun.to_track_quat('-Z', 'Y').to_euler())
light('sky', 'AREA', (wc, Y1 - .02, zm), 26, (1, .86, .66), 'day', ww, (-pi / 2, 0, 0), sy=wh)
light('dayfill', 'AREA', (3.2, -4.2, 4.4), 150, (.80, .74, 1), 'day', 3.5, Vector((-.55, .8, -.62)).to_track_quat('-Z', 'Y').to_euler(), sy=3)
light('moon', 'AREA', (wc, Y1 - .02, zm), 34, (.25, .50, 1), 'night', ww, (-pi / 2, 0, 0), sy=wh)
light('nightfill', 'AREA', (3.4, -4.2, 4), 60, (.42, .28, 1), 'night', 3.5, Vector((-.55, .8, -.6)).to_track_quat('-Z', 'Y').to_euler(), sy=3)
light('neon', 'AREA', (-3, -3.5, 2.6), 22, (1, .16, .56), 'night', 1.5, Vector((.8, .8, -.3)).to_track_quat('-Z', 'Y').to_euler())
light('desklamp', 'SPOT', j3 + Vector((.05, -.06, -.09)), 34, (1, 1, 1), 'lamp', .03, Vector((.28, -.12, -1)).to_track_quat('-Z', 'Y').to_euler(), cone=2.3); light('desklamp2', 'POINT', j3 + Vector((.05, -.06, -.12)), 3, (1, 1, 1), 'lamp', .04)
light('monitor', 'AREA', (mx, my - .03, dz + .36), 13, (1, 1, 1), 'screen', .64, (-pi / 2, 0, 0), sy=.36)
for i, p in enumerate(bulbs): light(f'b{i}', 'POINT', p + (Vector((.05, 0, 0)) if p.x < X0 + .07 else Vector((0, -.05, 0))), .85, (1, 1, 1), 'warm', .03)
light('bedside', 'POINT', (-.99, 1.70, .84), 12, (1, 1, 1), 'warm', .088)
w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True

# camera -----------------------------------------------------------
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.scene.collection.objects.link(cam); cam.data.lens = 52; cam.location = (6.3, -7.6, 4.6)
cam.rotation_euler = (Vector((.02, .1, 1.05)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.camera = cam
for k, v in emissive.items():
    for o in v: o['emit'] = k
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs); print('@@ objects', len(objs), 'tris', tris)
top = sorted(objs, key=lambda o: -len(o.data.polygons))[:6]; print('@@ heaviest', [(o.name, len(o.data.polygons)) for o in top])
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'room.blend'))
