import { W, H, Game, pick, rect } from './kit';

const X = 74; // where the pigeon flies
const WIDTH = 34, EVERY = 98, FLOOR = 182;

/** One button: keep a pigeon in the air between the rooftops and the billboards. */
export default class Rooftops extends Game {
  begin() { this.y = 84; this.fall = 0; this.gone = 0; this.first = Math.floor(Math.random() * 900); this.started = !this.live; this.flapped = 9; }

  /** The gap in building number i. It narrows a little with time. */
  gap(i) { const size = Math.max(56, 78 - i * 0.7); return { top: 26 + pick(i + this.first) * (FLOOR - 62 - size), size }; }

  act() { this.started = true; this.fall = -118; this.flapped = 0; this.sound('flap'); }

  tap() { this.press(); }

  auto() {
    const i = Math.max(0, Math.floor((this.gone + X - 170 - WIDTH) / EVERY) + 1), { top, size } = this.gap(i);
    if (this.y > top + size * 0.62 && this.fall > -20) this.act();
  }

  move(dt) {
    this.flapped += dt;
    if (!this.started) { this.y = 84 + Math.sin(this.time * 4) * 4; return; }
    this.fall += 400 * dt;
    this.y += this.fall * dt;
    if (this.y < 8) { this.y = 8; this.fall = 0; }
    this.gone += Math.min(96, 66 + this.score * 0.9) * dt;
    const passed = Math.max(0, Math.floor((this.gone + X - 170 - WIDTH) / EVERY) + 1);
    if (passed > this.score) { this.score = passed; this.sound('tick'); }
    const i = Math.floor((this.gone + X + 7 - 170) / EVERY), x = 170 + i * EVERY - this.gone;
    if (i >= 0 && x < X + 7 && x + WIDTH > X - 7) { const { top, size } = this.gap(i); if (this.y - 6 < top || this.y + 6 > top + size) this.crash(); }
    if (this.y > FLOOR - 6) this.crash();
  }

  crash() { if (this.over) return; this.sound('crash'); this.end(); }

  draw(ctx) {
    ['#7cc4ee', '#93d0f0', '#aedcf0', '#cbe6ec', '#f3e2c8', '#f8cfa4'].forEach((c, i) => rect(ctx, c, 0, i * 32, W, 33));
    for (let i = Math.floor(this.gone / 260); i * 90 - this.gone * 0.35 < W; i += 1) { const x = Math.round(i * 90 - this.gone * 0.35), y = 18 + Math.floor(pick(i + 50) * 44); rect(ctx, '#ffffff', x, y + 5, 40, 8); rect(ctx, '#ffffff', x + 8, y, 22, 6); }
    for (let i = Math.floor(this.gone * 0.5 / 26); i * 26 - this.gone * 0.5 < W; i += 1) { // the skyline behind
      const x = Math.round(i * 26 - this.gone * 0.5), h = 30 + Math.floor(pick(i + 9) * 58);
      rect(ctx, '#8fb3cf', x, FLOOR - h, 25, h);
      if (pick(i + 31) > 0.7) { rect(ctx, '#8fb3cf', x + 11, FLOOR - h - 14, 3, 14); }
    }
    for (let i = Math.max(0, Math.floor((this.gone - 170 - WIDTH) / EVERY)); 170 + i * EVERY - this.gone < W; i += 1) this.building(ctx, Math.round(170 + i * EVERY - this.gone), i);
    rect(ctx, '#4a4f74', 0, FLOOR, W, H - FLOOR);
    for (let i = 0; i < 9; i += 1) rect(ctx, '#ffe14a', Math.round(((i * 32 - this.gone) % 288 + 288) % 288 - 20), FLOOR + 6, 14, 2);
    this.pigeon(ctx);
    this.counter(ctx);
  }

  building(ctx, x, i) {
    const { top, size } = this.gap(i), roof = Math.round(top + size), wall = ['#b5563c', '#8f4a4a', '#c98a4e'][Math.floor(pick(i + 4) * 3)];
    rect(ctx, '#10142e', x - 2, roof - 2, WIDTH + 4, FLOOR - roof + 2); rect(ctx, wall, x, roof + 4, WIDTH, FLOOR - roof - 4); rect(ctx, '#f0dcc0', x - 1, roof - 1, WIDTH + 2, 5);
    for (let y = roof + 10; y < FLOOR - 8; y += 13) for (let k = 0; k < 3; k += 1) rect(ctx, pick(i * 31 + y + k) > 0.4 ? '#ffe08a' : '#3a2f52', x + 5 + k * 10, y, 5, 7);
    const low = Math.round(top); // a billboard hangs from above
    rect(ctx, '#10142e', x + 5, 0, 3, low - 20); rect(ctx, '#10142e', x + WIDTH - 8, 0, 3, low - 20);
    rect(ctx, '#10142e', x - 2, low - 22, WIDTH + 4, 22); rect(ctx, ['#2f6fe0', '#e0385a', '#1fa08a'][i % 3], x, low - 20, WIDTH, 18); rect(ctx, '#ffffff', x + 5, low - 15, WIDTH - 10, 3); rect(ctx, '#ffe14a', x + 5, low - 9, WIDTH - 18, 3);
  }

  pigeon(ctx) {
    ctx.save();
    ctx.translate(X, Math.round(this.y));
    ctx.rotate(this.over ? 1.2 : Math.max(-0.4, Math.min(0.9, this.fall / 260)));
    const box = (c, ...r) => rect(ctx, c, ...r);
    box('#10142e', -12, -6, 19, 13); box('#10142e', 2, -11, 12, 12); // outline
    box('#5d668f', -14, -3, 6, 5); box('#98a1c4', -10, -5, 16, 10); box('#5b6b8f', 4, -9, 8, 9); box('#3f9a7c', 3, -3, 7, 4);
    box('#ffffff', 8, -8, 3, 3); box('#10142e', 9, -7, 2, 2); box('#ff9a3a', 12, -6, 5, 3);
    if (this.flapped < 0.14) { box('#10142e', -8, -15, 11, 12); box('#c3cae2', -7, -14, 9, 11); } else { box('#10142e', -8, -2, 11, 9); box('#c3cae2', -7, -1, 9, 7); }
    ctx.restore();
  }
}
