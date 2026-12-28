import * as THREE from 'three';

const CW = 512, CH = 614; // one polaroid on the canvas

/** "New York NY, United States" -> "New York" */
export const shortPlace = (location) => location.replace(/[^\p{L}\p{M}\s,.'’-]/gu, '').split(',')[0].replace(/\s+[A-Z]{2}$/, '').trim();

const load = (src) => new Promise((resolve, reject) => { const i = new Image(); i.onload = () => resolve(i); i.onerror = () => reject(new Error(`Could not load ${src}`)); i.src = src; });
/** A small copy of a picture, or the original when that is not available. */
export const loadSmall = (src) => load(`/_next/image?url=${encodeURIComponent(src)}&w=640&q=75`).catch(() => load(src));
export const loadPhoto = (filename) => loadSmall(`/gallery/${encodeURIComponent(filename)}`);

/** Cuts the polaroids out of the wall's artwork and gives them a picture of their own, so they can show real photos. */
export default class Polaroids {
  constructor(source, { size, rect, order }, material) {
    this.canvas = document.createElement('canvas');
    this.canvas.width = CW * order.length;
    this.canvas.height = CH;
    this.texture = new THREE.CanvasTexture(this.canvas);
    Object.assign(this.texture, { flipY: false, colorSpace: THREE.NoColorSpace, anisotropy: 4 });

    const { geometry } = source, uv = geometry.attributes.uv2.clone(), index = geometry.index.array, [x, y, w, h] = rect, cell = w / 4;
    const at = (i) => [(uv.getX(i) * size[0] - x) / cell, (uv.getY(i) * size[1] - y) / h]; // which polaroid, and where on it
    const ours = (i) => { const [u, v] = at(i); return u > 0 && u < 4 && v > 0 && v < 1; };
    const mine = [], rest = [];
    for (let i = 0; i < index.length; i += 3) (ours(index[i]) && ours(index[i + 1]) && ours(index[i + 2]) ? mine : rest).push(index[i], index[i + 1], index[i + 2]);
    for (const i of new Set(mine)) { const [u, v] = at(i), k = Math.floor(u); uv.setXY(i, (order.indexOf(k) + u - k) / order.length, v); }
    geometry.setIndex(rest);
    const cut = new THREE.BufferGeometry();
    for (const name in geometry.attributes) cut.setAttribute(name, name === 'uv2' ? uv : geometry.attributes[name]);
    cut.setIndex(mine);
    this.mesh = new THREE.Mesh(cut, material(this.texture));
    this.mesh.frustumCulled = false;
    this.mesh.matrixAutoUpdate = false;
    this.mesh.matrix.copy(source.matrix);
    this.mesh.visible = source.visible;
    source.parent.add(this.mesh);
    this.mesh.updateMatrixWorld(true);
  }

  draw(images, places) {
    const g = this.canvas.getContext('2d'), font = `${getComputedStyle(document.body).getPropertyValue('--font-shadows-into-light') || ''}`.trim();
    images.forEach((image, i) => {
      const x = i * CW, px = x + 40, py = 40, pw = CW - 80, ph = 424;
      g.fillStyle = '#fbf8ef';
      g.fillRect(x, 0, CW, CH);
      // fill the square window, keeping a little more of the top of upright photos
      const scale = Math.max(pw / image.width, ph / image.height), sw = pw / scale, sh = ph / scale;
      const crop = [image, (image.width - sw) / 2, (image.height - sh) * 0.4, sw, sh, px, py, pw, ph];
      g.drawImage(...crop);
      g.globalCompositeOperation = 'multiply'; // the wall lamp is strong, so print the photo darker
      g.globalAlpha = 0.6;
      g.drawImage(...crop);
      g.globalCompositeOperation = 'source-over';
      g.globalAlpha = 1;
      g.fillStyle = '#3a3560';
      g.textAlign = 'center';
      g.textBaseline = 'middle';
      let s = 68;
      do { s -= 2; g.font = `${s}px ${font ? `${font}, ` : ''}cursive`; } while (g.measureText(places[i]).width > pw && s > 24);
      g.fillText(places[i], x + CW / 2, 540, pw);
    });
    this.texture.needsUpdate = true;
  }

  dispose() { this.texture.dispose(); }
}
