"""Unwraps, bakes and exports the cozy room, one mesh per wall group. Faces no camera can ever see are deleted after baking.
Blender -b room.blend --python bake.py -- <albedo px> <light px> <samples> <outdir>
STAGE splits the work so that a cluster can run the light passes side by side (hpc/bake.sbatch):
  prep: unwrap and save <outdir>/prep.blend   pass: bake PASSES=base,day,... from prep.blend   finish: combine and export
  lights: only combine the passes again, when lights changed but the model did not
Albedo and lighting are baked separately, so the web shader can draw halftone and hatching from real light."""
import bpy, sys, os, time, json, math, numpy as np
from mathutils import Vector, bvhtree
A, LP, SPP, OUT = [f(x) for f, x in zip((int, int, int, str), sys.argv[sys.argv.index('--') + 1:])]
os.makedirs(OUT, exist_ok=True); sc = bpy.context.scene; T0 = time.time()
STAGE = os.environ.get('STAGE', 'all'); names = 'core N E S W C'.split(); W = json.loads(sc['walls']); SP = json.loads(sc['spots'])
def log(*a): print('@@ %5.0fs' % (time.time() - T0), *a, flush=True)
if STAGE in ('all', 'prep'):
    def join(obs, name):
        bpy.ops.object.select_all(action='DESELECT')
        for o in obs: o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        if len(obs) > 1: bpy.ops.object.join()
        obs[0].name = obs[0].data.name = name; return obs[0]
    if bpy.app.version >= (4, 1, 0):      # room.blend is made by 3.4, whose auto smooth no longer exists
        for o in sc.objects:
            if o.type != 'MESH': continue
            f = o.data.polygons; smooth = np.empty(len(f), bool); f.foreach_get('use_smooth', smooth)      # the next call would also round off the flat faces
            o.modifiers.clear(); o.data.set_sharp_from_angle(angle=.6632); f.foreach_set('use_smooth', smooth)
    groups = {}; keys = []     # every (wall group, art?, moving part) becomes a mesh of its own
    for o in list(sc.objects):
        if o.type != 'MESH' or 'proxy' in o: continue
        if 'emit' in o: groups.setdefault(o['emit'], []).append(o); continue
        d = o.data.uv_layers['id'].data; uv = np.empty(len(d) * 2, 'f'); d.foreach_get('uv', uv); uv[1::2] = o['boost'] / 4; d.foreach_set('uv', uv); groups.setdefault('room', []).append(o); k = (o['grp'], o['art'], o['part']); k in keys or keys.append(k); a = o.data.attributes.new('key', 'INT', 'FACE'); a.data.foreach_set('value', np.full(len(o.data.polygons), keys.index(k), 'i'))
    emit = [join(v, k) for k, v in groups.items() if k != 'room']; room = join(groups['room'], 'room'); me = room.data; log('joined', len(me.polygons), 'faces')

    # ---- unwrap: islands at true scale, multiplied by each object's importance
    # Faces no allowed camera angle can see still matter for lighting, but only get a sliver of texture.
    key = np.empty(len(me.polygons), 'i'); me.attributes['key'].data.foreach_get('value', key); grp = np.array([names.index(k[0]) for k in keys], 'i')[key]; isart = np.array([k[1] for k in keys], bool)[key]; moving = np.array([bool(k[2]) for k in keys])[key]
    def gone(c):
        """Same rule as the web viewer: a wall disappears when the camera is outside it."""
        h = {k for k in 'NESW' if c.x * W[k][0] + c.y * W[k][1] > W[k][2] + .05}
        return h | ({'C'} if c.z > W['C'][0] + W['C'][1] * (max(W['C'][2], min(W['C'][3], c.x)) - W['C'][2]) else set())
    cams = [Vector((R_ * math.sin(math.radians(a)) * math.cos(math.radians(e)), -R_ * math.cos(math.radians(a)) * math.cos(math.radians(e)), 1.25 + R_ * math.sin(math.radians(e)))) for R_, step, els in ((9, 24, (2, 20, 42, 76)), (4.5, 24, (0, 20, 42, 76)), (1.8, 45, (0, 25, 60))) for a in range(0, 360, step) for e in els]
    cams += [Vector(v['cam']) + Vector(q) for v in SP['spots'].values() if v.get('cam') for q in ((0, 0, 0), (.25, .1, .1), (-.25, .1, -.05))]
    P = [tuple(p.vertices) for p in me.polygons]; V = [v.co.copy() for v in me.vertices]; trees = {}; hidden = np.ones(len(P), bool); sets = [frozenset(gone(c)) for c in cams]
    for k in set(sets): trees[k] = bvhtree.BVHTree.FromPolygons(V, [P[i] for i in np.nonzero(~np.isin(grp, [names.index(n) for n in k]))[0]])
    for p in me.polygons:
        i = p.index; n = p.normal; c = p.center; g = names[grp[i]]; tri = len(p.vertices) == 3; pts = [c] + ([c.lerp(V[v], .85) for v in p.vertices] if p.area > .0006 else [])
        if p.area > .004:      # large faces can be covered except for a narrow strip along an edge, like the bed frame around the mattress
            for a, b in p.edge_keys:
                for j in range(m := max(1, int((V[a] - V[b]).length / .07))): q = V[a].lerp(V[b], (j + .5) / m); pts.append(q + (c - q).normalized() * min(.008, (c - q).length * .5))
        for cam, k in zip(cams, sets):
            side = (cam - c).dot(n)
            if g in k or (side <= 0 and not tri): continue        # triangles are mostly leaves, which are seen from both sides
            o_ = n * (.003 if side > 0 else -.003)
            if any(trees[k].ray_cast(q + o_, (cam - q).normalized(), (cam - q).length)[0] is None for q in pts): hidden[i] = False; break
    # Where two shapes meet, a face can show only a sliver, which the points above miss. So everything next to a visible face gets a closer look.
    around = {}; [around.setdefault(v, []).append(i) for i, f in enumerate(P) for v in f]; fresh = np.nonzero(~hidden)[0]; saved = 0
    for _ in range(4):
        near = {j for i in fresh for v in P[i] for j in around[v] if hidden[j]}; fresh = []
        for i in near:
            p = me.polygons[i]; n = p.normal; c = p.center; g = names[grp[i]]; vs = [V[v] for v in P[i]]; pts = [c.lerp(q, t) for q in vs + [(a + b) / 2 for a, b in zip(vs, vs[1:] + vs[:1])] for t in (.5, .96)]
            for cam, k in zip(cams, sets):
                if g in k or (cam - c).dot(n) <= 0: continue
                if any(trees[k].ray_cast(q + n * .0006, (cam - q).normalized(), (cam - q).length)[0] is None for q in pts): hidden[i] = False; fresh.append(i); break
        saved += len(fresh)
    log('slivers kept', saved)
    hidden[moving] = False
    log('hidden faces %.0f%%' % (hidden.mean() * 100))
    me.uv_layers.active = me.uv_layers['atlas']; me.use_paint_mask = False
    for sel in (~hidden, hidden):
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT'); me.polygons.foreach_set('select', sel)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    log('unwrapped')
    nl, npoly = len(me.loops), len(me.polygons); uv = np.empty(nl * 2, 'f'); ids = uv.copy(); me.uv_layers['atlas'].data.foreach_get('uv', uv); me.uv_layers['id'].data.foreach_get('uv', ids)
    tot = np.empty(npoly, 'i'); me.polygons.foreach_get('loop_total', tot); pid = np.repeat(np.arange(npoly), tot)
    st = np.cumsum(tot) - tot; warea = np.empty(npoly, 'f'); me.polygons.foreach_get('area', warea)
    def uvarea(q):
        out = np.zeros(npoly)
        for n in np.unique(tot):
            f = tot == n; P = np.stack([q[st[f] + k] for k in range(n)], 1); x, y = P[..., 0], P[..., 1]; out[f] = np.abs((x * np.roll(y, -1, 1) - np.roll(x, -1, 1) * y).sum(1)) / 2
        return out
    ua = uvarea(uv.reshape(-1, 2)); norm = np.where(hidden, (warea[hidden].sum() / ua[hidden].sum()) ** .5, (warea[~hidden].sum() / ua[~hidden].sum()) ** .5)
    scale = (ids[1::2] * 4) * (np.where(hidden, .10, 1) * np.where(isart, .42, 1) * norm)[pid] * .1; uv = (uv.reshape(-1, 2) * scale[:, None]).astype('f').ravel(); me.uv_layers['atlas'].data.foreach_set('uv', uv)
    # An island thinner than a pixel catches no colour at all and shows up as a black chip, so the thinnest ones are enlarged.
    vid = np.empty(nl, 'i'); me.loops.foreach_get('vertex_index', vid); q = uv.reshape(-1, 2); lead = np.arange(npoly); seen = {}
    def root(i):
        while lead[i] != i: lead[i] = lead[lead[i]]; i = lead[i]
        return i
    for l, k in enumerate(zip(vid.tolist(), *np.round(q / max(1e-9, np.abs(q).max()) * 2e6).astype('i8').T.tolist())):
        a, b = root(pid[l]), root(pid[seen.setdefault(k, l)]); lead[a] = b
    isle = np.unique([root(i) for i in range(npoly)], return_inverse=True)[1].ravel(); m = isle.max() + 1; area = np.bincount(isle, uvarea(q), m); lo = np.full((m, 2), 1e9); hi = -lo; np.minimum.at(lo, isle[pid], q); np.maximum.at(hi, isle[pid], q)
    long = np.maximum(np.linalg.norm(hi - lo, axis=1), 1e-9); vis = np.zeros(m, bool); vis[isle[~hidden]] = True; pxm = 10 * float(os.environ.get('PXM', 228)) * A / 4096      # uv is in decimetres here, times the boost
    wide = 2 * area / long * pxm; grow = np.where(vis & (wide < 3.5), np.minimum(5, 3.5 / np.maximum(wide, 1e-6)), 1); uv = (lo[isle[pid]] + (q - lo[isle[pid]]) * grow[isle[pid]][:, None]).astype('f').ravel(); me.uv_layers['atlas'].data.foreach_set('uv', uv)
    log('islands', m, 'enlarged', int((grow > 1).sum()))
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, margin=float(os.environ.get('MARGIN', .0002)), **({'rotate_method': 'CARDINAL', 'shape_method': 'CONVEX'} if bpy.app.version >= (3, 6, 0) else {})); bpy.ops.object.mode_set(mode='OBJECT')
    me.uv_layers['atlas'].data.foreach_get('uv', uv); q = uv.reshape(-1, 2); ua = uvarea(q)
    log('packed, coverage %.0f%% (visible %.0f%%)' % (ua.sum() * 100, ua[~hidden].sum() * 100), 'bounds', q.min(0), q.max(0), 'px/m %.0f' % (np.median((ua[~hidden] / np.maximum(warea[~hidden], 1e-12)) ** .5 / (ids[1::2] * 4)[st][~hidden]) * A))
    if os.environ.get('PACKONLY'): sys.stdout.flush(); os._exit(0)
    h = me.attributes.new('hidden', 'INT', 'FACE'); h.data.foreach_set('value', hidden.astype('i')); sc['keys'] = json.dumps(keys)
    if STAGE == 'prep': bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'prep.blend'), copy=True); log('prepared'); sys.stdout.flush(); os._exit(0)

