"""Macintosh screens: 1-bit, 512 x 342 like the real one. Writes mac_desktop.png, mac_code.png and mac_icons (hit areas) for the site."""
import json, os, subprocess, sys
from html import escape
from PIL import Image, ImageDraw, ImageFont
out = sys.argv[1]; tmp = sys.argv[2]; here = os.path.dirname(os.path.abspath(__file__))
CODE = open(os.path.join(here, 'mac_code.txt')).read().rstrip('\n').split('\n')
ICON = {'About': '<rect x="9" y="5" width="14" height="22" rx="2"/><rect x="12" y="8" width="8" height="7"/><path d="M12,20h8M11,30h10v-3h-10z"/>', 'Projects': '<path d="M3,9h10l3,3h13v16H3z"/><path d="M3,14h26"/>', 'Experience': '<rect x="3" y="11" width="26" height="16" rx="1"/><path d="M11,11V7h10v4M3,18h26M14,16h4v5h-4z"/>', 'Gallery': '<rect x="4" y="5" width="24" height="22"/><path d="M7,23l7,-9l5,6l3,-3l4,6z" fill="#000"/><circle cx="21" cy="11" r="2.5" fill="#000"/>', 'Contact': '<rect x="3" y="8" width="26" height="17"/><path d="M3,8l13,10l13,-10"/>'}
X, Y, STEP = 424, 30, 60; icons = {}
def page(w, h, body): return f'<body style="margin:0;background:#fff;width:{w}px;height:{h}px;overflow:hidden;font:9px Monaco;-webkit-font-smoothing:none">{body}</body>'
def shot(name, w, h, body):
    p = f'{tmp}/{name}.html'; open(p, 'w').write(page(w, h, body)); subprocess.run(['node', f'{here}/render.mjs', p, f'{tmp}/{name}.png', str(w), str(max(h, 400)), f'{tmp}/mac-chrome'], check=True)
    Image.open(f'{tmp}/{name}.png').convert('L').crop((0, 0, w, h)).point(lambda v: 255 if v > 118 else 0).convert('1').save(f'{out}/{name}.png', optimize=True)
s = '<defs><pattern id="g" width="2" height="2" patternUnits="userSpaceOnUse"><rect width="2" height="2" fill="#fff"/><rect width="1" height="1"/><rect x="1" y="1" width="1" height="1"/></pattern></defs><rect width="512" height="342" rx="0" fill="url(#g)"/><rect width="512" height="20" fill="#fff"/><rect y="19.5" width="512" height="1"/>'
s += '<g fill="none" stroke="#000" stroke-width="1.4"><circle cx="16" cy="10" r="4"/><path d="M12,8L8,4M12,12L8,16M20,8l4,-4M20,12l4,4M11,10H6M21,10h5"/></g>'
s += ''.join(f'<text x="{x}" y="14" font-size="12" font-family="Geneva" font-weight="bold">{t}</text>' for x, t in ((38, 'File'), (74, 'Edit'), (112, 'View'), (152, 'Special')))
s += '<rect x="13" y="33" width="392" height="296"/><rect x="11.5" y="31.5" width="391" height="295" fill="#fff" stroke="#000"/>' + ''.join(f'<rect x="14" y="{y}" width="386" height="1"/>' for y in range(35, 47, 2)) + '<rect x="20" y="33" width="15" height="15" fill="#fff"/><rect x="22.5" y="35.5" width="10" height="10" fill="#fff" stroke="#000"/><rect x="168" y="32" width="80" height="16" fill="#fff"/><text x="208" y="45" font-size="12" font-family="Geneva" font-weight="bold" text-anchor="middle">room.c</text><rect x="12" y="49" width="390" height="1"/><rect x="387" y="50" width="1" height="276"/><rect x="388" y="66" width="14" height="246" fill="url(#g)"/><path d="M394.5,53l5,6h-10zM394.5,322l5,-6h-10z" fill="#fff" stroke="#000"/><rect x="388.5" y="96.5" width="13" height="16" fill="#fff" stroke="#000"/>'
for i, (n, g) in enumerate(ICON.items()):
    y = Y + i * STEP; icons[n] = [X - 6, y - 2, 84, 52]; w = len(n) * 6 + 6; s += f'<g transform="translate({X + 20},{y})" fill="#fff" stroke="#000" stroke-width="1.4">{g}</g><rect x="{X + 36 - w / 2}" y="{y + 34}" width="{w}" height="13" fill="#fff"/><text x="{X + 36}" y="{y + 44}" font-size="10" font-family="Geneva" text-anchor="middle">{n}</text>'
shot('mac_desktop', 512, 342, f'<svg width="512" height="342" shape-rendering="crispEdges">{s}</svg>')
# The letters the apps on the screen are written with, side by side. MacScreen.js cuts them out by their widths.
LETTERS = ''.join(map(chr, range(33, 127))) + '\u2019\u2014\u2026'; face = ImageFont.truetype('/System/Library/Fonts/Geneva.ttf', 16); widths = [round(face.getlength(c)) for c in LETTERS]
strip = Image.new('1', (sum(widths) + 2 * len(widths), 20), 1); pen = ImageDraw.Draw(strip); pen.fontmode = '1'; left = 0
for c, w in zip(LETTERS, widths): pen.text((left + 1, 0), c, font=face, fill=0); left += w + 2
strip.save(f'{out}/mac_font.png', optimize=True); font = {'letters': LETTERS, 'widths': widths, 'space': round(face.getlength(' '))}
LH = 11; shot('mac_code', 372, LH * len(CODE), '<pre style="margin:0;font:9px/11px Monaco">' + escape('\n'.join(CODE)) + '</pre>'); json.dump({'icons': icons, 'lines': len(CODE), 'lineHeight': LH, 'chars': [len(c) for c in CODE], 'font': font}, open(f'{out}/mac.json', 'w'))
