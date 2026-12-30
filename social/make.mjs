// Makes the link preview and the social media banners from the 3D room.
//   npm run dev        (the room can only be posed on the development server)
//   node social/make.mjs [names]        for example: node social/make.mjs x linkedin
// Needs Google Chrome. The link preview goes to public/images, everything else stays in this folder.
import { spawn } from 'child_process';
import { mkdtempSync, rmSync, writeFileSync } from 'fs';
import { tmpdir } from 'os';
import path from 'path';
import { fileURLToPath } from 'url';

const here = path.dirname(fileURLToPath(import.meta.url)), URL_ = process.env.SITE || 'http://localhost:3000/', OUT = process.env.OUT;
const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const NAME = '<h1>Saad<br>Sifar</h1>', LINE = '<p>AI researcher and computer<br>science student at NYU Abu Dhabi</p>', SITE = '<b>saadsifar.com</b>';

// size: in pixels, and scale times as large in the file. view: camera position, what it looks at, and the height of the view in degrees.
// calm: without the Z's of the cat, which are huge from up close. shift: how far the room moves right and down, as a share of the picture. css: where the text goes.
const FORMATS = {
  preview: { file: '../public/images/preview.jpg', size: [1200, 630], scale: 1, time: 'dusk', view: [[.92, 2.42, 6.75], [0, 1.42, 0], 30], shift: [.24, 0], html: `<div>${NAME}${LINE}${SITE}</div>`, css: 'div { left: 60px; bottom: 54px } h1 { font-size: 128px } p { font-size: 22px } b { font-size: 21px }' },
  github: { file: 'github.jpg', size: [1280, 640], scale: 1, time: 'dusk', view: [[.92, 2.42, 6.75], [0, 1.42, 0], 30], shift: [.24, 0], html: `<div>${NAME}${LINE}${SITE}</div>`, css: 'div { left: 68px; bottom: 56px } h1 { font-size: 134px } p { font-size: 23px } b { font-size: 21px }' },
  x: { file: 'x-banner.jpg', size: [1500, 500], scale: 2, time: 'dusk', calm: true, view: [[.0, 1.98, 2.75], [-.07, 1.01, -1.6], 23], shift: [0, 0], html: SITE, css: 'b { right: 26px; bottom: 26px; font-size: 21px }' },
  linkedin: { file: 'linkedin-banner.jpg', size: [1584, 396], scale: 2, time: 'dusk', calm: true, view: [[.0, 1.75, 2.75], [-.07, 1.12, -1.6], 17.5], shift: [0, 0], html: SITE, css: 'b { right: 26px; bottom: 26px; font-size: 21px }' },
  square: { file: 'square-post.jpg', size: [1080, 1080], scale: 1, time: 'dusk', view: [[.92, 2.42, 6.75], [0, 1.4, 0], 37], shift: [0, .165], html: `<div>${NAME.replace('<br>', ' ')}${LINE.replace('<br>', ' ')}</div>${SITE}`, css: 'div { left: 0; right: 0; top: 42px; text-align: center } h1 { font-size: 116px } p { font-size: 26px } b { right: 40px; bottom: 40px; font-size: 24px }' },
  story: { file: 'story.jpg', size: [1080, 1920], scale: 1, time: 'night', view: [[.92, 2.42, 6.75], [0, 1.4, 0], 56], shift: [0, .155], html: `<div>${NAME}${LINE}</div>${SITE}`, css: 'div { left: 0; right: 0; top: 240px; text-align: center } h1 { font-size: 190px } p { font-size: 38px } b { left: 50%; transform: translateX(-50%); bottom: 230px; font-size: 34px }' },
};
const LOOK = `
  #card { position: fixed; inset: 0; z-index: 2147483647; overflow: hidden; color: #f6f3f7; background:
    radial-gradient(60% 90% at 78% 4%, rgba(74, 70, 168, .55), transparent 70%), radial-gradient(55% 80% at 96% 100%, rgba(150, 62, 128, .45), transparent 70%), radial-gradient(60% 80% at 0% 0%, rgba(86, 44, 104, .6), transparent 70%), #171829; }
  #card::before { content: ''; position: absolute; inset: 0; background: linear-gradient(rgba(255,255,255,.035) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.035) 1px, transparent 1px); background-size: 48px 48px; }
  #card img { position: absolute; inset: 0; width: 100%; height: 100%; }
  #card div, #card > b { position: absolute; }
  #card h1 { margin: 0 0 .2em -.04em; font: 400 100px/.84 'New Spirit', serif; font-family: var(--font-new-spirit), 'New Spirit', serif; letter-spacing: -.02em; text-align: inherit; color: #fff; }
  #card p { margin: 0; font-family: var(--font-inter), sans-serif; font-weight: 400; line-height: 1.42; color: #d9d5e4; }
  #card b { display: inline-block; padding: .38em .62em .42em; background: #fff4dc; color: #17122b; border: 3px solid #17122b; box-shadow: 5px 5px 0 rgba(23, 18, 43, .6); font-family: var(--font-inter), sans-serif; font-weight: 700; line-height: 1.1; }
  #card div b { margin-top: 1.25em; }`;

