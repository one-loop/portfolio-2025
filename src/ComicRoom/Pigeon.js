import * as THREE from 'three';

const CELL = 256, FRAMES = 6; // standing, head forward, looking round, pecking, wings up, wings down
const SIZE = 0.24; // one frame, in metres

/** A pigeon that now and then lands outside the window, looks around, pecks and leaves. */
export default class Pigeon {
  constructor(scene, material, [left, right, sill], depth) {
    const canvas = document.createElement('canvas');
    canvas.width = CELL * FRAMES;
    canvas.height = CELL;
    const g = canvas.getContext('2d');
    for (let i = 0; i < FRAMES; i += 1) { g.save(); g.translate(i * CELL, 0); g.beginPath(); g.rect(0, 0, CELL, CELL); g.clip(); this.draw(g, i); g.restore(); }
    this.texture = new THREE.CanvasTexture(canvas);
    Object.assign(this.texture, { colorSpace: THREE.NoColorSpace, anisotropy: 4 });
    this.mesh = new THREE.Mesh(new THREE.PlaneGeometry(SIZE, SIZE).translate(0, SIZE / 2, 0), material(this.texture));
    Object.assign(this.mesh, { visible: false, matrixAutoUpdate: false });
    scene.add(this.mesh);
    this.ends = [left, right];
    this.home = new THREE.Vector3(0, sill, depth);
    this.state = 'away';
    this.wait = 7;
  }

  draw(g, frame) {
    const flying = frame > 3, [hx, hy] = [[168, 78], [184, 84], [160, 76], [200, 176], [190, 104], [190, 104]][frame];
    const oval = (x, y, rx, ry, turn, fill) => { g.beginPath(); g.ellipse(x, y, rx, ry, turn, 0, 7); g.fillStyle = fill; g.fill(); };
    const shape = (points, fill) => { g.beginPath(); points.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); g.fillStyle = fill; g.fill(); };
    if (flying && frame === 4) shape([[92, 140], [40, 20], [84, 40], [124, 34], [150, 130]], '#6d779f'); // far wing
    if (!flying) { g.strokeStyle = '#e0616c'; g.lineWidth = 8; g.lineCap = 'round'; g.beginPath(); for (const x of [116, 140]) { g.moveTo(x, 206); g.lineTo(x + 2, 247); g.lineTo(x + 18, 249); } g.stroke(); }
    shape([[70, 150], [10, flying ? 150 : 196], [22, flying ? 176 : 216], [90, 190]], '#5d668f'); // tail
    oval(120, 158, 66, 48, flying ? 0.05 : -0.28, '#98a1c4');
    g.strokeStyle = '#5b6b8f'; g.lineWidth = 46; g.lineCap = 'round'; g.beginPath(); g.moveTo(154, 140); g.lineTo(hx, hy); g.stroke();
    g.strokeStyle = '#3f9a7c'; g.lineWidth = 40; g.beginPath(); g.moveTo(158, 132); g.lineTo(158 + (hx - 158) * 0.4, 132 + (hy - 132) * 0.4); g.stroke();
    g.strokeStyle = '#8a5fb0'; g.lineWidth = 42; g.beginPath(); g.moveTo(152, 146); g.lineTo(154, 142); g.stroke();
    oval(hx, hy, 26, 24, 0, '#5b6b8f');
    const way = frame === 2 ? -1 : 1, down = frame === 3 ? 14 : 0; // looking round turns the beak to the other side
    shape([[hx + way * 20, hy - 6], [hx + way * 46, hy + 5 + down], [hx + way * 20, hy + 10]], '#3a3550');
    oval(hx + way * 19, hy - 5, 7, 5, 0, '#f3efe8');
    oval(hx + way * 8, hy - 6, 7.5, 7.5, 0, '#ff8a3a');
    oval(hx + way * 8, hy - 6, 3.6, 3.6, 0, '#1b1430');
    if (frame === 4) shape([[82, 156], [66, 14], [104, 34], [140, 24], [158, 140]], '#c3cae2');
    else if (frame === 5) shape([[88, 146], [58, 246], [104, 236], [134, 250], [156, 150]], '#c3cae2');
    else {
      oval(104, 160, 54, 32, -0.30, '#c3cae2');
      g.strokeStyle = '#4a4f74'; g.lineWidth = 9; g.beginPath(); g.moveTo(66, 160); g.lineTo(86, 192); g.moveTo(88, 150); g.lineTo(110, 186); g.stroke(); // the two dark bars
    }
  }

  /** Off it goes. Returns false when there is no pigeon to scare. */
  scare() { if (this.state !== 'sits' && this.state !== 'lands') return false; this.go('leaves', 1.1); return true; }

  go(state, wait) { this.state = state; this.wait = this.length = wait; }

  /** welcome: it stays away late at night. place: where on the sill it lands, from 0 to 1. Returns true while there is something to draw. */
  update(dt, time, welcome, place) {
    this.wait -= dt;
    if (this.wait <= 0) {
      if (this.state === 'away') { if (welcome) { this.home.x = THREE.MathUtils.lerp(...this.ends, place); this.go('lands', 1.3); } else this.wait = 4; } else if (this.state === 'lands') this.go('sits', 11 + Math.random() * 8);
      else if (this.state === 'sits') this.go('leaves', 1.1);
      else this.go('away', 14 + Math.random() * 16);
    }
    const { mesh, home, state } = this, k = 1 - Math.max(0, this.wait) / this.length;
    const was = mesh.visible;
    mesh.visible = state !== 'away';
    if (!mesh.visible) return was;
    let frame = 0, x = home.x, y = home.y;
    if (state === 'sits') {
      const beat = Math.floor(time * 2.2) % 23; // a fixed little routine
      frame = [0, 1, 0, 1, 0, 0, 2, 2, 0, 0, 3, 0, 3, 3, 0, 1, 0, 0, 2, 0, 0, 1, 0][beat];
      x += [0, 0, 0.012, 0.012, 0.024, 0.024, 0.024, 0.024, 0.024, 0.024, 0.024, 0.024, 0.024, 0.024, 0.024, 0.024, 0.012, 0.012, 0.012, 0.012, 0.012, 0, 0][beat];
    } else {
      const far = state === 'lands' ? (1 - k) ** 2 : k ** 1.6;
      frame = Math.floor(time * 12) % 2 ? 4 : 5;
      x += far * (state === 'lands' ? -1.5 : 1.7);
      y += far * 1.05;
    }
    mesh.material.uniforms.uCell.value.set(frame / FRAMES, 1 / FRAMES);
    mesh.matrix.makeTranslation(x, y, home.z);
    mesh.matrixWorld.copy(mesh.matrix);
    return true;
  }

  dispose() { this.texture.dispose(); }
}
