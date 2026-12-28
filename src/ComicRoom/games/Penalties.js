import { W, H, Game, canvas, rect, text } from './kit';

const GOAL = { x: 52, y: 52, w: 152, h: 62 };
const SPOT = { x: 128, y: 166 };
const SHOTS = 5;

/** A penalty shootout: stop the moving target where the ball should go. */
export default class Penalties extends Game {
  begin() { this.stadium ??= this.paintStadium(); this.results = []; this.target = null; this.aimAgain(); }

  aimAgain() {
    this.state = 'aim';
    this.since = 0;
    this.phase = Math.random() * 6;
    this.patience = 1.2 + Math.random() * 1.6; // how long the console waits when it plays alone
    this.dive = null;
    this.ball = { ...SPOT, size: 9 };
  }

  get goals() { return this.results.filter(Boolean).length; }

  /** Where the target is. It speeds up with every goal and swings a little past the posts. */
  get aim() {
    const t = this.phase + this.since * (1.9 + this.goals * 0.35);
    return { x: 128 + Math.sin(t) * 82, y: GOAL.y + 30 + Math.sin(t * 1.62 + 1) * 24 };
  }

  act() {
    if (this.state !== 'aim' || this.since < 0.25) return;
    this.target = this.aim;
    this.state = 'fly';
    this.since = 0;
    const third = Math.sign(Math.round((this.target.x - 128) / 40)), guess = Math.random() < 0.38 ? third : Math.floor(Math.random() * 3) - 1;
    this.dive = { side: guess, high: Math.random() < 0.5 };
    this.sound('shot');
  }

  judge() {
    const { x, y } = this.target, { side, high } = this.dive, inside = x > GOAL.x + 5 && x < GOAL.x + GOAL.w - 5 && y > GOAL.y + 5;
    const reach = Math.abs(x - (128 + side * 44)) < 20 && (side === 0 || Math.abs(y - (high ? GOAL.y + 22 : GOAL.y + 44)) < 20);
    this.verdict = !inside ? 'WIDE!' : reach ? 'SAVED!' : 'GOAL!';
    this.results.push(this.verdict === 'GOAL!');
    this.sound(this.verdict === 'GOAL!' ? 'cheer' : 'miss');
  }

  auto() { if (this.state === 'aim' && this.since > this.patience) this.act(); }

  move() {
    if (this.state === 'fly' && this.since > 0.42) { this.judge(); this.state = 'result'; this.since = 0; }
    if (this.state === 'result' && this.since > 1.25) { if (this.results.length === SHOTS) { this.score = this.goals; this.end(); } else this.aimAgain(); }
  }

  paintStadium() {
    const [c, g] = canvas(), fill = (...r) => rect(g, ...r);
    fill('#141a44', 0, 0, W, H);
    const shirts = ['#e0584c', '#f2c14a', '#f4f1ea', '#4f74d8', '#2b356e', '#2b356e', '#202858'];
    for (let y = 8; y < 74; y += 5) for (let x = (y % 2) * 2; x < W; x += 5) { fill(shirts[Math.floor(Math.random() * shirts.length)], x, y + 2, 4, 3); fill('#d9a07c', x + 1, y, 2, 2); }
    g.fillStyle = 'rgba(16, 20, 60, .45)'; g.fillRect(0, 0, W, 40);
    fill('#f4f1ea', 0, 74, W, 15);
    ['#e0483e', '#2f4fb0', '#f2c14a', '#1f8a7c'].forEach((color, i) => fill(color, i * 64 + 1, 75, 62, 13));
    for (let i = 0; i < 9; i += 1) { const y = 89 + (i * (i + 3)) * 1.1; fill(i % 2 ? '#2f9a4c' : '#38ab57', 0, y, W, H); }
    g.strokeStyle = '#e9f7ea'; g.lineWidth = 2;
    g.beginPath(); g.moveTo(0, 115); g.lineTo(W, 115); g.moveTo(34, 115); g.lineTo(10, 142); g.lineTo(246, 142); g.lineTo(222, 115); g.stroke();
    g.fillStyle = '#e9f7ea'; g.beginPath(); g.ellipse(SPOT.x, SPOT.y + 7, 6, 2, 0, 0, 7); g.fill();
    const { x, y, w, h } = GOAL;
    g.fillStyle = 'rgba(12, 18, 50, .5)'; g.fillRect(x, y, w, h);
    g.strokeStyle = 'rgba(255, 255, 255, .34)'; g.lineWidth = 1; g.beginPath();
    for (let i = 6; i < w; i += 7) { g.moveTo(x + i + 0.5, y); g.lineTo(x + i + 0.5, y + h); }
    for (let i = 6; i < h; i += 7) { g.moveTo(x, y + i + 0.5); g.lineTo(x + w, y + i + 0.5); }
    g.stroke();
    fill('#ffffff', x - 4, y - 4, w + 8, 4); fill('#ffffff', x - 4, y, 4, h + 1); fill('#ffffff', x + w, y, 4, h + 1);
    return c;
  }

