import * as THREE from 'three';

const W = 512, H = 630, TOP = 236; // the page in pixels, and how much of it is the picture
const INK = '#23203f', RED = '#e0383e', PEN = 'rgba(224, 56, 62, .82)', PAPER = '#fff8e6';
// Sky, sun, three hills from far to near, and what is in the air. January first.
const MONTHS = [
  ['#a9d4ee', '#fff6d8', '#8fb0dc', '#c9dcf2', '#ffffff', 'snow'], ['#f7b9c4', '#fff0d0', '#d98aa8', '#b9658f', '#7d3f70', 'hearts'], ['#bfe6df', '#ffe37a', '#8ccf9a', '#5fb37c', '#3a8a66', 'petals'],
  ['#9fd6f0', '#fff3b0', '#a5d86f', '#6fbf5b', '#3f9a55', 'rain'], ['#ffd9a8', '#fff6c8', '#f3a37c', '#7fc06a', '#3f8f5a', 'petals'], ['#7fd0f0', '#ffe25c', '#f7d48a', '#f0b85e', '#e09544', 'birds'],
  ['#ff9a5c', '#ffe25c', '#f0704a', '#c9483f', '#8a2f45', 'birds'], ['#ffc65c', '#fff3c0', '#f0954a', '#d9743a', '#a84f36', 'birds'], ['#f2c98a', '#ff9a5c', '#c98a5a', '#a0633f', '#6f4236', 'leaves'],
  ['#5a3f86', '#ffb03a', '#40306b', '#2f2454', '#1f1a3d', 'stars'], ['#e9b08a', '#fff0d0', '#b5735a', '#8a4f4a', '#5a3547', 'leaves'], ['#2f4a86', '#fff6d8', '#4a6cab', '#a9c4e8', '#ffffff', 'snow'],
];
const inAir = {
  snow: (g, x, y, s) => { g.fillStyle = '#fff'; g.beginPath(); g.arc(x, y, 2 + s * 4, 0, 7); g.fill(); },
  stars: (g, x, y, s) => { if (y > 130) return; g.fillStyle = '#ffe9a8'; g.beginPath(); g.arc(x, y, 1.5 + s * 2, 0, 7); g.fill(); },
  rain: (g, x, y) => { g.strokeStyle = '#4f86c9'; g.lineWidth = 3; g.beginPath(); g.moveTo(x, y); g.lineTo(x - 5, y + 16); g.stroke(); },
  petals: (g, x, y, s) => { g.fillStyle = s > 0.5 ? '#ff8fb0' : '#fff'; g.beginPath(); g.ellipse(x, y, 7, 4, s * 6, 0, 7); g.fill(); },
  leaves: (g, x, y, s) => { g.fillStyle = s > 0.5 ? '#e0563a' : '#ffc23a'; g.beginPath(); g.ellipse(x, y, 9, 5, s * 6, 0, 7); g.fill(); },
  hearts: (g, x, y, s) => { const k = 5 + s * 5; g.fillStyle = '#e0405e'; g.beginPath(); g.moveTo(x, y + k); g.bezierCurveTo(x - 2 * k, y - k * 0.4, x - k * 0.7, y - k * 1.5, x, y - k * 0.4); g.bezierCurveTo(x + k * 0.7, y - k * 1.5, x + 2 * k, y - k * 0.4, x, y + k); g.fill(); },
  birds: (g, x, y, s) => { if (s < 0.62 || y > 110) return; g.strokeStyle = INK; g.lineWidth = 3; g.beginPath(); g.arc(x - 7, y, 8, -2.6, -0.4); g.arc(x + 7, y, 8, -2.7, -0.5); g.stroke(); },
};

/** The front page of the wall calendar: this month, with the days that have passed crossed out. */
export default class Calendar {
  /** mesh: the page as it comes out of the bake, rect: where its picture is in the artwork */
  constructor(mesh, { size, rect }, material) {
    this.canvas = document.createElement('canvas');
    this.canvas.width = W;
    this.canvas.height = H;
    this.texture = new THREE.CanvasTexture(this.canvas);
    Object.assign(this.texture, { flipY: false, colorSpace: THREE.NoColorSpace, anisotropy: 8 });
    const uv = mesh.geometry.attributes.uv2.clone(), [x, y, w, h] = rect;
    for (let i = 0; i < uv.count; i += 1) uv.setXY(i, (uv.getX(i) * size[0] - x) / w, (uv.getY(i) * size[1] - y) / h);
    mesh.geometry.setAttribute('uv2', uv);
    mesh.material = material(this.texture);
  }

