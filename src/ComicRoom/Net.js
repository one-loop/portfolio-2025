const LONG = 0.125; // from the ring to the end of the net

/** The net of the hoop: it widens around the ball, is dragged down with it and flicks back. Only this small mesh is bent. */
export default class Net {
  constructor(meshes) {
    this.pieces = meshes.map((mesh) => ({ mesh, points: mesh.geometry.attributes.position, still: Float32Array.from(mesh.geometry.attributes.position.array) }));
    for (const { mesh } of this.pieces) mesh.frustumCulled = false;
    this.pull = 0; this.pulling = 0; // how much longer than usual, and how fast that changes
    this.side = [0, 0]; this.siding = [0, 0];
    this.wide = 0;
    this.moving = false;
    this.was = false;
  }

  /** A ball going through, or a knock on the ring. */
  kick([x, , z], down) {
    this.siding[0] += x;
    this.siding[1] += z;
    this.pulling += down;
    this.moving = true;
  }

  /** ball: where the ball is, seen from the middle of the ring. */
  update(dt, ball) {
    const within = !!ball && ball[1] < 0.03 && ball[1] > -LONG - 0.05 && Math.hypot(ball[0], ball[2]) < 0.1;
    if (this.was && !within) this.pulling -= 7; // the ball has left: the net snaps up
    this.was = within;
    this.wide += ((within ? 1 : 0) - this.wide) * (1 - Math.exp(-dt * (within ? 60 : 14)));
    for (let left = dt; left > 0; left -= 1 / 240) {
      const h = Math.min(left, 1 / 240);
      this.pulling += (-420 * (this.pull - (within ? 0.22 : 0)) - 7 * this.pulling) * h;
      this.pull += this.pulling * h;
      for (const i of [0, 1]) { this.siding[i] += (-240 * this.side[i] - 4.5 * this.siding[i]) * h; this.side[i] += this.siding[i] * h; }
    }
    if (!within && Math.abs(this.pull) + Math.abs(this.pulling) * 0.05 + Math.hypot(...this.side) * 4 + Math.hypot(...this.siding) * 0.2 + this.wide < 0.01) { this.pull = this.pulling = this.wide = 0; this.side = [0, 0]; this.siding = [0, 0]; this.moving = false; }
    if (ball) this.height = ball[1];
    this.bend();
  }

  bend() {
    for (const { points, still } of this.pieces) {
      const to = points.array;
      for (let i = 0; i < still.length; i += 3) {
        const x = still[i], y = still[i + 1], z = still[i + 2], low = Math.min(1, Math.max(0, -y / LONG)), near = (y - (this.height ?? 0)) / 0.05;
        const out = 1 + this.wide * 0.42 * low * Math.exp(-near * near) - this.pull * 0.35 * low, sway = low ** 1.4;
        to[i] = x * out + this.side[0] * sway;
        to[i + 1] = y * (1 + this.pull);
        to[i + 2] = z * out + this.side[1] * sway;
      }
      points.needsUpdate = true;
    }
  }
}
