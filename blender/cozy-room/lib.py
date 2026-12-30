"""Small modelling toolkit on top of bmesh. Units are metres, Z is up."""
import bpy, bmesh, math, os, random, json, sys
from mathutils import Matrix, Vector, Euler, noise
from mathutils.bvhtree import BVHTree
from contextlib import contextmanager
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.join(HERE, 'art')
pi = math.pi
_stack = [Matrix()]
_group = ['core']     # which wall (or 'core') new objects belong to
def use_art(path):
    global ART; ART = path
@contextmanager
def group(name):
    _group.append(name)
    try: yield
    finally: _group.pop()
_motion = [None]     # gives each point a movement weight, see sway() and breathe()
@contextmanager
def motion(fn):
    _motion.append(fn)
    try: yield
    finally: _motion.pop()
def sway(fn): return motion(lambda p: max(0., min(.98, fn(p))) * .5)            # plants: weight = rough distance from the root in metres
def breathe(fn): return motion(lambda p: .5 + max(0., min(.98, fn(p))) * .5)
_part = [None]; pivots = {}
@contextmanager
def part(name, pivot=(0, 0, 0)):
    """Objects made inside become their own node on the website, turning or moving about the pivot."""
    pivots[name] = tuple(_stack[-1] @ Vector(pivot)); _part.append(name)
    try: yield
    finally: _part.pop()
def trims(): return json.load(open(os.path.join(HERE, 'art_src', 'pictures', 'trim.json')))      # posters that use only a part of their picture
class pic:
    """A picture from art/atlas.png, used like a material. sub = part of the picture (u0, v0, u1, v1)."""
    def __init__(s, name, sub=(0, 0, 1, 1)):
        a = atlas(); W, H = a['size']; x, y, w, h = a['rects'][name]; t = trims().get(name); s.aspect = (t[2] - t[0]) / (t[3] - t[1]) if t else w / h
        s.box = ((x + w * sub[0]) / W, 1 - (y + h * (1 - sub[1])) / H, (x + w * sub[2]) / W, 1 - (y + h * (1 - sub[3])) / H)
_atlas = {}
def atlas():
    if not _atlas: _atlas.update(json.load(open(os.path.join(ART, 'atlas.json'))))
    return _atlas
_mats = {}
objs = []          # everything that goes in the baked mesh
emissive = {}      # name -> [objects], exported as separate unbaked meshes

@contextmanager
def at(x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1):
    _stack.append(_stack[-1] @ Matrix.Translation((x, y, z)) @ Euler((rx, ry, rz)).to_matrix().to_4x4() @ Matrix.Scale(s, 4))
    try: yield
    finally: _stack.pop()

def hexc(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)

