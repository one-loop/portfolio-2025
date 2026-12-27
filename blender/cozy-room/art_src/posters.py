"""Posters for the room: films, cars, cities, games and sport. All original drawings."""
from kit import *
A = {}
W, H = 480, 720
def cap(a, t, y=690, size=20, fill='#fff', font='DIN Condensed', ls=6, **k): a.text(a.w / 2, y, t, size, fill, font, letter_spacing=ls, **k)

# ------------------------------------------------------------------ films
def leap():
    a = Art(W, H, '#e01f3d'); a.rect(0, 0, W, H, a.grad([(0, '#0b0a24'), (.45, '#3a0f4a'), (1, '#e8233f')])); a.dots('#ff4a5c', 13, lambda u, v: max(0, v - .25) * .95); a.dots('#1b1446', 11, lambda u, v: max(0, .5 - v) * 1.3, angle=.8)
    a.g(transform=f'translate(0,0) scale(1,-1)'); skyline(a, 0, W, 60, 190, '#1c1748', 5, win=['#ff5f8a', '#ffd166', '#5de1f0'], wc=9); skyline(a, 0, W, 20, 110, '#0b0a22', 8, win='#ffd166', wc=8, prob=.25); a.end()
    a.poly(burst(250, 340, 235, 120, 13, .1, 1, 1, 4), '#ffd23f', opacity=.95); a.poly(burst(250, 340, 200, 105, 13, .1, 1, 1, 4), '#ff3b6b'); a.dots('#ffd23f', 12, lambda u, v: .62 - 1.0 * math.hypot(u - .5, v - .5), box=(80, 175, 340, 330))
    pose = dict(head=(6, -74), le=(-46, -56), lh=(-86, -78), re=(44, -34), rh=(80, -66), lk=(-34, 38), lf=(-20, 88), rk=(38, 30), rf=(66, 70))
    figure(a, 258, 330, 1.75, 168, '#00d5e8', pose=pose, outline='#00d5e8', ow=6); figure(a, 246, 326, 1.75, 168, '#ff1f6b', pose=pose, outline='#ff1f6b', ow=6)
    figure(a, 252, 328, 1.75, 168, '#14122e', accent='#ff2b4a', eyes='#fff', pose=pose, outline='#0a0818', ow=5, jacket='#1d5b55')
    a.line([(262, 180), (300, 60), (330, -10)], '#fff', 3.5); a.text(240, 648, 'LEAP', 128, '#0a0818', 'Impact', letter_spacing=8, transform='skewX(-7) translate(78,4)'); a.text(240, 640, 'LEAP', 128, '#fff', 'Impact', letter_spacing=8, transform='skewX(-7) translate(74,0)'); cap(a, 'ANYONE CAN WEAR THE MASK', 692, 23, '#ffd23f', ls=4); return a
def interstellar():
    a = Art(W, H, '#05060f'); rn = random.Random(2); [a.circle(rn.uniform(0, W), rn.uniform(0, H), rn.uniform(.5, 2), '#cfe0ff', opacity=rn.uniform(.3, 1)) for _ in range(170)]
    a.circle(240, 285, 190, a.grad([(0, '#ffb24a', .0), (.55, '#ffb24a', .55), (.62, '#fff1c9', 1), (.72, '#f0812c', .75), (1, '#5a1a10', 0)], radial=(.5, .5, .5)))
    a.g(transform='translate(240,285) rotate(-9)')
    for r, c, o in ((235, '#c2501f', .55), (214, '#f0812c', .8), (190, '#ffc46b', .95), (160, '#fff3d6', 1)): a.ellipse(0, 6, r, r * .115, c, opacity=o)
    a.circle(0, 0, 103, '#04040a'); a.path('M-226,12 C-120,46 120,46 226,12 C120,30 -120,30 -226,12Z', '#fff3d6'); a.path('M-200,8 C-120,34 120,34 200,8 C120,22 -120,22 -200,8Z', '#ffc46b'); a.end()
    a.path(f'M0,585 C120,560 300,600 480,560 L480,720 L0,720Z', '#c9d6e6'); a.path('M0,612 C160,590 300,628 480,596 L480,720 L0,720Z', '#8fa3c2'); a.dots('#5b6d92', 10, lambda u, v: v * .7, box=(0, 610, 480, 110))
    figure(a, 240, 570, .2, 0, '#f4f7ff', outline='#0a0d1c', ow=16); a.path('M240,590 l14,40 l70,60 l-78,-40z', '#4a5a80', opacity=.6)
    a.text(240, 672, 'INTERSTELLAR', 48, '#0a0d1c', 'Futura', letter_spacing=9); return a
