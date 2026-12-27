"""The painted brick walls. Spray paint is drawn over the bricks, then the mortar lines are laid back on top."""
from kit import *
A = {}
def bricks(a, ppm, base=('#7a3f4c', '#6b3546', '#844a50', '#5c2e42'), seed=1):
    rn = random.Random(seed); bw, bh = .225 * ppm, .078 * ppm; d = {}
    for j in range(int(a.h / bh) + 1):
        for i in range(-1, int(a.w / bw) + 1): d.setdefault(rn.choice(base), []).append(f'M{i * bw + (j % 2) * bw / 2 + 1.5:.1f},{j * bh + 1.5:.1f}h{bw - 3:.1f}v{bh - 3:.1f}h{-bw + 3:.1f}z')
    for c, p in d.items(): a.path(''.join(p), c)
def mortar(a, ppm, col='#1a1030', op=.42):
    bw, bh = .225 * ppm, .078 * ppm; d = ''
    for j in range(int(a.h / bh) + 2):
        d += f'M0,{j * bh:.1f}H{a.w}'
        for i in range(-1, int(a.w / bw) + 2): d += f'M{i * bw + (j % 2) * bw / 2:.1f},{j * bh:.1f}v{bh:.1f}'
    a.path(d, stroke=col, stroke_width=2.6, opacity=op); a.path(d, stroke='#fff', stroke_width=1, opacity=.10, transform='translate(0,2)')
def spray(a, x, y, r, c, op=.8): a.circle(x, y, r, a.grad([(0, c, op), (.55, c, op * .55), (1, c, 0)], radial=(.5, .5, .5)))

def north():
    a = Art(1080, 1770, '#2a1836', wobble=2, grain=.06); P = 600; bricks(a, P)
    for x, y, r, c, o in ((180, 420, 420, '#5b2bd0', .95), (700, 300, 430, '#ff2f7e', .95), (900, 800, 430, '#1fb6d8', .85), (330, 900, 430, '#ff4f9a', .8), (560, 620, 330, '#ffb03a', .9), (980, 330, 260, '#7a2be0', .9), (80, 760, 260, '#18a8d0', .7), (560, 1180, 380, '#5b2bd0', .7)): spray(a, x, y, r, c, o)
    a.dots('#ffe05a', 24, lambda u, v: .72 - 1.5 * math.hypot(u - .5, v - .5), box=(230, 330, 660, 560), op=.9); a.dots('#17103a', 20, lambda u, v: max(0, v - .35) * .9, box=(0, 760, 1080, 420), angle=.9, op=.55); a.dots('#4ff0ff', 18, lambda u, v: max(0, .75 - 1.3 * math.hypot(u - .9, v - .1)), box=(560, 20, 520, 480), op=.8)
    # skyline cut from paper, hanging upside down as he falls
    a.g(transform='scale(1,-1)'); skyline(a, 60, 1080, 60, 250, '#1b1250', 61, (44, 100), win=['#ff5fa8', '#ffd84a', '#4ff0ff'], wc=16, prob=.35); a.end()
    a.poly(burst(560, 510, 390, 215, 15, .15, 1.08, .92, 8), '#17103a'); a.poly(burst(556, 502, 372, 205, 15, .15, 1.08, .92, 8), '#ffd84a'); a.poly(burst(556, 502, 318, 180, 15, .15, 1.08, .92, 8), '#ff2f7e'); a.dots('#ffd84a', 20, lambda u, v: .62 - 1.15 * math.hypot(u - .5, v - .5), box=(290, 270, 540, 460))
    pose = dict(head=(10, -76), le=(-50, -62), lh=(-92, -92), re=(46, -40), rh=(88, -20), lk=(-40, 30), lf=(-78, 62), rk=(30, 44), rf=(18, 98))
    for dx, dy, c in ((14, 8, '#4ff0ff'), (-14, -8, '#ff1f5a')): figure(a, 560 + dx, 492 + dy, 2.45, 152, c, pose=pose, outline=c, ow=7)
    figure(a, 560, 492, 2.45, 152, '#15122e', accent='#ff2f4e', eyes='#fff', pose=pose, outline='#fff', ow=9, jacket='#1f6b5e'); a.line([(655, 300), (760, 110), (800, -10)], '#fff', 7)
    # tag across the middle and the white outline figure
    bubble(a, 'SAAD', 92, 846, 2.12, a.grad([(0, '#ffffff'), (.45, '#7ff4ff'), (1, '#2f8cff')]), line='#120e30', under='#ff2f7e', rim='#f4f0ff', off=(10, 12))
    for x, y, l in ((150, 1080, 150), (330, 1100, 90), (505, 1096, 190), (700, 1090, 120), (905, 1070, 170)): a.drip(x, y, l, 9, '#f4f0ff')
    a.text(770, 1262, 'one more loop', 84, '#ffd84a', 'Marker Felt', transform='rotate(-3 640 1250)', font_weight='bold'); a.path('M540,1296 C660,1272 880,1290 1030,1256', stroke='#ff2f7e', stroke_width=14, stroke_linecap='round')
    spider(a, 960, 640, 1.2, '#e0182f', rot=14, drip=True); a.path('M60,640 l70,-46 l-12,44 l98,-6 l-104,52 l14,-36z', '#ffd84a', stroke='#120e30', stroke_width=7); [a.path(f'M{x},{y} l{s},0 M{x + s / 2},{y - s / 2} l0,{s}', stroke='#fff', stroke_width=7, stroke_linecap='round') for x, y, s in ((90, 330, 40), (940, 480, 34), (300, 760, 28), (1000, 180, 30))]
    a.path('M60,520 q30,-70 80,-30 q60,-30 70,30 q50,10 20,50 l-160,0 q-50,-10 -10,-50z', '#fff', stroke='#120e30', stroke_width=8); a.text(138, 552, 'whoa', 44, '#120e30', 'Marker Felt'); mortar(a, P); return a

