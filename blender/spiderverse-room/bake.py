"""Unwraps, bakes and exports the room.
Blender -b room.blend --python bake.py -- <albedo px> <light px> <samples> <outdir>
Albedo and lighting are baked separately, so the web shader can draw halftone and hatching from real light."""
import bpy, sys, os, time, numpy as np
A, LP, SPP, OUT = [f(x) for f, x in zip((int, int, int, str), sys.argv[sys.argv.index('--') + 1:])]
os.makedirs(OUT, exist_ok=True); sc = bpy.context.scene; T0 = time.time()
def log(*a): print('@@ %5.0fs' % (time.time() - T0), *a, flush=True)
def join(obs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1: bpy.ops.object.join()
    obs[0].name = obs[0].data.name = name; return obs[0]
groups = {}
for o in list(sc.objects):
    if o.type != 'MESH': continue
    if 'emit' in o: groups.setdefault(o['emit'], []).append(o); continue
    d = o.data.uv_layers['id'].data; uv = np.empty(len(d) * 2, 'f'); d.foreach_get('uv', uv); uv[1::2] = o['boost'] / 4; d.foreach_set('uv', uv); groups.setdefault('room', []).append(o)
emit = [join(v, k) for k, v in groups.items() if k != 'room']; room = join(groups['room'], 'room'); me = room.data; log('joined', len(me.polygons), 'faces')

# ---- unwrap: islands at true scale, multiplied by each object's importance
# Faces no allowed camera angle can see still matter for lighting, but only get a sliver of texture.
from mathutils import Vector, bvhtree
import math
cams = [Vector((.1 + R * math.sin(math.radians(a)) * math.cos(math.radians(e)), -.1 - R * math.cos(math.radians(a)) * math.cos(math.radians(e)), 1 + R * math.sin(math.radians(e)))) for R in (4.5, 11) for a in (0, 22, 45, 68, 90) for e in (0, 25, 60)]
tree = bvhtree.BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices for p in me.polygons]); hidden = np.ones(len(me.polygons), bool)
for p in me.polygons:
    n = p.normal; c = p.center; ds = [k for k in cams if (k - c).dot(n) > 0]
    if not ds: continue
    pts = [c] + ([c.lerp(me.vertices[v].co, .85) for v in p.vertices] if p.area > .0004 else [])
    if any(tree.ray_cast(q + n * .004, (k - q).normalized())[0] is None for q in pts for k in ds): hidden[p.index] = False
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
scale = (ids[1::2] * 4) * (np.where(hidden, .10, 1) * norm)[pid] * .1; uv = (uv.reshape(-1, 2) * scale[:, None]).astype('f').ravel(); me.uv_layers['atlas'].data.foreach_set('uv', uv)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, margin=float(os.environ.get('MARGIN', .0003))); bpy.ops.object.mode_set(mode='OBJECT')
me.uv_layers['atlas'].data.foreach_get('uv', uv); q = uv.reshape(-1, 2); ua = uvarea(q)
log('packed, coverage %.0f%% (visible %.0f%%)' % (ua.sum() * 100, ua[~hidden].sum() * 100), 'bounds', q.min(0), q.max(0), 'px/m %.0f' % (np.median((ua[~hidden] / np.maximum(warea[~hidden], 1e-12)) ** .5 / (ids[1::2] * 4)[st][~hidden]) * A))
if os.environ.get('PACKONLY'): sys.stdout.flush(); os._exit(0)

# ---- bake
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for d in p.devices: d.use = d.type == 'METAL'
sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'; sc.cycles.max_bounces = 5; sc.cycles.use_denoising = False
for o in emit: o.hide_render = True
def target(img):
    for m in me.materials:
        nt = m.node_tree; n = nt.nodes.get('BAKE') or nt.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'; n.image = img; nt.nodes.active = n
bg = sc.world.node_tree.nodes['Background']; bake = sc.render.bake; bake.margin_type = 'EXTEND'; bake.use_clear = True
def run(name, px, spp, filt, group=None, world=None, isfloat=True):
    img = bpy.data.images.new(name, px, px, float_buffer=isfloat, alpha=False); img.colorspace_settings.name = 'Linear' if isfloat else 'sRGB'; target(img)
    for o in sc.objects:
        if o.type == 'LIGHT': o.hide_render = o['group'] != group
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
al = run('albedo', A, 6, {'COLOR'}, isfloat=False); al.filepath_raw = os.path.join(OUT, 'albedo.png'); al.file_format = 'PNG'; al.save()
save('light_day', enc(denoise(run('day', LP, SPP, LIT, 'day', ((.62, .66, 1), .55)))))
save('light_night', enc(denoise(run('night', LP, SPP, LIT, 'night', ((.16, .10, .42), .30)))))
save('light_lamps', enc(np.stack([denoise(run(g, LP, SPP, LIT, g)).mean(-1) for g in ('lamp', 'screen', 'warm')], -1)))

# ---- export
me.uv_layers.remove(me.uv_layers['img'])
for o in emit:
    for n in ('atlas', 'id'): o.data.uv_layers.remove(o.data.uv_layers[n])
    o.hide_render = False
bpy.ops.object.select_all(action='DESELECT')
for o in emit + [room]: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'room.glb'), export_format='GLB', use_selection=True, export_materials='NONE', export_draco_mesh_compression_enable=True, export_draco_position_quantization=14, export_draco_texcoord_quantization=14, export_draco_normal_quantization=10)
log('exported', os.path.getsize(os.path.join(OUT, 'room.glb')) // 1024, 'KB')
