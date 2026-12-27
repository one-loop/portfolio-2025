'use client';
import React, { useEffect, useRef, useState } from 'react';

// Five pictures taken from the running room, all from the same camera, added up by the same formula the site uses.
const BASE = '/projects/portfolio-2027/lab-';
const LAYERS = ['albedo', 'base', 'lamps', 'extra', 'mask'];
const SIZE = [1100, 1051];

// `top` is how strong the light is at 100%. The colors and strengths are the ones in src/ComicRoom/room.js.
const SITE = [
  { key: 'window', label: 'Window', color: '#b4bdff', top: 0.88, level: 1 },
  { key: 'lamps', label: 'Lamps', color: '#ff9233', top: 1.4, level: 1 },
  { key: 'fairy', label: 'Fairy lights', color: '#ff6f28', top: 1.15, level: 1 },
  { key: 'bedside', label: 'Salt lamp', color: '#ff5e2f', top: 1.35, level: 1 },
  { key: 'neon', label: 'Neon loop', color: '#ff257b', top: 1.5, level: 1 },
  { key: 'screens', label: 'Screens', color: '#8abfff', top: 1.15, level: 1 },
];
const only = (levels) => SITE.map((l) => ({ ...l, level: levels[l.key] ?? 0 }));
const PRESETS = [['As on the site', SITE], ['Lamps out', only({ window: 1, screens: 1 })], ['Just the neon', only({ neon: 1.5 })], ['Salt lamp and stars', only({ fairy: 0.9, bedside: 1.2 })]];
const VIEWS = [['Lit', 0], ['Paint only', 1], ['Light only', 2]];

const vertex = `#version 300 es
out vec2 vUv; void main() { vec2 p = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 4. - 1.; vUv = vec2(p.x, -p.y) * .5 + .5; gl_Position = vec4(p, 0., 1.); }`;
const fragment = `#version 300 es
precision highp float;
in vec2 vUv; out vec4 outColor;
uniform sampler2D albedo, base, lamps, extra, mask;
uniform vec3 uLight[6]; uniform float uLevel[6]; uniform int uView;
float luma(vec3 c) { return dot(c, vec3(.2126, .7152, .0722)); }
vec3 toLinear(vec3 c) { return mix(c / 12.92, pow((c + .055) / 1.055, vec3(2.4)), step(.04045, c)); }
vec3 toSRGB(vec3 c) { c = clamp(c, 0., 1.); return mix(c * 12.92, 1.055 * pow(c, vec3(1. / 2.4)) - .055, step(.0031308, c)); }
vec3 decode(vec3 c) { return c * c * 4.; }
void main() {
  vec4 m = texture(mask, vUv); vec3 paint = texture(albedo, vUv).rgb, l1 = texture(lamps, vUv).rgb, l2 = texture(extra, vUv).rgb, c;
  if (m.g > .5) {                       // bulbs and screens glow by themselves
    float on = m.b > .5 ? 1. : clamp(l1.r * uLevel[1] + l1.g * uLevel[2] + l1.b * uLevel[3] + l2.g * uLevel[4], 0., 1.);
    c = uView == 2 ? vec3(on) * .9 : paint * (uView == 1 ? 1. : mix(.4, 1., on));
  } else {
    vec3 a = decode(l1), b = decode(l2);
    vec3 light = decode(texture(base, vUv).rgb) * uLight[0] + a.r * uLight[1] + a.g * uLight[2] + a.b * uLight[3] + b.r * vec3(.3, .38, .86) * uLevel[0] + b.g * uLight[4] + b.b * uLight[5];
    float hot = luma(light); light = mix(light, vec3(hot) * vec3(1.10, 1., .84), smoothstep(.9, 3.2, hot) * .55);
    light *= mix(1., clamp(pow(max(luma(light), .001) / .55, .38), .45, 1.5), .85);
    c = uView == 1 ? toLinear(paint) : (uView == 2 ? vec3(.62) : toLinear(paint)) * light;
    if (uView != 1) c = c * (1. + c * .12) / (1. + c * .32);
    c = toSRGB(c);
  }
  float shape = smoothstep(.35, .65, m.r); outColor = vec4(c, 1.) * shape;
}`;

const rgb = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255);

