"""Preview renders with view-blocking walls hidden from the camera only.
[DAY=1] Blender -b room.blend --python render.py -- <scale> out.png "x,y,z,tx,ty,tz,fov" [out.png view ...]"""
import bpy, os, sys, json, math; DAY = bool(os.environ.get('DAY'))      # DAY=1: afternoon sun instead of dusk
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; sc = bpy.context.scene; W = json.loads(sc['walls'])
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for d in p.devices: d.use = d.type == 'METAL'
sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = int(1600 * float(a[0])); sc.render.resolution_y = int(900 * float(a[0]))
tint = {'fill': (.30, .40, 1), 'lamps': (1, .62, .22), 'fairy': (1, .45, .16), 'bedside': (1, .36, .18), 'neon': (1, .16, .50), 'screen': (.7, .85, 1), 'tv': (1, .72, .3)}
for o in sc.objects:
    if o.type == 'LIGHT' and o['group'] in tint: o.data.color = tint[o['group']]
    if o.type == 'LIGHT': o.hide_render = (o['group'] == 'day') != DAY and not (DAY and o['group'] == 'fill')
    if 'emit' in o: o.visible_diffuse = o.visible_shadow = False
def hidden(c): h = {k for k in 'NESW' if c.x * W[k][0] + c.y * W[k][1] > W[k][2] + .05}; return h | ({'C'} if c.z > W['C'][0] + W['C'][1] * (max(W['C'][2], min(W['C'][3], c.x)) - W['C'][2]) else set())
for i in range(1, len(a), 2):
    v = list(map(float, a[i + 1].split(','))); c = sc.camera; c.location = v[:3]; c.data.sensor_fit = 'VERTICAL'; c.data.angle = math.radians(v[6]); c.rotation_euler = (Vector(v[3:6]) - c.location).to_track_quat('-Z', 'Y').to_euler(); h = hidden(c.location)
    for o in sc.objects:
        if o.type == 'MESH': o.visible_camera = o['grp'] not in h
    sc.render.filepath = a[i]; bpy.ops.render.render(write_still=True)
