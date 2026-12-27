"""Compress a bake folder into public/room-cozy, with smaller textures for phones. Usage: python3 publish.py <bakedir>"""
import os, shutil, sys
from PIL import Image
src = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__)); dst = os.path.join(here, '..', '..', 'public', 'room-cozy'); os.makedirs(dst, exist_ok=True)
for n, q in (('albedo', 84), ('light_base', 88), ('light_lamps', 90)):
    im = Image.open(os.path.join(src, n + '.png')).convert('RGB'); im.save(os.path.join(dst, n + '.webp'), quality=q, method=5); im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(os.path.join(dst, n + '_sm.webp'), quality=q, method=5)
for n in ('city_dusk', 'screen_laptop'): Image.open(os.path.join(here, 'art', n + '.png')).save(os.path.join(dst, n + '.webp'), quality=86, method=5)
shutil.copy(os.path.join(src, 'room.glb'), dst)
for f in sorted(os.listdir(dst)): print('%6d KB  %s' % (os.path.getsize(os.path.join(dst, f)) // 1024, f))
