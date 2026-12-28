"""Lists separate things that cut into each other, deepest first. Things that are built from several meshes count as one.
Blender -b room.blend --python overlaps.py -- [smallest depth in mm, 6]"""
import bpy, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; LEAST = float(a[0]) / 1000 if a else .006
class Mesh: pass
M = []
for o in bpy.data.objects:
    if o.type != 'MESH' or 'src' not in o: continue
    q = Mesh(); q.src = o['src']; q.color = o.data.materials[0].name; w = o.matrix_world; v = [w @ p.co for p in o.data.vertices]; q.lo = [min(p[i] for p in v) for i in range(3)]; q.hi = [max(p[i] for p in v) for i in range(3)]
    q.tree = BVHTree.FromPolygons(v, [tuple(p.vertices) for p in o.data.polygons]); q.pts = v + [(v[e.vertices[0]] * (3 - k) + v[e.vertices[1]] * k) / 3 for e in o.data.edges for k in (1, 2)] + [w @ p.center for p in o.data.polygons]; q.edges = [(v[e.vertices[0]], v[e.vertices[1]]) for e in o.data.edges]; M.append(q)
M.sort(key=lambda q: q.lo[0]); found = {}; DIR = [Vector(d).normalized() for d in ((.31, .87, .39), (-.72, .11, .68), (.13, -.44, -.89))]
def inside(t, p):
    odd = 0
    for d in DIR:
        n, s = 0, p.copy()
        while n < 40:
            h = t.ray_cast(s, d)
            if h[0] is None: break
            n += 1; s = h[0] + d * 1e-5
        odd += n % 2
    return odd >= 2
def depth(A, B):
    best = (0, None)
    for p in A.pts:
        if all(B.lo[i] < p[i] < B.hi[i] for i in range(3)):
            d = B.tree.find_nearest(p)[3]
            if d > max(best[0], LEAST) and inside(B.tree, p): best = (d, p)
    return best
def pierce(A, B):
    """Thin things that go right through: how far an edge of A sticks out on both sides of B."""
    best = (0, None)
    if not A.tree.overlap(B.tree): return best
    for a, b in A.edges:
        d = b - a; l = d.length
        if l < 2 * LEAST: continue
        h = B.tree.ray_cast(a, d / l, l)
        if h[0] is None: continue
        g = B.tree.ray_cast(b, -d / l, l); s = min(h[3], g[3] if g[0] else l - h[3])
        if s > max(best[0], LEAST): best = (s, h[0])
    return best
for i, A in enumerate(M):
    for B in M[i + 1:]:
        if B.lo[0] > A.hi[0] - LEAST: break
        if A.src == B.src or any(B.lo[k] > A.hi[k] - LEAST or A.lo[k] > B.hi[k] - LEAST for k in (1, 2)): continue
        d, p = max(depth(A, B), depth(B, A), pierce(A, B), pierce(B, A), key=lambda t: t[0])
        if p:
            k = tuple(sorted((A.src, B.src)))
            if d > found.get(k, (0,))[0]: found[k] = (d, p, A.color, B.color)
for (x, y), (d, p, c1, c2) in sorted(found.items(), key=lambda t: -t[1][0]): print('##%4d mm  %-26s %-26s at %.2f %.2f %.2f  %s %s' % (d * 1000, x, y, *p, c1, c2))