def runner():
    a = Art(W, H, '#f07a1c'); a.rect(0, 0, W, H, a.grad([(0, '#a62c10'), (.4, '#f58a22'), (.72, '#ffd07a'), (1, '#c2410f')])); a.circle(300, 300, 92, '#ffe9b8', opacity=.85)
    for k, (c, hm, hM, y, bw) in enumerate((('#e8782a', 180, 360, 560, (40, 90)), ('#b8431a', 120, 300, 600, (50, 110)), ('#6e1f18', 60, 210, 650, (60, 130)))): skyline(a, y, W, hm, hM, c, 20 + k, bw, win='#ffd58a', wc=13, prob=.10 + .05 * k)
    a.dots('#ffe2a0', 12, lambda u, v: .55 * math.sin(v * 3.1) ** 2 * (1 - u * .6)); a.rect(0, 640, W, 90, '#2a0d18'); a.path('M150,640 L330,640 L420,730 L60,730Z', '#ff9a3c', opacity=.55)
    a.path('M240,452 C229,452 225,463 228,474 C214,478 206,492 203,520 L196,590 L206,592 L212,548 L206,640 L224,640 L228,664 L238,664 L240,640 L242,664 L252,664 L256,640 L276,640 L268,548 L275,592 L285,590 L277,520 C274,492 266,478 252,474 C255,463 251,452 240,452Z', '#1a0a16'); [a.line([(rx, ry), (rx - 9, ry + 46)], '#fff3d0', 1.4, opacity=.45) for rx, ry in [(random.Random(k).uniform(0, 500), random.Random(k + 99).uniform(0, 640)) for k in range(70)]]
    a.text(240, 92, 'BLADE RUNNER', 62, '#2a0d18', 'DIN Condensed', letter_spacing=9); a.text(240, 144, '2 0 4 9', 40, '#2a0d18', 'DIN Condensed', letter_spacing=16); return a
def spirited():
    a = Art(W, H, '#10264f'); a.rect(0, 0, W, 430, a.grad([(0, '#101a4a'), (.55, '#5b3a8c'), (1, '#ff9aa0')])); a.circle(350, 150, 54, '#fff4d0'); a.dots('#ffd3b0', 12, lambda u, v: max(0, v - .4) * .8, box=(0, 0, W, 430))
    for x, y, s in ((90, 210, 1), (400, 260, .8), (190, 120, .6)): [a.ellipse(x + dx * s, y + dy * s, rx * s, 17 * s, '#f7c9d6', opacity=.8) for dx, dy, rx in ((0, 0, 60), (-30, 12, 50), (36, 10, 54))]
    a.path('M0,430 L0,392 C60,380 90,405 150,400 C230,392 300,420 480,396 L480,430Z', '#2b2560'); a.rect(0, 428, W, 300, a.grad([(0, '#ff9aa0'), (.25, '#6a62b8'), (1, '#122a5c')]))
    for k in range(26): y = 440 + k * k * .42; a.line([(20 + (k * 97) % 380, y), (70 + (k * 97) % 380 + k * 3, y)], '#ffe2c4', 1.5 + k * .1, opacity=.55)
    a.g(transform='translate(40,372)'); a.rect(0, 0, 330, 62, '#d8432f', 8); a.rect(0, 0, 330, 16, '#f0a13c', 8); a.rect(0, 46, 330, 8, '#f6e2b0'); [a.rect(16 + i * 40, 20, 27, 22, '#fff0b8', 3) for i in range(8)]; figure(a, 151, 40, .1, 0, '#1b1440'); figure(a, 190, 38, .13, 0, '#0c0a20'); a.rect(-6, 60, 344, 7, '#241c4c'); a.end(); a.g(transform='translate(40,868) scale(1,-.72)', opacity=.35); a.rect(0, 500, 330, 62, '#d8432f', 8); a.end()
    for x in range(0, 480, 60): a.line([(x + 20, 300), (x + 20, 440)], '#1b1440', 3); 
    a.line([(0, 312), (480, 306)], '#1b1440', 1.6); a.text(240, 610, 'SPIRITED', 70, '#fff4d0', 'Bodoni 72', font_weight='bold', letter_spacing=5); a.text(240, 668, 'AWAY', 70, '#fff4d0', 'Bodoni 72', font_weight='bold', letter_spacing=22); return a

