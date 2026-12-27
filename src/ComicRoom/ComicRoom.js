import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/examples/jsm/loaders/DRACOLoader.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { roomVertex, roomFragment, glowFragment, printVertex, printFragment, haloFragment } from './shaders';

const deg = THREE.MathUtils.degToRad;
const vec3 = (a) => new THREE.Vector3(...a);
const DEFAULT_OFF = [0.1, 0.08, 0.2];
const MAX_DPR = 2;

export default class ComicRoom {
  constructor(container, config, { onProgress, onReady, onError } = {}) {
    this.container = container;
    this.config = config;
    this.reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    this.lampKeys = Object.keys(config.lamps);
    // `goal` is what the room is easing towards, `now` is what is on screen.
    this.goal = { comic: 1, ...config.start };
    this.now = { ...this.goal };
    this.disposed = false;
    this.onScreen = true;
    this.sceneDirty = true; // geometry pass needed
    this.printDirty = true; // comic pass needed
    this.dprCap = MAX_DPR;
    this.slow = 0;

    this.renderer = new THREE.WebGLRenderer({ antialias: false, depth: false, stencil: false, powerPreference: 'high-performance' });
    this.renderer.outputColorSpace = THREE.LinearSRGBColorSpace; // shaders already write sRGB
    this.renderer.info.autoReset = false;
    container.appendChild(this.renderer.domElement);

    const c = config.camera;
    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(c.fov, 1, 0.1, 40);
    this.target = vec3(c.target);
    this.controls = new OrbitControls(this.camera, this.renderer.domElement);
    Object.assign(this.controls, {
      enableDamping: true, dampingFactor: 0.07, enablePan: false, rotateSpeed: 0.5, zoomSpeed: 0.7,
      minPolarAngle: deg(c.polarLimits[0]), maxPolarAngle: deg(c.polarLimits[1]),
    });
    if (c.azimuthLimits) [this.controls.minAzimuthAngle, this.controls.maxAzimuthAngle] = c.azimuthLimits.map(deg);
    this.controls.target.copy(this.target);
    this.controls.addEventListener('change', () => { this.sceneDirty = true; });
    this.controls.addEventListener('start', () => { this.moved = true; });

    this.buffer = new THREE.WebGLRenderTarget(4, 4, { count: 2, samples: 4, depthTexture: new THREE.DepthTexture(4, 4, THREE.UnsignedIntType) });
    this.print = new THREE.ShaderMaterial({
      glslVersion: THREE.GLSL3, vertexShader: printVertex, fragmentShader: printFragment, depthTest: false, depthWrite: false,
      uniforms: {
        tColor: { value: this.buffer.textures[0] }, tData: { value: this.buffer.textures[1] }, tDepth: { value: this.buffer.depthTexture },
        uSky: { value: config.sky.map(vec3) }, uRes: { value: new THREE.Vector2() }, uDpr: { value: 1 },
        uNear: { value: this.camera.near }, uFar: { value: this.camera.far }, uFocus: { value: 10 },
        uNightMix: { value: 0 }, uComic: { value: 1 }, uFrame: { value: 0 },
      },
    });
    const noise = Uint8Array.from({ length: 64 * 64 }, () => Math.random() * 256);
    this.noise = new THREE.DataTexture(noise, 64, 64, THREE.RedFormat);
    this.noise.wrapS = this.noise.wrapT = THREE.RepeatWrapping;
    this.noise.minFilter = this.noise.magFilter = THREE.LinearFilter;
    this.noise.needsUpdate = true;
    this.haloBuffer = new THREE.WebGLRenderTarget(4, 4, { depthBuffer: false });
    this.print.uniforms.tNoise = { value: this.noise };
    this.print.uniforms.tHalo = { value: this.haloBuffer.texture };
    const { tColor, uRes, uDpr, uFocus } = this.print.uniforms;
    this.halo = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: printVertex, fragmentShader: haloFragment, depthTest: false, depthWrite: false, uniforms: { tColor, uRes, uDpr, uFocus } });
    this.printScene = new THREE.Scene();
    this.printQuad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.print);
    this.printQuad.frustumCulled = false;
    this.printScene.add(this.printQuad);
    this.printCamera = new THREE.Camera();
    this.dotSize = { value: 8 };
    this.walls = {}; // name -> { fade, meshes }

    this.resize();
    this.resetView();
    this.resizeObserver = new ResizeObserver(() => this.resize());
    this.resizeObserver.observe(container);
    this.visibility = new IntersectionObserver(([e]) => { this.onScreen = e.isIntersecting; });
    this.visibility.observe(container);

    this.load(onProgress)
      .then(() => {
        if (this.disposed) return;
        this.updateWalls(1);
        this.renderer.setAnimationLoop((t) => this.tick(t));
        onReady?.();
      })
      .catch((e) => { if (!this.disposed) onError?.(e); });
  }

  /** Phones and low-memory devices get textures a quarter of the size. */
  get lite() {
    return Math.min(window.screen.width, window.screen.height) < 700 || (navigator.deviceMemory || 8) < 4 || this.renderer.capabilities.maxTextureSize < 4096;
  }

  async load(onProgress) {
    const { base, light, glow, gain, lamps, lampGain } = this.config;
    const manager = new THREE.LoadingManager();
    manager.onProgress = (_, done, total) => onProgress?.(done / total);
    const loader = new THREE.TextureLoader(manager);
    const size = this.lite && this.config.walls ? '_sm' : '';
    const cache = {};
    const tex = (name, mipmaps = true) => (cache[name] ??= loader.loadAsync(`${base}${name}.webp`).then((t) => {
      t.flipY = false;
      t.colorSpace = THREE.NoColorSpace;
      t.generateMipmaps = mipmaps;
      t.minFilter = mipmaps ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter;
      if (mipmaps) t.anisotropy = Math.min(4, this.renderer.capabilities.getMaxAnisotropy());
      return t;
    }));
    const draco = new DRACOLoader(manager).setDecoderPath('/draco/gltf/');
    const glowMaps = Object.fromEntries(Object.entries(glow).map(([k, g]) => [k, Promise.all((g.maps || []).map((m) => tex(m)))]));
    const [gltf, albedo, lampMap, ...lights] = await Promise.all([
      new GLTFLoader(manager).setDRACOLoader(draco).loadAsync(`${base}room.glb`),
      tex('albedo' + size), tex('light_lamps' + size, false), ...light.map((l) => tex(l + size, false)),
    ]);
    draco.dispose();

    const lampColors = Object.values(lamps).map(vec3);
    // One set of uniforms shared by every wall, plus a private fade value each.
    this.shared = {
      tNoise: { value: this.noise }, uGrow: { value: 0 }, uDotSize: this.dotSize, uAlbedo: { value: albedo }, uLamps: { value: lampMap }, uDay: { value: lights[0] }, uNight: { value: lights[lights.length - 1] },
      uNightMix: { value: 0 }, uComic: { value: 1 }, uLampOn: { value: new THREE.Vector3() },
      uGainA: { value: vec3(gain[0]) }, uGainB: { value: vec3(gain[1]) }, uLampGain: { value: new THREE.Vector2(...lampGain) },
      uLampA: { value: lampColors[0] }, uLampB: { value: lampColors[1] }, uLampC: { value: lampColors[2] },
    };
    this.glows = [];
    const shader = (fragmentShader, uniforms) => new THREE.ShaderMaterial({
      glslVersion: THREE.GLSL3, vertexShader: roomVertex, fragmentShader, uniforms, side: this.config.walls ? THREE.DoubleSide : THREE.FrontSide,
    });

    const meshes = [];
    gltf.scene.traverse((o) => { if (o.isMesh) meshes.push(o); });
    for (const mesh of meshes) {
      const [kind, group] = mesh.name.split('__');
      const wall = group || kind;
      const entry = (this.walls[wall] ??= { fade: { value: 1 }, meshes: [] });
      entry.meshes.push(mesh);
      const g = glow[kind];
      if (g) {
        const [a = null, b = a] = await glowMaps[kind];
        mesh.material = shader(glowFragment, {
          uGrow: { value: g.grow || 0 }, uDotSize: this.dotSize, uFade: entry.fade, uMapA: { value: a }, uMapB: { value: b }, uUseMap: { value: a ? 1 : 0 },
          uMix: { value: 0 }, uOn: { value: 1 }, uSeed: { value: g.noInk ? 1 : 0.11 + 0.16 * Object.keys(glow).indexOf(kind) }, uGlow: { value: g.quiet ? 0 : 1 },
          uParallax: { value: g.parallax || 0 }, uColor: { value: vec3(g.color || [1, 1, 1]) }, uOff: { value: vec3(g.off || DEFAULT_OFF) },
        });
        this.glows.push({ settings: g, uniforms: mesh.material.uniforms });
      } else {
        mesh.material = shader(roomFragment, { ...this.shared, uFade: entry.fade });
      }
      mesh.matrixAutoUpdate = false;
    }
    this.scene.add(gltf.scene);
    this.renderer.compile(this.scene, this.camera);
  }

  set(next) { Object.assign(this.goal, next); this.sceneDirty = true; }

  /** Pulls back on narrow screens so the room stays in frame. */
  get fitDistance() {
    const { distance, fitAspect } = this.config.camera;
    return distance * Math.max(1, fitAspect / this.camera.aspect);
  }

  resetView() {
    const { polar, azimuth } = this.config.camera;
    this.camera.position.setFromSphericalCoords(this.fitDistance, deg(polar), deg(azimuth)).add(this.target);
    this.moved = false;
    this.sceneDirty = true;
  }

  resize() {
    const w = Math.max(1, this.container.clientWidth), h = Math.max(1, this.container.clientHeight);
    const dpr = Math.min(window.devicePixelRatio || 1, this.dprCap);
    this.renderer.setPixelRatio(dpr);
    this.renderer.setSize(w, h);
    const bw = Math.round(w * dpr), bh = Math.round(h * dpr);
    // Resolving 4x antialiasing costs more than drawing the room. Sharp screens do not need it: the ink covers the edges.
    const samples = dpr >= 1.5 ? 0 : 4;
    if (samples !== this.buffer.samples) { this.buffer.samples = samples; this.buffer.dispose(); }
    this.buffer.setSize(bw, bh);
    this.haloBuffer.setSize(Math.ceil(bw / 8), Math.ceil(bh / 8));
    this.print.uniforms.uRes.value.set(bw, bh);
    this.print.uniforms.uDpr.value = dpr;
    this.dotSize.value = 7 * dpr;
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    this.controls.minDistance = this.config.camera.min;
    this.controls.maxDistance = Math.max(this.config.camera.max || 0, this.fitDistance * 1.25);
    if (!this.moved) this.resetView();
    this.sceneDirty = true;
  }

  /** Is this wall between the camera and the room? */
  blocks(name) {
    const { walls, ceiling } = this.config, p = this.camera.position;
    if (walls?.[name]) { const [x, z, d] = walls[name]; return p.x * x + p.z * z > d + 0.05; }
    if (name === 'C' && ceiling) {
      const t = (THREE.MathUtils.clamp(p.x, -ceiling.x, ceiling.x) + ceiling.x) / (2 * ceiling.x);
      return p.y > ceiling.left + (ceiling.right - ceiling.left) * t;
    }
    return false;
  }

  updateWalls(step) {
    if (!this.config.walls) return;
    for (const name in this.walls) {
      const { fade, meshes } = this.walls[name], goal = this.blocks(name) ? 0 : 1;
      if (fade.value === goal) continue;
      fade.value = goal > fade.value ? Math.min(goal, fade.value + step) : Math.max(goal, fade.value - step);
      for (const m of meshes) m.visible = fade.value > 0;
      this.sceneDirty = true;
    }
  }

  tick(ms) {
    const dt = (ms - (this.last ?? ms)) / 1000;
    this.last = ms;
    if (!this.onScreen) return;
    this.controls.update();
    const eased = Math.min(0.05, dt);
    for (const k in this.goal) {
      const d = this.goal[k] - this.now[k];
      if (d === 0) continue;
      this.now[k] = Math.abs(d) < 0.004 ? this.goal[k] : this.now[k] + d * (1 - Math.exp(-eased * 6));
      this.sceneDirty = true;
    }
    this.updateWalls(this.reduceMotion ? 1 : eased / 0.35);
    this.adapt(dt);
    // The ink is redrawn 6 times a second. That only repeats the comic pass, not the 3D one.
    const frame = this.reduceMotion ? 0 : Math.floor(ms / 166) % 4;
    if (this.now.comic > 0 && frame !== this.print.uniforms.uFrame.value) { this.print.uniforms.uFrame.value = frame; this.printDirty = true; }
    if (this.sceneDirty || this.printDirty) this.render();
  }

  /** Lowers the resolution if moving the camera cannot hold about 40 fps. */
  adapt(dt) {
    if (!this.sceneDirty || !this.wasMoving) { this.wasMoving = this.sceneDirty; return; }
    if (dt > 0.2) return; // tab switch or hiccup
    this.slow = dt > 0.025 ? this.slow + 1 : Math.max(0, this.slow - 1);
    if (this.slow > 24 && this.dprCap > 1) {
      this.dprCap = Math.max(1, Math.min(this.dprCap, window.devicePixelRatio || 1) - 0.25);
      this.slow = 0;
      this.resize();
    }
  }

  render() {
    const { renderer, now } = this, p = this.print.uniforms;
    renderer.info.reset();
    if (this.sceneDirty) {
      const u = this.shared;
      u.uNightMix.value = p.uNightMix.value = now.night;
      u.uComic.value = p.uComic.value = now.comic;
      u.uLampOn.value.fromArray(this.lampKeys.map((k) => now[k]));
      for (const { settings, uniforms } of this.glows) {
        uniforms.uMix.value = now.night;
        uniforms.uOn.value = settings.lamp ? now[settings.lamp] : settings.dim ? 1 - now.night * 0.55 : 1;
      }
      p.uFocus.value = Math.max(2.5, this.camera.position.distanceTo(this.target));
      renderer.setRenderTarget(this.buffer);
      renderer.render(this.scene, this.camera);
      this.printQuad.material = this.halo;
      renderer.setRenderTarget(this.haloBuffer);
      renderer.render(this.printScene, this.printCamera);
      this.printQuad.material = this.print;
    }
    renderer.setRenderTarget(null);
    renderer.render(this.printScene, this.printCamera);
    this.sceneDirty = this.printDirty = false;
  }

  dispose() {
    this.disposed = true;
    this.renderer.setAnimationLoop(null);
    this.resizeObserver.disconnect();
    this.visibility.disconnect();
    this.controls.dispose();
    this.scene.traverse((o) => {
      if (!o.isMesh) return;
      o.geometry.dispose();
      Object.values(o.material.uniforms || {}).forEach(({ value }) => value?.isTexture && value.dispose());
      o.material.dispose();
    });
    this.printQuad.geometry.dispose();
    this.print.dispose();
    this.halo.dispose();
    this.haloBuffer.dispose();
    this.noise.dispose();
    this.buffer.depthTexture.dispose();
    this.buffer.dispose();
    this.renderer.dispose();
    this.renderer.domElement.remove();
  }
}
