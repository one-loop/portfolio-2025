import * as THREE from 'three';

const CELL = 192, GLYPHS = ['z', 'note', 'notes', 'heart'];
const INK = '#2a1650';

/** Small comic symbols that rise and break up into dots: z's over the cat, notes over the record, hearts when you pet it. */
export default class Floaters {
  constructor(scene, material, count = 14) {
    const canvas = document.createElement('canvas');
    canvas.width = CELL * GLYPHS.length;
    canvas.height = CELL;
    const g = canvas.getContext('2d');
    GLYPHS.forEach((name, i) => { g.save(); g.translate(i * CELL, 0); g.scale(CELL / 100, CELL / 100); this[name](g); g.restore(); });
    this.texture = new THREE.CanvasTexture(canvas);
    Object.assign(this.texture, { colorSpace: THREE.NoColorSpace, anisotropy: 4 });
    this.geometry = new THREE.PlaneGeometry(1, 1);
    this.pool = Array.from({ length: count }, () => {
      const mesh = new THREE.Mesh(this.geometry, material(this.texture));
      Object.assign(mesh, { visible: false, frustumCulled: false, matrixAutoUpdate: false });
      scene.add(mesh);
      return { mesh, life: 0 };
    });
  }

  /** Fills are white, so each symbol can be tinted. The outline is part of the drawing. */
  shape(g, path) {
    g.lineJoin = g.lineCap = 'round';
    g.strokeStyle = INK;
    g.lineWidth = 15;
    path();
    g.stroke();
    g.fillStyle = '#fff';
    path();
    g.fill();
  }

  z(g) { this.shape(g, () => { g.beginPath(); [[20, 20], [80, 16], [82, 34], [48, 66], [82, 64], [80, 84], [18, 86], [16, 68], [51, 37], [21, 39]].forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); }); }

  note(g) { this.shape(g, () => { g.beginPath(); g.ellipse(38, 76, 19, 14, -0.35, 0, 7); g.moveTo(47, 74); g.lineTo(47, 14); g.quadraticCurveTo(60, 32, 80, 38); g.lineTo(79, 54); g.quadraticCurveTo(66, 48, 56, 43); g.lineTo(56, 76); g.closePath(); }); }

  notes(g) { this.shape(g, () => { g.beginPath(); g.ellipse(27, 78, 16, 12, -0.35, 0, 7); g.moveTo(87, 68); g.ellipse(71, 68, 16, 12, -0.35, 0, 7); g.moveTo(34, 78); g.lineTo(34, 24); g.lineTo(87, 12); g.lineTo(87, 68); g.lineTo(78, 68); g.lineTo(78, 34); g.lineTo(43, 42); g.lineTo(43, 78); g.closePath(); }); }

  heart(g) { this.shape(g, () => { g.beginPath(); g.moveTo(50, 86); g.bezierCurveTo(4, 54, 10, 14, 34, 14); g.bezierCurveTo(44, 14, 50, 24, 50, 30); g.bezierCurveTo(50, 24, 56, 14, 66, 14); g.bezierCurveTo(90, 14, 96, 54, 50, 86); g.closePath(); }); }

  /** still: a number from 0 to 1 pins the symbol at that part of its way up, for people who prefer no motion. */
  add(glyph, from, { color = [1, 1, 1], size = 0.12, rise = 0.5, drift = 0.12, life = 3.2, still } = {}) {
    const p = this.pool.find((q) => q.life <= 0);
    if (!p) return;
    Object.assign(p, { life, full: life, from: from.clone(), size, rise, drift, still, turn: Math.random() * 6.28, tag: glyph });
    const u = p.mesh.material.uniforms;
    u.uCell.value.set(GLYPHS.indexOf(glyph) / GLYPHS.length, 1 / GLYPHS.length);
    u.uTint.value.fromArray(color);
    p.mesh.visible = true;
    this.move(p);
  }

  clear(...glyphs) { for (const p of this.pool) if (glyphs.includes(p.tag)) { p.life = 0; p.mesh.visible = false; } }

  update(dt) {
    for (const p of this.pool) {
      if (p.life <= 0 || p.still !== undefined) continue;
      p.life -= dt;
      p.mesh.visible = p.life > 0;
      if (p.mesh.visible) this.move(p);
    }
  }

  move(p) {
    const k = p.still ?? 1 - p.life / p.full, u = p.mesh.material.uniforms;
    p.at = p.from.clone();
    p.at.y += p.rise * k;
    p.at.x += p.drift * k + 0.035 * Math.sin(k * 7 + p.turn);
    p.scale = p.size * (0.55 + 0.45 * k) * Math.min(1, k * 7 + 0.25);
    p.tilt = 0.22 * Math.sin(k * 6 + p.turn);
    u.uFade.value = Math.min(1, (1 - k) / 0.3);
  }

  /** Turns everything towards the camera. */
  face(camera) {
    const turn = new THREE.Quaternion(), axis = new THREE.Vector3(0, 0, 1), scale = new THREE.Vector3();
    for (const p of this.pool) {
      if (!p.mesh.visible) continue;
      p.mesh.matrix.compose(p.at, turn.setFromAxisAngle(axis, p.tilt).premultiply(camera.quaternion), scale.setScalar(p.scale));
      p.mesh.matrixWorld.copy(p.mesh.matrix);
    }
  }

  dispose() { this.texture.dispose(); }
}
