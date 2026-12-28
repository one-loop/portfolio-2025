// The mini basketball hoop on the door. All positions are [x, y, z] in the room, in metres: y is up, and the door is at z = 2.
const G = 9.8;
const BALL = 0.052; // a little smaller than it looks, so a shot that looks good goes in
const RING = 0.094;
const HAND = [0.42, 1.05, 0.8]; // where the ball waits, in front of the camera
const LIFT = (66 * Math.PI) / 180; // every throw leaves at this angle
const STEP = 1 / 240;
const SIDE = 0.34, SOFT = 3.35, HARD = 5.05; // how far the aim turns, and the slowest and fastest throw

const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));

/** Aim and flight of the ball. aim.side goes from -1 (left) to 1 (right), aim.power from 0 to 1. */
export default class Hoops {
  constructor(rim, home, floor) {
    this.rim = rim;
    this.home = home; // where the ball lies when nobody plays
    this.floor = floor; // height of the ball's centre on the floor
    this.board = { x: 0.2, low: rim[1] - 0.025, high: rim[1] + 0.255, z: rim[2] + 0.107 };
    this.steady = false; // no swaying, for people who asked for less motion
    this.streak = 0;
    this.best = 0;
    this.time = 0;
    this.state = 'home'; // home, pickup, hand, air
    this.at = [...home];
    this.aim = { side: 0, power: 0.5 };
  }

  /** Stands the player in front of the hoop, or sends them away again. */
  play(on) {
    if (on === (this.state !== 'home')) return;
    this.streak = 0;
    if (on) this.pickUp(); else { this.state = 'home'; this.at = [...this.home]; }
  }

  pickUp() {
    this.state = 'pickup';
    this.since = 0;
    this.from = [...this.at];
    // Every ball starts badly aimed, so it has to be lined up again.
    const off = (least, most) => (Math.random() < 0.5 ? -1 : 1) * (least + Math.random() * (most - least));
    this.aim = { side: clamp(off(0.25, 0.7), -1, 1), power: clamp(0.5 + off(0.14, 0.34), 0, 1) };
  }

  move(side, power) {
    if (this.state !== 'hand' && this.state !== 'pickup') return;
    this.aim = { side: clamp(this.aim.side + side, -1, 1), power: clamp(this.aim.power + power, 0, 1) };
  }

  /** Speed of a throw. A held ball is never quite still, so the moment counts too. */
  throwing() {
    const t = this.time, sway = this.steady ? 0 : 1;
    const side = this.aim.side + sway * 0.035 * Math.sin(t * 1.7), power = this.aim.power + sway * 0.012 * Math.sin(t * 2.3 + 1);
    const turn = Math.atan2(this.rim[0] - HAND[0], this.rim[2] - HAND[2]) - side * SIDE, v = SOFT + (HARD - SOFT) * power, flat = v * Math.cos(LIFT); // seen from the bed, the right is towards smaller x
    return [flat * Math.sin(turn), v * Math.sin(LIFT), flat * Math.cos(turn)];
  }

  throw() {
    if (this.state !== 'hand') return false;
    this.v = this.throwing();
    this.state = 'air';
    this.since = 0;
    this.left = 0;
    this.result = null;
    this.touched = null;
    this.bounces = 0;
    return true;
  }

  /** The first part of the flight, as points to draw. The last part is left to the player's judgement. */
  path(steps = 9) {
    if (this.state !== 'hand') return null;
    const v = this.throwing(), length = (v[1] / G) * 1.12;
    return Array.from({ length: steps }, (_, i) => { const t = ((i + 1.4) / (steps + 0.4)) * length; return [HAND[0] + v[0] * t, HAND[1] + v[1] * t - (G / 2) * t * t, HAND[2] + v[2] * t]; });
  }

  /** Moves the ball. Returns what happened: 'rim', 'board', 'floor', 'in' or 'miss', in order. */
  update(dt) {
    this.time += dt;
    this.since += dt;
    const news = [];
    if (this.state === 'pickup') {
      const k = Math.min(1, this.since / 0.45), e = k * k * (3 - 2 * k);
      this.at = this.from.map((p, i) => p + (HAND[i] - p) * e + (i === 1 ? Math.sin(Math.PI * k) * 0.12 : 0));
      if (k === 1) this.state = 'hand';
    } else if (this.state === 'hand') this.at = [...HAND];
    else if (this.state === 'air') {
      for (this.left += dt; this.left >= STEP; this.left -= STEP) this.fly(news);
      if (this.since > (this.result ? this.done + 1 : 4)) { if (!this.result) this.finish('miss', news); this.pickUp(); }
    }
    return news;
  }

  finish(result, news) {
    this.result = result;
    this.done = this.since;
    this.streak = result === 'in' ? this.streak + 1 : 0;
    this.best = Math.max(this.best, this.streak);
    news.push(result);
  }

  hit(normal, springy) {
    const { v } = this, into = v[0] * normal[0] + v[1] * normal[1] + v[2] * normal[2];
    if (into >= 0) return 0;
    for (let i = 0; i < 3; i += 1) v[i] -= (1 + springy) * into * normal[i];
    return -into;
  }

  fly(news) {
    const { at, v, rim, board } = this, before = at[1];
    v[1] -= G * STEP;
    for (let i = 0; i < 3; i += 1) at[i] += v[i] * STEP;
    // the ring: the nearest point on its circle
    const dx = at[0] - rim[0], dy = at[1] - rim[1], dz = at[2] - rim[2], out = Math.hypot(dx, dz) || 1e-6;
    const n = [dx - (dx / out) * RING, dy, dz - (dz / out) * RING], far = Math.hypot(...n);
    if (far < BALL && far > 1e-6) {
      const normal = n.map((c) => c / far), hard = this.hit(normal, 0.5);
      for (let i = 0; i < 3; i += 1) at[i] += normal[i] * (BALL - far);
      if (hard > 0.25) { this.touched ??= 'rim'; news.push('rim'); }
    }
    // the board in front of the door, then the door itself
    const wall = Math.abs(dx) < board.x + 0.02 && at[1] > board.low - 0.02 && at[1] < board.high + 0.02 ? board.z : 1.96;
    if (at[2] > wall - BALL && at[2] < wall + 0.06) { at[2] = wall - BALL; if (this.hit([0, 0, -1], 0.6) > 0.25) { if (wall === board.z) this.touched = 'board'; news.push('board'); } }
    // through the net: it slows the ball down and drops it straight
    if (!this.result && before >= rim[1] && at[1] < rim[1] && out < RING - 0.01 && v[1] < 0) this.finish('in', news);
    if (this.result === 'in' && at[1] < rim[1] && at[1] > rim[1] - 0.13) { v[0] *= 0.965; v[2] *= 0.965; if (v[1] < -1.5) v[1] *= 0.985; }
    if (at[1] < this.floor) {
      at[1] = this.floor;
      if (this.hit([0, 1, 0], 0.62) > 0.5) news.push('floor');
      v[0] *= 0.8; v[2] *= 0.8;
      this.bounces += 1;
      if (!this.result) this.finish('miss', news);
    }
    for (const [i, lo, hi] of [[0, -0.6, 1.4], [2, -1, 2]]) if (at[i] < lo || at[i] > hi) { at[i] = clamp(at[i], lo, hi); v[i] *= -0.4; }
  }
}
