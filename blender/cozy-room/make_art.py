"""Draws all artwork: packs prints into art/atlas.png + atlas.json and writes the city, globe and Macintosh images.
NE_JSON=<ne_110m_admin_0_countries.geojson> python3 make_art.py <temp folder>   (Mac with Google Chrome; the globe is skipped without NE_JSON)
python3 make_art.py <temp folder> pins    redraws only the book spines, the corkboard strip and the city"""
import json, os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); src = os.path.join(here, 'art_src'); sys.path.insert(0, src); out = os.path.join(here, 'art'); tmp = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True)
import posters, mural, bits, city, globe, pins
from PIL import Image
def shot(name, w, h, body): p = f'{tmp}/{name}.html'; open(p, 'w').write(f'<body style="margin:0;background:transparent">{body}'); subprocess.run(['node', f'{src}/render.mjs', p, f'{tmp}/{name}.png', str(w), str(h), f'{tmp}/chrome-{name}'], check=True); return Image.open(f'{tmp}/{name}.png')
def pin_strip(atlas, rects, top):
    """Adds the corkboard pictures below the packed ones, or replaces them, and draws the books."""
    h = ''
    for n, (x, y, w) in pins.PLACE.items(): a = pins.A[n]; k = w / a.w; hh = round(a.h * k); rects[n] = [x, top + y, w, hh]; h += f'<div style="position:absolute;left:{x - 4}px;top:{y - 4}px;width:{w + 8}px;height:{hh + 8}px;overflow:hidden"><div style="position:absolute;left:4px;top:4px;transform:scale({k});transform-origin:0 0">{a.svg().replace("<svg ", "<svg overflow=visible ", 1)}</div></div>'
    im = Image.new('RGB', (atlas.width, top + pins.STRIP)); im.paste(atlas.crop((0, 0, atlas.width, top)), (0, 0)); im.paste(shot('pins', atlas.width, pins.STRIP, h).convert('RGB'), (0, top)); rects['spines2'] = [4, top + 396, 1536, 512]
    for n in ('spines', 'spines2'): x, y, w, hh = rects[n]; im.paste(shot(n, w, hh, bits.A[n].svg()).convert('RGB'), (x, y))      # on their own, or the paper filter of another picture frays them
    seen = Image.open(f'{src}/mirror.png').convert('RGB'); w, hh = seen.width, seen.height // 2      # what the wall mirror shows, in two halves
    for i in (0, 1): x, y, half = 1560 + i * (w + 24), top + 396, seen.crop((0, (1 - i) * hh, w, (2 - i) * hh)); im.paste(half.resize((w + 8, hh + 8)), (x - 4, y - 4)); im.paste(half, (x, y)); rects[f'mirror{i}'] = [x, y, w, hh]
    im.save(f'{out}/atlas.png'); json.dump({'size': list(im.size), 'rects': rects, 'top': top}, open(f'{out}/atlas.json', 'w'), indent=0)
def cities():
    for f, c in (('city', city.A), ('city_day', city.DAY)): shot(f, 1536, 1920, ''.join(f'<div style="position:absolute;top:{i * 640}px;width:1536px;height:640px;overflow:hidden">{c[k].svg()}</div>' for i, k in enumerate(('city_sky', 'city_far', 'city_near')))).save(f'{out}/{f}.png')
if sys.argv[2:] == ['pins']:
    old = json.load(open(f'{out}/atlas.json')); im = Image.open(f'{out}/atlas.png').convert('RGB'); pin_strip(im, old['rects'], old.get('top', old['size'][1])); cities(); sys.exit()
SCALE = {**{k: .8 for k in posters.A}, 'film_leap': 1, 'mural_n': .92, 'mural_e': .8, 'sketch': .8, 'rug': .9, 'spines': 1, 'pennant': .7, 'hello': .7, 'duvet': .7, 'comic0': .7, 'comic1': .7, 'comic2': .7, 'record0': .6, 'record1': .6, 'record2': .6, 'cassette': .7}
SKIP = {'mural_n', 'mural_e', 'spines2'}      # the murals are not used in this layout, the second row of books sits below the corkboard pictures
W, PAD = 3072, 4; items = sorted(((n, a, round(a.w * SCALE.get(n, 1)), round(a.h * SCALE.get(n, 1)), SCALE.get(n, 1)) for m in (posters, mural, bits) for n, a in m.A.items() if n not in SKIP), key=lambda t: (-t[3], -t[2])); rects, sky, h = {}, [[0, 0, W]], ''
for n, a, w, hh, s in items:        # skyline packing: sky lists [x, height, width] steps, every picture goes as high up as it fits
    bw, best = w + 2 * PAD, None
    for i, (sx, _, _) in enumerate(sky):
        if sx + bw > W: break
        sy = max(q[1] for q in sky if q[0] < sx + bw and q[0] + q[2] > sx)
        if best is None or sy < best[1]: best = (sx, sy)
    sx, sy = best; new = [[sx, sy + hh + 2 * PAD, bw]]
    for q in sky:
        if q[0] < sx: new.append([q[0], q[1], min(q[2], sx - q[0])])
        if q[0] + q[2] > sx + bw: k = max(q[0], sx + bw); new.append([k, q[1], q[0] + q[2] - k])
    sky = sorted(new); x, y = sx + PAD, sy + PAD; rects[n] = [x, y, w, hh]
    h += f'<div style="position:absolute;left:{x - PAD}px;top:{y - PAD}px;width:{w + 2 * PAD}px;height:{hh + 2 * PAD}px;overflow:hidden"><div style="position:absolute;left:{PAD}px;top:{PAD}px;transform:scale({s});transform-origin:0 0">{a.svg().replace("<svg ", "<svg overflow=visible ", 1)}</div></div>'
rects['comic3'] = [1552, 2676, 228, 342]      # free corner under the other comics, filled from art_src/pictures
H = max(q[1] for q in sky); H += -H % 4; pin_strip(shot('atlas', W, H, h).convert('RGB'), rects, H); print('atlas', W, H, len(rects), 'pictures')
import swap_art; swap_art.paste()      # real pictures go over the drawn ones
cities()
if globe.A: shot('globe', 2048, 1024, globe.A['globe'].svg()).convert('RGB').save(f'{out}/globe.png')
subprocess.run([sys.executable, f'{src}/mac.py', out, tmp], check=True)
