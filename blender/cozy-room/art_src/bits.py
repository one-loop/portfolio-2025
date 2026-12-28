"""Rug, bedding, books, comics, stickers and other small printed things."""
from kit import *
A = {}
def hello(name='SAAD'):
    a = Art(560, 380, '#f5f3ee', 2); a.rect(0, 0, 560, 380, '#e3202f', 34); a.rect(16, 130, 528, 210, '#fdfcf8', 8); a.text(280, 72, 'HELLO', 72, '#fff', 'Futura', font_weight='bold', letter_spacing=8); a.text(280, 114, 'my name is', 36, '#fff', 'Futura', font_weight='bold'); bubble(a, name, 62, 160, 1.08, '#fff', line='#141220', shine='#cfd3e6', under='#141220', off=(5, 6)); return a
def comic(k):
    bg, c1, c2, t, w = (('#ffd23f', '#e0182f', '#1f3fb0', 'THE NIGHT BUG', 'ZAP!'), ('#e0182f', '#1b1446', '#ffd23f', 'LEAP DAY', 'POW!'), ('#2f8cff', '#ff2f7e', '#fff36a', 'STACK HERO', 'BOOM!'))[k]
    a = Art(400, 600, bg, 2); a.dots(c1, 14, lambda u, v: v * .75, op=.8); a.poly(burst(200, 330, 215, 120, 14, .1 * k, 1, 1.1, k), c1); a.poly(burst(200, 330, 165, 95, 14, .1 * k, 1, 1.1, k), '#fff'); figure(a, 200, 350, 1.25, (-20, 14, 6)[k], '#14122a', accent=c1, eyes='#fff', pose=dict(le=(-46, -60), lh=(-76, -96), re=(46, -28), rh=(82, -44), lk=(-34, 36), lf=(-62, 74), rk=(26, 48), rf=(44, 98)), outline='#fff', ow=6, jacket=c2)
    a.rect(0, 0, 400, 104, '#14122a'); a.text(200, 76, t, 58, bg, 'Impact', textLength=360, lengthAdjust='spacingAndGlyphs'); a.text(200, 566, w, 92, '#fff', 'Impact', stroke='#14122a', stroke_width=12, paint_order='stroke', transform='rotate(-6 200 540)'); a.rect(14, 118, 62, 40, '#fff'); a.text(45, 146, f'#{k + 7}', 28, '#14122a', 'Impact'); return a
def sketch():
    a = Art(900, 600, '#f3ecd8', 2, .12); a.rect(446, 0, 8, 600, '#c9bd9c'); a.rect(454, 0, 446, 600, '#efe7d0'); rn = random.Random(3)
    for k in range(17): a.path(f'M32,{40 + k * 32} q{rn.uniform(60, 160):.0f},{rn.uniform(-6, 6):.0f} {rn.uniform(180, 300):.0f},0' if 4 < k < 9 else f'M32,{40 + k * 32} h{rn.uniform(120, 380):.0f}', stroke='#5a5f8a', stroke_width=2.2, stroke_dasharray='14 5 26 6 9 7', opacity=.7)
    spray(a, 230, 260, 170, '#8a4be0', .85); bubble(a, 'SAAD', 62, 200, .84, '#fff', line='#241458', shine='#c9b8ff', under='#2f8cff', off=(5, 6)); spider(a, 100, 480, .6, '#14122a'); a.poly(burst(330, 490, 82, 46, 10, .2), '#e8ff3a', stroke='#14122a', stroke_width=4); a.text(330, 506, '!!!', 46, '#14122a', 'Impact')
    figure(a, 590, 180, 1.15, 156, '#14122a', accent='#e0182f', eyes='#fff', pose=dict(le=(-50, -62), lh=(-88, -88), re=(46, -40), rh=(84, -20), lk=(-40, 30), lf=(-78, 62)), jacket='#2b8a78'); skyline(a, 590, 420, 40, 150, '#fff', 4, (30, 60), x0=470); a.path('M470,590 v-110 h44 v-50 h40 v70 h36 v-120 h30 v-40 h20 v60 h40 v100 h50 v-70 h44 v90 h60 v70', stroke='#14122a', stroke_width=4); a.text(760, 84, 'WHAT IF', 60, '#e0182f', 'Impact', transform='rotate(-5 760 84)'); a.text(766, 146, 'you just jumped?', 34, '#2f5cff', 'Marker Felt', transform='rotate(-3 760 146)'); [a.circle(x, y, r, c, opacity=.9) for x, y, r, c in ((820, 260, 20, '#ff9a3a'), (770, 300, 12, '#ff2f7e'), (846, 320, 10, '#4fd0e0'))]; return a