  /** today: { year, month (from 0), day }. Returns whether the page looks different now. */
  show(today) {
    const key = [today.year, today.month, today.day].join();
    if (key === this.key) return false;
    this.key = key;
    this.draw(today);
    return true;
  }

  draw({ year, month, day: today }) {
    const g = this.canvas.getContext('2d'), first = new Date(Date.UTC(year, month, 1)), [sky, sun, far, middle, near, air] = MONTHS[month];
    const font = (size, weight = 800) => { g.font = `${weight} ${size}px ${getComputedStyle(document.body).getPropertyValue('--font-inter') || 'sans-serif'}, sans-serif`; };
    g.fillStyle = PAPER;
    g.fillRect(0, 0, W, H);
    // the picture
    g.save();
    g.beginPath(); g.rect(0, 0, W, TOP); g.clip();
    g.fillStyle = sky; g.fillRect(0, 0, W, TOP);
    g.fillStyle = sun; g.beginPath(); g.arc(330, 96, 44, 0, 7); g.fill();
    g.fillStyle = 'rgba(255, 255, 255, .28)';
    for (let y = 8; y < TOP; y += 14) for (let x = (y / 14) % 2 < 1 ? 4 : 11; x < W; x += 14) { g.beginPath(); g.arc(x, y, Math.max(0, 4.4 - Math.hypot(x - 330, y - 96) / 42), 0, 7); g.fill(); }
    [[far, 142, 30, 0.013, 1.2], [middle, 176, 22, 0.017, 4 + month], [near, 210, 16, 0.012, 2.4]].forEach(([color, base, tall, wide, from]) => {
      g.beginPath(); g.moveTo(-5, TOP + 5);
      for (let x = -5; x <= W + 5; x += 8) g.lineTo(x, base + Math.sin(x * wide + from) * tall + Math.sin(x * wide * 2.3 + from) * tall * 0.3);
      g.lineTo(W + 5, TOP + 5); g.closePath(); g.fillStyle = color; g.fill(); g.strokeStyle = INK; g.lineWidth = 4; g.stroke();
    });
    for (let i = 0; i < 30; i += 1) inAir[air](g, (i * 137.5 + 20) % W, 14 + ((i * 71.3) % 170), (i * 0.381 + 0.2) % 1);
    g.restore();
    g.fillStyle = INK; g.fillRect(0, TOP - 3, W, 6);
    // the days, weeks starting on Monday
    g.textBaseline = 'middle';
    g.textAlign = 'left'; g.fillStyle = RED; font(50);
    g.fillText(first.toLocaleDateString('en-US', { month: 'long', timeZone: 'UTC' }), 26, TOP + 46);
    g.textAlign = 'right'; g.fillStyle = INK; font(34, 700);
    g.fillText(year, W - 28, TOP + 48);
    g.textAlign = 'center';
    const cell = (W - 40) / 7, offset = (first.getUTCDay() + 6) % 7, days = new Date(Date.UTC(year, month + 1, 0)).getUTCDate(), rows = Math.ceil((offset + days) / 7), step = Math.min(50, 250 / rows);
    font(22, 700);
    [...'MTWTFSS'].forEach((d, i) => { g.fillStyle = i > 4 ? RED : '#8a84a8'; g.fillText(d, 20 + (i + 0.5) * cell, TOP + 94); });
    font(29, 700);
    for (let day = 1; day <= days; day += 1) {
      const at = offset + day - 1, x = 20 + ((at % 7) + 0.5) * cell, y = TOP + 130 + Math.floor(at / 7) * step;
      g.fillStyle = at % 7 > 4 ? RED : INK;
      g.fillText(day, x, y);
      if (day < today) { // two strokes of a felt pen, never quite the same
        const r = (k) => 15 + ((day * 7.3 + k * 3.7) % 5);
        g.strokeStyle = PEN; g.lineWidth = 3.6; g.lineCap = 'round';
        g.beginPath(); g.moveTo(x - r(1), y - r(2)); g.lineTo(x + r(3), y + r(4) - 1); g.moveTo(x + r(5), y - r(6)); g.lineTo(x - r(7), y + r(8) - 1); g.stroke();
      }
    }
    this.texture.needsUpdate = true;
  }

  dispose() { this.texture.dispose(); }
}