# ------------------------------------------------------------------ cars
def wheel(a, x, y, r, spoke='#d8dce8', n=5, dark='#14121e'):
    a.circle(x, y, r, dark); a.circle(x, y, r * .70, spoke); a.circle(x, y, r * .60, '#2b2a3a')
    for i in range(n): t = i * 2 * math.pi / n - 1.57; a.line([(x, y), (x + r * .60 * math.cos(t), y + r * .60 * math.sin(t))], spoke, r * .17)
    a.circle(x, y, r * .16, dark)
def car911(a, x, y, s, body, dark, glass='#1c2748', stripe=None):
    a.g(transform=f'translate({x},{y}) scale({s},{-s})'); a.ellipse(500, 42, 500, 16, '#000', opacity=.35)
    d = 'M28,112 C6,130 4,160 24,184 C46,216 92,240 134,246 C196,257 254,254 322,250 C366,288 414,326 474,338 C546,350 616,344 684,315 C764,280 842,246 902,234 L960,240 L976,226 C988,208 994,190 992,172 C994,146 988,122 962,108 L856,100 L632,92 L318,92 L112,100Z'
    a.path(d, body, stroke='#0d0b18', stroke_width=7); a.path('M28,150 C200,168 760,172 992,160 C994,146 988,122 962,108 L856,100 L632,92 L318,92 L112,100 C40,104 22,120 28,150Z', dark, opacity=.55); a.path('M134,240 C196,250 254,247 322,243 M902,228 C860,232 800,250 740,276', stroke='#fff', stroke_width=5, opacity=.75)
    if stripe: a.path('M120,120 L880,120 L880,138 L120,138Z', stripe)
    a.path('M356,256 C392,290 430,316 478,324 L540,328 L540,254Z', glass, stroke='#0d0b18', stroke_width=5); a.path('M554,328 C612,328 666,314 718,288 C740,276 756,266 768,256 L554,254Z', glass, stroke='#0d0b18', stroke_width=5); a.path('M392,262 L452,312 L472,316 L416,262Z', '#8fd0e8', opacity=.6)
    a.path('M542,328 L546,100', stroke='#0d0b18', stroke_width=3.5); a.path('M556,214 L598,214', stroke='#0d0b18', stroke_width=7); a.ellipse(88, 208, 25, 31, '#fff4cc', stroke='#0d0b18', stroke_width=5, transform='rotate(20 88 208)'); a.rect(958, 176, 30, 20, '#ff3b30', 4); a.rect(20, 118, 60, 12, '#0d0b18', 5)
    for wx in (222, 748): a.path(f'M{wx - 96},100 A96,96 0 0 1 {wx + 96},100Z', '#0d0b18'); wheel(a, wx, 118, 78)
    a.end()
def car34(a, x, y, s, body, dark, glass='#101a3c'):
    a.g(transform=f'translate({x},{y}) scale({s},{-s})'); a.ellipse(500, 42, 500, 16, '#000', opacity=.4)
    d = 'M22,96 L14,150 L30,196 L96,222 L330,240 C372,276 412,312 452,326 L640,330 C690,322 744,284 786,250 L952,242 L984,214 L990,120 L960,92 L640,84 L330,84Z'
    a.path(d, body, stroke='#0a0918', stroke_width=7, stroke_linejoin='round'); a.path('M14,150 L990,156 L990,120 L960,92 L330,84 L22,96Z', dark, opacity=.6); a.path('M96,214 L326,232 M790,243 L950,235', stroke='#fff', stroke_width=6, opacity=.8); a.path('M120,172 L960,184', stroke='#0a0918', stroke_width=3)
    a.path('M362,248 C396,282 424,304 458,314 L560,317 L560,248Z', glass, stroke='#0a0918', stroke_width=5); a.path('M574,317 L636,318 C676,310 716,282 748,252 L574,248Z', glass, stroke='#0a0918', stroke_width=5); a.path('M400,256 L456,306 L480,308 L430,256Z', '#8fe6ff', opacity=.6); a.path('M566,318 L570,90', stroke='#0a0918', stroke_width=3.5)
    a.path('M838,244 L846,296 M930,242 L938,296', stroke='#0a0918', stroke_width=9); a.path('M806,292 L986,300 L990,314 L812,306Z', body, stroke='#0a0918', stroke_width=5); a.path('M34,182 L104,200 L112,180 L40,164Z', '#eaf8ff', stroke='#0a0918', stroke_width=4); [a.circle(970, k, 11, '#ff4a3a') for k in (186, 212)]; a.path('M14,122 L78,122 L78,102 L22,102Z', '#0a0918')
    for wx in (212, 770): a.path(f'M{wx - 96},92 A96,100 0 0 1 {wx + 96},92Z', '#0a0918'); wheel(a, wx, 118, 80, '#c8ced8', 6)
    a.end()
