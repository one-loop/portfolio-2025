import { W, H, Game, pick, rect, text } from './kit';

const SKY = 80; // the horizon
const LANES = [-0.62, 0, 0.62];
const COLORS = ['#2f6fe0', '#f28a2e', '#1fa08a', '#c9d1e6', '#7a4fd0'];

/** A race through the night in a red car: change lanes and pass as many cars as you can. */
export default class GrandPrix extends Game {
  begin() { this.lane = 1; this.x = 0; this.gone = 0; this.speed = 15; this.cars = []; this.next = 30; this.shake = 0; }

  turn(direction) {
    const to = this.lane + (direction === 'left' ? -1 : direction === 'right' ? 1 : 0);
    if (to === this.lane || to < 0 || to > 2) return;
    this.lane = to;
    this.sound('tick');
  }

  tap(x) { if (this.over) this.press(); else this.turn(x < 0.5 ? 'left' : 'right'); }

  /** Moves over when somebody is ahead and there is room. */
  auto() {
    const ahead = (lane) => Math.min(...this.cars.filter((c) => c.lane === lane && c.z > 0.5).map((c) => c.z), 99);
    if (ahead(this.lane) > 9 || Math.abs(this.x - LANES[this.lane]) > 0.1) return;
    const free = [this.lane - 1, this.lane + 1].filter((l) => l >= 0 && l <= 2).sort((a, b) => ahead(b) - ahead(a))[0];
    if (ahead(free) > ahead(this.lane)) this.lane = free;
  }

  move(dt) {
    this.speed = Math.min(34, 15 + this.gone * 0.012);
    const d = this.speed * dt;
    this.gone += d;
    this.x += (LANES[this.lane] - this.x) * Math.min(1, dt * 11);
    this.next -= d;
    if (this.next <= 0) { // one or two cars side by side, never three
      const first = Math.floor(Math.random() * 3), both = Math.random() < Math.min(0.55, this.gone / 1500);
      for (const lane of both ? [first, (first + 1) % 3] : [first]) this.cars.push({ lane, z: 42 + Math.random() * 1.5, color: COLORS[Math.floor(Math.random() * COLORS.length)] });
      this.next = 15 + Math.random() * 9 + this.speed * 0.25;
    }
    for (const c of this.cars) {
      c.z -= d * 0.62;
      if (!c.passed && c.z < 0.5) { c.passed = true; this.score += 1; this.sound('tick'); }
      if (c.z < 1.35 && c.z > 0.7 && Math.abs(LANES[c.lane] - this.x) < 0.42) { this.sound('crash'); this.end(); }
    }
    this.cars = this.cars.filter((c) => c.z > 0.3);
  }

  /** Where something on the road is drawn: z is the distance, side goes from -1 to 1. */
  place(side, z) {
    const k = 1 / z, y = SKY + 1 + 98 * k, bend = this.bend * (1 - k) ** 2 * 60;
    return { x: 128 + side * 128 * k * 1.02 + bend - this.x * 26 * k, y, k };
  }

  car(ctx, x, y, k, color, lean = 0) {
    const s = 62 * k, box = (c, bx, by, w, h) => rect(ctx, c, Math.round(x + bx * s), Math.round(y + by * s), Math.max(1, Math.round(w * s)), Math.max(1, Math.round(h * s)));
    rect(ctx, 'rgba(8, 10, 30, .4)', Math.round(x - s * 0.5), Math.round(y - s * 0.05), Math.round(s), Math.max(1, Math.round(s * 0.09)));
    box('#14152a', -0.5, -0.34, 0.2, 0.34); box('#14152a', 0.3, -0.34, 0.2, 0.34); // tyres
    box('#4a5078', -0.44, -0.3, 0.05, 0.26); box('#4a5078', 0.39, -0.3, 0.05, 0.26);
    box(color, -0.3, -0.3, 0.6, 0.2); box('#1d2040', -0.24, -0.12, 0.48, 0.08); // body and floor
    box(color, -0.13 + lean, -0.44, 0.26, 0.2); box('#ffd23f', -0.07 + lean, -0.53, 0.14, 0.11); // cockpit and helmet
    box('#14152a', -0.36, -0.47, 0.05, 0.2); box('#14152a', 0.31, -0.47, 0.05, 0.2);
    box(color, -0.4, -0.52, 0.8, 0.1); box('#ffffff', -0.12, -0.5, 0.24, 0.05); // rear wing
    box(Math.floor(this.time * 8) % 2 ? '#ff5a4a' : '#8a1f2c', -0.04, -0.2, 0.08, 0.07); // rain light
  }

  draw(ctx) {
    this.bend = Math.sin(this.gone / 70) + 0.5 * Math.sin(this.gone / 31);
    ['#171b4a', '#2a2566', '#4c2f80', '#7d3f8c', '#b5557f'].forEach((c, i) => rect(ctx, c, 0, i * 16, W, 17));
    rect(ctx, '#ffd9a0', 186, 16, 18, 18); rect(ctx, '#ffd9a0', 183, 19, 24, 12);
    const pan = this.gone * 0.35 + this.bend * 12; // the city drifts past in the distance
    for (let i = Math.floor(pan / 18); i * 18 - pan < W; i += 1) {
      const x = Math.round(i * 18 - pan), h = 14 + Math.floor(pick(i) * 34);
      rect(ctx, '#1b1c48', x, SKY - h, 17, h);
      for (let k = 0; k < 6; k += 1) if (pick(i * 7 + k) > 0.45) rect(ctx, '#ffce6a', x + 3 + (k % 3) * 5, SKY - h + 4 + Math.floor(k / 3) * 7, 2, 3);
    }
    for (let y = SKY; y < H; y += 2) {
      const k = (y - SKY + 1) / 98, z = 1 / k, mid = 128 + this.bend * (1 - Math.min(1, k)) ** 2 * 60 - this.x * 26 * k, half = 128 * k, on = Math.floor((this.gone * 0.62 + z) / 1.6) % 2;
      rect(ctx, on ? '#20704a' : '#1a6143', 0, y, W, 2);
      const edge = Math.max(1, half * 0.1);
      rect(ctx, on ? '#f4f1ea' : '#e0384a', Math.round(mid - half - edge), y, Math.round(2 * (half + edge)), 2);
      rect(ctx, on ? '#3a3d63' : '#363958', Math.round(mid - half), y, Math.round(2 * half), 2);
      if (on) for (const s of [-0.31, 0.31]) rect(ctx, '#c9cfe8', Math.round(mid + s * half - k), y, Math.max(1, Math.round(k * 3)), 2);
    }
    [...this.cars].sort((a, b) => b.z - a.z).filter((c) => c.z > 1).forEach((c) => { const p = this.place(LANES[c.lane], c.z); this.car(ctx, p.x, p.y, p.k, c.color); });
    const jolt = this.over && this.since < 0.4 ? Math.sin(this.since * 90) * 4 : Math.sin(this.gone * 2) * 0.5;
    this.car(ctx, 128 + this.x * 102 + jolt, 184, 1, '#e3222f', (LANES[this.lane] - this.x) * 0.12);
    this.counter(ctx);
    rect(ctx, '#10142e', 8, 8, 62, 17); text(ctx, `${Math.round(this.speed * 9)} KMH`, 39, 12, 2, '#ffe14a');
  }
}