function build(canvas, images) {
  const gl = canvas.getContext('webgl2', { alpha: true, antialias: false, depth: false, preserveDrawingBuffer: false });
  if (!gl) throw new Error('WebGL 2 is not available');
  const program = gl.createProgram();
  [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]].forEach(([type, source]) => { const s = gl.createShader(type); gl.shaderSource(s, source); gl.compileShader(s); gl.attachShader(program, s); });
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(program) || 'The shader did not compile');
  gl.useProgram(program);
  gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
  images.forEach((image, i) => {
    gl.activeTexture(gl.TEXTURE0 + i);
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image);
    [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]].forEach(([k, v]) => gl.texParameteri(gl.TEXTURE_2D, k, v));
    gl.uniform1i(gl.getUniformLocation(program, LAYERS[i]), i);
  });
  const at = (name) => gl.getUniformLocation(program, name);
  const uLight = at('uLight'), uLevel = at('uLevel'), uView = at('uView');
  return {
    draw(lights, view) {
      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.uniform3fv(uLight, lights.flatMap((l) => rgb(l.color).map((c) => c * l.top * l.level)));
      gl.uniform1fv(uLevel, lights.map((l) => l.level));
      gl.uniform1i(uView, view);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    },
    dispose() { gl.getExtension('WEBGL_lose_context')?.loseContext(); },
  };
}

const load = (name) => new Promise((resolve, reject) => { const i = new Image(); i.onload = () => resolve(i); i.onerror = () => reject(new Error(`Could not load ${name}`)); i.src = `${BASE}${name}.webp`; });

export default function LightLab() {
  const stage = useRef(null);
  const lab = useRef(null);
  const [state, setState] = useState('waiting');
  const [lights, setLights] = useState(SITE);
  const [view, setView] = useState(0);

  useEffect(() => {
    let gone = false, canvas;
    const io = new IntersectionObserver(async ([e]) => {
      if (!e.isIntersecting) return;
      io.disconnect();
      try {
        const images = await Promise.all(LAYERS.map(load));
        if (gone) return;
        canvas = document.createElement('canvas'); // a fresh one each time, because a lost WebGL context cannot be reused
        [canvas.width, canvas.height] = SIZE;
        lab.current = build(canvas, images);
        stage.current.prepend(canvas);
        setState('ready');
      } catch (err) { console.error(err); if (!gone) setState('failed'); }
    }, { rootMargin: '400px' });
    io.observe(stage.current);
    return () => { gone = true; io.disconnect(); lab.current?.dispose(); lab.current = null; canvas?.remove(); };
  }, []);

  useEffect(() => { if (state === 'ready') lab.current?.draw(lights, view); }, [state, lights, view]);

  const change = (i, next) => { setLights((all) => all.map((l, j) => (j === i ? { ...l, ...next } : l))); if (view === 1) setView(0); };

  return (
    <div className="ub-figure pf-light">
      <div className="pf-light-stage" ref={stage} role="img" aria-label="The room, lit by the lights set next to it">
        {state !== 'ready' && (
          <div className="pf-lab-overlay">
            {state === 'failed' ? <><img src="/projectthumbnails/portfolioroom-2027.webp" alt="" /><span>This demo needs WebGL 2, so here is a still picture instead.</span></> : <span>Loading the room…</span>}
          </div>
        )}
      </div>
      <div className="pf-light-side">
        <div className="ub-tabs" role="group" aria-label="What to show">
          {VIEWS.map(([label, v]) => <button key={label} type="button" className={`ub-tab ${view === v ? 'is-on' : ''}`} aria-pressed={view === v} onClick={() => setView(v)}>{label}</button>)}
        </div>
        <div className="pf-light-rows">
          {lights.map((l, i) => (
            <div className="pf-light-row" key={l.key}>
              <input type="color" className="pf-swatch pf-swatch-lg" value={l.color} onChange={(e) => change(i, { color: e.target.value })} aria-label={`${l.label} color`} />
              <label htmlFor={`light-${l.key}`}>{l.label}</label>
              <output htmlFor={`light-${l.key}`}>{Math.round(l.level * 100)}%</output>
              <input id={`light-${l.key}`} type="range" min="0" max="1.5" step="0.01" value={l.level} onChange={(e) => change(i, { level: +e.target.value })} />
            </div>
          ))}
        </div>
        <div className="pf-light-presets">
          {PRESETS.map(([label, set]) => <button key={label} type="button" className="ub-button ub-button-ghost" onClick={() => { setLights(set); setView(0); }}>{label}</button>)}
        </div>
      </div>
    </div>
  );
}
