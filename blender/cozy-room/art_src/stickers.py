"""Cuts the stickers of the Macintosh along their edges. Reads pictures/sticker_*.webp (with a transparent background) and writes
art/stickers.json: {name: outline from 0 to 1, x to the right and y up}. Usage: python3 art_src/stickers.py"""
import glob, json, math, os
import numpy as np
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__))


def simplify(p, eps):
    """Leaves out the points that a straight line would nearly pass through"""
    a, b = np.array(p[0]), np.array(p[-1]); n = np.linalg.norm(b - a); d = [abs((b - a)[0] * (a - q)[1] - (b - a)[1] * (a - q)[0]) / n if n else np.linalg.norm(np.array(q) - a) for q in p]; i = int(np.argmax(d))
    return simplify(p[:i + 1], eps)[:-1] + simplify(p[i:], eps) if d[i] > eps else [p[0], p[-1]]


out = {}
for f in sorted(glob.glob(os.path.join(here, 'pictures', 'sticker_*.webp'))):
    solid = np.array(Image.open(f).convert('RGBA'))[..., 3] > 127; h, w = solid.shape; y, x = np.nonzero(solid); cx, cy = (x.min() + x.max()) / 2, (y.min() + y.max()) / 2; ring = []
    for i in range(360):      # how far the sticker reaches in every direction, seen from its middle
        a = math.radians(i); r = np.arange(0, math.hypot(w, h), .5); u, v = np.round(cx + r * math.cos(a)).astype(int), np.round(cy - r * math.sin(a)).astype(int); ok = (u >= 0) & (u < w) & (v >= 0) & (v < h); k = r[ok][solid[v[ok], u[ok]]].max() - 1; ring.append(((cx + k * math.cos(a)) / w, 1 - (cy - k * math.sin(a)) / h))
    half = simplify(ring[:181], .006)[:-1] + simplify(ring[180:] + ring[:1], .006)[:-1]; out[os.path.basename(f)[:-5]] = [[round(c, 4) for c in q] for q in half]; print(os.path.basename(f), (w, h), len(half), 'corners')
json.dump(out, open(os.path.join(here, '..', 'art', 'stickers.json'), 'w'))