/** Runs in the page: poses the room and lays the text over a picture of it. */
async function compose({ size: [w, h], time, view: [from, to, fov], shift, calm, html, css }, look, scale) {
  const wait = (ms) => new Promise((r) => { setTimeout(r, ms); }), R = window.__room;
  R.picked = true;
  R.controls.enabled = false;
  R.fit = () => {
    const bw = w * scale, bh = h * scale, u = R.print.uniforms;
    R.wake(); // draw the room before the ink, or the ink brings the depth texture back in its old size
    R.dpr = scale; R.renderer.setDrawingBufferSize(w, h, scale); R.buffer.samples = 4; R.buffer.dispose(); R.buffer.setSize(bw, bh);
    [R.haloBuffer, R.haloRaw].forEach((b) => b.setSize(Math.ceil(bw / 8), Math.ceil(bh / 8)));
    u.uRes.value.set(bw, bh); u.uDpr.value = scale; R.dotSize.value = 7 * scale;
  };
  R.set({ rain: 1, snow: 0 });
  if (R.posed !== time) { await R.setTime(time); await wait(4000); }
  R.posed = time;
  R.fit();
  R.pigeon.mesh.visible = false;
  Object.assign(R.camera, { fov, aspect: w / h });
  R.camera.position.set(...from);
  R.controls.target.set(...to);
  R.camera.lookAt(R.controls.target);
  R.camera.setViewOffset(w, h, -shift[0] * w, -shift[1] * h, w, h);
  R.print.uniforms.uCentre.value.set(0.5 + shift[0], 0.5 - shift[1]);
  await wait(1800); // walls in front of the camera fade out
  R.camera.position.set(...from);
  R.camera.lookAt(R.controls.target);
  if (calm) R.floaters.clear('z');
  R.sceneDirty = true;
  R.render();
  const img = new Image();
  img.src = R.canvas.toDataURL('image/png');
  await img.decode();
  document.getElementById('card')?.remove();
  const card = Object.assign(document.createElement('div'), { id: 'card', innerHTML: `<style>${look} ${css.replace(/(^|\} )/g, '$1#card ')}</style>${html}` });
  card.insertBefore(img, card.children[1]);
  document.body.append(card);
  document.querySelector('nextjs-portal')?.remove();
  await document.fonts.ready;
  await wait(300);
  return [R.canvas.width, R.canvas.height];
}

const wait = (ms) => new Promise((r) => { setTimeout(r, ms); }), dir = mkdtempSync(path.join(tmpdir(), 'social-')), port = 9477;
const chrome = spawn(CHROME, ['--headless=new', '--mute-audio', '--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', `--remote-debugging-port=${port}`, `--user-data-dir=${dir}`, 'about:blank'], { stdio: 'ignore' });
try {
  let page;
  for (let i = 0; i < 80 && !page; i++) { await wait(200); page = await fetch(`http://127.0.0.1:${port}/json`).then((r) => r.json()).then((l) => l.find((t) => t.type === 'page')).catch(() => null); }
  const ws = new WebSocket(page.webSocketDebuggerUrl), open = {};
  let id = 0;
  await new Promise((r) => { ws.onopen = r; });
  ws.onmessage = (m) => { const d = JSON.parse(m.data); open[d.id]?.(d); };
  const send = (method, params = {}) => new Promise((r) => { open[++id] = r; ws.send(JSON.stringify({ id, method, params })); });
  const js = async (expression) => { const { result } = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (result.exceptionDetails) throw new Error(result.exceptionDetails.exception?.description); return result.result.value; };
  const screen = (w, h, deviceScaleFactor) => send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor, mobile: false });
  await screen(1440, 900, 1);
  await send('Page.navigate', { url: URL_ });
  for (let i = 0; i < 90 && !(await js('!!(window.__room?.loaded && __room.print.uniforms.uReveal.value >= 1)')); i++) await wait(500);
  const only = process.argv.slice(2);
  for (const [name, f] of Object.entries(FORMATS)) {
    if (only.length && !only.includes(name)) continue;
    await screen(...f.size, f.scale);
    await wait(500);
    const drawn = await js(`(${compose})(${JSON.stringify(f)}, ${JSON.stringify(LOOK)}, 2)`);
    const shot = await send('Page.captureScreenshot', { format: 'jpeg', quality: 90 }), file = OUT ? path.join(OUT, path.basename(f.file)) : path.join(here, f.file), data = Buffer.from(shot.result.data, 'base64');
    writeFileSync(file, data);
    console.log(name, f.size.map((v) => v * f.scale).join('x'), `${Math.round(data.length / 1024)} KB`, drawn);
  }
} finally {
  chrome.kill();
  await wait(500);
  rmSync(dir, { recursive: true, force: true });
}
