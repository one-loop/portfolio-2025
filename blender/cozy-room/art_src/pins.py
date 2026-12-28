"""What hangs on the corkboard: a pencil sketch or a sticky note for each project. Also the board itself and the breadboard."""
from kit import *
A = {}
INK, RED, BLUE, PEN = '#2a2550', '#d8323f', '#2f5fd0', 'Marker Felt'
def paper(bg='#fbf6e8', rule=None, w=560, h=412):
    a = Art(w, h, bg, 2, .12)
    if rule == 'grid': [a.line([(x, 0), (x, h)], '#b9cdea', 1.6) for x in range(28, w, 28)]; [a.line([(0, y), (w, y)], '#b9cdea', 1.6) for y in range(28, h, 28)]
    if rule == 'lines': [a.line([(0, y), (w, y)], '#c3d2ea', 2) for y in range(92, h, 34)]; a.line([(64, 0), (64, h)], '#f0a0a8', 2.5)
    return a
def title(a, t, x=280, y=62, s=54, c=INK, **k): a.text(x, y, t, s, c, PEN, font_weight='bold', **k)
def note(a, t, x, y, s=28, c=INK, rot=0, anchor='middle'): a.text(x, y, t, s, c, PEN, anchor, transform=f'rotate({rot} {x} {y})')
def pencil(a, d, w=5, c=INK, fill='none', **k): a.path(d, fill, stroke=c, stroke_width=w, stroke_linecap='round', stroke_linejoin='round', **k)
def adventrip():
    a = paper('#f4ecd2'); a.path('M0,150 C90,110 150,190 240,160 S420,110 560,170 V412 H0Z', '#bfe0c4'); a.path('M330,412 C330,330 420,320 440,250 S520,200 560,210 V412Z', '#a9d3ee'); [pencil(a, f'M{x},412 L{x + q},150', 3, '#cdbf98') for x, q in ((90, 40), (210, -30))]
    pencil(a, 'M80,340 C130,240 210,330 270,250 S370,200 452,150', 7, RED, stroke_dasharray='4 17'); title(a, 'AdvenTrip')
    for x, y, c in ((80, 326, BLUE), (270, 236, '#e8902c')): a.path(f'M{x},{y + 14} C{x - 30},{y - 22} {x - 24},{y - 52} {x},{y - 52} S{x + 30},{y - 22} {x},{y + 14}Z', c, stroke=INK, stroke_width=5); a.circle(x, y - 28, 9, '#fff')
    a.path('M440,162 L522,92 L496,190 L478,158Z', '#fff', stroke=INK, stroke_width=5, stroke_linejoin='round'); pencil(a, 'M522,92 L478,158', 4); note(a, 'where next?', 160, 388, 34, INK, -3); return a
def fieldnotes():
    a = paper('#fffdf3', 'lines'); title(a, 'Fieldnotes', 300)
    for i, (l, hi) in enumerate(((430, 0), (380, 1), (410, 0), (300, 0), (400, 1), (240, 0))):
        y = 118 + i * 44
        if hi: a.rect(92, y - 17, l * .74, 30, '#ffe45c', opacity=.9)
        pencil(a, f'M92,{y} q{l * .25:.0f},-6 {l * .5:.0f},0 t{l * .5:.0f},0', 5, '#5b5a80')
    a.path('M470,-10 h54 v150 l-27,-26 l-27,26z', RED, stroke=INK, stroke_width=5); note(a, 'read it later!', 420, 372, 36, BLUE, -5); return a