def porsche():
    a = Art(W, H, '#f3e3c0'); a.circle(240, 300, 178, '#f26a3d'); a.dots('#d43a2a', 11, lambda u, v: v * .95, box=(62, 122, 356, 356), clip=a.clip('<circle cx="240" cy="300" r="178"/>'))
    for k in range(9): a.rect(0, 392 + k * 11, W, 11 - k * .9, '#f3e3c0' if k % 2 else '#1f3d5c')
    a.rect(0, 440, W, 60, '#1f3d5c'); car911(a, 30, 478, .42, '#f7f4ec', '#c9c2b4', stripe='#d43a2a'); [a.rect(rx, 500 + k * 8, 120 - k * 14, 3, '#1f3d5c') for k, rx in enumerate((20, 260, 110, 330, 60))]
    a.text(240, 98, '911', 104, '#1f3d5c', 'DIN Condensed', letter_spacing=12); a.text(240, 616, 'STUTTGART', 74, '#1f3d5c', 'DIN Condensed', letter_spacing=6); cap(a, 'AIR-COOLED SINCE 1964', 660, 24, '#d43a2a', ls=5); return a
def skyline34():
    a = Art(W, H, '#0c0a2a'); a.rect(0, 0, W, 520, a.grad([(0, '#0b0826'), (.6, '#46107a'), (1, '#ff2f86')])); a.circle(240, 330, 130, a.grad([(0, '#ffe05a'), (1, '#ff2f86')])); [a.rect(100, 330 + k * 19, 280, 4 + k * 1.6, '#7a1a86') for k in range(7)]
    skyline(a, 470, W, 60, 230, '#170f42', 31, (30, 66), win=['#39e0ff', '#ff5fa8', '#ffe05a'], wc=9, prob=.35); a.rect(0, 466, W, 260, '#0d0a28'); [a.line([(240 + k * 30, 466), (240 + k * 130, 720)], '#ff2f86', 2, opacity=.7) for k in range(-9, 10)]; [a.line([(0, 470 + k * k * 7), (W, 470 + k * k * 7)], '#ff2f86', 2, opacity=.7) for k in range(1, 7)]
    car34(a, 22, 588, .436, '#2f7dff', '#143a9c'); a.path('M34,512 L-10,500 L-10,545Z', '#fff6c8', opacity=.8); a.text(240, 88, 'SKYLINE', 84, '#fff', 'Impact', letter_spacing=6, font_style='italic'); a.text(240, 88, 'SKYLINE', 84, 'none', 'Impact', letter_spacing=6, font_style='italic', stroke='#39e0ff', stroke_width=2, transform='translate(5,4)'); a.text(240, 682, 'MIDNIGHT EXPRESSWAY', 34, '#39e0ff', 'DIN Condensed', letter_spacing=7); return a

# ------------------------------------------------------------------ cities
def city(name, sub, sky, fn, ink, paper='#f6e7c8', y=640):
    a = Art(W, H, paper); a.g(clip_path=a.clip('<rect x="24" y="24" width="432" height="560"/>')); a.rect(24, 24, 432, 560, a.grad(sky)); fn(a); a.end(); a.path('M24,24h432v560h-432z', stroke=ink, stroke_width=5)
    a.text(240, y + 14, name, min(74, 920 / len(name) ** .92), ink, 'DIN Condensed', letter_spacing=5); cap(a, sub, 691, 20, ink, ls=6); return a
