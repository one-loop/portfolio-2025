// Drawing in black and white, for the Macintosh screen.

/** Writes with the letters in mac_font.webp, so the text has the same pixels on every computer. */
export class Pen {
  constructor(image, { letters, widths, space }) {
    this.space = space;
    this.height = image.height;
    this.sheet = Object.assign(document.createElement('canvas'), { width: image.width, height: image.height });
    const g = this.sheet.getContext('2d', { willReadFrequently: true });
    g.drawImage(image, 0, 0);
    const ink = g.getImageData(0, 0, image.width, image.height); // black on nothing instead of black on white
    for (let i = 0; i < ink.data.length; i += 4) { ink.data[i + 3] = 255 - ink.data[i]; ink.data[i] = ink.data[i + 1] = ink.data[i + 2] = 0; }
    g.putImageData(ink, 0, 0);
    this.glyphs = {};
    let left = 0;
    [...letters].forEach((letter, i) => { this.glyphs[letter] = [left, widths[i]]; left += widths[i] + 2; });
  }

  /** Only letters the font has: accents go, other dashes and quotes become the ones it knows. */
  clean(text) {
    return [...text.replace(/[‘`]/g, '’').replace(/[“”]/g, '"').replace(/–/g, '-').normalize('NFD')].filter((c) => c === ' ' || this.glyphs[c]).join('').replace(/ +/g, ' ').trim();
  }

  measure(text, bold) { let w = 0; for (const c of text) w += c === ' ' ? this.space : this.glyphs[c][1] + (bold ? 1 : 0); return w; }

  write(g, text, x, y, bold) {
    let at = Math.round(x);
    for (const c of text) {
      if (c === ' ') { at += this.space; continue; }
      const [left, w] = this.glyphs[c];
      g.drawImage(this.sheet, left, 0, w + 2, this.height, at - 1, y, w + 2, this.height);
      if (bold) { g.drawImage(this.sheet, left, 0, w + 2, this.height, at, y, w + 2, this.height); at += 1; } // twice, one pixel apart, is how the Mac made bold
      at += w;
    }
  }

  /** Breaks text into lines. Text that does not fit ends in an ellipsis. */
  wrap(text, width, { bold, most = 99 } = {}) {
    const lines = [];
    let line = '';
    for (const word of this.clean(text).split(' ')) {
      const longer = line ? `${line} ${word}` : word;
      if (line && this.measure(longer, bold) > width) { lines.push(line); line = word; } else line = longer;
    }
    lines.push(line);
    if (lines.length <= most) return lines;
    const kept = lines.slice(0, most);
    let last = kept[most - 1];
    while (last.includes(' ') && this.measure(`${last}…`, bold) > width) last = last.slice(0, last.lastIndexOf(' '));
    kept[most - 1] = `${last.replace(/[.,;:]$/, '')}…`;
    return kept;
  }
}

/** A photo in black and white dots, with the method Bill Atkinson came up with for the first Mac. */
export function dither(image, w, h, { top = 0.4 } = {}) {
  const canvas = Object.assign(document.createElement('canvas'), { width: w, height: h });
  const g = canvas.getContext('2d', { willReadFrequently: true }), scale = Math.max(w / image.width, h / image.height), sw = w / scale, sh = h / scale;
  g.fillStyle = '#fff';
  g.fillRect(0, 0, w, h);
  g.imageSmoothingQuality = 'high';
  g.drawImage(image, (image.width - sw) / 2, (image.height - sh) * top, sw, sh, 0, 0, w, h);
  const picture = g.getImageData(0, 0, w, h), { data } = picture, grey = new Float32Array(w * h);
  for (let i = 0; i < grey.length; i += 1) grey[i] = data[i * 4] * 0.3 + data[i * 4 + 1] * 0.59 + data[i * 4 + 2] * 0.11;
  const sorted = Float32Array.from(grey).sort(), dark = sorted[Math.floor(grey.length * 0.03)], range = Math.max(40, sorted[Math.floor(grey.length * 0.97)] - dark);
  for (let i = 0; i < grey.length; i += 1) grey[i] = ((grey[i] - dark) / range) * 255;
  for (let y = 0; y < h; y += 1) {
    for (let x = 0; x < w; x += 1) {
      const i = y * w + x, white = grey[i] > 127 ? 255 : 0, rest = (grey[i] - white) / 8;
      for (const [dx, dy] of [[1, 0], [2, 0], [-1, 1], [0, 1], [1, 1], [0, 2]]) if (x + dx >= 0 && x + dx < w && y + dy < h) grey[i + dy * w + dx] += rest;
      data[i * 4] = data[i * 4 + 1] = data[i * 4 + 2] = white;
      data[i * 4 + 3] = 255;
    }
  }
  g.putImageData(picture, 0, 0);
  return canvas;
}
