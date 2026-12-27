import * as THREE from 'three';

const W = 512, H = 342;
const CODE = { x: 17, y: 53, w: 368, h: 270 }; // blank part of the code window
const CHAR = 5.4;
const TYPE_FPS = 24;

/** The Macintosh display: code types itself, the icons open pages once you are sitting in front of it. */
export default class MacScreen {
  constructor(desktop, code, info) {
    Object.assign(this, { desktop, code, info });
    this.canvas = Object.assign(document.createElement('canvas'), { width: W, height: H });
    this.ctx = this.canvas.getContext('2d');
    this.ctx.imageSmoothingEnabled = false;
    this.texture = new THREE.CanvasTexture(this.canvas);
    this.texture.flipY = false;
    this.texture.colorSpace = THREE.NoColorSpace;
    this.texture.anisotropy = 8;
    this.line = 34;
    this.char = 0;
    this.wait = 0;
    this.clock = 0;
    this.pointer = null;
    this.hover = null;
    this.active = false;
    this.draw();
  }

  get rows() { return Math.floor(CODE.h / this.info.lineHeight); }

  type(steps) {
    for (let i = 0; i < steps; i += 1) {
      if (this.wait > 0) { this.wait -= 1; continue; }
      if (this.char < this.info.chars[this.line]) this.char += 1;
      else {
        this.char = 0;
        this.line = (this.line + 1) % this.info.lines;
        this.wait = this.info.chars[this.line] === 0 ? 6 : 2;
      }
    }
  }

  update(dt) {
    this.clock += dt;
    const steps = Math.floor(this.clock * TYPE_FPS);
    if (!steps) return;
    this.clock -= steps / TYPE_FPS;
    this.type(Math.min(steps, 6));
    this.draw();
  }

  /** Icon under a texture coordinate, if any. */
  at({ x, y }) {
    const px = x * W, py = y * H;
    return Object.keys(this.info.icons).find((k) => { const [l, t, w, h] = this.info.icons[k]; return px >= l && px < l + w && py >= t && py < t + h; }) || null;
  }

  point(uv) {
    this.pointer = uv ? [Math.round(uv.x * W), Math.round(uv.y * H)] : null;
    this.hover = uv ? this.at(uv) : null;
    this.draw();
    return this.hover;
  }

  draw() {
    const { ctx, info, line } = this, lh = info.lineHeight;
    ctx.globalCompositeOperation = 'source-over';
    ctx.drawImage(this.desktop, 0, 0);
    // Finished lines above, the one being typed at the bottom. The listing wraps around.
    const shown = this.rows - 2;
    for (let i = 0; i <= shown; i += 1) {
      const n = (line - shown + i + info.lines) % info.lines, w = i === shown ? Math.round(this.char * CHAR) : CODE.w;
      if (w > 0) ctx.drawImage(this.code, 0, n * lh, w, lh, CODE.x, CODE.y + i * lh, w, lh);
    }
    ctx.fillStyle = '#000';
    ctx.fillRect(CODE.x + Math.round(this.char * CHAR) + 1, CODE.y + shown * lh + 1, 5, lh - 2);
    if (this.hover) {
      const [l, t, w, h] = info.icons[this.hover];
      ctx.globalCompositeOperation = 'difference';
      ctx.fillStyle = '#fff';
      ctx.fillRect(l, t, w, h);
      ctx.globalCompositeOperation = 'source-over';
    }
    if (this.pointer && this.active) {
      const [x, y] = this.pointer;
      ctx.beginPath();
      [[0, 0], [0, 16], [4, 12.5], [7, 19], [10, 17.5], [7, 11.5], [12, 11.5]].forEach(([a, b]) => ctx.lineTo(x + a, y + b));
      ctx.closePath();
      ctx.fillStyle = '#000';
      ctx.strokeStyle = '#fff';
      ctx.lineWidth = 2;
      ctx.stroke();
      ctx.fill();
    }
    this.texture.needsUpdate = true;
  }

  dispose() { this.texture.dispose(); }
}
