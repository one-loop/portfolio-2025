import * as THREE from 'three';

const G = 9.8, STEP = 1 / 240;
const STRETCH = 90; // how strongly the thread pulls back, per metre
const DOWN = new THREE.Vector3(0, -1, 0), UP = new THREE.Vector3(0, 1, 0);

/** The paper planes under the roof. Each hangs on a thread that gives a little, so it can be pulled, let go, and bounces until it is tired. */
export default class PaperPlanes {
  constructor(parts, roof) {
    this.roof = roof; // height of the ceiling at x
    this.held = null;
    this.planes = [];
    for (let i = 0; parts[`plane${i}`]; i += 1) {
      const body = parts[`plane${i}`], thread = parts[`string${i}`], rest = body[0].position.clone(), top = thread[0].position.clone();
      this.planes.push({ body, thread, rest, top, length: top.y - rest.y, at: rest.clone(), speed: new THREE.Vector3(), turn: 0, turning: 0, still: true });
    }
    this.shown = new THREE.Vector3(); this.along = new THREE.Vector3(); this.size = new THREE.Vector3(1, 1, 1);
    this.lean = new THREE.Quaternion(); this.spin = new THREE.Quaternion(); this.to = new THREE.Vector3();
  }

  /** The plane under the pointer: { index, distance }. The target is a little larger than the paper, and grows with distance so that a finger can hit it. */
  hit(ray) {
    let best = null;
    this.planes.forEach(({ at }, index) => {
      const distance = this.along.copy(at).sub(ray.origin).dot(ray.direction);
      if (distance > 0 && ray.distanceToPoint(at) < Math.max(0.12, distance * 0.02) && !(best?.distance < distance)) best = { index, distance };
    });
    return best;
  }

  grab(index) {
    this.held = this.planes[index];
    this.held.still = false;
    this.goal = this.held.at.clone();
  }

  drag(point) { if (this.held) this.goal.copy(point); }

  /** Lets go. A plane that was only tapped gets a push. */
  release(tapped) {
    const p = this.held;
    this.held = null;
    if (!p) return;
    if (tapped) p.speed.set((Math.random() - 0.5) * 2.4, 1.6, (Math.random() - 0.5) * 2.4);
    p.turning += (p.speed.x - p.speed.z) * 2.5 + (Math.random() - 0.5) * 6;
  }

  /** Moves the planes; time drives the draught that never quite stops. Returns whether one is on the loose. */
  update(dt, time) {
    let loose = false;
    for (const p of this.planes) {
      if (p.still) continue;
      loose = true;
      if (p === this.held) this.pull(p, dt);
      else for (p.left = (p.left || 0) + dt; p.left >= STEP; p.left -= STEP) this.swing(p);
      this.inside(p);
      p.turning += (-7 * p.turn - 0.9 * p.turning) * dt;
      p.turn += p.turning * dt;
      if (p !== this.held && p.at.distanceTo(p.rest) < 0.004 && p.speed.length() < 0.03 && Math.abs(p.turn) + Math.abs(p.turning) < 0.03) { p.still = true; p.at.copy(p.rest); p.speed.set(0, 0, 0); p.turn = p.turning = 0; }
    }
    this.planes.forEach((p, i) => this.pose(p, i, time));
    return loose;
  }

  /** Follows the finger, as far as the thread allows. */
  pull(p, dt) {
    const away = this.to.copy(this.goal).sub(p.top), far = away.length(), most = p.length * 1.7;
    if (far > most) away.multiplyScalar(most / far);
    away.add(p.top).sub(p.at);
    const k = 1 - Math.exp(-dt * 16);
    if (dt > 0) p.speed.copy(away).multiplyScalar(k / dt).clampLength(0, 4);
    p.at.addScaledVector(away, k);
  }

  swing(p) {
    const away = this.to.copy(p.at).sub(p.top), far = away.length() || 1e-6, over = far - (p.length - G / STRETCH); // hangs at its own length when still
    p.speed.y -= G * STEP;
    if (over > 0) {
      away.multiplyScalar(1 / far);
      p.speed.addScaledVector(away, -(STRETCH * over + 1.1 * p.speed.dot(away)) * STEP);
    }
    p.speed.multiplyScalar(1 - (0.85 + 0.25 * p.speed.length()) * STEP); // paper meets a lot of air
    p.at.addScaledVector(p.speed, STEP);
  }

  /** Walls, floor and roof push back. */
  inside(p) {
    const { at, speed } = p, limits = [['x', -1.1, 1.4], ['y', 0.12, this.roof(at.x) - 0.1], ['z', -1.6, 1.9]];
    for (const [axis, low, high] of limits) {
      if (at[axis] >= low && at[axis] <= high) continue;
      at[axis] = THREE.MathUtils.clamp(at[axis], low, high);
      speed[axis] *= -0.55;
      p.turning += (Math.random() - 0.5) * 8;
    }
  }

  pose(p, i, time) {
    const { shown, along, lean, spin, size } = this;
    shown.copy(p.at);
    if (p !== this.held) { shown.x += 0.012 * Math.sin(time * 0.9 + i * 2.1); shown.z += 0.012 * Math.cos(time * 0.7 + i * 1.3); }
    along.copy(shown).sub(p.top);
    const length = along.length();
    lean.setFromUnitVectors(DOWN, along.multiplyScalar(1 / Math.max(length, 1e-6)));
    size.set(1, length / p.length, 1);
    for (const m of p.thread) { m.matrix.compose(p.top, lean, size); m.updateMatrixWorld(true); }
    spin.setFromAxisAngle(UP, p.turn + 0.10 * Math.sin(time * 0.5 + i));
    size.set(1, 1, 1);
    lean.multiply(spin);
    for (const m of p.body) { m.matrix.compose(shown, lean, size); m.updateMatrixWorld(true); }
  }
}