def _base(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = .8; b.inputs['Specular'].default_value = .15
    return m, nt, b

def _paint(nt, src, b, amount, scale=(3, 3, 3)):
    """Painterly value variation: stretched noise, stepped so it reads as brush marks."""
    N, L = nt.nodes, nt.links
    g = N.new('ShaderNodeNewGeometry'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = scale; mp.inputs['Rotation'].default_value = (.3, .5, .4)
    L.new(g.outputs['Position'], mp.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.2; n.inputs['Detail'].default_value = 5; n.inputs['Distortion'].default_value = 1.2
    L.new(mp.outputs[0], n.inputs['Vector']); r = N.new('ShaderNodeValToRGB'); e = r.color_ramp; e.interpolation = 'EASE'
    e.elements[0].position = .40; e.elements[1].position = .60; lo, hi = 1 - amount, 1 + amount * .6
    e.elements[0].color = (lo * .96, lo * .94, min(1, lo * 1.12), 1); e.elements[1].color = (hi, hi * .99, hi * .94, 1)
    L.new(n.outputs['Fac'], r.inputs[0]); mx = N.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
    if isinstance(src, tuple): mx.inputs[1].default_value = src
    else: L.new(src, mx.inputs[1])
    L.new(r.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], b.inputs['Base Color'])

def mat(color, amount=.16, scale=(3, 3, 3)):
    k = ('c', color, amount, scale)
    if k not in _mats:
        m, nt, b = _base('c_' + color); _paint(nt, hexc(color), b, amount, scale); _mats[k] = m
    return _mats[k]

def wood(color, axis='x'):
    return mat(color, .30, {'x': (.7, 9, 9), 'y': (9, .7, 9), 'z': (9, 9, .7)}[axis])

def bricks(name, c1, c2, mortar, plane, w, h, gap, offset=.5, amount=.2):
    k = ('b', name)
    if k not in _mats:
        m, nt, b = _base(name); N, L = nt.nodes, nt.links; g = N.new('ShaderNodeNewGeometry'); s = N.new('ShaderNodeSeparateXYZ'); c = N.new('ShaderNodeCombineXYZ')
        L.new(g.outputs['Position'], s.inputs[0]); L.new(s.outputs[plane[0]], c.inputs[0]); L.new(s.outputs[plane[1]], c.inputs[1])
        t = N.new('ShaderNodeTexBrick'); t.offset = offset; L.new(c.outputs[0], t.inputs['Vector'])
        for i, v in (('Color1', hexc(c1)), ('Color2', hexc(c2)), ('Mortar', hexc(mortar)), ('Scale', 1), ('Mortar Size', gap), ('Mortar Smooth', .1), ('Brick Width', w), ('Row Height', h), ('Bias', 0)): t.inputs[i].default_value = v
        _paint(nt, t.outputs['Color'], b, amount, (4, 4, 4)); _mats[k] = m
    return _mats[k]

def image(name, amount=.0):
    k = ('i', name)
    if k not in _mats:
        m, nt, b = _base(name); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(ART, name)); t.extension = 'EXTEND'
        u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'img'; nt.links.new(u.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], b.inputs['Base Color']); _mats[k] = m
    return _mats[k]

def glow(name, color, strength, img=None):
    k = ('e', name)
    if k not in _mats:
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial')
        e.inputs[0].default_value = hexc(color); e.inputs[1].default_value = strength; nt.links.new(e.outputs[0], o.inputs[0])
        if img:
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(ART, img)); u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'img'; nt.links.new(u.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], e.inputs[0])
        _mats[k] = m
    return _mats[k]

def thicken(bm, t):
    """Give an open sheet a back side and a rim, all wound consistently (t may be negative)."""
    bm.normal_update(); front = bm.faces[:]; rim = [(l.vert, l.link_loop_next.vert, l) for f in front for l in f.loops if l.edge.is_boundary]
    back = {v: bm.verts.new(v.co - v.normal * abs(t)) for v in bm.verts[:]}; uvs = list(bm.loops.layers.uv.values())
    for f in front:
        g = bm.faces.new([back[v] for v in reversed(f.verts)])
        for a, b in zip(g.loops, reversed(f.loops[:])):
            for u in uvs: a[u].uv = b[u].uv
    for a, b, l in rim:
        g = bm.faces.new([b, a, back[a], back[b]])
        for q, src in zip(g.loops, (l.link_loop_next, l, l, l.link_loop_next)):
            for u in uvs: q[u].uv = src[u].uv
_n = [0]; _calls = []
def source():
    """What is being modelled right now, as 'line in build_room.py:object:number'. overlaps.py uses it to tell things apart."""
    f = sys._getframe(2); thing = None; line = 0
    while f:
        n = os.path.basename(f.f_code.co_filename)
        if n == 'props.py': thing = f
        if n == 'build_room.py':
            if not line: line = f.f_lineno
            if f.f_code.co_name not in ('<module>', '<listcomp>', '<lambda>', 'ngon', 'garland', 'P') and thing is None: thing = f
        f = f.f_back
    if thing is None: return f'{line}:loose:{_n[0]}'
    if not any(c is thing for c in _calls[-3:]): _calls.append(thing)
    return f'{line}:{thing.f_code.co_name}:{next(i for i in range(len(_calls) - 1, -1, -1) if _calls[i] is thing)}'