  keeper(ctx) {
    const { dive } = this, k = dive ? Math.min(1, this.state === 'fly' ? this.since / 0.34 : 1) : 0, side = dive?.side || 0;
    ctx.save();
    ctx.translate(128 + side * 34 * k + (dive ? 0 : Math.sin(this.time * 3) * 5), 114 - (side ? (dive.high ? 30 : 9) * k : 0));
    ctx.rotate(side * 1.25 * k);
    const box = (c, ...r) => { ctx.fillStyle = c; ctx.fillRect(...r); };
    box('#1b1f48', -7, -14, 5, 14); box('#1b1f48', 2, -14, 5, 14); // legs
    box('#ffd23f', -9, -33, 18, 20); // shirt
    const up = side || (dive && !side) ? 12 * k : 0;
    box('#ffd23f', -14, -33 - up, 5, 13); box('#ffd23f', 9, -33 - up, 5, 13);
    box('#ffffff', -15, -21 - up * 1.9, 7, 6); box('#ffffff', 8, -21 - up * 1.9, 7, 6); // gloves
    box('#d9a07c', -4, -42, 8, 8); box('#3a2430', -5, -44, 10, 4);
    ctx.restore();
  }

  draw(ctx) {
    const { state } = this;
    ctx.drawImage(this.stadium, 0, 0);
    this.keeper(ctx);
    if (state === 'aim') {
      const { x, y } = this.aim;
      ctx.strokeStyle = '#ff4f6d'; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(x, y, 7, 0, 7); ctx.moveTo(x - 11, y); ctx.lineTo(x - 3, y); ctx.moveTo(x + 3, y); ctx.lineTo(x + 11, y); ctx.moveTo(x, y - 11); ctx.lineTo(x, y - 3); ctx.moveTo(x, y + 3); ctx.lineTo(x, y + 11); ctx.stroke();
    }
    if (this.target && (state === 'fly' || state === 'result')) {
      const saved = state === 'result' && this.verdict === 'SAVED!', k = state === 'fly' ? this.since / 0.42 : 1, after = state === 'result' ? this.since : 0;
      this.ball.x = SPOT.x + (this.target.x - SPOT.x) * k + (saved ? (this.target.x < 128 ? -1 : 1) * after * 60 : 0);
      this.ball.y = Math.min(this.verdict === 'WIDE!' && after ? 999 : 118, SPOT.y + (this.target.y - SPOT.y) * k - Math.sin(k * Math.PI) * 14 + after * after * 130);
      this.ball.size = 9 - 4.5 * k;
    }
    if (!this.over) {
      const { x, y, size } = this.ball;
      ctx.fillStyle = '#10142e'; ctx.beginPath(); ctx.arc(x, y, size + 1, 0, 7); ctx.fill();
      ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.arc(x, y, size, 0, 7); ctx.fill();
      ctx.fillStyle = '#10142e';
      const roll = state === 'fly' ? this.since * 14 : 0;
      for (let i = 0; i < 4; i += 1) { const a = roll + i * 1.571; ctx.fillRect(Math.round(x + Math.cos(a) * size * 0.62 - 1), Math.round(y + Math.sin(a) * size * 0.62 - 1), 2, 2); }
      ctx.fillRect(Math.round(x - size * 0.22), Math.round(y - size * 0.22), Math.ceil(size * 0.45), Math.ceil(size * 0.45));
    }
    // score: one light per penalty
    ctx.fillStyle = '#10142e'; ctx.fillRect(8, 8, 74, 17);
    for (let i = 0; i < SHOTS; i += 1) { ctx.fillStyle = i >= this.results.length ? '#3d4780' : this.results[i] ? '#5fe07f' : '#ff4f5e'; ctx.fillRect(13 + i * 13, 12, 9, 9); }
    ctx.fillStyle = '#10142e'; ctx.fillRect(W - 46, 8, 38, 17);
    text(ctx, `${this.goals}-${this.results.length - this.goals}`, W - 27, 12, 2, '#ffffff');
    if (state === 'result') text(ctx, this.verdict, 128, 124, 6, this.verdict === 'GOAL!' ? '#ffe14a' : '#ffffff', '#d0314a');
  }

  paint(ctx) { this.draw(ctx); if (this.over) this.ending(ctx, this.goals === SHOTS ? 'PERFECT!' : 'FULL TIME', `${this.goals}/${SHOTS}`); }
}
