"""Bakes the low sun of a lazy afternoon (late) or an early morning (dawn) onto the room that is already on the website, without unwrapping it again.
Blender -b room.blend --python bake_sun.py -- <late or dawn> <light px> <samples> <outdir>      then python3 publish.py sun <outdir>
Run it for both after every full bake (hpc/bake.sh does so, with SITE=<folder of the bake>), from the same room.blend: the published model says where each surface sits in the light map, room.blend adds what
only casts shadows. Writes light_late.png or light_dawn.png, brightness only. Red: sun that comes straight in, green: sun that bounced, blue: glow of the window."""
import bpy, sys, os, time, math, json, random, numpy as np
from mathutils import Vector, kdtree
LINEAR = 'Linear Rec.709' if bpy.app.version >= (4, 0, 0) else 'Linear'
def picture(n): return next(p for p in (os.path.join(SITE, n + e) for e in ('.webp', '.png')) if os.path.exists(p))
HOUR, LP, SPP, OUT = [f(x) for f, x in zip((str, int, int, str), sys.argv[sys.argv.index('--') + 1:])]
SUN = {'late': (.20, -1, -.45), 'dawn': (-.26, -1, -.42)}[HOUR]   # onto the rug, or onto the bed, the cat and the plant
SITE = os.environ.get('SITE') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'room-cozy'); os.makedirs(OUT, exist_ok=True); sc = bpy.context.scene; T0 = time.time()
def log(*a): print('@@ %5.0fs' % (time.time() - T0), *a, flush=True)
old = [o for o in sc.objects if o.type == 'MESH']; WX0, WX1, WZ0, WZ1 = json.loads(sc['spots'])['window']; Y1 = json.loads(sc['walls'])['N'][2]
for o in list(sc.objects):
    if o.type == 'LIGHT': bpy.data.objects.remove(o)

# ---- the published room, coloured with its own textures so that bounced light is right
bpy.ops.import_scene.gltf(filepath=os.path.join(SITE, 'room.glb')); new = [o for o in sc.objects if o.type == 'MESH' and o not in old]; room = []
def paint(name, file, layer):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = layer; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(picture(file)); d = nt.nodes.new('ShaderNodeBsdfDiffuse'); o = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(u.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], d.inputs[0]); nt.links.new(d.outputs[0], o.inputs[0]); return m
wall, print_ = paint('low', 'albedo', 'UVMap'), paint('low_art', 'art', 'UVMap.002')
for o in new:
    kind = o.name.split('__')[0] if '__' in o.name else ''
    if kind and not kind.startswith('part_'): bpy.data.objects.remove(o); continue      # lamps, screens and panes give no shadow
    o.data.materials.clear(); o.data.materials.append(print_ if o.name.split('.')[0].endswith('_art') else wall); room.append(o)
bpy.context.view_layer.update()

# ---- faces of room.blend that are in the published room already would lie exactly on top of it
def corners(o): me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); i = np.empty(n * 3, 'i'); me.loop_triangles.foreach_get('vertices', i); c = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', c); M = np.array(o.matrix_world); return (c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])[i].reshape(n, 3, 3)
mids = np.concatenate([corners(o).mean(1) for o in room]); tree = kdtree.KDTree(len(mids)); [tree.insert(p, i) for i, p in enumerate(mids)]; tree.balance(); hit = np.zeros(len(mids), bool); kept = 0
import bmesh
for o in old:
    if 'emit' in o or 'proxy' in o or not len(o.data.polygons): o.hide_render = True; continue
    c = corners(o).mean(1); own = np.empty(len(c), 'i'); o.data.loop_triangles.foreach_get('polygon_index', own); gone = set()
    for p, f in zip(c, own):
        _, i, d = tree.find(p)
        if d < .0012: hit[i] = True; gone.add(f)
    b = bmesh.new(); b.from_mesh(o.data); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[int(i)] for i in gone], context='FACES'); kept += len(b.faces); me = o.data.copy(); b.to_mesh(me); b.free(); o.data = me; o.hide_render = not len(me.polygons)
log('published triangles', len(mids), 'found in room.blend %.1f%%' % (hit.mean() * 100), 'extra faces for shadows', kept); assert hit.mean() > .97, 'room.blend is not the one that was published'
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in room]; bpy.context.view_layer.objects.active = room[0]; bpy.ops.object.make_single_user(object=True, obdata=True); bpy.ops.object.join(); room = bpy.context.view_layer.objects.active; room.data.uv_layers.active = room.data.uv_layers['UVMap']; room.data.uv_layers['UVMap'].active_render = True