def newyork(a):
    a.circle(330, 170, 70, '#fff0b0'); a.dots('#ff8a5a', 12, lambda u, v: v * .75, box=(24, 24, 432, 400)); skyline(a, 470, 480, 80, 210, '#a8336a', 3, win='#ffd58a', wc=9, prob=.25); a.path('M214,470 L214,250 L222,250 L222,205 L230,205 L230,170 L236,170 L240,100 L244,170 L250,170 L250,205 L258,205 L258,250 L266,250 L266,470Z', '#3a1450'); a.path(''.join(f'M{220 + i * 8},{262 + j * 12}h4v7h-4z' for i in range(6) for j in range(17)), '#ffd58a'); skyline(a, 500, 480, 30, 130, '#3a1450', 12, win='#ffb35a', wc=9, prob=.3)
    a.rect(0, 488, 480, 120, '#1d1140'); a.path('M24,440 C120,560 200,560 300,372 C360,560 420,540 480,470', stroke='#f6e7c8', stroke_width=5); [a.line([(x, 520), (x, 520 - abs(math.sin(x / 47)) * 40)], '#f6e7c8', 1.6) for x in range(30, 470, 11)]; a.rect(24, 516, 440, 11, '#f6e7c8'); a.path('M286,560 L286,372 L292,360 L308,360 L314,372 L314,560Z', '#d9704a')
def abudhabi(a):
    a.circle(240, 220, 96, '#fff3c4'); a.dots('#f08a5a', 12, lambda u, v: v * .7, box=(24, 24, 432, 420)); skyline(a, 430, 480, 60, 200, '#c76a8a', 44, (18, 44), tops=False); [a.path(f'M{x},430 C{x - 6},300 {x + 4},{t + 30} {x + 22},{t} L{x + 30},430Z', '#a34d80') for x, t in ((52, 210), (88, 180), (372, 196), (408, 236))]
    def dome(x, y, r): a.path(f'M{x - r},{y} C{x - r * 1.25},{y - r * .9} {x - r * .3},{y - r * 1.2} {x},{y - r * 1.62} C{x + r * .3},{y - r * 1.2} {x + r * 1.25},{y - r * .9} {x + r},{y}Z', '#fffaf0', stroke='#4a2c6c', stroke_width=3); a.line([(x, y - r * 1.6), (x, y - r * 2)], '#e8b04a', 4)
    for x in (62, 418): a.rect(x - 11, 250, 22, 240, '#fffaf0', stroke='#4a2c6c', stroke_width=3); a.rect(x - 16, 330, 32, 9, '#e8b04a'); a.rect(x - 8, 215, 16, 40, '#fffaf0', stroke='#4a2c6c', stroke_width=3); dome(x, 216, 10)
    a.rect(84, 440, 312, 70, '#fffaf0', stroke='#4a2c6c', stroke_width=3); dome(240, 442, 62); dome(146, 444, 34); dome(334, 444, 34); [a.path(f'M{x},510 v-34 a11,14 0 0 1 22,0 v34z', '#6a4a9a') for x in range(96, 380, 30)]; a.rect(24, 508, 440, 90, '#2a8aa8'); [a.line([(60 + (k * 83) % 330, 522 + k * 6), (110 + (k * 83) % 330, 522 + k * 6)], '#fff3c4', 3, opacity=.8) for k in range(10)]
def paris(a):
    a.dots('#ffd9b8', 12, lambda u, v: v * .8, box=(24, 24, 432, 420)); [a.ellipse(x, y, 60, 14, '#fff', opacity=.7) for x, y in ((110, 130), (380, 200), (330, 90))]; skyline(a, 500, 480, 40, 90, '#8a5a9a', 14, (40, 80), win='#ffe2a0', wc=11, prob=.3)
    a.path('M240,70 L246,70 L250,210 C256,310 286,420 330,512 L276,512 C268,470 256,452 240,452 C224,452 212,470 204,512 L150,512 C194,420 224,310 230,210 L234,70Z', '#3a2a6a'); [a.rect(240 - w, y, 2 * w, 9, '#f4b860') for y, w in ((206, 15), (318, 28), (420, 52))]; a.path(''.join(f'M{240 - w},{y} L{240 + w},{y + 24} M{240 + w},{y} L{240 - w},{y + 24}' for y, w in ((222, 10), (250, 13), (280, 17), (335, 22), (365, 28))), stroke='#b9a0e0', stroke_width=2.5); a.rect(24, 508, 440, 90, '#3f7a5c'); [a.circle(x, 510, 24, '#57a06a') for x in range(30, 470, 38)]
