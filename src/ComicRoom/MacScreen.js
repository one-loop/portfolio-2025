import * as THREE from 'three';
import APPS from './macApps';
import { dither, Pen } from './macPaint';
import { loadSmall } from './Polaroids';

const W = 512, H = 342;
const CODE = { x: 17, y: 53, w: 368, h: 270 }; // blank part of the code window
const CHAR = 5.4;
const TYPE_FPS = 24;
const WINDOW = [11, 31, 392, 296]; // apps open over the code
const OPENING = 4; // pictures of the frame growing out of the icon
const LINE = 20;

/** The Macintosh display: code types itself, and the icons open small apps once you are sitting in front of it. */
export default class MacScreen {
  constructor(desktop, code, font, info, changed) {
    Object.assign(this, { desktop, code, info, changed });
    this.canvas = Object.assign(document.createElement('canvas'), { width: W, height: H });
    this.ctx = this.canvas.getContext('2d');
    this.ctx.imageSmoothingEnabled = false;
    this.pen = new Pen(font, info.font);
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
    this.app = null;
    this.opening = 0;
    this.states = {}; // where you were in each app
    this.pictures = {};
    this.tools = this.toolbox();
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
    if (this.opening) { this.opening -= 1; this.draw(); if (!this.opening) this.changed(); return; }
    if (this.app) return; // nobody is typing now
    this.clock += dt;
    const steps = Math.floor(this.clock * TYPE_FPS);
    if (!steps) return;
    this.clock -= steps / TYPE_FPS;
    this.type(Math.min(steps, 6));
    this.draw();
  }

  // ------------------------------------------------------------ apps
  open(name) {
    if (this.app === name) return;
    this.app = name;
    this.words = [];
    this.opening = this.still ? 0 : OPENING;
    this.refresh();
  }

  close() { this.app = null; this.opening = 0; this.refresh(); }

  leave() {
    this.active = false;
    this.pointer = this.hover = null;
    this.close();
  }

  refresh() { this.draw(); this.changed(); }

  /** Presses what is under the pointer. Returns an address when that leads to another page. */
  press(id) {
    const target = this.targets.find((t) => t.id === id);
    if (!target) return null;
    if (target.href) return target.href;
    target.act();
    this.refresh();
    return null;
  }

  /** Everything on the screen in words, for people who cannot see or point at it. */
  view() { return { app: this.app, text: this.app ? this.words.join(' ') : '', targets: this.targets.map(({ id, say, href }) => ({ id, say, href })) }; }

  /** What the apps draw with. Text and buttons also end up in view(). */
  toolbox() {
    const { ctx, pen } = this;
    const target = (id, say, box, does) => this.targets.push({ id, say, box, ...does });
    return {
      refresh: () => this.refresh(),
      line: (x, y, w) => { ctx.fillStyle = '#000'; ctx.fillRect(x, y, w, 1); },
      frame: (x, y, w, h) => { ctx.fillStyle = '#000'; ctx.fillRect(x - 1, y - 1, w + 2, h + 2); ctx.fillStyle = '#fff'; ctx.fillRect(x, y, w, h); },
      /** Returns where the next line goes. */
      text: (text, x, y, { bold, centre, width = W, most } = {}) => {
        const lines = pen.wrap(text, width, { bold, most });
        lines.forEach((l, i) => pen.write(ctx, l, centre ? x - pen.measure(l, bold) / 2 : x, y + i * LINE, bold));
        this.words.push(lines.join(' '));
        return y + lines.length * LINE;
      },
      /** A whole photo with a thin frame, as large as fits in the space. */
      picture: (src, x, y, w, h, { load = loadSmall, top } = {}) => {
        const key = `${src} ${w} ${h}`, photo = this.pictures[key];
        if (photo) {
          const l = x + Math.round((w - photo.width) / 2), t = top ? y : y + Math.round((h - photo.height) / 2);
          this.tools.frame(l, t, photo.width, photo.height);
          ctx.drawImage(photo, l, t);
        } else if (this.pictures[key] === undefined) {
          this.pictures[key] = null;
          load(src).then((image) => {
            const scale = Math.min(w / image.width, h / image.height);
            this.pictures[key] = dither(image, Math.round(image.width * scale), Math.round(image.height * scale));
            this.refresh();
          }).catch((e) => console.error(e));
        }
      },
      /** `x` is the left side, or the right side for the one that leads to the full page, which has a heavy edge like every default button on a Mac. */
      button: (id, label, x, y, width, { say, left, ...does }) => {
        const main = !!does.href && !left, w = width || pen.measure(label, true) + 24, l = main ? x - w : x;
        const box = (grow, r, fill) => { ctx.beginPath(); ctx[ctx.roundRect ? 'roundRect' : 'rect'](l - grow, y - grow, w + grow * 2, 26 + grow * 2, r); ctx.fillStyle = fill; ctx.fill(); };
        if (main) { box(4, 10, '#000'); box(1, 7, '#fff'); }
        box(0, 6, '#000');
        box(-1, 5, '#fff');
        if (label === '<' || label === '>') {
          const way = label === '<' ? -1 : 1, c = l + w / 2;
          ctx.fillStyle = '#000';
          for (let i = 0; i < 7; i += 1) ctx.fillRect(way > 0 ? c - 3 + i : c + 2 - i, y + 6 + i, 1, 14 - i * 2);
        } else pen.write(ctx, label, l + (w - pen.measure(label, main)) / 2, y + 3, main);
        target(id, say || label, [l, y, w, 26], does);
      },
      /** A document with its name beside it. */
      file: (id, name, x, y, w, h, act) => {
        ctx.fillStyle = '#000';
        ctx.fillRect(x + 6, y + 6, 22, 30);
        ctx.fillStyle = '#fff';
        ctx.fillRect(x + 7, y + 7, 20, 28);
        ctx.fillStyle = '#000';
        ctx.beginPath();
        ctx.rect(x + 20, y + 6, 1, 8); ctx.rect(x + 20, y + 13, 8, 1);
        for (let i = 18; i < 32; i += 4) ctx.rect(x + 10, y + i, i === 30 ? 8 : 14, 1);
        ctx.fill();
        pen.write(ctx, pen.clean(name), x + 32, y + 11);
        target(id, name, [x, y, w, h], { act });
      },
    };
  }

