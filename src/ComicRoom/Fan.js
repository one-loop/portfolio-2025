import * as THREE from 'three';

const TURNS = 1.35; // a second. With three blades and 12 pictures a second it reads as fast, without seeming to turn backwards
const STEP = 0.01, STEPS = 18; // the paper is followed in steps of a centimeter
const APART = 0.0318; // between two strips

/** The desk fan. The strips of paper are modelled straight out in the wind; here they flutter, or hang down when it is off. */
export default class Fan {
  constructor(blades, strips, { to }) {
    this.blades = blades;
    this.axis = new THREE.Vector3(...to).normalize();
    this.side = new THREE.Vector3(0, 1, 0).cross(this.axis).normalize();
    this.up = this.axis.clone().cross(this.side);
    this.power = 0;
    this.angle = 0;
    this.pieces = strips.map((mesh) => {
      const points = mesh.geometry.attributes.position, at = [], p = new THREE.Vector3();
      for (let i = 0; i < points.count; i += 1) { p.fromBufferAttribute(points, i); const across = p.dot(this.side); at.push({ along: Math.max(0, p.dot(this.axis)), across, strip: Math.round(across / APART) }); }
      mesh.frustumCulled = false;
      return { points, at };
    });
    this.pose(0);
  }

  update(dt, on, time) {
    const was = this.power;
    this.power += THREE.MathUtils.clamp(on - was, -dt * 0.55, dt * 1.1); // it runs out slower than it starts
    if (!this.power && !was) return;
    this.angle = (this.angle + this.power * TURNS * Math.PI * 2 * dt) % (Math.PI * 2);
    this.pose(time);
  }

  pose(time) {
    for (const mesh of this.blades) { mesh.quaternion.setFromAxisAngle(this.axis, this.angle); mesh.updateMatrix(); mesh.updateMatrixWorld(true); }
    const lift = THREE.MathUtils.smoothstep(this.power, 0.05, 0.9), paths = {};
    const path = (strip) => {
      const line = [[0, 0]];
      for (let i = 0; i < STEPS; i += 1) {
        const far = i / STEPS, wave = Math.sin(i * 0.52 - time * 13 + strip * 1.9) * (0.2 + 0.75 * far) + 0.16 * Math.sin(time * 4.3 + strip * 2.7);
        const lean = (1 - lift) * -1.5 - lift * (0.12 + 0.8 * far) + this.power * wave, [x, y] = line[i];
        line.push([x + Math.cos(lean) * STEP, y + Math.sin(lean) * STEP]);
      }
      return line;
    };
    for (const { points, at } of this.pieces) {
      at.forEach(({ along, across, strip }, i) => {
        const line = (paths[strip] ??= path(strip)), k = Math.min(STEPS - 0.001, along / STEP), n = Math.floor(k), [x0, y0] = line[n], [x1, y1] = line[n + 1], f = k - n;
        const x = x0 + (x1 - x0) * f, y = y0 + (y1 - y0) * f, z = across + this.power * 0.06 * along * Math.sin(time * 6.1 + strip);
        points.setXYZ(i, this.axis.x * x + this.up.x * y + this.side.x * z, this.axis.y * x + this.up.y * y + this.side.y * z, this.axis.z * x + this.up.z * y + this.side.z * z);
      });
      points.needsUpdate = true;
    }
  }
}