def istanbul(a):
    a.circle(352, 128, 40, '#fff3c4'); a.circle(370, 118, 36, '#7a4a9c'); a.dots('#ffb070', 12, lambda u, v: v * .8, box=(24, 24, 432, 400))
    def dome(x, y, r, c='#3a2460'): a.path(f'M{x - r},{y} A{r},{r * .85} 0 0 1 {x + r},{y}Z', c); a.line([(x, y - r * .8), (x, y - r * 1.15)], '#f4b860', 3)
    for x, t in ((70, 190), (128, 150), (352, 150), (410, 190)): a.rect(x - 6, t, 12, 480 - t, '#3a2460'); a.path(f'M{x - 7},{t} L{x},{t - 48} L{x + 7},{t}Z', '#3a2460'); a.rect(x - 11, t + 50, 22, 7, '#f4b860'); a.rect(x - 11, t + 130, 22, 7, '#f4b860')
    a.rect(110, 400, 260, 90, '#3a2460'); dome(240, 402, 92); dome(158, 420, 46); dome(322, 420, 46); dome(240, 330, 40, '#4c3080'); [a.path(f'M{x},480 v-26 a8,10 0 0 1 16,0 v26z', '#ffd58a') for x in range(124, 352, 28)]; a.rect(24, 484, 440, 120, '#1f6a90'); a.path('M150,540 L330,540 L306,566 L172,566Z', '#fff3e0', stroke='#241640', stroke_width=3); a.rect(190, 522, 96, 18, '#e2543c'); [a.path(f'M{x},{y} q9,-10 18,0 q9,-10 18,0', stroke='#fff', stroke_width=3) for x, y in ((190, 220), (260, 190), (230, 260))]
def sanfran(a):
    a.circle(130, 170, 62, '#fff0b0'); a.dots('#ffb08a', 12, lambda u, v: v * .8, box=(24, 24, 432, 400)); a.path('M0,420 C90,350 170,390 250,380 C340,360 400,400 480,370 L480,520 L0,520Z', '#4a5a9a'); a.rect(24, 470, 440, 130, '#1f5a86')
    for x, w in ((170, 22), (366, 15)): a.path(f'M{x - w},520 L{x - w * .72},130 L{x - w * .3},130 L{x - w * .3},520Z M{x + w},520 L{x + w * .72},130 L{x + w * .3},130 L{x + w * .3},520Z', '#e2432f'); [a.rect(x - w * .8, y, w * 1.6, 10, '#e2432f') for y in (140, 205, 275, 350)]
    a.path('M0,250 C60,330 110,230 170,134 C230,380 310,380 366,134 C400,230 430,300 480,330', stroke='#e2432f', stroke_width=6); a.rect(0, 430, 480, 13, '#e2432f'); [a.ellipse(x, y, 90, 15, '#fff', opacity=.8) for x, y in ((90, 478), (300, 494), (420, 464), (210, 452))]
def colombo(a):
    a.dots('#ffcf8a', 12, lambda u, v: v * .8, box=(24, 24, 432, 420)); a.circle(110, 180, 52, '#fff3c4'); skyline(a, 480, 480, 60, 170, '#2f8a80', 9, (26, 60), win='#ffe9a8', wc=10, prob=.25)
    a.path('M228,480 L234,230 L246,230 L252,480Z', '#5a2a7a'); [a.path(f'M240,232 C{240 + k * 18},{226} {240 + k * 30},{190} {240 + k * 24},{150} C{240 + k * 12},{180} {240 + k * 4},{200} 240,232Z', c, stroke='#4a1f62', stroke_width=2) for k, c in ((-2.2, '#e85a9a'), (2.2, '#e85a9a'), (-1.2, '#ff8abc'), (1.2, '#ff8abc'), (0, '#ffb3d2'))]; a.line([(240, 160), (240, 90)], '#5a2a7a', 4)
    a.path('M24,470 C140,450 330,480 480,456 L480,600 L24,600Z', '#17708a'); a.path('M24,540 C140,516 320,556 480,524 L480,600 L24,600Z', '#f0c987')
    for x, y, s in ((74, 560, 1), (418, 566, .85)): a.path(f'M{x},{y} C{x + 8 * s},{y - 100 * s} {x - 4 * s},{y - 170 * s} {x + 16 * s},{y - 230 * s}', stroke='#4a2c3c', stroke_width=11 * s); [a.path(f'M{x + 16 * s},{y - 230 * s} q{42 * s * math.cos(t)},{42 * s * math.sin(t) - 26 * s} {88 * s * math.cos(t)},{66 * s * math.sin(t) + 14 * s}', stroke='#1c5a48', stroke_width=11 * s) for t in (-2.9, -2.2, -1.5, -.8, -.1, .5, 2.7)]

