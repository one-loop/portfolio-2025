// Paste this into the browser console on the home page of the dev server (npm run dev) after the room has loaded.
// It downloads inkwide.png and inktall.png, which sketch.py turns into the drawing on the loading screen. Reload the page afterwards.
(async () => {
  const r = window.__room, c = r.camera, S = 1500;
  r.renderer.setAnimationLoop(null);
  r.print.fragmentShader = r.print.fragmentShader
    .replace('outColor = vec4(mix(plain, c, uComic), alpha) * show;', 'float raw = edge(p, vec2(width, 0.) * px, dist(p)); float idv = floor(data.b * 4095. + .5); outColor = vec4(raw, floor(idv / 256.) / 255., mod(idv, 256.) / 255., 1.); if (sky) { outColor.gb = vec2(1.); }')
    .replace('{ outColor = back * show; return; }', '{ outColor = vec4(0., 1., 1., 1.); return; }');
  r.print.needsUpdate = true;
  r.buffer.samples = 0; r.buffer.dispose();
  r.pigeon.mesh.visible = false;
  r.floaters.clear('z');
  for (const [name, away, fov, turn] of [['inkwide', 7.25, 42, 8], ['inktall', 12.5, 26, (Math.asin(1.45 / 12.5) * 180) / Math.PI]]) { // the same numbers are in LoadingScreen.js
    r.renderer.setPixelRatio(1); r.renderer.setSize(S, S, false);
    r.buffer.setSize(S, S); r.haloBuffer.setSize(188, 188); r.haloRaw.setSize(188, 188);
    r.print.uniforms.uRes.value.set(S, S); r.print.uniforms.uDpr.value = 1.5; r.print.uniforms.uFrame.value = 0;
    c.clearViewOffset(); c.aspect = 1; c.fov = fov;
    c.position.setFromSphericalCoords(away, (81 * Math.PI) / 180, (turn * Math.PI) / 180).add(r.target);
    c.lookAt(r.target); c.updateProjectionMatrix(); c.updateMatrixWorld();
    for (const k in r.walls) if (k !== 'core') { const hide = r.blocks(k); r.walls[k].fade.value = hide ? 0 : 1; r.walls[k].meshes.forEach((m) => { m.visible = !hide; }); }
    for (let i = 0; i < 2; i += 1) { r.sceneDirty = r.printDirty = true; r.render(); }
    Object.assign(document.createElement('a'), { href: r.canvas.toDataURL('image/png'), download: `${name}.png` }).click();
    await new Promise((go) => { setTimeout(go, 500); });
  }
})();