def east():
    a = Art(1600, 1160, '#2a1836', wobble=2, grain=.06); P = 400; bricks(a, P, seed=2)
    for x, y, r, c, o in ((120, 420, 380, '#ff2f7e', .85), (480, 320, 420, '#5b2bd0', .95), (860, 420, 380, '#1fb6d8', .85), (1180, 330, 330, '#ff2f7e', .7), (640, 640, 300, '#ffb03a', .7), (1420, 500, 300, '#5b2bd0', .7)): spray(a, x, y, r, c, o)
    a.dots('#ffe05a', 20, lambda u, v: .7 - 1.4 * math.hypot(u - .5, v - .5), box=(420, 160, 620, 460), op=.85); a.dots('#17103a', 17, lambda u, v: max(0, v - .3) * .8, box=(0, 560, 1600, 330), angle=.9, op=.5)
    bubble(a, 'LEAP', 330, 270, 1.9, a.grad([(0, '#fff36a'), (.5, '#ff9a3a'), (1, '#ff2f7e')]), line='#120e30', under='#2f8cff', rim='#f4f0ff'); [a.drip(x, y, l, 7, '#f4f0ff') for x, y, l in ((400, 500, 130), (640, 510, 80), (860, 500, 160), (1020, 490, 90))]
    spider(a, 1290, 330, 1.75, '#120e30', rot=-8, drip=True); spider(a, 1282, 324, 1.75, '#ff2f4e', rot=-8, drip=True); a.text(200, 700, 'of faith', 92, '#4ff0ff', 'Marker Felt', transform='rotate(-6 200 700)', font_weight='bold')
    a.poly(burst(150, 230, 150, 86, 11, .2, 1.1, .8, 3), '#120e30'); a.poly(burst(146, 224, 138, 80, 11, .2, 1.1, .8, 3), '#7dff6a'); a.text(146, 246, 'BAM', 66, '#120e30', 'Impact', transform='rotate(-9 146 230)')
    a.path('M1120,620 C1200,560 1300,700 1380,610 C1440,560 1480,640 1560,600', stroke='#ffd84a', stroke_width=12, stroke_linecap='round'); a.path('M1040,150 l90,-60 l-14,56 l120,-8 l-130,66 l16,-46z', '#ffd84a', stroke='#120e30', stroke_width=7); [a.path(f'M{x},{y} l{s},0 M{x + s / 2},{y - s / 2} l0,{s}', stroke='#fff', stroke_width=6, stroke_linecap='round') for x, y, s in ((300, 120, 34), (1450, 200, 30), (980, 640, 26), (90, 480, 26))]
    figure(a, 1490, 720, 1.5, 0, '#15122e', outline='#fff', ow=9); [a.drip(x, 860, l, 6, '#fff') for x, l in ((1462, 60), (1490, 100), (1520, 44))]; mortar(a, P); return a
A.update(mural_n=north(), mural_e=east())