# ------------------------------------------------------------------ games, sport, bits
def ring():
    a = Art(W, H, '#0d0c14'); a.rect(0, 0, W, H, a.grad([(0, '#100d1c'), (.5, '#3a2a18'), (1, '#0c0a12')])); a.circle(240, 250, 230, a.grad([(0, '#ffe9a0', .9), (.4, '#e0a63a', .45), (1, '#e0a63a', 0)], radial=(.5, .5, .5))); rn = random.Random(4)
    a.path('M224,560 C234,450 220,400 228,330 L252,330 C260,400 248,450 258,560Z', '#ffdf80')
    def branch(x, y, t, l, w):
        x2, y2 = x + l * math.cos(t), y + l * math.sin(t); a.line([(x, y), (x2, y2)], '#ffdf80', w)
        if l > 17: [branch(x2, y2, t + q + rn.uniform(-.15, .15), l * rn.uniform(.70, .82), w * .68) for q in (-.42, .38)]
        else: a.circle(x2, y2, rn.uniform(4, 8), rn.choice(['#ffe9a0', '#f5c04a', '#fff6d0']), opacity=.85)
    [branch(240, 340, t, 78, 12) for t in (-1.57, -2.25, -.89)]; a.path('M0,560 C100,520 200,566 300,540 C380,524 430,556 480,536 L480,720 L0,720Z', '#0a0910'); [a.path(f'M{x},{y} l10,-{h} l10,{h}z', '#17131f') for x, y, h in ((40, 560, 90), (62, 560, 130), (400, 556, 110), (424, 552, 70))]; figure(a, 240, 552, .24, 0, '#0a0910', outline='#e0a63a', ow=5); a.line([(256, 540), (268, 580)], '#ffdf80', 3); [a.circle(rn.uniform(20, 460), rn.uniform(60, 560), rn.uniform(1, 3), '#ffdf80') for _ in range(60)]
    a.text(240, 650, 'ELDEN RING', 58, '#f0c866', 'Bodoni 72 Smallcaps', letter_spacing=9); return a
def smash():
    a = Art(W, H, '#0f8f8c'); [a.poly([(250, 330), (250 + 900 * math.cos(t), 330 + 900 * math.sin(t)), (250 + 900 * math.cos(t + .13), 330 + 900 * math.sin(t + .13))], '#15aaa4') for t in [i * .262 for i in range(24)]]; a.dots('#0a6a70', 13, lambda u, v: max(0, v - .4) * .9)
    a.g(transform='translate(306,214) rotate(35)'); [a.path(f'M{x * .3},60 L{x - 15},-110 q15,-26 30,0 L{x * .3 + 6},60Z', '#fffdf4', stroke='#14122a', stroke_width=5) for x in (-64, 64, -38, 38, -12, 14)]; a.path('M-58,-30 Q0,-8 58,-30 M-42,10 Q0,28 42,10', stroke='#e23a52', stroke_width=6); a.path('M-30,56 L30,56 C36,100 -36,100 -30,56Z', '#f6f0e0', stroke='#14122a', stroke_width=6); a.rect(-31, 50, 62, 15, '#e23a52', stroke='#14122a', stroke_width=5); a.end()
    a.g(transform='translate(150,470) rotate(-38)'); a.ellipse(0, -60, 78, 98, 'none', stroke='#14122a', stroke_width=22); a.path(''.join(f'M{x},-154 L{x},34' for x in range(-60, 70, 15)) + ''.join(f'M-76,{y} L76,{y}' for y in range(-140, 30, 15)), stroke='#eafff8', stroke_width=2, clip_path=a.clip('<ellipse cx="0" cy="-60" rx="76" ry="96"/>')); a.ellipse(0, -60, 78, 98, 'none', stroke='#ffd23f', stroke_width=11); a.line([(0, 40), (0, 180)], '#14122a', 14); a.line([(0, 40), (0, 180)], '#e8e4f0', 7); a.end()
    a.text(248, 678, 'SMASH!', 132, '#14122a', 'Impact', letter_spacing=3, transform='rotate(-5 240 640)'); a.text(240, 668, 'SMASH!', 132, '#ffd23f', 'Impact', letter_spacing=3, transform='rotate(-5 240 640)', stroke='#14122a', stroke_width=6, paint_order='stroke'); return a