def spray(a, x, y, r, c, op=.8): a.circle(x, y, r, a.grad([(0, c, op), (.55, c, op * .55), (1, c, 0)], radial=(.5, .5, .5)))
def rug():
    a = Art(720, 960, '#b3202f', 5, .16); a.rect(0, 0, 720, 960, '#7e1526'); a.rect(26, 26, 668, 908, '#d8384a'); a.rect(40, 40, 640, 880, '#1f1a4c'); a.rect(92, 92, 536, 776, '#c12638'); [a.poly(burst(x, y, 17, 8, 4), '#f2b04a') for x in range(66, 680, 49) for y in (66, 894)]; [a.poly(burst(x, y, 17, 8, 4), '#f2b04a') for y in range(115, 870, 48) for x in (66, 654)]
    a.rect(108, 108, 504, 744, 'none', stroke='#f2b04a', stroke_width=5); a.dots('#d8485a', 26, lambda u, v: .55, box=(116, 116, 488, 728)); a.g(clip_path=a.clip('<rect x="110" y="110" width="500" height="740"/>'))
    for r, c in ((330, '#8a1830'), (292, '#f2b04a'), (278, '#1f1a4c'), (206, '#e8606a'), (150, '#f6dfb0'), (120, '#c12638'), (62, '#2b8a96'), (30, '#f6dfb0')): a.poly([(360, 480 - r * 1.28), (360 + r, 480), (360, 480 + r * 1.28), (360 - r, 480)], c)
    for sx in (-1, 1):
        for sy in (-1, 1): cx, cy = 360 + sx * 190, 480 + sy * 300; a.poly(burst(cx, cy, 66, 30, 8), '#f2b04a'); a.circle(cx, cy, 26, '#1f1a4c'); a.circle(cx, cy, 11, '#f6dfb0'); [a.ellipse(cx - sx * (70 + k * 26), cy - sy * k * 22, 17, 8, '#2b8a96', transform=f'rotate({sx * sy * 40} {cx - sx * (70 + k * 26)} {cy - sy * k * 22})') for k in range(3)]
    a.end(); return a
def duvet():
    a = Art(640, 640, '#27408c', 4, .1); a.dots('#3152a8', 30, lambda u, v: .5); rn = random.Random(7)
    for i in range(7):
        for j in range(7): x, y = 46 + i * 92 + (j % 2) * 46, 46 + j * 92; a.poly(burst(x, y, 15, 5, 4, rn.uniform(0, 1)), '#f4d68a') if (i + j) % 2 else a.circle(x, y, 6, '#8fa8e8')
    a.rect(0, 560, 640, 80, '#f4d68a'); a.rect(0, 572, 640, 14, '#e2603c'); return a
