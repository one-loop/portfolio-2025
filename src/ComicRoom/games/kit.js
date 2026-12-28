export const W = 256, H = 196; // the television's picture, in pixels
// 3 x 5 pixel letters, one digit per row
const FONT = { A: '25755', B: '65656', C: '34443', D: '65556', E: '74647', F: '74644', G: '34553', H: '55755', I: '72227', J: '11152', K: '55655', L: '44447', M: '57755', N: '65555', O: '25552', P: '65644', Q: '25563', R: '65655', S: '34216', T: '72222', U: '55557', V: '55522', W: '55775', X: '55255', Y: '55222', Z: '71247', 0: '75557', 1: '26227', 2: '61247', 3: '61216', 4: '55711', 5: '74616', 6: '34757', 7: '71122', 8: '75757', 9: '75716', '!': '22202', '-': '00700', '/': '11244' };

/** Pixel letters, centred on x. */
export function text(ctx, string, x, y, size, color, shadow = '#10142e') {
  const left = Math.round(x - (string.length * 4 - 1) * size / 2);
  for (const [c, d] of [[shadow, size > 2 ? 2 : 1], [color, 0]]) {
    ctx.fillStyle = c;
    [...string].forEach((ch, i) => [...(FONT[ch] || '')].forEach((row, r) => { for (let b = 0; b < 3; b += 1) if (row & (4 >> b)) ctx.fillRect(left + (i * 4 + b) * size + d, y + r * size + d, size, size); }));
  }
}

export function rect(ctx, color, ...r) { ctx.fillStyle = color; ctx.fillRect(...r); }

export function canvas(width = W, height = H) {
  const c = Object.assign(document.createElement('canvas'), { width, height });
  return [c, c.getContext('2d')];
}

/** A repeatable random number for each whole number, so a building looks the same in every frame. */
export function pick(n) { const v = Math.sin(n * 127.1 + 3.7) * 43758.5453; return v - Math.floor(v); }

/** What the games share: a clock, a score, the best one so far, and an end screen. A game that is not `live` plays itself. */
export class Game {
  constructor(console) { this.console = console; this.best = 0; this.time = 0; this.live = false; this.restart(); }

  sound(name) { if (this.live) this.console.onSound?.(name); }

  restart() { this.over = false; this.since = 0; this.score = 0; this.begin(); }

  /** The round is over. */
  end() { this.over = true; this.since = 0; this.record = this.live && this.score > this.best; if (this.live) this.best = Math.max(this.best, this.score); }

  press() { if (this.over) { if (this.since > 0.6) this.restart(); } else this.act?.(); }

  /** direction: 'left', 'right', 'up' or 'down' */
  steer(direction) { if (!this.over) this.turn?.(direction); else if (this.since > 1) this.restart(); }

  step(dt) {
    this.time += dt;
    this.since += dt;
    if (this.over) { if (!this.live && this.since > 2.5) this.restart(); return; }
    if (!this.live) this.auto();
    this.move(dt);
  }

  paint(ctx) { this.draw(ctx); if (this.over) this.ending(ctx, 'GAME OVER', `${this.score}`); }

  ending(ctx, title, score) {
    rect(ctx, 'rgba(16, 20, 46, .84)', 38, 58, 180, 84);
    text(ctx, title, 128, 67, 4, '#ffe14a');
    text(ctx, score, 128, 94, 5, '#ffffff');
    if (this.live) text(ctx, this.record ? 'NEW BEST!' : `BEST ${this.best}`, 128, 126, 2, this.record ? '#5fe07f' : '#aab4e6');
  }

  counter(ctx) { const w = Math.max(24, `${this.score}`.length * 8 + 12); rect(ctx, '#10142e', W - 8 - w, 8, w, 17); text(ctx, `${this.score}`, W - 8 - w / 2, 12, 2, '#ffffff'); }
}
