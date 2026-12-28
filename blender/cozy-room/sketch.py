"""Turns the ink lines of the opening view into the drawing on the loading screen (src/components/Room/LoadingScreen.js).
  python3 sketch.py <folder with inkwide.png and inktall.png> [<out folder>]
Red is the ink, green and blue the number of the object under it (see README.md). The result is one grey picture per
view: black is paper, any other value is ink, and the brighter it is, the later it is drawn."""
import sys, os, numpy as np
from PIL import Image
from scipy import ndimage as nd
src = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else '../../public/room-cozy'; STEPS = 60
for name, size in (('wide', 1400), ('tall', 1200)):
    a = np.array(Image.open(os.path.join(src, 'ink%s.png' % name)).convert('RGB')); full = a.shape[0]; ink = a[..., 0].astype('f') / 255; ids = a[..., 1].astype(int) * 256 + a[..., 2]
    label = np.zeros(ids.shape, int); n = 0
    for i in np.unique(ids):      # the same number is used for several objects, so split them where they do not touch
        if i == 65535: continue
        l, k = nd.label(ids == i); label[l > 0] = l[l > 0] + n; n += k
    count = np.bincount(label.ravel(), minlength=n + 1); small = (count < 120)[label] | (label == 0)
    near = nd.distance_transform_edt(small, return_distances=False, return_indices=True); label = label[tuple(near)]; use = np.unique(label)
    label = np.searchsorted(use, label); boxes = nd.find_objects(label + 1); rng = np.random.default_rng(4)
    span = np.array([max(b[0].stop - b[0].start, b[1].stop - b[1].start) for b in boxes]) / full
    order = np.argsort(-span + rng.normal(0, .035, len(span))); amount = np.bincount(label.ravel(), (ink > .3).ravel(), len(span))[order]
    before = np.empty(len(span)); before[order] = (np.cumsum(amount) - amount) / amount.sum(); length = np.clip(span * .6, .06, .45); start = before * (1 - length)      # large things first, at a steady pace
    y, x = np.mgrid[:full, :full]; low = np.array([[b[0].start, b[1].start] for b in boxes]); high = np.array([[b[0].stop, b[1].stop] for b in boxes])
    along = ((x - low[label, 1]) * .8 + (y - low[label, 0]) * .6) / np.maximum(1, (high - low)[label] @ np.array([.6, .8]))
    when = np.clip(start[label] + along * length[label], 0, 1)
    pick = np.linspace(0, full - 1, size).round().astype(int); ink = np.array(Image.fromarray((ink * 255).astype('u1')).resize((size, size), Image.BOX)); when = when[np.ix_(pick, pick)]
    v = np.where(ink > 74, 15 + np.round(when * STEPS) * 4, 0).astype('u1'); p = os.path.join(out, 'sketch_%s.webp' % name)
    Image.fromarray(v).convert('RGB').save(p, lossless=True, method=6, quality=100); print(name, len(use), 'objects', os.path.getsize(p) // 1024, 'KB')