CREAMY, INKY = '#f0e6d2', '#17141f'
BOOKS = [      # title, cover, lettering. A few of the shelf's own first, then books Saad has read
    ('Algorithms', '#24305e', '#f2c14a'), ('Python', '#3f7ab8', '#ffe08a'), ('SQL', '#8a2f4c', '#fff'), ('NYC', '#eab04a', INKY), ('Kyoto', '#d9a0a8', '#7a1f34'), ('Neuromancer', '#2b8a96', '#fff'), ('Film', INKY, '#f6e7c0'),
    ('Atomic Habits', CREAMY, '#b8862c'), ('The Hunger Games', INKY, '#e8b23a'), ('Harry Potter', '#7e1b2c', '#f2c14a'), ('When Breath Becomes Air', '#cfe0ea', '#24405e'), ('The Way of Kings', '#2a5a86', '#f6d58a'), ('Influence', '#d8342c', '#fff'), ('The Psychology of Money', '#efe9dc', '#1f6a4c'), ('Born a Crime', '#e8a23c', '#5a1f1c'),
    ('Daring Greatly', '#c8323f', '#fff'), ('The Magic of Thinking Big', '#1f4a9a', '#ffd84a'), ("Can't Hurt Me", '#1b1b22', '#f0f0f0'), ('The Book Thief', '#5a4a44', '#f0dcc0'), ('Why We Sleep', '#1c2a5a', '#cfd8ff'), ('Sisters', '#f2c93a', '#c8323f'), ('Ghosts', '#3a3f86', '#ffb04a'), ('Smile', '#4ab8d8', '#fff36a'), ('A Man Called Ove', '#6aa0b8', '#fff'),
    ('El Deafo', '#4a9ad8', '#fff04a'), ("Man's Search for Meaning", '#e8e0cc', '#7a2f1c'), ('Maus', '#1c1a1a', '#e0303c'), ('1984', '#c8242c', INKY), ('Of Mice and Men', '#c89a52', '#3a2412'), ('Siddhartha', '#e2783c', '#fff3dc'), ('The Stranger', '#f0ece2', INKY), ('The Perks of Being a Wallflower', '#b8cc3a', '#2a3a14'),
    ('The Twits', '#5b8a5a', '#fff36a'), ('Animal Farm', '#d86a78', '#2a1218'), ('Matilda', '#ffd23f', '#c8323f'), ('The Dip', '#2f9a8a', '#fff'), ('The Richest Man in Babylon', '#8a5a24', '#ffe08a'), ('We Were Liars', '#3a86a8', '#fff'), ('I Am Legend', '#2a1a1e', '#e2583c'), ('Deep Work', '#f0d04a', '#1b1838'), ('Kafka on the Shore', '#c8323f', '#f6e7c0'), ('Anything You Want', '#f4f0e6', '#e0642c'),
    ('The Art of War', '#9a1c24', '#f2c14a'), ('The Alchemist', '#e8943a', '#4a1c3a'), ('Persepolis', '#d8342c', '#fff'), ('How to Win Friends and Influence People', '#b8242c', '#fff3dc'), ('The Little Prince', '#e4eef4', '#2a4a8a'), ('Freakonomics', '#f08a2c', '#1f4a2a'), ('The Kite Runner', '#c87a3a', '#fff3dc'), ('The Great Gatsby', '#16285e', '#f2c14a'), ('Life of Pi', '#2a7ab0', '#ffb84a'),
    ('A Thousand Splendid Suns', '#a83a2c', '#ffd88a'), ('Wonder', '#6ab8e0', '#14304a'), ("My Grandmother Asked Me to Tell You She's Sorry", '#7b4a8a', '#fff'), ('Murder on the Orient Express', '#1f3a4a', '#e8b23a'), ('Trash', '#7a8a3a', '#fff'), ('All the Light We Cannot See', '#1f4f7a', '#f6e7c0'), ('To Kill a Mockingbird', '#5a2f24', '#a8cc6a'), ("The Hitchhiker's Guide to the Galaxy", '#14204a', '#6af08a'),
    ('Chainsaw Man', '#f0642c', INKY), ('The 7 Habits of Highly Effective People', '#e8e4da', '#1f3a7a'), ('A Short History of Nearly Everything', '#24687a', '#fff'), ('Dune', '#d87a2c', '#2a1420'), ('Awaken the Giant Within', '#1c1c2c', '#ffc83a')]
def spines(part=0):
    """32 of the 64 book spines, 48px each. Rows: spine art, plain cover colour (440-475), page edges (476-512)."""
    a = Art(1536, 512, '#222', 0, .05); rn = random.Random(17 + part); room = 304      # px a title may be long
    for i, (t, c, ink) in enumerate(BOOKS[part * 32:part * 32 + 32]):
        x = i * 48; t = t.upper(); a.rect(x, 0, 48, 476, c); a.rect(x, 0, 5, 476, '#fff', opacity=.18); a.rect(x + 42, 0, 6, 476, '#000', opacity=.22); y = rn.choice([22, 34, 46])
        [a.rect(x, yy, 48, hh, ink, opacity=.9) for yy, hh in rn.choice([((y, 7), (y + 14, 3)), ((y, 20),), ((y, 4), (402, 4), (412, 9)), ((396, 20), (y, 3))])]
        font, wide = rn.choice([('DIN Condensed', .43), ('Futura', .70), ('Bodoni 72', .66), ('Impact', .56)] if len(t) < 14 else [('DIN Condensed', .43), ('Impact', .56)]); w = t.split(); lines = [t]
        if len(t) > 19: j = min(range(1, len(w)), key=lambda j: max(len(' '.join(w[:j])), len(' '.join(w[j:])))); lines = [' '.join(w[:j]), ' '.join(w[j:])]
        k = min(34 if len(lines) == 1 else 21, room / (max(map(len, lines)) * wide)); step = k * .98
        for q, l in enumerate(lines): off = ((len(lines) - 1) / 2 - q) * step - k * .36; a.raw(f'<text x="0" y="0" transform="translate({x + 24 + off:.1f},232) rotate(90)" font-family="{font}" font-weight="bold" font-size="{k:.1f}" fill="{ink}" text-anchor="middle">{l}</text>')
        rn.random() < .3 and a.circle(x + 24, 432, 7, ink); a.rect(x, 440, 48, 36, c); a.rect(x, 476, 48, 36, '#efe3c6'); [a.rect(x, 478 + q * 5, 48, 1.6, '#c9b88f') for q in range(7)]
    return a
