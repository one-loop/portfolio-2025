"""Small SVG toolkit for the room's artwork. Everything is original vector art, rendered with headless Chrome."""
import math, random
from html import escape
_id = [0]
def uid(p='i'): _id[0] += 1; return f'{p}{_id[0]}'
class Art:
    """Collects shapes and definitions for one picture."""
    def __init__(s, w, h, bg='#000', wobble=3, grain=.10): s.w, s.h, s.out, s.defs, s.wobble, s.grain = w, h, [], [], wobble, grain; s.rect(-20, -20, w + 40, h + 40, bg)
    def raw(s, t): s.out.append(t); return s
    def rect(s, x, y, w, h, fill, rx=0, **k): return s.raw(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"{att(k)}/>')
    def circle(s, x, y, r, fill, **k): return s.raw(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}"{att(k)}/>')
    def ellipse(s, x, y, rx, ry, fill, **k): return s.raw(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{fill}"{att(k)}/>')
    def path(s, d, fill='none', **k): return s.raw(f'<path d="{d}" fill="{fill}"{att(k)}/>')
    def poly(s, pts, fill='none', close=True, **k): return s.path('M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + ('Z' if close else ''), fill, **k)
    def line(s, pts, stroke, w, **k): return s.poly(pts, 'none', False, stroke=stroke, stroke_width=w, stroke_linecap='round', stroke_linejoin='round', **k)
    def text(s, x, y, t, size, fill, font='Impact', anchor='middle', **k): return s.raw(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{att(k)}>{escape(t)}</text>')
    def grad(s, stops, x1=0, y1=0, x2=0, y2=1, radial=None):
        i = uid('g'); st = ''.join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a[0]}"' if a else '') + '/>' for o, c, *a in stops)
        s.defs.append(f'<radialGradient id="{i}" cx="{radial[0]}" cy="{radial[1]}" r="{radial[2]}">{st}</radialGradient>' if radial else f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{st}</linearGradient>'); return f'url(#{i})'
    def dots(s, color, step, fn, box=None, angle=.35, clip=None, op=1):
        """Halftone field: fn(u, v) in 0..1 sets the dot size."""
        x0, y0, w, h = box or (0, 0, s.w, s.h); c, sn = math.cos(angle), math.sin(angle); n = int((w + h) / step) + 2; o = []
        for i in range(-n, n):
            for j in range(-n, n):
                x = x0 + w / 2 + (i * c - j * sn) * step; y = y0 + h / 2 + (i * sn + j * c) * step
                if x0 - step < x < x0 + w + step and y0 - step < y < y0 + h + step:
                    r = max(0, min(1, fn((x - x0) / w, (y - y0) / h))) * step * .66
                    if r > .5: o.append(f'M{x - r:.1f},{y:.1f}a{r:.1f},{r:.1f} 0 1,0 {2 * r:.1f},0a{r:.1f},{r:.1f} 0 1,0 {-2 * r:.1f},0')
        return s.raw(f'<path d="{"".join(o)}" fill="{color}" opacity="{op}"' + (f' clip-path="{clip}"' if clip else '') + '/>')
    def clip(s, inner): i = uid('c'); s.defs.append(f'<clipPath id="{i}">{inner}</clipPath>'); return f'url(#{i})'
    def g(s, **k): return s.raw(f'<g{att(k)}>')
    def end(s): return s.raw('</g>')
    def splat(s, x, y, r, fill, seed=0, spikes=11, drips=0, **k):
        rn = random.Random(seed); pts = []
        for i in range(spikes * 2): a = i * math.pi / spikes; q = r * (rn.uniform(.95, 1.45) if i % 2 else rn.uniform(.55, .8)); pts.append((x + q * math.cos(a), y + q * math.sin(a)))
        d = f'M{(pts[-1][0] + pts[0][0]) / 2:.1f},{(pts[-1][1] + pts[0][1]) / 2:.1f}' + ''.join(f'Q{p[0]:.1f},{p[1]:.1f} {(p[0] + q[0]) / 2:.1f},{(p[1] + q[1]) / 2:.1f}' for p, q in zip(pts, pts[1:] + pts[:1])); s.path(d, fill, **k)
        for _ in range(int(spikes * .8)): a = rn.uniform(0, 6.28); q = r * rn.uniform(1.2, 1.9); s.circle(x + q * math.cos(a), y + q * math.sin(a), r * rn.uniform(.03, .11), fill, **k)
        for _ in range(drips): dx = rn.uniform(-.7, .7) * r; s.drip(x + dx, y + r * .3, r * rn.uniform(.8, 1.9), r * .05, fill)
        return s
    def drip(s, x, y, l, w, fill): return s.line([(x, y), (x, y + l)], fill, w).circle(x, y + l, w * .85, fill)
    def svg(s):
        f = f'<filter id="ink" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".018" numOctaves="2" seed="3" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="{s.wobble * 2}"/></filter>'
        p = f'<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".7" numOctaves="2" seed="8"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1.4 -.62"/></filter>'
        return f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{s.h}" viewBox="0 0 {s.w} {s.h}"><defs>{f}{p}{"".join(s.defs)}</defs><g filter="url(#ink)">{"".join(s.out)}</g><rect width="{s.w}" height="{s.h}" filter="url(#grain)" opacity="{s.grain * 3}"/></svg>'
def att(k): return ''.join(f' {a.replace("_", "-")}="{v}"' for a, v in k.items())

def burst(x, y, r1, r2, n, rot=0, sx=1, sy=1, seed=None):
    rn = random.Random(seed); return [(x + (r2 if i % 2 else r1) * (rn.uniform(.86, 1.14) if seed is not None else 1) * sx * math.cos(rot + i * math.pi / n), y + (r2 if i % 2 else r1) * (rn.uniform(.86, 1.14) if seed is not None else 1) * sy * math.sin(rot + i * math.pi / n)) for i in range(2 * n)]

# ---- graffiti letters: a centre line stroked very wide gives real throw-up bubble letters
GLYPH = {'S': 'M78,14 C50,-6 8,6 16,36 C24,60 80,48 84,78 C88,108 34,116 10,92', 'A': 'M6,102 C18,62 30,22 48,4 C66,24 80,62 92,102 M26,70 L74,70', 'D': 'M14,6 L14,100 C64,104 92,84 90,52 C88,20 60,0 14,6',
         'N': 'M12,102 L14,6 L84,100 L86,4', 'Y': 'M8,4 L48,52 L90,4 M48,52 L46,104', 'C': 'M88,20 C60,-6 8,6 10,54 C12,104 62,112 90,86', 'O': 'M50,4 C10,4 4,40 8,60 C14,100 82,112 92,58 C96,20 74,4 50,4', 'E': 'M86,8 L14,6 L14,100 L88,98 M14,52 L72,52', 'L': 'M14,4 L14,100 L84,98', 'P': 'M14,104 L14,6 C70,-4 96,24 80,46 C68,60 40,60 14,58', 'R': 'M14,104 L14,6 C70,-4 96,24 80,44 C68,58 40,58 14,56 M44,58 L88,104', 'T': 'M4,8 L96,6 M50,8 L48,104', 'M': 'M8,104 L16,6 L50,66 L84,6 L92,104', 'U': 'M12,4 C6,70 16,104 50,102 C84,104 92,70 86,4', 'I': 'M50,4 L50,104', 'B': 'M14,54 L14,6 C78,-2 84,46 40,50 C100,54 92,108 14,102 L14,54', 'K': 'M14,4 L14,104 M84,4 L16,56 L88,104', 'W': 'M4,4 L24,102 L50,40 L76,102 L96,4', '!': 'M50,0 L50,62 M50,96 L50,98'}
# dark slits that keep the counters of fat letters readable
HOLE = {'A': 'M48,50 L48,62 M48,94 L48,122', 'D': 'M46,40 L46,66', 'P': 'M46,28 L52,28', 'R': 'M46,28 L52,28', 'O': 'M50,42 L50,66', 'E': 'M62,30 L92,29 M62,75 L92,76', 'L': 'M52,60 L66,62', 'S': 'M52,34 L84,38 M12,70 L44,70'}
def bubble(a, word, x, y, s, fill, line='#14102a', shine='#fff', width=44, gap=.98, tilt=(-7, 5), under=None, off=(9, 10), rim=None):
    """Layered bubble lettering: shadow, outline, fill, highlight."""
    rn = random.Random(word); L = [(GLYPH[c], x + i * 100 * gap * s, y + rn.uniform(-9, 9) * s, rn.uniform(*tilt)) for i, c in enumerate(word)]
    def layer(col, w, dx=0, dy=0, **k):
        for d, lx, ly, r in L: a.path(d, 'none', stroke=col, stroke_width=w, stroke_linecap='round', stroke_linejoin='round', transform=f'translate({lx + dx * s:.1f},{ly + dy * s:.1f}) scale({s}) rotate({r:.1f} 50 50)', **k)
    if rim: layer(rim, width + 44)
    if under:
        for i in range(6, 0, -1): layer(under, width + 16, off[0] * i / 6 * 1.8, off[1] * i / 6 * 1.8)
    layer(line, width + 16)
    for d, lx, ly, r in L:      # each letter overlaps the last one, as in a real throw-up
        t = f'translate({lx:.1f},{ly:.1f}) scale({s}) rotate({r:.1f} 50 50)'
        for col, w in ((line, width + 14), (fill, width)): a.path(d, 'none', stroke=col, stroke_width=w, stroke_linecap='round', stroke_linejoin='round', transform=t)
        h = next((HOLE.get(c) for c in GLYPH if GLYPH[c] == d), None)
        if h: a.path(h, 'none', stroke=line, stroke_width=8, stroke_linecap='round', transform=t)
    for d, lx, ly, r in L: a.path(d, 'none', stroke=shine, stroke_width=5, stroke_linecap='round', stroke_dasharray='26 60 8 200', transform=f'translate({lx - 9 * s:.1f},{ly - 11 * s:.1f}) scale({s}) rotate({r:.1f} 50 50)')

def figure(a, x, y, s, rot, col, accent=None, eyes=None, pose=None, outline=None, ow=10, jacket=None):
    """A lean figure built from thick strokes. pose: joints in a 200-unit tall body, y down."""
    P = dict(head=(0, -78), neck=(0, -58), hip=(0, 6), le=(-34, -30), lh=(-58, -2), re=(34, -30), rh=(58, -2), lk=(-20, 48), lf=(-24, 96), rk=(20, 48), rf=(24, 96)); P.update(pose or {}); ls, rs = (P['neck'][0] - 15, P['neck'][1] + 9), (P['neck'][0] + 15, P['neck'][1] + 9); lh_, rh_ = (P['hip'][0] - 9, P['hip'][1]), (P['hip'][0] + 9, P['hip'][1])
    a.g(transform=f'translate({x},{y}) rotate({rot}) scale({s})')
    def body(c, e, jc=None):
        for pts, w in (([lh_, P['lk'], P['lf']], 15), ([rh_, P['rk'], P['rf']], 15)): a.line(pts, c, w + e)
        for f, k in ((P['lf'], P['lk']), (P['rf'], P['rk'])): a.line([f, (f[0] + (10 if f[0] >= k[0] else -10), f[1] + 3)], c, 13 + e)
        for pts in ([ls, P['le'], P['lh']], [rs, P['re'], P['rh']]): a.line(pts, jc or c, 12 + e); a.circle(*pts[2], 6 + e / 2, c)
        a.poly([ls, rs, (rh_[0] + 3, rh_[1] + 4), (lh_[0] - 3, lh_[1] + 4)], jc or c, stroke=jc or c, stroke_width=11 + e, stroke_linejoin='round'); a.line([P['neck'], P['head']], c, 10 + e); a.ellipse(P['head'][0], P['head'][1], 15 + e / 2, 18 + e / 2, c)
    if outline: body(outline, ow)
    body(col, 0, jacket)
    if accent: a.line([ls, (P['hip'][0], P['hip'][1] - 22), rs], accent, 2.4); a.line([P['neck'], P['hip']], accent, 2.4); [a.path(f'M{P["head"][0] - 14},{P["head"][1] + k} q14,7 28,0', stroke=accent, stroke_width=1.1) for k in (-8, 0, 8)]
    if eyes: hx, hy = P['head']; [a.path(f'M{hx + q * 2.5},{hy + 4} C{hx + q * 3},{hy - 7} {hx + q * 13},{hy - 11} {hx + q * 12.5},{hy + 1} C{hx + q * 11},{hy + 7} {hx + q * 5},{hy + 8} {hx + q * 2.5},{hy + 4}Z', eyes, stroke='#0c0a18', stroke_width=1.4) for q in (-1, 1)]
    a.end()

def spider(a, x, y, s, col, rot=0, drip=False):
    a.g(transform=f'translate({x},{y}) rotate({rot}) scale({s})'); a.ellipse(0, 22, 11, 21, col); a.ellipse(0, -7, 8, 11, col); a.path('M-6,-14 L-10,-27 L-2,-18 M6,-14 L10,-27 L2,-18', stroke=col, stroke_width=4, stroke_linejoin='round')
    for q in (-1, 1):
        for pts in ([(5, -9), (30, -38), (24, -78)], [(7, -5), (44, -22), (58, -54)], [(7, 0), (42, 16), (52, 58)], [(5, 5), (26, 34), (22, 88)]): a.path('M' + 'L'.join(f'{q * px},{py}' for px, py in pts), stroke=col, stroke_width=5.5, stroke_linejoin='miter', stroke_linecap='round')
    if drip: [a.drip(q, w, l, 3, col) for q, w, l in ((-52, 56, 26), (52, 56, 40), (0, 40, 44), (-22, 86, 20), (22, 86, 34))]
    a.end()

def skyline(a, y, w, hmin, hmax, col, seed, bw=(26, 70), win=None, wc=8, x0=0, prob=.4, tops=True):
    rn = random.Random(seed); x = x0 - 10
    while x < x0 + w:
        b = rn.uniform(*bw); h = rn.uniform(hmin, hmax); a.rect(x, y - h, b + 1, h + 4, col)
        if tops and rn.random() < .4: k = rn.uniform(.3, .6) * b; a.rect(x + (b - k) / 2, y - h - k * .7, k, k * .8, col); 
        if tops and rn.random() < .3: a.rect(x + b / 2 - 1.5, y - h - rn.uniform(20, 50), 3, 60, col)
        if win:
            d = ''
            for i in range(int((b - 6) / wc)):
                for j in range(int((h - 8) / (wc * 1.4))):
                    if rn.random() < prob: d += f'M{x + 5 + i * wc:.1f},{y - h + 8 + j * wc * 1.4:.1f}h{wc * .5:.1f}v{wc * .7:.1f}h{-wc * .5:.1f}z'
            a.path(d, rn.choice(win) if isinstance(win, (list, tuple)) else win)
        x += b