NO_INK = 778       # object id for details too fine to outline
def add(bm, m, name='part', boost=1., oid=None, emit=None, smooth=True, local=None, keep=False):
    """Turn a bmesh into an object: applies the transform stack and tags it."""
    _n[0] += 1
    if local is not None: bm.transform(local)
    for l in ('atlas', 'img', 'id', 'anim'):
        if l not in bm.loops.layers.uv: bm.loops.layers.uv.new(l)
    if _motion[-1]:
        al = bm.loops.layers.uv['anim']
        for v in bm.verts:
            w = _motion[-1](v.co)
            for lp in v.link_loops: lp[al].uv = (w, 0)
    is_pic = isinstance(m, pic)
    if is_pic:
        il = bm.loops.layers.uv['img']; b = m.box; m = image('atlas.png')
        for f in bm.faces:
            for lp in f.loops: u = lp[il].uv; lp[il].uv = (b[0] + (b[2] - b[0]) * u.x, b[1] + (b[3] - b[1]) * u.y)
    bm.transform(_stack[-1])
    if not keep and bm.calc_volume(signed=True) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)   # baking samples the front side only
    r = random.Random(_n[0] * 7919 if oid is None else oid * 104729).random(); idl = bm.loops.layers.uv['id']; r = 1. if oid == NO_INK else r * .97
    for f in bm.faces:
        f.smooth = smooth
        for lp in f.loops: lp[idl].uv = (r, .5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.use_auto_smooth = True; me.auto_smooth_angle = math.radians(38); me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o['boost'] = boost; o['grp'] = _group[-1]; o['art'] = int(is_pic); o['part'] = _part[-1] or ''; o['src'] = source()
    (emissive.setdefault(emit, []) if emit else objs).append(o); return o

def L(loc=(0, 0, 0), rot=(0, 0, 0)): return Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4()

def box(size, loc, m, bevel=.008, rot=(0, 0, 0), seg=1, taper=1., **k):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if taper != 1:
        for v in bm.verts:
            if v.co.z > 0: v.co.x *= taper; v.co.y *= taper
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, min(size) * .45), segments=seg, affect='EDGES', profile=.5)
    return add(bm, m, local=L(loc, rot), **k)

def cyl(r1, r2, h, loc, m, rot=(0, 0, 0), seg=20, bevel=0, **k):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=h)
    if bevel: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6], offset=bevel, segments=2, affect='EDGES', profile=.5)
    return add(bm, m, local=L(loc, rot), **k)

def ball(r, loc, m, scale=(1, 1, 1), rot=(0, 0, 0), seg=20, **k):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2), radius=r); bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    return add(bm, m, local=L(loc, rot), **k)

def lathe(profile, loc, m, rot=(0, 0, 0), seg=24, **k):
    bm = bmesh.new(); rings = [[bm.verts.new((r * math.cos(2 * pi * i / seg), r * math.sin(2 * pi * i / seg), z)) for i in range(seg)] if r > 1e-5 else [bm.verts.new((0, 0, z))] for r, z in profile]
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            if len(a) == 1 and len(b) == 1: continue
            bm.faces.new([a[0], b[j], b[i]] if len(a) == 1 else [a[i], a[j], b[0]] if len(b) == 1 else [a[i], a[j], b[j], b[i]])
    return add(bm, m, local=L(loc, rot), **k)

def tube(pts, r, m, seg=8, closed=False, **k):
    pts = [Vector(p) for p in pts]; n = len(pts); bm = bmesh.new(); rings = []; up = None
    for i, p in enumerate(pts):
        t = ((pts[(i + 1) % n] - pts[i - 1]) if closed else (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)])).normalized()
        if up is None: up = t.orthogonal().normalized()
        up = (up - t * up.dot(t)).normalized(); s = t.cross(up); rr = r[i] if isinstance(r, (list, tuple)) else r
        rings.append([bm.verts.new(p + (up * math.cos(2 * pi * j / seg) + s * math.sin(2 * pi * j / seg)) * rr) for j in range(seg)])
    for i in range(n if closed else n - 1):
        a, b = rings[i], rings[(i + 1) % n]
        for j in range(seg): bm.faces.new([a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]])
    if not closed: bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return add(bm, m, **k)