def pennant():
    a = Art(840, 320, '#57068c', 3, .12); a.rect(0, 0, 70, 320, '#fff'); a.dots('#7a1fc0', 20, lambda u, v: .5 - u * .4, box=(70, 0, 770, 320)); a.text(330, 226, 'NYU', 176, '#fff', 'Rockwell', font_weight='bold', letter_spacing=4, stroke='#2a0348', stroke_width=12, paint_order='stroke'); return a
def polaroids():
    a = Art(800, 240, '#f6f1e4', 2)
    for i, (sky, fn) in enumerate((('#ff9a6a', 0), ('#6ab8e8', 1), ('#4a2c7a', 2), ('#ffd08a', 3))):
        x = i * 200; a.rect(x + 3, 3, 194, 234, '#fbf8ef'); a.g(clip_path=a.clip(f'<rect x="{x + 16}" y="16" width="168" height="164"/>')); a.rect(x + 16, 16, 168, 164, sky)
        if fn == 0: a.circle(x + 100, 96, 34, '#fff0b0'); a.path(f'M{x},150 q60,-60 100,-10 q50,-50 110,10 v60 h-210z', '#5a2a6a')
        if fn == 1: a.rect(x, 120, 200, 70, '#2a7a9a'); a.path(f'M{x + 60},124 h80 l-14,20 h-52z M{x + 98},120 v-62 l36,56z', '#fff')
        if fn == 2: skyline(a, 184, 200, 30, 110, '#17103a', 5, (18, 34), win='#ffd58a', wc=7, x0=x)
        if fn == 3: figure(a, x + 76, 134, .55, 0, '#1b1440', jacket='#c8323f'); figure(a, x + 126, 132, .58, 0, '#1b1440', jacket='#2b8a96')
        a.end(); a.text(x + 100, 220, ('kandy', 'lisbon', 'nyc, 3am', 'the crew')[i], 28, '#3a3560', 'Bradley Hand')
    return a
def stickers():
    a = Art(640, 440, '#8a4c38', 2); [a.rect(0, y, 640, 3, '#6d3a2c') for y in range(0, 440, 55)]; a.circle(110, 110, 74, '#fff'); a.circle(110, 110, 66, '#2f8cff'); a.path('M60,130 C90,70 130,70 160,130Z', '#fff'); a.text(110, 160, 'LISBOA', 27, '#fff', 'Futura', font_weight='bold'); a.g(transform='rotate(-10 320 100)'); a.rect(220, 50, 200, 96, '#ffd23f', 12, stroke='#fff', stroke_width=8); a.text(320, 120, 'CMB', 72, '#14122a', 'Impact', letter_spacing=6); a.end(); a.poly(burst(530, 120, 96, 54, 12), '#fff'); a.poly(burst(530, 120, 84, 48, 12), '#e0182f'); a.text(530, 134, 'NYC', 42, '#fff', 'Impact')
    a.g(transform='rotate(7 170 320)'); a.rect(50, 260, 230, 110, '#14122a', 10, stroke='#fff', stroke_width=8); a.text(165, 336, 'AUH', 76, '#4ff0ff', 'DIN Condensed', letter_spacing=8); a.end(); spider(a, 390, 310, .82, '#fff'); spider(a, 390, 310, .72, '#14122a'); a.circle(540, 320, 70, '#fff'); a.circle(540, 320, 62, '#ff2f7e'); a.text(540, 340, 'IST', 58, '#fff', 'Impact'); return a
