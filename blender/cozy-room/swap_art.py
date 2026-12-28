"""Put pictures from art_src/pictures/<name>.webp over the drawn ones in art/atlas.png and publish it. No bake needed.
Names and sizes are in art/atlas.json. Usage: python3 swap_art.py"""
import glob, json, os
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); atlas = os.path.join(here, 'art', 'atlas.png'); PAD = 4
def paste():
    rects = json.load(open(os.path.join(here, 'art', 'atlas.json')))['rects']; im = Image.open(atlas).convert('RGB')
    for p in sorted(glob.glob(os.path.join(here, 'art_src', 'pictures', '*.webp'))):
        x, y, w, h = rects[os.path.splitext(os.path.basename(p))[0]]; pic = Image.open(p).convert('RGB')
        im.paste(pic.resize((w + 2 * PAD, h + 2 * PAD), Image.LANCZOS), (x - PAD, y - PAD))      # a margin, so neighbours do not bleed in
        im.paste(pic.resize((w, h), Image.LANCZOS), (x, y))
    im.save(atlas); return im
if __name__ == '__main__':
    im = paste(); dst = os.path.join(here, '..', '..', 'public', 'room-cozy')
    im.save(os.path.join(dst, 'art.webp'), quality=80, method=5); im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(os.path.join(dst, 'art_sm.webp'), quality=80, method=5)
