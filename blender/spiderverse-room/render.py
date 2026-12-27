"""Preview render: Blender -b room.blend --python render.py -- mode out.png view|- [mode out.png view|- ...]"""
import bpy, sys
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; sc = bpy.context.scene
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for d in p.devices: d.use = d.type == 'METAL'
sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5
sc.render.resolution_x, sc.render.resolution_y = 1120, 840; sc.view_settings.view_transform = 'Standard'
def job(mode, out, view):
    on = {'day': ['day'], 'night': ['night', 'lamp', 'screen', 'warm']}[mode]; tint = {'lamp': (1, .55, .22), 'screen': (.25, .75, 1), 'warm': (1, .52, .2)}
    for o in sc.objects:
        if o.type == 'LIGHT':
            o.hide_render = o['group'] not in on
            if o['group'] in tint: o.data.color = tint[o['group']]
        if o.get('emit') == 'city': o.visible_shadow = o.visible_diffuse = False
    bg = sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (.62, .66, 1, 1) if mode == 'day' else (.16, .10, .42, 1); bg.inputs[1].default_value = .55 if mode == 'day' else .30
    if view:
        v = list(map(float, view.split(','))); c = sc.camera; c.location = v[:3]; c.data.lens = v[6]; c.rotation_euler = (Vector(v[3:6]) - c.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = out; bpy.ops.render.render(write_still=True)
for i in range(0, len(a), 3): job(a[i], a[i + 1], None if a[i + 2] == '-' else a[i + 2])