def redlookit():
    a = paper('#eef3fb'); a.rect(26, 84, 508, 300, '#fff', 10, stroke=INK, stroke_width=6); a.rect(29, 87, 502, 44, '#2a6fd0'); a.rect(29, 131, 150, 250, '#dfe9f8'); title(a, 'Redlookit', 280, 60)
    for i in range(4): a.rect(192, 148 + i * 56, 326, 44, '#fff2ea' if i == 1 else '#f6f7fb', 5); a.path(f'M212,{178 + i * 56} l13,-20 l13,20z', '#ff5a1f'); pencil(a, f'M256,{162 + i * 56} h{(190, 230, 150, 210)[i]} M256,{178 + i * 56} h{(110, 90, 130, 70)[i]}', 5, '#7a80a6'); pencil(a, f'M48,{158 + i * 34} h{(90, 70, 104, 60)[i]}', 6, '#8aa4cf')
    a.circle(478, 322, 50, '#ff5a1f', stroke=INK, stroke_width=6); note(a, '150k', 478, 322, 34, '#fff'); note(a, 'users', 478, 348, 25, '#fff'); note(a, 'shh, working', 120, 356, 23, INK, -8); return a
def lotus():
    a = paper('#ece2fb'); title(a, 'Lotus Pay', 350, 74); a.rect(44, 40, 176, 336, '#fff', 26, stroke=INK, stroke_width=7); a.rect(58, 68, 148, 280, '#4a2f9c', 12)
    for r, c in ((-64, '#c9a8ff'), (64, '#c9a8ff'), (-34, '#e2ccff'), (34, '#e2ccff'), (0, '#fff')): a.path('M132,214 C104,176 112,140 132,118 C152,140 160,176 132,214Z', c, transform=f'rotate({r} 132 214)', stroke='#2c1a6a', stroke_width=3)
    note(a, 'Rs 25,000', 132, 270, 30, '#fff'); a.rect(82, 292, 100, 34, '#ffd34a', 17); note(a, 'paid', 132, 317, 25)
    a.circle(330, 190, 44, '#ffd34a', stroke=INK, stroke_width=5); note(a, '$', 330, 208, 54); a.circle(478, 262, 44, '#7fd8a8', stroke=INK, stroke_width=5); note(a, 'Rs', 478, 277, 42); pencil(a, 'M380,170 C440,160 470,176 480,206 M464,192 L481,208 L492,186', 6, RED); note(a, 'for freelancers', 392, 362, 34, INK, -2); return a
def unlearning():
    a = paper('#fbf6e8', 'grid'); title(a, 'Unlearning backdoor', 280, 60, 48); L = [(80, (150, 230, 310)), (200, (120, 190, 260, 330)), (320, (150, 230, 310)), (430, (190, 270))]
    for (x, p), (u, q) in zip(L, L[1:]): [pencil(a, f'M{x},{i} L{u},{j}', 2.6, '#8a8fb8') for i in p for j in q]
    pencil(a, 'M80,230 L200,260 L320,310 L430,270', 8, RED)
    for x, p in L: [a.circle(x, y, 19, '#fff', stroke=INK, stroke_width=5) for y in p]
    for x, y in ((80, 230), (200, 260), (320, 310), (430, 270)): a.circle(x, y, 19, RED, stroke=INK, stroke_width=5)
    a.rect(476, 214, 60, 116, '#8a5a3a', 4, stroke=INK, stroke_width=6); a.circle(522, 274, 5, '#ffd34a'); pencil(a, 'M476,214 L506,226 V342 L476,330Z', 5, INK, '#17142a'); note(a, 'forgets it... or not?', 270, 388, 34, BLUE, -2); return a
def worldle():
    a = paper('#e6f4ec'); title(a, 'Worldle', 190, 66); a.circle(148, 232, 104, '#8ccbea', stroke=INK, stroke_width=6); a.path('M92,164 C130,140 160,168 142,196 S100,226 88,212Z M150,232 C196,214 218,250 196,286 S160,322 154,286Z M196,160 l28,22 -18,18z', '#5fb36a', stroke=INK, stroke_width=4)
    for r in range(4):
        for c in range(5): a.rect(296 + c * 48, 104 + r * 48, 40, 40, ('#4fae63' if r == 3 or (c + r * 2) % 5 == 0 else ('#f2c23c' if (c * 2 + r) % 4 == 0 else '#c9cddb')), 6, stroke=INK, stroke_width=4)
    note(a, 'guess the country', 390, 352, 34, INK, -2); return a