def prism(pts, depth, loc, m, rot=(0, 0, 0), bevel=0, img=False, area=None, **k):
    """Extrude a 2D outline (x,z) by depth along y; img maps the outline bounds (or area = x0, z0, x1, z1) to 0..1."""
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, 0, z)) for x, z in pts]); f.normal_update()
    if f.normal.y > 0: f.normal_flip()
    e = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, depth, 0), verts=[v for v in e['geom'] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=1, affect='EDGES', profile=.5)
    if img:
        uv = bm.loops.layers.uv.new('atlas'); uv = bm.loops.layers.uv.new('img'); x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts); z0, z1 = min(p[1] for p in pts), max(p[1] for p in pts)
        if area: x0, z0, x1, z1 = area
        for f in bm.faces:
            for lp in f.loops: lp[uv].uv = ((lp.vert.co.x - x0) / (x1 - x0), (lp.vert.co.z - z0) / (z1 - z0))
    return add(bm, m, local=L(loc, rot), smooth=False, **k)

def card(w, h, loc, m, rot=(0, 0, 0), depth=.006, **k):
    """Flat picture facing -y, standing in the xz plane."""
    return prism([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], depth, loc, m, rot, img=True, **k)

def sheet(fn, nu, nv, m, thick=0, img=False, **k):
    """Surface from fn(u,v)->(x,y,z), u,v in 0..1."""
    bm = bmesh.new(); uvl = [bm.loops.layers.uv.new(n) for n in ('atlas', 'img')][1]; V = [[bm.verts.new(fn(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv):
            f = bm.faces.new([V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]])
            for lp, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): lp[uvl].uv = (a / nu, b / nv)
    if thick: thicken(bm, thick)
    return add(bm, m, **k)

def pillow(w, h, t, loc, m, rot=(0, 0, 0), seed=0, **k):
    bm = bmesh.new(); N = 14
    for s in (1, -1):
        V = [[None] * (N + 1) for _ in range(N + 1)]
        for i in range(N + 1):
            for j in range(N + 1):
                u, v = i / N * 2 - 1, j / N * 2 - 1; z = t * ((1 - u ** 4) * (1 - v ** 4)) ** .5
                z *= 1 + .25 * noise.noise(Vector((u * 1.7 + seed, v * 1.7, s))); V[i][j] = bm.verts.new((w / 2 * u * (1 - .09 * v * v), h / 2 * v * (1 - .09 * u * u), s * z))
        for i in range(N):
            for j in range(N):
                q = [V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]]; bm.faces.new(q if s > 0 else q[::-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); return add(bm, m, local=L(loc, rot), **k)

def drape(w, h, loc, colliders, m, rot=(0, 0, 0), res=.03, frames=55, seed=0, thick=.012, stiff=6, img=False, crumple=.03, gap=.008, on=None, limp=False, **k):
    """Run a real cloth simulation over box colliders [(size, loc, rot)] and keep the result. on=(x0, x1, y0, y1) adds everything already standing there, for one cloth on top of another. The cloth is thickened inwards, so gap should be about as large as thick."""
    sc = bpy.context.scene; tmp = []; W = _stack[-1]
    for size, l, r in colliders:
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(.02, min(size) * .3), segments=2, affect='EDGES', profile=.5)
        bm.transform(W @ L(l, r)); me = bpy.data.meshes.new('col'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('col', me); sc.collection.objects.link(o); o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = gap; o.collision.cloth_friction = 25; tmp.append(o)
    if on:      # a solid with the shape of whatever is there: far safer to land on than thin cloth
        x0, x1, y0, y1 = on; a, b = int((x1 - x0) / .02), int((y1 - y0) / .02); g = [[Vector((x0 + (x1 - x0) * i / a, y0 + (y1 - y0) * j / b, 0)) for j in range(b + 1)] for i in range(a + 1)]
        for r in g:
            for p in r: p.z = top(p.x, p.y, 1.2)
        bm = bmesh.new(); hi = [[bm.verts.new(W @ p) for p in r] for r in g]; lo = [[bm.verts.new(W @ Vector((p.x, p.y, -.1))) for p in r] for r in g]
        for i in range(a):
            for j in range(b): bm.faces.new([hi[i][j], hi[i + 1][j], hi[i + 1][j + 1], hi[i][j + 1]]); bm.faces.new([lo[i][j], lo[i][j + 1], lo[i + 1][j + 1], lo[i + 1][j]])
        rim = [(i, 0) for i in range(a)] + [(a, j) for j in range(b)] + [(i, b) for i in range(a, 0, -1)] + [(0, j) for j in range(b, 0, -1)]
        for (i, j), (k_, l) in zip(rim, rim[1:] + rim[:1]): bm.faces.new([lo[i][j], lo[k_][l], hi[k_][l], hi[i][j]])
        me = bpy.data.meshes.new('col'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('col', me); sc.collection.objects.link(o); o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = gap; o.collision.cloth_friction = 15; tmp.append(o)
    nu, nv = int(w / res), int(h / res); bm = bmesh.new(); uv = [bm.loops.layers.uv.new(n) for n in ('atlas', 'img')][1]; V = []
    for i in range(nu + 1):
        row = []
        for j in range(nv + 1):
            p = Vector(((i / nu - .5) * w, (j / nv - .5) * h, 0)); p.z = crumple * noise.noise(Vector((p.x * 4 + seed, p.y * 4, seed))) * 2; row.append(bm.verts.new(p))
        V.append(row)
    for i in range(nu):
        for j in range(nv):
            f = bm.faces.new([V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]])
            for lp, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): lp[uv].uv = (a / nu, b / nv)
    bm.transform(W @ L(loc, rot)); me = bpy.data.meshes.new('cloth'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('cloth', me); sc.collection.objects.link(o)
    c = o.modifiers.new('cl', 'CLOTH'); s = c.settings; s.quality = 6; s.mass = .3; s.tension_stiffness = s.compression_stiffness = 12; s.shear_stiffness = 5; s.bending_stiffness = stiff * .1; s.air_damping = 2
    if limp: s.mass = .6; s.air_damping = 1; s.tension_stiffness = s.compression_stiffness = 8; s.shear_stiffness = 2; s.bending_stiffness = .02
    c.collision_settings.distance_min = .008; c.collision_settings.collision_quality = 3; c.collision_settings.use_self_collision = True; c.collision_settings.self_distance_min = .006; c.point_cache.frame_end = frames
    sc.frame_start = 1; sc.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f)
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); bm = bmesh.new(); bm.from_mesh(ev.to_mesh()); 
    for q in tmp + [o]: bpy.data.objects.remove(q)
    thicken(bm, thick); bm.transform(W.inverted()); sc.frame_set(1)
    return add(bm, m, **k)

