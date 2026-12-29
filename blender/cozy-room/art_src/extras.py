"""Small prints for the things on the shelves and walls: the card game, the two medals and the calendar's page."""
import math
from kit import *
A = {}
INK, GOLD, FAT = '#1d1838', '#f0b63a', 'Arial Black'
def logo(a, x, y, s, back='#e3262e'):
    """The word on the tilted oval"""
    a.g(transform=f'translate({x} {y}) rotate(-14) scale({s})'); a.ellipse(0, 0, 104, 60, '#fff'); a.ellipse(0, 0, 95, 52, back)
    a.text(5, 27, 'UNO', 72, INK, FAT, font_weight='900', stroke=INK, stroke_width=12, stroke_linejoin='round', letter_spacing=-5); a.text(0, 22, 'UNO', 72, '#ffd52e', FAT, font_weight='900', stroke='#fff', stroke_width=3, letter_spacing=-5); a.end()
def box():
    a = Art(440, 640, '#e3262e', 0, .04); a.path('M0,0 H440 V150 L0,60Z', '#ffd52e'); a.path('M0,640 H440 V520 L0,600Z', '#1f6fd6'); a.path('M0,600 L440,520 V480 L0,565Z', '#2fae4e'); logo(a, 220, 300, 1.92)
    a.text(220, 505, 'CARD GAME', 34, '#fff', FAT, font_weight='900', transform='rotate(-10 220 505)'); a.rect(5, 5, 430, 630, 'none', 14, stroke=INK, stroke_width=10); return a
def cards():
    """Four cards beside each other: back, red 7, blue skip, yellow +2"""
    a = Art(1120, 420, INK, 0, .03)
    for i, (c, t) in enumerate((('#1a1626', ''), ('#e3262e', '7'), ('#1f6fd6', 'skip'), ('#f5b81c', '+2'))):
        x = i * 280; a.rect(x, 0, 280, 420, '#fff'); a.rect(x + 16, 16, 248, 388, c, 26)
        if not t: logo(a, x + 140, 210, 1.12); continue
        a.ellipse(x + 140, 210, 96, 150, '#fff', transform=f'rotate(28 {x + 140} 210)')
        if t == 'skip': a.circle(x + 140, 210, 56, 'none', stroke=c, stroke_width=24); a.line([(x + 101, 249), (x + 179, 171)], c, 24); [a.circle(x + u, v, 15, 'none', stroke='#fff', stroke_width=8) for u, v in ((52, 58), (228, 362))]
        else: a.text(x + 140, 210 + 52, t, 146 if len(t) < 2 else 112, c, FAT, font_weight='900', stroke=INK, stroke_width=5); a.text(x + 52, 78, t, 54 if len(t) < 2 else 44, '#fff', FAT, font_weight='900'); a.text(x + 228, 382, t, 54 if len(t) < 2 else 44, '#fff', FAT, font_weight='900')
    return a
def medal(subject, draw):
    """Struck gold: a wreath, the subject's sign and a big 1"""
    a = Art(440, 440, '#c98a22', 0, .05); a.circle(220, 220, 218, '#f7c94e'); a.circle(220, 220, 188, '#e3a22c'); a.circle(220, 220, 178, '#ffd967')
    for s in (-1, 1):
        for i in range(9): t = math.radians(24 + i * 15); x, y = 220 + s * 148 * math.sin(t), 220 + 148 * math.cos(t); a.ellipse(x, y, 25, 10.5, '#c07d1a', transform=f'rotate({-s * (math.degrees(t) - 38):.0f} {x:.0f} {y:.0f})')
    draw(a); a.text(220, 318, subject, 46 if len(subject) < 6 else 38, '#7a4308', FAT, font_weight='900', letter_spacing=1); a.text(220, 116, 'WORLD', 34, '#7a4308', FAT, font_weight='900', letter_spacing=3); return a
def root(a): a.line([(146, 212), (166, 200), (192, 268), (222, 142), (302, 142)], '#7a4308', 17); a.text(262, 250, 'x', 96, '#7a4308', 'Times New Roman', font_style='italic', font_weight='bold')
def atom(a): [a.ellipse(220, 204, 88, 33, 'none', stroke='#7a4308', stroke_width=12, transform=f'rotate({r} 220 204)') for r in (0, 60, 120)]; a.circle(220, 204, 16, '#7a4308')
def page():
    """Only seen for a moment: the website prints the real month over it"""
    a = Art(416, 512, '#fff8e6', 0, .02); a.rect(0, 0, 416, 200, '#f28c4a')
    for r in range(6): [a.rect(22 + c * 54, 246 + r * 42, 44, 32, '#eadfc6', 4) for c in range(7)]
    return a
A.update(uno_box=box(), uno_cards=cards(), medal_maths=medal('MATHS', root), medal_physics=medal('PHYSICS', atom), calendar=page())
PLACE = {'uno_box': (1552, 400, 232), 'uno_cards': (1796, 400, 560), 'medal_maths': (2364, 400, 220), 'medal_physics': (2592, 400, 220), 'calendar': (2820, 400, 244)}
