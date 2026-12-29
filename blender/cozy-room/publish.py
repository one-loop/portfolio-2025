"""Compress a bake folder into public/room-cozy, with smaller textures for phones. Usage: python3 publish.py <bakedir>
python3 publish.py street    only the view from the window, which is not part of the bake
python3 publish.py sun <folder>    only the afternoon and early morning light, from bake_sun.py"""
import os, shutil, sys
from PIL import Image
from swap_art import squeeze
src = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__)); dst = os.path.join(here, '..', '..', 'public', 'room-cozy'); os.makedirs(dst, exist_ok=True)
def web(im, n, q, small=True):
    im.save(os.path.join(dst, n + '.webp'), quality=q, method=5)
    if small: im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(os.path.join(dst, n + '_sm.webp'), quality=q, method=5)
art = lambda n: Image.open(os.path.join(here, 'art', n + '.png'))
def suns(folder):
    for n in ('light_late', 'light_dawn'):
        if os.path.exists(os.path.join(folder, n + '.png')): web(Image.open(os.path.join(folder, n + '.png')).convert('RGB'), n, 86)
if src == 'sun': suns(sys.argv[2]); sys.exit()
for n in ('street', 'street_day', 'street_mask'): squeeze(art(n).convert('RGB'), os.path.join(dst, n), 30, 45)      # flat colours, and the comic look goes on top
if src == 'street': sys.exit()
squeeze(Image.open(os.path.join(src, 'albedo.png')).convert('RGB'), os.path.join(dst, 'albedo'))
for n, q in (('light_base', 88), ('light_day', 86), ('light_lamps', 90), ('light_extra', 88)): web(Image.open(os.path.join(src, n + '.png')).convert('RGB'), n, q)
suns(src)      # a bake on the cluster has them too
squeeze(art('atlas').convert('RGB'), os.path.join(dst, 'art')); web(art('globe').convert('RGB'), 'globe', 84)
for n in ('mac_desktop', 'mac_code', 'mac_font'): art(n).convert('RGB').save(os.path.join(dst, n + '.webp'), lossless=True, method=6)
for n in ('room.glb', 'room.json'): shutil.copy(os.path.join(src, n), dst)
shutil.copy(os.path.join(here, 'art', 'mac.json'), dst)
for n in ('city_dusk', 'screen_laptop'):      # pictures of the first version
    if os.path.exists(os.path.join(dst, n + '.webp')): os.remove(os.path.join(dst, n + '.webp'))
for f in sorted(os.listdir(dst)): print('%6d KB  %s' % (os.path.getsize(os.path.join(dst, f)) // 1024, f))