# ---- everything below reads the prepared scene, whether it was made just now or loaded from prep.blend
room = bpy.data.objects['room']; me = room.data; emit = [o for o in sc.objects if o.type == 'MESH' and 'emit' in o]; keys = [tuple(k) for k in json.loads(sc['keys'])]
nl, npoly = len(me.loops), len(me.polygons)
def face(n): v = np.empty(npoly, 'i'); me.attributes[n].data.foreach_get('value', v); return v
grp = np.array([names.index(k[0]) for k in keys], 'i')[face('key')]; hidden = face('hidden').astype(bool); tot = np.empty(npoly, 'i'); me.polygons.foreach_get('loop_total', tot); pid = np.repeat(np.arange(npoly), tot)

# ---- bake
p = bpy.context.preferences.addons['cycles'].preferences; DEV = os.environ.get('DEVICE', 'METAL' if sys.platform == 'darwin' else 'OPTIX'); p.compute_device_type = DEV; p.get_devices()
for d in p.devices: d.use = d.type == DEV
if STAGE != 'finish': log('baking on', [d.name for d in p.devices if d.use])
sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'; sc.cycles.max_bounces = 5; sc.cycles.use_denoising = False
for o in emit: o.hide_render = True
def target(img):
    for m in me.materials:
        nt = m.node_tree; n = nt.nodes.get('BAKE') or nt.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'; n.image = img; nt.nodes.active = n