def record(k):
    a = Art(420, 420, ('#ff9a6a', '#1b1446', '#2b8a96')[k], 3)
    if k == 0: a.circle(210, 210, 120, '#fff0b0'); a.dots('#e0324a', 14, lambda u, v: v * .8); a.text(210, 380, 'SLOW RAIN', 58, '#1b1446', 'Futura', font_weight='bold')
    if k == 1: [a.path(f'M0,{150 + i * 20} ' + ' '.join(f'L{x},{150 + i * 20 - 60 * math.exp(-((x - 210) / 80) ** 2) * abs(math.sin(x * .09 + i * 1.7)):.0f}' for x in range(0, 421, 10)), '#1b1446', stroke='#ff5fa8', stroke_width=4) for i in range(11)]; a.text(210, 80, 'NIGHT TAPES', 50, '#4ff0ff', 'Futura', font_weight='bold')
    if k == 2: [a.circle(210, 210, r, c) for r, c in ((180, '#ffd23f'), (140, '#e2543c'), (96, '#1f3a6a'), (50, '#f6e7c8'))]; a.text(210, 226, 'loops', 46, '#1f3a6a', 'Marker Felt')
    return a
def small(k):
    a = Art(240, 320, '#f2e8d2', 2)
    if k == 0: a.path('M120,290 C116,200 124,130 120,60', stroke='#2f6a4c', stroke_width=5); [a.ellipse(120 + s * 38, 90 + i * 34, 38, 13, '#4a8a5c', transform=f'rotate({-s * 26} {120 + s * 38} {90 + i * 34})') for i in range(6) for s in (-1, 1)]
    if k == 1: [a.line(p, c, 9) for p, c in (([(40, 20), (40, 150), (110, 220), (110, 300)], '#e0182f'), ([(90, 20), (90, 120), (170, 200), (170, 300)], '#2f5cff'), ([(20, 90), (130, 90), (200, 160), (220, 160)], '#f0a020'), ([(200, 20), (200, 110), (60, 250), (60, 300)], '#2f9a5a'))]; [a.circle(x, y, 7, '#fff', stroke='#14122a', stroke_width=4) for x, y in ((90, 90), (110, 220), (170, 200), (40, 90))]
    if k == 2: a.rect(0, 0, 240, 320, '#e8785a'); a.circle(120, 130, 62, '#fff0b0'); [a.path(f'M0,{190 + i * 28} C60,{170 + i * 28} 120,{215 + i * 28} 240,{180 + i * 28} V320 H0Z', c) for i, c in enumerate(('#c24a5a', '#8a2f62', '#4a1f5a', '#24124a'))]
    if k == 3: a.rect(20, 20, 200, 200, '#fff36a'); a.text(120, 90, 'ship', 60, '#14122a', 'Marker Felt'); a.text(120, 150, 'it :)', 60, '#14122a', 'Marker Felt'); a.rect(20, 230, 200, 74, '#ff8abc'); a.text(120, 280, 'write tests', 34, '#14122a', 'Marker Felt')
    return a
def cassette():
    a = Art(480, 640, '#ecd9b0', 3); a.dots('#e8b98a', 16, lambda u, v: v * .7); a.rect(60, 170, 360, 236, '#17141f', 22); a.rect(84, 192, 312, 140, '#e2543c', 10); a.rect(84, 206, 312, 26, '#fff3dc'); a.rect(136, 246, 208, 66, '#17141f', 33); [(a.circle(x, 279, 27, '#fff3dc'), a.circle(x, 279, 12, '#17141f')) for x in (172, 308)]; a.path('M130,406 l20,-46 h180 l20,46z', '#3a3550'); a.text(240, 226, 'rainy day mix', 24, '#17141f', 'Marker Felt'); a.text(240, 520, 'SIDE A', 86, '#17141f', 'Futura', font_weight='bold', letter_spacing=6); return a
A.update(hello=hello(), comic0=comic(0), comic1=comic(1), comic2=comic(2), sketch=sketch(), rug=rug(), duvet=duvet(), spines=spines(), spines2=spines(1), pennant=pennant(), polaroids=polaroids(), stickers=stickers(), record0=record(0), record1=record(1), record2=record(2), leafprint=small(0), subway=small(1), dunes=small(2), notes=small(3), cassette=cassette())
