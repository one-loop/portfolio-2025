import * as THREE from 'three';
import { roomVertex, globeFragment, pinVertex, pinFragment } from './shaders';
import places from './places';

const RAD = Math.PI / 180;
const REST = -1.85; // spin that shows Africa, Europe and the Middle East from the front
const FRONT = new THREE.Vector3(0, 0, 1);
const spot = (lat, lon) => new THREE.Vector3(Math.cos(lat * RAD) * Math.cos(lon * RAD), Math.sin(lat * RAD), -Math.cos(lat * RAD) * Math.sin(lon * RAD));
/** Closest equivalent of `a` to `b`, so the globe takes the short way round. */
const near = (a, b) => b + THREE.MathUtils.euclideanModulo(a - b + Math.PI, Math.PI * 2) - Math.PI;

/** The globe at the foot of the bed: spins by dragging, with a pin for every place. */
export default class Globe {
  /** `cam` and `look` are the close-up, so a picked city turns to where the visitor is. */
  constructor({ c, r, tilt }, map, uniforms, { cam, look }) {
    const [x, y, z] = cam.map((v, i) => v - look[i]);
    this.side = Math.atan2(x, z);
    this.above = Math.atan2(y, Math.hypot(x, z));
    this.across = new THREE.Vector3(Math.cos(this.side), 0, -Math.sin(this.side)); // the axis it tips around
    this.radius = r;
    this.root = new THREE.Group();
    this.root.position.set(...c);
    this.tilt = tilt;
    this.pitch = 0;
    this.spin = REST;
    this.velocity = 0;
    this.goal = null; // { spin, pitch } while flying to a place
    this.points = places.map((p) => spot(p.lat, p.lon));

    this.ball = new THREE.Mesh(new THREE.SphereGeometry(r, 48, 32), new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: roomVertex, fragmentShader: globeFragment, uniforms: { ...uniforms, uMap: { value: map } } }));
    const pin = new THREE.LatheGeometry([[0, 0], [0.0011, 0.007], [0.0032, 0.0105], [0.0036, 0.0135], [0.0026, 0.0163], [0, 0.0174]].map(([x, y]) => new THREE.Vector2(x, y)), 10);
    this.picked = { value: -1 };
    this.pins = new THREE.InstancedMesh(pin, new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: pinVertex, fragmentShader: pinFragment, uniforms: { uPick: this.picked } }), places.length);
    const m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1);
    this.points.forEach((p, i) => this.pins.setMatrixAt(i, m.compose(p.clone().multiplyScalar(r * 0.995), q.setFromUnitVectors(up, p), one)));
    this.pins.frustumCulled = false;
    this.ball.add(this.pins);
    this.root.add(this.ball);
    this.ray = new THREE.Raycaster();
    this.pose();
  }

  pose() {
    // Lean first, then spin around the leaning axis, so the axis stays on the brass arm until the visitor tips it.
    this.root.quaternion.setFromAxisAngle(this.across, this.pitch).multiply(new THREE.Quaternion().setFromAxisAngle(FRONT, -this.tilt * (1 - Math.min(1, Math.abs(this.pitch) * 1.2))));
    this.ball.rotation.y = this.spin;
    this.root.updateMatrixWorld(true);
  }

  drag(dx, dy) {
    this.goal = null;
    this.velocity = dx * 0.006;
    this.spin += this.velocity;
    this.pitch = THREE.MathUtils.clamp(this.pitch + dy * 0.005, -0.9, 0.9);
  }

  flyTo(i) {
    this.picked.value = i;
    const { lat, lon } = places[i];
    this.goal = { spin: near(-(lon + 90) * RAD + this.side, this.spin), pitch: THREE.MathUtils.clamp(lat * RAD - this.above, -0.9, 0.9) };
    this.velocity = 0;
  }

  rest() { this.picked.value = -1; this.goal = { spin: near(REST, this.spin), pitch: 0 }; }

  /** Returns true while something moved. */
  update(dt, still) {
    const { spin, pitch } = this;
    if (this.goal) {
      const k = still ? 1 : 1 - Math.exp(-dt * 5);
      this.spin += (this.goal.spin - this.spin) * k;
      this.pitch += (this.goal.pitch - this.pitch) * k;
      if (Math.abs(this.goal.spin - this.spin) + Math.abs(this.goal.pitch - this.pitch) < 0.002) this.goal = null;
    } else if (Math.abs(this.velocity) > 0.0004) {
      this.spin += this.velocity * dt * 60;
      this.velocity *= Math.exp(-dt * 2.2);
    }
    if (spin === this.spin && pitch === this.pitch) return false;
    this.pose();
    return true;
  }

  /** Index of the pin under a ray, 'ball' for the globe itself, or null. */
  hit(ray) {
    const p = ray.intersectSphere(new THREE.Sphere(this.root.position, this.radius * 1.04), new THREE.Vector3());
    if (!p) return null;
    this.ball.worldToLocal(p).normalize();
    let best = 'ball', angle = 0.075;
    this.points.forEach((q, i) => { const a = p.angleTo(q); if (a < angle) { angle = a; best = i; } });
    return best;
  }

  /** World position of a pin and whether it is on the visible side. */
  locate(i, camera) {
    const p = this.points[i].clone().multiplyScalar(this.radius * 1.1).applyMatrix4(this.ball.matrixWorld);
    const n = p.clone().sub(this.root.position).normalize();
    return { point: p, visible: n.dot(camera.position.clone().sub(p).normalize()) > 0.12 };
  }

  dispose() { this.ball.geometry.dispose(); this.ball.material.dispose(); this.pins.geometry.dispose(); this.pins.material.dispose(); this.pins.dispose(); }
}