def goal():
    a = Art(W, H, '#5a1a8a'); a.poly([(0, 0), (480, 0), (480, 300), (0, 460)], '#7a2ac0'); a.poly([(0, 470), (480, 310), (480, 720), (0, 720)], '#2fae5a'); a.dots('#4a1480', 12, lambda u, v: (1 - v) * .7, box=(0, 0, 480, 400)); a.dots('#1f8a48', 12, lambda u, v: v * .8, box=(0, 420, 480, 300)); [a.line([(x, y), (x + 150, y - 62)], '#fff', w, opacity=.85) for x, y, w in ((20, 380, 5), (0, 320, 3), (60, 430, 7), (30, 270, 2.5))]
    a.circle(292, 262, 96, '#fff', stroke='#14122a', stroke_width=8); a.poly([(292 + 34 * math.cos(t), 262 + 34 * math.sin(t)) for t in [i * 1.2566 - 1.57 for i in range(5)]], '#14122a')
    for t in [i * 1.2566 - 1.57 for i in range(5)]: a.line([(292 + 34 * math.cos(t), 262 + 34 * math.sin(t)), (292 + 66 * math.cos(t), 262 + 66 * math.sin(t))], '#14122a', 5); a.poly([(292 + r * math.cos(t + q), 262 + r * math.sin(t + q)) for r, q in ((64, 0), (80, .33), (93, .24), (93, -.24), (80, -.33))], '#14122a')
    figure(a, 150, 560, 1.15, 14, '#14122a', pose=dict(le=(-44, -58), lh=(-76, -44), re=(40, -34), rh=(66, -58), lk=(-10, 50), lf=(-28, 98), rk=(40, 22), rf=(86, -6)), outline='#ffd23f', ow=7, jacket='#e23a52'); a.text(250, 118, 'GOAL!', 128, '#ffd23f', 'Impact', letter_spacing=4, transform='rotate(-7 240 100)', stroke='#14122a', stroke_width=10, paint_order='stroke'); return a
def spiderprint():
    a = Art(W, H, '#f2ecdf'); a.splat(240, 320, 165, '#17141f', 3, 15, drips=6); a.dots('#e0182f', 12, lambda u, v: .75 - 1.15 * math.hypot(u - .5, v - .5), box=(40, 120, 400, 400)); spider(a, 247, 326, 1.75, '#f2ecdf', drip=True); spider(a, 240, 320, 1.75, '#e0182f', drip=True); a.text(240, 640, 'one bite', 66, '#17141f', 'Marker Felt', transform='rotate(-4 240 640)'); a.line([(130, 664), (352, 650)], '#e0182f', 6); return a

A.update(film_leap=leap(), film_interstellar=interstellar(), film_runner=runner(), film_spirited=spirited(), car_911=porsche(), car_skyline=skyline34(), game_ring=ring(), smash=smash(), goal=goal(), spider=spiderprint(),
    city_ny=city('NEW YORK', 'THE CITY THAT NEVER SLEEPS', [(0, '#5a2a8a'), (.6, '#ff7a5a'), (1, '#ffd08a')], newyork, '#3a1450'), city_ad=city('ABU DHABI', 'UNITED ARAB EMIRATES', [(0, '#ff8a6a'), (.7, '#ffd9a0'), (1, '#ffe9c0')], abudhabi, '#4a2c6c'),
    city_paris=city('PARIS', 'BON VOYAGE', [(0, '#7ab8e0'), (.7, '#ffc2a8'), (1, '#ffe2c0')], paris, '#3a2a6a'), city_istanbul=city('ISTANBUL', 'WHERE TWO CONTINENTS MEET', [(0, '#7a4a9c'), (.7, '#ff8a6a'), (1, '#ffc88a')], istanbul, '#3a2460'),
    city_sf=city('SAN FRANCISCO', 'GOLDEN GATE', [(0, '#4a8ac0'), (.7, '#ffb090'), (1, '#ffe0b0')], sanfran, '#1f3a6a'), city_colombo=city('COLOMBO', 'SRI LANKA', [(0, '#ff9a5a'), (.7, '#ffd08a'), (1, '#fff0c0')], colombo, '#5a2a7a'))
