import { W, H, Game, rect, text } from './kit';

const SIZE = 12, COLS = 20, ROWS = 13, LEFT = 8, TOP = 32;
const WAYS = { left: [-1, 0], right: [1, 0], up: [0, -1], down: [0, 1] };

/** The one from old phones, on a rug. The edges are open: leave on one side, come back on the other. */
export default class Snake extends Game {
  begin() { this.body = [[8, 6], [7, 6], [6, 6], [5, 6]]; this.way = [1, 0]; this.turns = []; this.wait = 0.3; this.serve(); }

  serve() { do this.food = [Math.floor(Math.random() * COLS), Math.floor(Math.random() * ROWS)]; while (this.hits(this.food)); }

  hits([x, y], length = this.body.length) { return this.body.slice(0, length).some(([a, b]) => a === x && b === y); }

  ahead([dx, dy]) { const [x, y] = this.body[0]; return [(x + dx + COLS) % COLS, (y + dy + ROWS) % ROWS]; }

  /** Keeps up to two turns waiting, so quick corners work. */
  turn(direction) {
    const to = WAYS[direction], last = this.turns[this.turns.length - 1] || this.way;
    if (this.turns.length < 2 && to[0] !== -last[0] && to[1] !== -last[1]) this.turns.push(to);
  }

  /** A tap turns the snake towards that side of the screen. */
  tap(u, v) {
    if (this.over) { this.press(); return; }
    const [hx, hy] = this.body[0], x = (u * W - LEFT) / SIZE - hx - 0.5, y = (v * H - TOP) / SIZE - hy - 0.5;
    if ((this.turns[this.turns.length - 1] || this.way)[0]) this.turn(y < 0 ? 'up' : 'down'); else this.turn(x < 0 ? 'left' : 'right');
  }

  auto() {
    if (this.turns.length) return;
    const far = (p) => { const x = Math.abs(p[0] - this.food[0]), y = Math.abs(p[1] - this.food[1]); return Math.min(x, COLS - x) + Math.min(y, ROWS - y); };
    const safe = Object.values(WAYS).filter((d) => (d[0] !== -this.way[0] || d[1] !== -this.way[1]) && !this.hits(this.ahead(d), this.body.length - 1));
    if (safe.length) this.way = safe.sort((a, b) => far(this.ahead(a)) - far(this.ahead(b)))[0];
  }

  move(dt) {
    this.wait -= dt;
    if (this.wait > 0) return;
    this.wait = Math.max(0.075, 0.15 - this.score * 0.003);
    this.way = this.turns.shift() || this.way;
    const head = this.ahead(this.way), eats = head[0] === this.food[0] && head[1] === this.food[1];
    if (this.hits(head, this.body.length - 1)) { this.sound('crash'); this.end(); return; }
    this.body.unshift(head);
    if (!eats) { this.body.pop(); return; }
    this.score += 1;
    this.sound('eat');
    if (this.body.length === COLS * ROWS) this.end(); else this.serve();
  }

  draw(ctx) {
    rect(ctx, '#1d2450', 0, 0, W, H);
    rect(ctx, '#e8b04a', LEFT - 3, TOP - 3, COLS * SIZE + 6, ROWS * SIZE + 6);
    for (let x = 0; x < COLS; x += 1) for (let y = 0; y < ROWS; y += 1) rect(ctx, (x + y) % 2 ? '#a92c4a' : '#b5314f', LEFT + x * SIZE, TOP + y * SIZE, SIZE, SIZE);
    const at = ([x, y]) => [LEFT + x * SIZE, TOP + y * SIZE];
    const [fx, fy] = at(this.food), hop = Math.floor(this.time * 3) % 2; // a mouse
    rect(ctx, '#e9ecf8', fx + 2, fy + 4 - hop, 8, 6); rect(ctx, '#ffb0c0', fx + 1, fy + 2 - hop, 3, 3); rect(ctx, '#ffb0c0', fx + 8, fy + 2 - hop, 3, 3); rect(ctx, '#10142e', fx + 3, fy + 6 - hop, 1, 2); rect(ctx, '#10142e', fx + 8, fy + 6 - hop, 1, 2);
    this.body.forEach((p, i) => { const [x, y] = at(p); rect(ctx, '#0f3a30', x, y, SIZE, SIZE); rect(ctx, i % 3 === 2 ? '#ffd84a' : '#4fd07a', x + 1, y + 1, SIZE - 2, SIZE - 2); });
    const [x, y] = at(this.body[0]), [dx, dy] = this.way;
    rect(ctx, '#7dee9c', x + 1, y + 1, SIZE - 2, SIZE - 2);
    for (const s of [-1, 1]) rect(ctx, '#10142e', x + 5 + dx * 2 + dy * s * 3, y + 5 + dy * 2 + dx * s * 3, 2, 2);
    text(ctx, 'SNAKE', 34, 10, 2, '#ffe14a');
    this.counter(ctx);
  }
}