def bezel(w, h, hw, hh, cz, inset, d, m, **k):
    """Front plate of a screen: outer w x h, opening hw x hh centred cz above the middle, walls sloping inward by inset."""
    bm = bmesh.new(); ring = lambda a, b, y, z: [bm.verts.new((x * a / 2, y, z + q * b / 2)) for x, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    rs = [ring(w, h, d, 0), ring(w, h, .008, 0), ring(w - .014, h - .014, 0, 0), ring(hw, hh, 0, cz), ring(hw - .016, hh - .016, inset, cz)]
    for a, b in zip(rs, rs[1:]):
        for i in range(4): j = (i + 1) % 4; bm.faces.new([a[i], a[j], b[j], b[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    f = max(bm.faces, key=lambda f: abs(f.normal.y) * f.calc_area())
    if f.normal.y > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return add(bm, m, keep=True, smooth=False, **k)

def loft(rings, m, caps=True, **k):
    """Skin over rings of points that all have the same length."""
    bm = bmesh.new(); V = [[bm.verts.new(p) for p in r] for r in rings]; n = len(V[0])
    for a, b in zip(V, V[1:]):
        for i in range(n): j = (i + 1) % n; bm.faces.new([a[i], a[j], b[j], b[i]])
    if caps: bm.faces.new(V[0][::-1]); bm.faces.new(V[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return add(bm, m, **k)

def top(x, y, z=3.):
    """Height of whatever is below (x, y), so loose things can rest on it."""
    bpy.context.view_layer.update(); p = _stack[-1] @ Vector((x, y, z)); hit = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), p, Vector((0, 0, -1)))
    return (_stack[-1].inverted() @ hit[1]).z if hit[0] else 0.

def rest(x, y, w, h, rz=0, n=9, above=1.5):
    """Where a flat thing of w x h comes to lie on whatever is below: arguments for at()."""
    c, s = math.cos(rz), math.sin(rz); P = [((i / (n - 1) - .5) * w, (j / (n - 1) - .5) * h) for i in range(n) for j in range(n)]; z = [top(x + u * c - v * s, y + u * s + v * c, above) for u, v in P]
    a, b = sum(u * q for (u, _), q in zip(P, z)) / sum(u * u for u, _ in P), sum(v * q for (_, v), q in zip(P, z)) / sum(v * v for _, v in P)
    return x, y, max(q - a * u - b * v for (u, v), q in zip(P, z)) + .002, math.atan(b), -math.atan(a), rz

# ---- keeping things out of each other
_tree = {}
def _solid(o):
    if o.name not in _tree:
        v = [p.co.copy() for p in o.data.vertices]; _tree[o.name] = (BVHTree.FromPolygons(v, [tuple(p.vertices) for p in o.data.polygons]), [min(p[i] for p in v) for i in range(3)], [max(p[i] for p in v) for i in range(3)])
    return _tree[o.name]
_dirs = [Vector(d).normalized() for d in ((.31, .87, .39), (-.72, .11, .68), (.13, -.44, -.89))]
def _within(t, p):
    odd = 0
    for d in _dirs:
        n, s = 0, p.copy()
        while n < 40:
            h = t.ray_cast(s, d)
            if h[0] is None: break
            n += 1; s = h[0] + d * 1e-5
        odd += n % 2
    return odd >= 2
def settle(o, others, gap=.003, rounds=3):
    """Presses a soft thing out of the solid things it sinks into. Returns how far its points had to move at most."""
    far = 0; me = o.data
    for _ in range(rounds):
        moved = False; lo, hi = [min(v.co[i] for v in me.vertices) for i in range(3)], [max(v.co[i] for v in me.vertices) for i in range(3)]
        for q in others:
            if q is o: continue
            t, a, b = _solid(q)
            if any(a[i] > hi[i] or b[i] < lo[i] for i in range(3)): continue
            for v in me.vertices:
                p = v.co
                if all(a[i] < p[i] < b[i] for i in range(3)) and _within(t, p):
                    near = t.find_nearest(p); out = near[0] - p; far = max(far, out.length); v.co = near[0] + (out.normalized() if out.length > 1e-6 else near[1]) * gap; moved = True
        if not moved: break
    me.update(); _tree.pop(o.name, None); return far
def tidy_leaves(lo, hi, deepest=.06):
    """Bends leaves and flowers away from walls and furniture. The few that are too far in, or still go through something, are removed. lo and hi are the corners of the room."""
    plants = [o for o in objs if o['src'].split(':')[1] in ('leaf', 'flower', 'bush', 'vine') or o.data.materials[0].name in ('c_#4b7f48', 'c_#6f7a3e')]; solid = [o for o in objs if o not in plants]; bent = gone = 0
    for o in plants:
        if len(o.data.polygons) > 12: continue      # stems stay
        before = [v.co.copy() for v in o.data.vertices]
        for v in o.data.vertices: v.co = [max(lo[i] + .004, min(hi[i] - .004, v.co[i])) for i in range(3)]
        A, B = [min(v.co[i] for v in o.data.vertices) for i in range(3)], [max(v.co[i] for v in o.data.vertices) for i in range(3)]
        close = [q for q in solid if all(_solid(q)[1][i] < B[i] + .01 and _solid(q)[2][i] > A[i] - .01 for i in range(3))]; bad = settle(o, close, .004) > deepest
        if not bad:
            for q in close:
                if any(_within(_solid(q)[0], v.co) for v in o.data.vertices): bad = True; break
                for e in o.data.edges:
                    a, b = (o.data.vertices[i].co for i in e.vertices); d = b - a; l = d.length
                    if l < .012: continue
                    h = _solid(q)[0].ray_cast(a, d / l, l)
                    if h[0] is not None and min(h[3], l - h[3]) > .005: bad = True; break
                if bad: break
        if bad: objs.remove(o); bpy.data.objects.remove(o); gone += 1
        elif any((v.co - b).length > .001 for v, b in zip(o.data.vertices, before)): bent += 1
    print('@@ leaves bent', bent, 'removed', gone, 'of', len(plants))

def nestle(cloths, below, spread=.07, sink=.010):
    """Presses soft cloth into the shape of the thing lying on it, so it carries the thing instead of touching it in one point. below is that thing, already in place."""
    pts = [p.co.copy() for o in below for p in o.data.vertices]; tree = [_solid(o)[0] for o in below]; lo = min(p.z for p in pts); x0, x1, y0, y1 = min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts), max(p.y for p in pts)
    under = lambda x, y: min([h[0].z for h in (t.ray_cast(Vector((x, y, lo - 1)), Vector((0, 0, 1))) for t in tree) if h[0] is not None], default=None)
    for o in cloths:
        for v in o.data.vertices:
            p = v.co
            if not (x0 - spread < p.x < x1 + spread and y0 - spread < p.y < y1 + spread) or p.z < lo - .10: continue
            best, near = None, spread
            for i in range(12):
                for q in (0, .33, .66, 1):
                    r = spread * q; z = under(p.x + r * math.cos(i * pi / 6), p.y + r * math.sin(i * pi / 6))
                    if z is not None and r < near: best, near = z, r
                if near == 0: break
            if best is None: continue
            k = 1 - near / spread; k = k * k * (3 - 2 * k); goal = min(best, lo + .035) + sink
            p.z += (goal - p.z) * k if p.z > goal else min(goal - p.z, .015) * k if near == 0 and p.z > goal - .05 else 0
        o.data.update(); _tree.pop(o.name, None)
from mathutils.geometry import tessellate_polygon
def onto(outline, things, m, lift=.004, fine=.016, **k):
    """A flat shape [(x, z)] facing -y, laid on the front of what is there: prints, pockets and patches on clothes."""
    W = _stack[-1]; d = W.to_3x3() @ Vector((0, 1, 0)); trees = [_solid(o)[0] for o in things]; bm = bmesh.new(); bm.loops.layers.uv.new('atlas')
    P = [Vector((x, 0, z)) for x, z in outline]; T = [list(t) for t in tessellate_polygon([P])]      # then halve the longest edge until all are short, so it can follow the folds
    while True:
        l, a, b = max(((P[t[i]] - P[t[i - 1]]).length, *sorted((t[i], t[i - 1]))) for t in T for i in range(3))
        if l <= fine: break
        P.append((P[a] + P[b]) / 2); T = [q for t in T for q in ([[len(P) - 1 if v == a else v for v in t], [len(P) - 1 if v == b else v for v in t]] if a in t and b in t else [t])]
    V = [bm.verts.new(p) for p in P]; [bm.faces.new([V[i] for i in (t if (P[t[1]] - P[t[0]]).cross(P[t[2]] - P[t[0]]).y < 0 else t[::-1])]) for t in T]
    for v in bm.verts:
        hits = [h[3] for h in (t.ray_cast(W @ Vector((v.co.x, -1, v.co.z)), d) for t in trees) if h[0] is not None]; v.co.y = (min(hits) / d.length - 1 if hits else -.05) - lift
    thicken(bm, lift + .003); return add(bm, m, **k)

def lean(things, along, sink=.012, far=1.):
    """Slides things in a direction until they touch what is there, and a little further when it is soft."""
    d = Vector(along).normalized(); solid = [o for o in objs if o not in things and not o.get('proxy')]; gap = far
    for t in things:
        for v in t.data.vertices:
            for o in solid:
                h = _solid(o)[0].ray_cast(v.co, d, gap)
                if h[0] is not None: gap = min(gap, h[3])
    for t in things: t.data.transform(Matrix.Translation(d * (gap + sink))); _tree.pop(t.name, None)
    return gap