  // ------------------------------------------------------------ pointing
  /** What is under a texture coordinate, if anything. Small things can be missed by a few pixels, which fingers need. */
  at({ x, y }) {
    const px = x * W, py = y * H;
    let best = null, near = 7;
    for (const { id, box: [l, t, w, h] } of this.targets) {
      const d = Math.max(l - px, px - l - w, t - py, py - t - h);
      if (d < near) { near = d; best = id; }
    }
    return best;
  }

  point(uv) {
    this.pointer = uv ? [Math.round(uv.x * W), Math.round(uv.y * H)] : null;
    this.hover = uv ? this.at(uv) : null;
    this.draw();
    return this.hover;
  }

  /** The same, for people using the keyboard. */
  highlight(id) { this.hover = id; this.draw(); }

  // ------------------------------------------------------------ drawing
  drawCode() {
    const { ctx, info, line } = this, lh = info.lineHeight;
    // Finished lines above, the one being typed at the bottom. The listing wraps around.
    const shown = this.rows - 2;
    for (let i = 0; i <= shown; i += 1) {
      const n = (line - shown + i + info.lines) % info.lines, w = i === shown ? Math.round(this.char * CHAR) : CODE.w;
      if (w > 0) ctx.drawImage(this.code, 0, n * lh, w, lh, CODE.x, CODE.y + i * lh, w, lh);
    }
    ctx.fillStyle = '#000';
    ctx.fillRect(CODE.x + Math.round(this.char * CHAR) + 1, CODE.y + shown * lh + 1, 5, lh - 2);
  }

  drawApp() {
    const { ctx, pen } = this, app = APPS[this.app], [x, y, w, h] = WINDOW;
    ctx.fillStyle = '#000';
    ctx.fillRect(x + 2, y + 2, w, h);
    this.tools.frame(x + 1, y + 1, w - 2, h - 2);
    ctx.fillStyle = '#000';
    for (let i = 4; i < 16; i += 2) ctx.fillRect(x + 3, y + i, w - 6, 1);
    ctx.fillRect(x, y + 19, w, 1);
    const wide = pen.measure(app.title, true) + 16;
    ctx.fillStyle = '#fff';
    ctx.fillRect(Math.round(x + (w - wide) / 2), y + 1, wide, 18);
    ctx.fillRect(x + 9, y + 2, 15, 16);
    this.tools.frame(x + 12, y + 5, 9, 9);
    pen.write(ctx, app.title, x + (w - wide) / 2 + 8, y, true);
    this.targets.push({ id: 'close', say: `Close ${app.title}`, box: [x + 9, y + 2, 15, 15], act: () => this.close() });
    app.draw(this.tools, (this.states[this.app] ??= {}));
  }

  draw() {
    const { ctx, info } = this;
    this.targets = Object.entries(info.icons).map(([name, box]) => ({ id: name, say: name, box, act: () => this.open(name) }));
    this.words = [];
    ctx.globalCompositeOperation = 'source-over';
    ctx.drawImage(this.desktop, 0, 0);
    if (this.app && !this.opening) this.drawApp(); else this.drawCode();
    if (this.opening) {
      const from = info.icons[this.app], t = 1 - this.opening / (OPENING + 1), [x, y, w, h] = from.map((v, i) => Math.round(v + (WINDOW[i] - v) * t));
      ctx.globalCompositeOperation = 'difference';
      ctx.fillStyle = '#fff';
      for (const [a, b, c, d] of [[x, y, w, 2], [x, y + h - 2, w, 2], [x, y + 2, 2, h - 4], [x + w - 2, y + 2, 2, h - 4]]) ctx.fillRect(a, b, c, d);
      ctx.globalCompositeOperation = 'source-over';
    }
    const hover = this.targets.find((t) => t.id === this.hover);
    if (hover) {
      const [l, t, w, h] = hover.box;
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