# ---- light
def light(name, kind, loc, energy, size, aim, sy=None):
    l = bpy.data.lights.new(name, kind); l.energy = energy; o = bpy.data.objects.new(name, l); o.location = loc; o.rotation_euler = Vector(aim).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
    if kind == 'SUN': l.angle = size
    else: l.shape = 'RECTANGLE'; l.size = size; l.size_y = sy
    return o
sun = light('low_sun', 'SUN', (0, 4, 5), 4, .014, SUN); glow = light('low_glow', 'AREA', ((WX0 + WX1) / 2, Y1 - .03, (WZ0 + WZ1) / 2), 26, WX1 - WX0 - .1, (0, -1, -.15), WZ1 - WZ0 - .1)
# a few boughs of the tree outside, high in the window, dapple the sunlight
rn = random.Random(5); b = bmesh.new(); s = Vector(SUN).normalized(); side = s.cross(Vector((0, 0, 1))).normalized(); up = side.cross(s)
for x, z, r, n in ((-.95, 1.98, .26, 34), (.52, 1.90, .24, 30), (-.25, 2.06, .20, 18), (.62, 1.34, .13, 9), (-1.05, 1.40, .12, 8)):
    for _ in range(n):
        c = Vector((x, Y1, z)) - s * 1.5 + side * rn.gauss(0, r * .55) + up * rn.gauss(0, r * .5); a = rn.uniform(0, 6.28); l = rn.uniform(.05, .08); d = side * math.cos(a) + up * math.sin(a); q = side * -math.sin(a) + up * math.cos(a)
        b.faces.new([b.verts.new(c + d * l * u + q * l * v) for u, v in ((-1, 0), (-.3, .42), (.4, .34), (1, 0), (.4, -.34), (-.3, -.42))])
me = bpy.data.meshes.new('boughs'); b.to_mesh(me); b.free(); sc.collection.objects.link(bpy.data.objects.new('boughs', me))

p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = os.environ.get('DEVICE', 'METAL' if sys.platform == 'darwin' else 'OPTIX'); p.get_devices()
for d in p.devices: d.use = d.type == p.compute_device_type
sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'; sc.cycles.max_bounces = 5; sc.cycles.use_denoising = False; sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0; bake = sc.render.bake; bake.margin_type = 'EXTEND'; bake.use_clear = True; bake.margin = max(3, LP // 512)
def run(name, on, parts, spp):
    img = bpy.data.images.new(name, LP, LP, float_buffer=True, alpha=False); img.colorspace_settings.name = LINEAR
    for m in (wall, print_): n = m.node_tree.nodes.get('BAKE') or m.node_tree.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'; n.image = img; m.node_tree.nodes.active = n
    for o in (sun, glow): o.hide_render = o != on
    sc.cycles.samples = spp; bpy.ops.object.select_all(action='DESELECT'); room.select_set(True); bpy.context.view_layer.objects.active = room; bpy.ops.object.bake(type='DIFFUSE', pass_filter=parts); path = os.path.join(OUT, name + '.exr'); img.filepath_raw = path; img.file_format = 'OPEN_EXR'; img.save(); log('baked', name)
    sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear(); i = nt.nodes.new('CompositorNodeImage'); i.image = bpy.data.images.load(path); d = nt.nodes.new('CompositorNodeDenoise'); d.use_hdr = True; c = nt.nodes.new('CompositorNodeComposite'); nt.links.new(i.outputs[0], d.inputs[0]); nt.links.new(d.outputs[0], c.inputs[0])
    sc.render.resolution_x = sc.render.resolution_y = LP; sc.render.resolution_percentage = 100; out = path.replace('.exr', '_dn.exr'); sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
    r = bpy.data.images.load(out); a = np.empty(len(r.pixels), 'f'); r.pixels.foreach_get(a); a = a.reshape(LP, LP, -1)[..., :3].mean(-1); os.remove(path); os.remove(out); log('denoised', name, 'max %.2f p99 %.2f p50 %.3f' % (a.max(), np.percentile(a, 99), np.median(a))); return a
BOTH = {'DIRECT', 'INDIRECT'}; direct = run('low_direct', sun, {'DIRECT'}, SPP); bounce = np.maximum(run('low_all', sun, BOTH, SPP * 2) - direct, 0)      # Blender 3.4 bakes nothing for INDIRECT alone
log('bounce p50 %.4f p99 %.3f' % (np.median(bounce), np.percentile(bounce, 99))); light_ = np.stack([direct, bounce, run('low_window', glow, BOTH, SPP)], -1)
out = np.ones((LP, LP, 4), 'f'); out[..., :3] = np.sqrt(np.clip(light_ / 4, 0, 1)); im = bpy.data.images.new('light_' + HOUR, LP, LP, alpha=False); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(out.ravel()); im.filepath_raw = os.path.join(OUT, 'light_%s.png' % HOUR); im.file_format = 'PNG'; im.save(); log('done')