def sticky(bg, lines, draw=None):
    a = Art(260, 260, bg, 2, .10); a.rect(0, 0, 260, 34, '#000', opacity=.06); [note(a, t, 130, y, s, INK, -3) for t, y, s in lines]
    if draw: draw(a)
    return a
def house(a): pencil(a, 'M70,214 V158 L130,118 L190,158 V214Z M112,214 V178 h36 v36', 7, INK, '#fff')
def bowl(a): a.path('M58,160 h144 c0,44 -30,64 -72,64 s-72,-20 -72,-64z', '#e8584a', stroke=INK, stroke_width=7); pencil(a, 'M96,146 q-12,-16 0,-30 M130,146 q-12,-16 0,-30 M164,146 q-12,-16 0,-30', 6)
def goggles(a): a.rect(52, 128, 156, 82, '#fff', 26, stroke=INK, stroke_width=8); a.rect(74, 148, 112, 40, '#5fc6e8', 16, stroke=INK, stroke_width=5); pencil(a, 'M52,160 H22 M208,160 H238', 9)
def checks(a):
    for i in range(3): a.rect(58, 104 + i * 42, 30, 30, '#fff', 4, stroke=INK, stroke_width=6); pencil(a, f'M64,{118 + i * 42} l9,10 l20,-24', 7, RED); pencil(a, f'M108,{120 + i * 42} h{(92, 70, 84)[i]}', 6)
def cork():
    a = Art(420, 600, '#c98f56', 2, .2); rn = random.Random(5); [a.ellipse(rn.uniform(0, 420), rn.uniform(0, 600), rn.uniform(2, 7), rn.uniform(1.5, 4), rn.choice(['#a86c3a', '#e0ad74', '#8f5a30', '#d9a067']), opacity=.8) for _ in range(900)]; return a
def bread():
    a = Art(660, 220, '#f3f1ea', 0, .02); a.rect(0, 100, 660, 20, '#cfccc0')
    for y, c in ((12, RED), (46, BLUE), (174, RED), (208, BLUE)): a.rect(16, y - 2, 628, 4, c)
    for i in range(30):
        x = 30 + i * 20.7; [a.rect(x - 4, y - 4, 8, 8, '#3c3a48', 1) for y in (58, 70, 82, 94, 126, 138, 150, 162)]
        if i % 6 != 5: [a.rect(x - 4, y - 4, 8, 8, '#3c3a48', 1) for y in (22, 34, 186, 198)]
    return a
A.update(pin_adventrip=adventrip(), pin_fieldnotes=fieldnotes(), pin_redlookit=redlookit(), pin_lotus=lotus(), pin_unlearning=unlearning(), pin_worldle=worldle(),
         pin_room=sticky('#ffe45c', [('this room!', 78, 46)], house), pin_agent=sticky('#ff9ec0', [('food bot', 76, 50)], bowl), pin_focus=sticky('#8fe0c8', [('VR + ADHD', 82, 44)], goggles), pin_paper=sticky('#a9cdfb', [('the paper', 76, 48)], checks), cork=cork(), breadboard=bread())
# Fixed places in a strip below everything make_art.py packs, so adding a card never moves the posters: name -> x, y (from the top of the strip), width
STRIP = 392
PLACE = {**{'pin_' + n: (4 + i * 408, 4, 400) for i, n in enumerate(('adventrip', 'fieldnotes', 'redlookit', 'lotus', 'unlearning', 'worldle'))}, 'pin_room': (2452, 4, 184), 'pin_agent': (2644, 4, 184), 'pin_focus': (2452, 196, 184), 'pin_paper': (2644, 196, 184), 'cork': (2836, 4, 228), 'breadboard': (4, 306, 240)}