bg = sc.world.node_tree.nodes['Background']; bake = sc.render.bake; bake.margin_type = 'EXTEND'; bake.use_clear = True
# Lamps with a switch of their own, by the name of their light in build_room.py. The hearth is shared by the three bedside lamps.
OWN = {'sconce': 'sconce', 'gooseneck': 'desklamp', 'floorlamp': 'floorlamp', 'salt': 'salt', 'mushroom': 'mushroom', 'orb': 'lava', 'hearth': 'hearth'}
own = lambda o: next((v for k, v in OWN.items() if o.name.startswith(k)), None)
def run(name, px, spp, filt, group=None, world=None, isfloat=True):
    img = bpy.data.images.new(name, px, px, float_buffer=isfloat, alpha=False); img.colorspace_settings.name = ('Linear Rec.709' if bpy.app.version >= (4, 0, 0) else 'Linear') if isfloat else 'sRGB'; target(img)
    for o in sc.objects:
        if o.type == 'LIGHT': o.hide_render = not {o['group'], own(o)} & set((group or '-').split('+'))
    c, s = world or ((0, 0, 0), 0); bg.inputs[0].default_value = (*c, 1); bg.inputs[1].default_value = s
    sc.cycles.samples = spp; bake.margin = max(3, px // 512); bpy.ops.object.select_all(action='DESELECT'); room.select_set(True); bpy.context.view_layer.objects.active = room
    me.uv_layers.active = me.uv_layers['atlas']; me.uv_layers['atlas'].active_render = True
    bpy.ops.object.bake(type='DIFFUSE', pass_filter=filt); log('baked', name); return img
def denoise(img):
    path = os.path.join(OUT, '_' + img.name + '.exr'); img.filepath_raw = path; img.file_format = 'OPEN_EXR'; img.save()
    sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear(); i = nt.nodes.new('CompositorNodeImage'); i.image = bpy.data.images.load(path); d = nt.nodes.new('CompositorNodeDenoise'); d.use_hdr = True; c = nt.nodes.new('CompositorNodeComposite')
    nt.links.new(i.outputs[0], d.inputs[0]); nt.links.new(d.outputs[0], c.inputs[0]); sc.render.resolution_x = sc.render.resolution_y = img.size[0]; sc.render.resolution_percentage = 100
    out = path.replace('.exr', '_dn.exr'); sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
    r = bpy.data.images.load(out); a = np.empty(len(r.pixels), 'f'); r.pixels.foreach_get(a); a = a.reshape(img.size[0], img.size[0], -1)[..., :3]; os.remove(path); os.remove(out); log('denoised', img.name, 'max %.2f p99 %.2f' % (a.max(), np.percentile(a, 99))); return a
def save(name, a):
    h, w, _ = a.shape; im = bpy.data.images.new('s_' + name, w, h, alpha=False); im.colorspace_settings.name = 'Non-Color'; b = np.ones((h, w, 4), 'f'); b[..., :3] = a; im.pixels.foreach_set(b.ravel()); im.filepath_raw = os.path.join(OUT, name + '.png'); im.file_format = 'PNG'; im.save()
RANGE = 4.; enc = lambda a: np.sqrt(np.clip(a / RANGE, 0, 1)); LIT = {'DIRECT', 'INDIRECT'}
def albedo(): al = run('albedo', A, 6, {'COLOR'}, isfloat=False); al.filepath_raw = os.path.join(OUT, 'albedo.png'); al.file_format = 'PNG'; al.save()
def alone():
    """Hiding a wall uncovers places its furniture kept pitch black (floor under the wardrobe, back of the headboard).
    So bake soft sky light once more with every group moved far away from the others, and use it as a minimum."""
    vi = np.empty(nl, 'i'); me.loops.foreach_get('vertex_index', vi); vg = np.zeros(len(me.vertices), 'i'); vg[vi] = grp[pid]
    co = np.empty(len(vg) * 3, 'f'); me.vertices.foreach_get('co', co); far = co.reshape(-1, 3).copy(); far[:, 0] += vg * 200.; me.vertices.foreach_set('co', far.ravel()); me.update()
    a = denoise(run('alone', LP, max(8, SPP // 3), LIT, 'none', ((.42, .44, .85), .17))); me.vertices.foreach_set('co', co); me.update(); return a
ALL = 'albedo base alone day fairy fill neon screen+tv sconce desklamp floorlamp salt mushroom lava hearth'.split(); got = {}; npy = lambda n: os.path.join(OUT, '_%s.npy' % n)
for n in ALL if STAGE == 'all' else os.environ.get('PASSES', '').split(',') if STAGE == 'pass' else []:
    if n == 'albedo': albedo(); continue
    a = got[n] = alone() if n == 'alone' else denoise(run(n, LP, SPP, LIT, n))
    if STAGE == 'pass': np.save(npy(n), a.astype('f'))
if STAGE == 'pass': sys.stdout.flush(); os._exit(0)
if STAGE in ('finish', 'lights'): got = {n: np.load(npy(n)) for n in ALL[1:]}
save('light_base', enc(np.maximum(got['base'], got['alone']))); save('light_day', enc(np.maximum(got['day'], got['alone'])))
L = {g: got[g].mean(-1) for g in ALL[4:]}; first = [L[g] for g in ('sconce', 'desklamp', 'floorlamp')]; second = [L[g] + L['hearth'] / 3 for g in ('salt', 'mushroom', 'lava')]
save('light_each1', enc(np.stack(first, -1))); save('light_each2', enc(np.stack(second, -1)))      # every lamp alone, which the site fetches later
save('light_lamps', enc(np.stack([sum(first[:2]), L['fairy'], sum(second)], -1)));      # as the room starts: without the floor lamp
save('light_extra', enc(np.stack([got[g].mean(-1) for g in ('fill', 'neon', 'screen+tv')], -1)))
if STAGE == 'lights': log('combined'); sys.stdout.flush(); os._exit(0)

# ---- export: uv0 = baked atlas, uv1 = (object id, movement code), uv2 = place in the art atlas
import bmesh
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); before = sum(len(f.verts) - 2 for f in bm.faces); idl, anl = bm.loops.layers.uv['id'], bm.loops.layers.uv['anim']
for f in bm.faces:
    for lp in f.loops: lp[idl].uv.y = lp[anl].uv.x
bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(hidden)[0]], context='FACES'); log('triangles', before, '->', sum(len(f.verts) - 2 for f in bm.faces)); parts = []; mover = SP['pivots']
for i, (g, art, part) in enumerate(keys):
    b2 = bm.copy(); l2 = b2.faces.layers.int['key']; bmesh.ops.delete(b2, geom=[f for f in b2.faces if f[l2] != i], context='FACES')
    if not b2.faces: b2.free(); continue
    U = b2.loops.layers.uv; pic = U.new('pic')
    if art:
        for f in b2.faces:
            for lp in f.loops: lp[pic].uv = lp[U['img']].uv
    for n in ('img', 'anim') + (() if art else ('pic',)): U.remove(U[n])
    if part: bmesh.ops.translate(b2, vec=-Vector(mover[part]), verts=b2.verts)
    n = ('part_%s__%s' % (part, g) if part else g) + ('_art' if art else ''); m2 = me.copy(); b2.to_mesh(m2); b2.free(); m2.name = n; [m2.attributes.remove(m2.attributes[q]) for q in ('key', 'hidden')]; m2.uv_layers.active_index = 0; o = bpy.data.objects.new(n, m2); sc.collection.objects.link(o); parts.append(o)
    if part: o.location = mover[part]
for o in emit:
    b2 = bmesh.new(); b2.from_mesh(o.data)      # not uv_layers.remove, which Blender 4.1 now and then ignores
    for n in ('atlas', 'id', 'anim'): b2.loops.layers.uv.remove(b2.loops.layers.uv[n])
    b2.to_mesh(o.data); b2.free()
    o.hide_render = False
bpy.ops.object.select_all(action='DESELECT')
for o in emit + parts: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'room.glb'), export_format='GLB', use_selection=True, export_materials='NONE', export_draco_mesh_compression_enable=True, export_draco_position_quantization=14, export_draco_texcoord_quantization=14, export_draco_normal_quantization=10)
Y = lambda p: [round(v, 4) for v in (p[0], p[2], -p[1])]; out = {'window': SP['window'], 'walls': W, 'spots': {}}      # Blender is z-up, the website y-up
for k, v in SP['spots'].items():
    if 'c' in v: out[k] = {**v, 'c': Y(v['c'])}; continue
    a, b = Y(v['lo']), Y(v['hi']); out['spots'][k] = {'min': [min(p) for p in zip(a, b)], 'max': [max(p) for p in zip(a, b)], **({'cam': Y(v['cam']), 'look': Y(v['look'])} if v['cam'] else {})}
json.dump(out, open(os.path.join(OUT, 'room.json'), 'w')); log('exported', os.path.getsize(os.path.join(OUT, 'room.glb')) // 1024, 'KB', [o.name for o in parts + emit])
