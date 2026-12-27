"""Compress a bake folder into public/room. Usage: python3 publish.py <bakedir>"""
import os, shutil, sys
from PIL import Image
src = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__)); dst = os.path.join(here, '..', '..', 'public', 'room'); os.makedirs(dst, exist_ok=True)
for n, q in (('albedo', 86), ('light_day', 90), ('light_night', 90), ('light_lamps', 95)): Image.open(os.path.join(src, n + '.png')).convert('RGB').save(os.path.join(dst, n + '.webp'), quality=q, method=5)
for n in ('city_day', 'city_night', 'screen_main', 'screen_laptop'): Image.open(os.path.join(here, 'art', n + '.png')).save(os.path.join(dst, n + '.webp'), quality=88)
shutil.copy(os.path.join(src, 'room.glb'), dst)
for f in sorted(os.listdir(dst)): print('%6d KB  %s' % (os.path.getsize(os.path.join(dst, f)) // 1024, f))
