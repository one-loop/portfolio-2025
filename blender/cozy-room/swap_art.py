"""Put pictures from art_src/pictures/<name>.webp over the drawn ones in art/atlas.png and publish it. No bake needed.
Names and sizes are in art/atlas.json. Usage: python3 swap_art.py"""
import glob, json, os, shutil, subprocess, tempfile
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); atlas = os.path.join(here, 'art', 'atlas.png'); PAD = 4
def squeeze(im, path, q=62, q_small=70):
    """Save the biggest pictures (art, albedo and the view from the window) small, plus a half-size _sm for phones. cwebp's sharp_yuv keeps lettering and coloured edges
    crisp at a much lower quality; Pillow cannot do that, so without cwebp (brew install webp) the files come out bigger."""
    for p, i, q in ((path + '.webp', im, q), (path + '_sm.webp', im.resize((im.width // 2, im.height // 2), Image.LANCZOS), q_small)):
        if not shutil.which('cwebp'): print('no cwebp, so', os.path.basename(p), 'will be bigger'); i.save(p, quality=80, method=6); continue
        with tempfile.TemporaryDirectory() as t: i.save(t + '/i.png', compress_level=1); subprocess.run(['cwebp', '-quiet', '-m', '6', '-sharp_yuv', '-q', str(q), t + '/i.png', '-o', p], check=True)
def paste():
    rects = json.load(open(os.path.join(here, 'art', 'atlas.json')))['rects']; im = Image.open(atlas).convert('RGB')
    for p in sorted(glob.glob(os.path.join(here, 'art_src', 'pictures', '*.webp'))):
        x, y, w, h = rects[os.path.splitext(os.path.basename(p))[0]]; pic = Image.open(p).convert('RGBA'); pic = Image.alpha_composite(Image.new('RGBA', pic.size, 'white'), pic).convert('RGB')
        im.paste(pic.resize((w + 2 * PAD, h + 2 * PAD), Image.LANCZOS), (x - PAD, y - PAD))      # a margin, so neighbours do not bleed in
        im.paste(pic.resize((w, h), Image.LANCZOS), (x, y))
    im.save(atlas); return im
if __name__ == '__main__':
    im = paste(); dst = os.path.join(here, '..', '..', 'public', 'room-cozy')
    squeeze(im, os.path.join(dst, 'art'))
