import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/examples/jsm/loaders/DRACOLoader.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { roomVertex, roomFragment, glowFragment, lavaFragment, streetFragment, skyFragment, screenFragment, mirrorFragment, tvFragment, steamFragment, cutoutFragment, printVertex, printFragment, haloFragment } from './shaders';
import Lighting from './lighting';
import Globe from './Globe';
import Polaroids, { loadPhoto, shortPlace } from './Polaroids';
import Floaters from './Floaters';
import Calendar from './Calendar';
import Mirror from './Mirror';
import { breathe, opening } from './framing';
import Net from './Net';
import Fan from './Fan';
import PaperPlanes from './PaperPlanes';
import Hoops from './games/Hoops';
import Pigeon from './Pigeon';
import MacScreen from './MacScreen';
import TvScreen from './TvScreen';

const deg = THREE.MathUtils.degToRad;
const vec3 = (a) => new THREE.Vector3(...a);
const ease = (t) => (t < 0.5 ? 4 * t ** 3 : 1 - (2 - 2 * t) ** 3 / 2);
const MAX_DPR = 2;
const TURNING_PIXELS = 1.7e6; // a little less while the camera moves, when nobody can tell but every frame counts
const MAX_PIXELS = 2.7e6; // more than this costs a lot and cannot be seen under the ink and dots
const LIFE_FPS = 12; // plants, rain and the cat move "on twos", like the films. It is also what keeps an idle page cheap.
const BLINK = ['10', '1000', '1010101000101000000000']; // rhythms for the light on the breadboard. The last one is Morse code.
// Times of day. `low` is how much of the daylight is low sun, and `dawn` how much of that comes from the morning side.
const HOURS = {
  dawn: { day: 1, low: 1, dawn: 1, night: 0 }, day: { day: 1, low: 0, night: 0 }, late: { day: 1, low: 1, dawn: 0, night: 0 },
  dusk: { day: 0, night: 0 }, night: { day: 0, night: 1 },
};
const FLIGHT = 1.25; // seconds to a close-up and back

/**
 * The bedroom. One instance lives as long as the site is open; attach() and detach() move it between page visits.
 * Events: onProgress, onReady, onError, onHover(name, x, y), onPick(name, detail), onFocus(name | null), onSound(name), onFrame(), onScreen(what the computer shows)
 */
export default class ComicRoom {
  constructor(config, hour = 'dusk') {
    this.config = config;
    this.lighting = new Lighting(config);
    this.on = {};
    this.reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    // `goal` is what the room is easing towards, `now` is what is on screen.
    this.hour = hour;
    this.goal = { ...config.start, ...HOURS[hour] };
    this.now = { ...this.goal };
    this.time = 20;
    this.shift = 0; // how far the room sits right of the middle, as a part of the width, and below it (drop)
    this.drop = 0;
    this.shiftNow = 0;
    this.sceneDirty = true; // geometry pass needed
    this.printDirty = true; // comic pass needed
    this.dprCap = this.turnCap = MAX_DPR; // turnCap is only for while the camera moves
    this.stillFor = 1;
    this.slow = 0;
    this.spin = 0; // speed of the record
    this.arm = 0; // where its arm is: 0 on the rest, 1 on the record
    this.played = 0; // seconds since the arm came down
    this.focused = null;

    this.renderer = new THREE.WebGLRenderer({ antialias: false, depth: false, stencil: false, alpha: true, powerPreference: 'high-performance' });
    this.renderer.outputColorSpace = THREE.LinearSRGBColorSpace; // shaders already write sRGB
    this.renderer.setClearColor(0, 0);
    this.renderer.info.autoReset = false;
    this.canvas = this.renderer.domElement;

    const c = config.camera;
    this.scene = new THREE.Scene();
    this.scene.matrixWorldAutoUpdate = false;
    this.camera = new THREE.PerspectiveCamera(c.fov, 1, 0.08, 40);
    this.target = vec3(c.target);
    this.controls = new OrbitControls(this.camera, this.canvas);
    Object.assign(this.controls, {
      enableDamping: true, dampingFactor: 0.07, enablePan: false, rotateSpeed: 0.5, zoomSpeed: 0.7, enabled: false,
      minPolarAngle: deg(c.polarLimits[0]), maxPolarAngle: deg(c.polarLimits[1]),
    });
    this.controls.target.copy(this.target);
    this.controls.addEventListener('change', () => { this.sceneDirty = true; });
    this.controls.addEventListener('start', () => { this.moved = true; });

    this.buffer = new THREE.WebGLRenderTarget(4, 4, { count: 2, samples: 4, depthTexture: new THREE.DepthTexture(4, 4, THREE.UnsignedIntType) });
    const noise = Uint8Array.from({ length: 64 * 64 }, () => Math.random() * 256);
    this.noise = new THREE.DataTexture(noise, 64, 64, THREE.RedFormat);
    this.noise.wrapS = this.noise.wrapT = THREE.RepeatWrapping;
    this.noise.minFilter = this.noise.magFilter = THREE.LinearFilter;
    this.noise.needsUpdate = true;
    this.haloBuffer = new THREE.WebGLRenderTarget(4, 4, { depthBuffer: false });
    this.haloRaw = this.haloBuffer.clone();
    this.print = this.pass(printFragment, {
      tColor: { value: this.buffer.textures[0] }, tData: { value: this.buffer.textures[1] }, tDepth: { value: this.buffer.depthTexture }, tNoise: { value: this.noise }, tHalo: { value: this.haloBuffer.texture },
      uDots: { value: config.dots.map(vec3) }, uRes: { value: new THREE.Vector2() }, uCentre: { value: new THREE.Vector2(0.5, 0.5) }, uDpr: { value: 1 },
      uNear: { value: this.camera.near }, uFar: { value: this.camera.far }, uFocus: { value: 10 },
      uNightMix: { value: 0 }, uComic: { value: 1 }, uFrame: { value: 0 }, uGlow: { value: 1 }, uReveal: { value: 1 },
    });
    const { tColor, uRes, uDpr, uFocus } = this.print.uniforms;
    this.halo = this.pass(haloFragment, { tColor, uRes, uDpr, uFocus, uReach: { value: 260 }, uClose: { value: 0.5 } });
    this.haloSoft = this.pass(haloFragment, { tColor: { value: this.haloRaw.texture }, uRes, uDpr, uFocus, uReach: { value: 90 }, uClose: { value: 0 } });   // blends the 16 taps of the first pass together
    this.printScene = new THREE.Scene();
    this.printQuad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.print);
    this.printQuad.frustumCulled = false;
    this.printScene.add(this.printQuad);
    this.printCamera = new THREE.Camera();

    this.dotSize = { value: 8 };
    this.clock = { value: this.time };
    this.nightMix = { value: 0 };
    this.dayMix = { value: 0 };
    this.lowMix = { value: 0 };
    this.dawnMix = { value: 0 };
    this.sunlight = { dawn: { value: null }, day: { value: null }, late: { value: null } };
    this.textures = [];
    this.street = { dusk: { value: null }, day: { value: null } }; // the view from the window
    this.lights = { value: config.lights.map(() => new THREE.Vector3()) };
    this.switches = config.lights.filter((l) => Array.isArray(l.on)).flatMap((l) => l.on.map((name) => ({ name, group: config.lights.indexOf(l), first: config.start[name] }))); // in the order of light_each1 and light_each2
    this.own = { value: this.switches.map(() => new THREE.Vector3()) };
    this.each = [{ value: null }, { value: null }];
    this.walls = {}; // name -> { fade, meshes }
    this.parts = {}; // moving pieces by name
    this.glows = [];
    this.pointer = { x: 0, y: 0, inside: false };
    this.ray = new THREE.Raycaster();
    this.boxHit = new THREE.Vector3();
    this.listen();

    this.ready = this.load().then(() => {
      if (this.disposed) return;
      this.loaded = true;
      this.updateWalls(1);
      this.controls.enabled = true;
      this.enter();
      this.on.onReady?.();
      if (!navigator.connection?.saveData) setTimeout(() => { if (!this.disposed) this.fetchLamps(); }, 4000); // quietly, so that the first click on a lamp finds it ready
    });
    this.ready.catch((e) => { if (!this.disposed) { this.error = e; this.on.onError?.(e); } });
  }

  pass(fragmentShader, uniforms) {
    return new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: printVertex, fragmentShader, uniforms, depthTest: false, depthWrite: false });
  }

  // ------------------------------------------------------------ page life cycle
  attach(container, events) {
    this.container = container;
    this.on = events;
    container.appendChild(this.canvas);
    this.resizeObserver = new ResizeObserver(() => this.resize());
    this.resizeObserver.observe(container);
    this.onScreen = true;
    this.visibility = new IntersectionObserver(([e]) => { this.onScreen = e.isIntersecting; });
    this.visibility.observe(container);
    this.focused = null;
    this.flight = null;
    this.moved = false;
    this.controls.enabled = !!this.loaded;
    if (this.mac) { this.mac.leave(); this.tv.active = false; }
    this.globe?.rest();
    this.resize();
    this.last = undefined;
    this.renderer.setAnimationLoop((t) => this.tick(t));
    if (this.loaded) { this.updateWalls(1); events.onReady?.(); }
    if (this.error) events.onError?.(this.error);
  }

  detach() {
    if (this.pull) { this.planes.release(); this.pull = null; }
    this.renderer.setAnimationLoop(null);
    this.resizeObserver?.disconnect();
    this.visibility?.disconnect();
    this.canvas.remove();
    this.on = {};
    this.container = null;
  }

  /** Phones and low-memory devices get textures a quarter of the size. */
  get lite() {
    return Math.min(window.screen.width, window.screen.height) < 700 || (navigator.deviceMemory || 8) < 4 || this.renderer.capabilities.maxTextureSize < 4096;
  }

  async load() {
    const { base, glow } = this.config;
    const manager = new THREE.LoadingManager();
    let best = 0;
    manager.onProgress = (_, done, total) => { best = Math.max(best, done / Math.max(total, 15)); this.on.onProgress?.(best); };
    const loader = new THREE.TextureLoader(manager), size = this.lite ? '_sm' : '';
    const tex = (name, mipmaps = true) => loader.loadAsync(`${base}${name}.webp`).then((t) => {
      t.flipY = false;
      t.colorSpace = THREE.NoColorSpace;
      t.generateMipmaps = mipmaps;
      t.minFilter = mipmaps ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter;
      if (mipmaps) t.anisotropy = Math.min(4, this.renderer.capabilities.getMaxAnisotropy());
      return t;
    });
    const image = (name) => new THREE.ImageLoader(manager).loadAsync(`${base}${name}.webp`);
    const json = (name) => new THREE.FileLoader(manager).setResponseType('json').loadAsync(`${base}${name}.json`);
    const draco = new DRACOLoader(manager).setDecoderPath('/draco/gltf/');
    this.loadMore = tex;
    const [gltf, info, albedo, art, baseLight, lamps, extra, mask, map, desktop, code, font, screenInfo] = await Promise.all([
      new GLTFLoader(manager).setDRACOLoader(draco).loadAsync(`${base}room.glb`), json('room'),
      tex(`albedo${size}`), tex(`art${size}`), tex(`light_base${size}`, false), tex(`light_lamps${size}`, false), tex(`light_extra${size}`, false),
      tex(`street_mask${size}`), tex(`globe${size}`), image('mac_desktop'), image('mac_code'), image('mac_font'), json('mac'), this.fetchHour(this.hour),
    ]);
    draco.dispose();
    if (this.disposed) return;
    this.info = info;
    this.textures.push(albedo, art, baseLight, lamps, extra, mask, map);
    this.mac = new MacScreen(desktop, code, font, screenInfo, () => { this.wake(); this.on.onScreen?.(this.mac.view()); });
    this.mac.still = this.reduceMotion;
    this.tv = new TvScreen((name) => this.on.onSound?.(name));
    this.weatherOn = []; // glass that shows rain and snow

    this.street.dusk.value ??= this.street.day.value; // until they are needed
    this.street.day.value ??= this.street.dusk.value;
    for (const light of [...Object.values(this.sunlight), ...this.each]) light.value ??= baseLight;
    const common = { tNoise: { value: this.noise }, uTime: this.clock, uGrow: { value: 0 }, uDotSize: this.dotSize, uNightMix: this.nightMix, uDay: this.dayMix, uLow: this.lowMix, uDawn: this.dawnMix, uLight: this.lights, uOwn: this.own };
    this.shared = { ...common, uAlbedo: { value: albedo }, uArt: { value: art }, uBase: { value: baseLight }, uSun: this.sunlight.day, uSunGain: { value: new THREE.Vector4() }, uLate: this.sunlight.late, uEarly: this.sunlight.dawn, uLowGain: { value: [0, 1, 2, 3, 4].map(() => new THREE.Vector3()) }, uLamps: { value: lamps }, uExtra: { value: extra }, uEach1: this.each[0], uEach2: this.each[1], uEach: { value: 0 }, uComic: { value: 1 }, uGain: { value: new THREE.Vector3() } };
    const shader = (fragmentShader, uniforms, defines = {}) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: roomVertex, fragmentShader, uniforms, defines, side: THREE.DoubleSide });

    this.print3d = (picture, wall) => shader(roomFragment, { ...this.shared, uArt: { value: picture }, uFade: this.walls[wall].fade }, { BAKED: 1, ART: 1 });

    const meshes = [];
    gltf.scene.traverse((o) => { if (o.isMesh) meshes.push(o); });
    for (const mesh of meshes) {
      const [, kind, wall, isArt] = mesh.name.match(/^(?:(.+)__)?(core|[A-Z])(_art)?$/);
      const entry = (this.walls[wall] ??= { fade: { value: 1 }, meshes: [] });
      entry.meshes.push(mesh);
      const g = glow[kind], glowing = { ...common, uFade: entry.fade, uOn: { value: 1 }, uSeed: { value: g?.noInk ? 1 : 0.11 + 0.13 * Object.keys(glow).indexOf(kind) } };
      if (g) {
        mesh.material = shader(glowFragment, { ...glowing, uGrow: { value: g.grow || 0 }, uTwinkle: { value: g.twinkle || 0 }, uHot: { value: g.hot ?? 0.6 }, uColor: { value: vec3(g.color) }, uOff: { value: vec3(g.off) } });
        this.glows.push({ settings: { ...g, on: g.on?.[wall] || g.on }, uniforms: mesh.material.uniforms });
      } else if (kind === 'lava') {
        const box = new THREE.Box3().setFromObject(mesh), at = box.getCenter(new THREE.Vector3());
        mesh.material = shader(lavaFragment, { ...glowing, uSeed: { value: 0.52 }, uLamp: { value: new THREE.Vector4(at.x, at.z, box.min.y, box.max.y - box.min.y) } });
        this.glows.push({ settings: { on: 'lava', group: 'bedside' }, uniforms: mesh.material.uniforms });
      } else if (kind === 'city') { // the pane of the window
        mesh.material = shader(streetFragment, { ...glowing, uSeed: { value: 0.72 }, uStreet: this.street.dusk, uStreetDay: this.street.day, uStreetMask: { value: mask }, uRain: { value: 1 }, uSnow: { value: 0 }, uWindow: { value: new THREE.Vector4(...info.window) } });
        this.weatherOn.push(mesh.material.uniforms);
      } else if (kind === 'sky') {
        mesh.material = shader(skyFragment, { ...glowing, uSeed: { value: 0.77 }, uRain: { value: 1 }, uSnow: { value: 0 } });
        this.weatherOn.push(mesh.material.uniforms);
      } else if (kind === 'tv') {
        mesh.material = shader(tvFragment, { ...glowing, uSeed: { value: 0.86 }, uScreen: { value: this.tv.texture } });
        this.television = mesh;
      } else if (kind === 'mirror') {
        this.mirror = new Mirror(mesh, { lite: this.lite });
        mesh.material = shader(mirrorFragment, { ...glowing, ...this.mirror.uniforms });
      } else if (kind === 'screen') {
        mesh.material = shader(screenFragment, { ...glowing, uSeed: { value: 0.81 }, uScreen: { value: this.mac.texture } });
        this.screen = mesh;
      } else {
        mesh.material = shader(roomFragment, { ...this.shared, uFade: entry.fade }, { BAKED: 1, ...(isArt && { ART: 1 }) });
        if (kind) (this.parts[kind.replace('part_', '')] ??= []).push(mesh);
      }
      mesh.matrixAutoUpdate = false;
    }
    this.scene.add(gltf.scene);

    const lamp = info.spots.floorlamp, mid = lamp.min.map((v, i) => (v + lamp.max[i]) / 2);
    this.globeFill = { value: 0 };
    this.globe = new Globe(info.globeBall, map, { ...common, uFade: { value: 1 }, uOn: { value: 1 }, uSeed: { value: 0.47 }, uLampPos: { value: vec3(mid) }, uFocused: this.globeFill }, info.spots.globe);
    this.scene.add(this.globe.root);
    this.steam = new THREE.Mesh(new THREE.PlaneGeometry(0.09, 0.2).translate(0, 0.1, 0), shader(steamFragment, { ...common, uFade: { value: 1 }, uOn: { value: 1 }, uSeed: { value: 1 } }));
    this.steam.position.set(...info.steam.c);
    this.scene.add(this.steam);
    const cutout = (fade, seed) => (map) => shader(cutoutFragment, { ...common, uFade: fade || { value: 1 }, uOn: { value: 1 }, uSeed: { value: seed }, uMap: { value: map }, uCell: { value: new THREE.Vector2() }, uTint: { value: new THREE.Vector3(1, 1, 1) } });
    this.floaters = new Floaters(this.scene, cutout(null, 0.33));
    const [left, right, sill] = info.window;
    this.pigeon = new Pigeon(this.scene, cutout(this.walls.N.fade, 0.6), [left, right, sill + 0.045], this.config.pigeonDepth);
    this.cards = Object.entries(info.spots).filter(([k]) => k.startsWith('card_')).map(([k, s]) => ({ name: k.slice(5), box: new THREE.Box3(vec3(s.min), vec3(s.max)).expandByScalar(0.004) }));
    this.spots = Object.fromEntries(Object.entries(info.spots).filter(([k]) => this.config.spots[k]).map(([k, s]) => [k, { ...s, wall: this.config.spots[k], box: new THREE.Box3(vec3(s.min), vec3(s.max)) }]));
    if (this.parts.calendar) this.calendar = new Calendar(this.parts.calendar[0], this.config.calendar, (picture) => this.print3d(picture, 'N'));
    this.ballHome = this.parts.ball?.[0].position.clone();
    const lying = this.parts.hoopball?.[0].position.toArray();
    if (lying) { this.hoops = new Hoops(info.rim.c, lying, lying[1]); this.hoops.steady = this.reduceMotion; }
    if (this.parts.net) this.net = new Net(this.parts.net);
    if (this.parts.strips) { this.fan = new Fan(meshes.find((m) => m.name === 'core'), this.parts.blades, this.parts.strips, info.breeze); this.scene.add(this.fan.head); this.fan.update(9, this.goal.fan, 0); }
    const [height, slope, from, to] = info.walls.C;
    this.planes = new PaperPlanes(this.parts, (x) => height + slope * (THREE.MathUtils.clamp(x, from, to) - from));
    this.scene.updateMatrixWorld(true);
    this.setClock();
    this.flipSwitch();
    if (this.reduceMotion) [0.12, 0.42, 0.68].forEach((still) => this.snore({ still }));
    this.syncLights();
    // Handing everything to the graphics card at once would freeze the page, and the drawing on it, for a second or more.
    await this.renderer.compileAsync(this.scene, this.camera);
    for (const texture of this.textures) { if (this.disposed) return; this.renderer.initTexture(texture); await breathe(); } // eslint-disable-line no-await-in-loop
    if (this.disposed || !this.size) return;
    this.print.uniforms.uReveal.value = 0;
    this.sceneDirty = true;
    this.updateWalls(1);
    this.render(); // the first picture takes longest, and nobody sees it
    await breathe();
  }

  // ------------------------------------------------------------ what the page can ask for
  /** Changes lights, weather or time of day: set({ night: 1, rain: 0 }) */
  set(next) {
    Object.assign(this.goal, next);
    if (this.loaded && this.switches.some(({ name }) => name in next)) this.fetchLamps();
    this.flipSwitch();
    if (this.reduceMotion) this.fan?.update(9, this.goal.fan, 0); // on or off, but nothing turns
    this.wake();
  }

  /** The switch by the door follows the fairy lights, whatever turned them on or off. */
  flipSwitch() { this.turn('rocker', 'x', this.goal.fairy > 0.5 ? 0.17 : -0.17); }

  /** Turns a moving piece around one of its axes. */
  turn(name, axis, angle) { this.parts[name]?.forEach((m) => { m.rotation[axis] = angle; m.updateMatrix(); m.updateMatrixWorld(true); }); }

  /** One of HOURS. The view from the window, and the light of the sunny ones, are fetched when first needed. Resolves to false if that fails. */
  async setTime(name) {
    const next = HOURS[name], { now } = this;
    this.hour = name;
    try { await this.ready; await this.fetchHour(name); } catch (e) { console.warn(e); return false; }
    if (this.disposed) return false;
    if (this.hour !== name) return true; // another one was picked while it loaded
    // What cannot be seen yet does not have to fade
    if (next.day && now.day < 0.01) now.low = next.low;
    if (next.low && (now.day < 0.01 || now.low < 0.01)) now.dawn = next.dawn;
    this.set(next);
    return true;
  }

  fetchHour(name) { return HOURS[name].day ? Promise.all([this.fetchInto(this.sunlight[name], `light_${name}`, false), this.fetchInto(this.street.day, 'street_day')]) : this.fetchInto(this.street.dusk, 'street'); }

  /** The light of every lamp alone. Until it is here, a lamp dims its whole group a little instead. */
  async fetchLamps() {
    if (this.goal.each) return;
    try { await Promise.all(this.each.map((uniform, i) => this.fetchInto(uniform, `light_each${i + 1}`, false))); } catch (e) { console.warn(e); return; }
    if (this.disposed || this.goal.each) return;
    this.goal.each = 1;
    if (this.switches.every(({ name, first }) => this.now[name] === first && this.goal[name] === first)) this.now.each = 1; // adds up to the same light, so there is nothing to see
    else this.wake();
  }

  /** Loads a picture into a uniform, once. */
  async fetchInto(uniform, name, mipmaps) {
    this.fetched ??= {};
    this.fetched[name] ??= this.loadMore(name + (this.lite ? '_sm' : ''), mipmaps);
    try {
      const texture = await this.fetched[name];
      if (this.disposed) { texture.dispose(); return; }
      if (uniform.value === texture) return;
      this.textures.push(texture);
      if (this.loaded) this.renderer.initTexture(texture);
      uniform.value = texture;
    } catch (e) { delete this.fetched[name]; throw e; } // so that it can be tried again
  }

  wake() { this.sceneDirty = true; }

  /** Moves the room sideways to leave space for text. */
  place(shift, drop = 0) { this.shift = this.shiftNow = shift; this.drop = drop; if (this.size) this.resize(); }

  /** Turns the hands of both clocks. today is for the calendar: { year, month, day }, months counted from 0. */
  setClock(hours = 10.2, today = null) {
    this.hours = hours;
    this.moveHands();
    if (today && this.calendar?.show(today)) this.wake();
  }

  /** The alarm clock goes off for a moment. */
  ring() { if (!this.reduceMotion) this.ringing = 1.3; }

  shake(dt) {
    this.ringing = Math.max(0, this.ringing - dt);
    this.turn('bells', 'z', this.ringing ? 0.09 * Math.sin(this.ringing * 95) * Math.min(1, this.ringing * 3) : 0);
    this.wake();
  }

  moveHands() {
    for (const [name, turns] of [['hour', this.hours / 12], ['minute', this.hours % 1], ['alarmhour', this.hours / 12], ['alarmminute', this.hours % 1]]) this.turn(name, 'z', -turns * Math.PI * 2);
    this.wake();
  }

  /** Puts gallery photos on the polaroids: [{ filename, location }]. */
  async hangPhotos(photos) {
    const [images] = await Promise.all([Promise.all(photos.map((p) => loadPhoto(p.filename))), this.ready]);
    if (this.disposed) return;
    if (!this.polaroids) {
      const wall = this.walls.N, art = wall.meshes.find((m) => m.name === 'N_art');
      this.polaroids = new Polaroids(art, this.config.polaroids, (picture) => this.print3d(picture, 'N'));
      wall.meshes.push(this.polaroids.mesh);
    }
    this.photos = photos.map((p) => shortPlace(p.location));
    this.polaroids.draw(images, this.photos);
    this.wake();
  }

  /** record: is it turning, beat: is the boombox on. Both let notes out. */
  play(record, beat = false) {
    this.spinGoal = record ? 1 : 0;
    this.beating = beat;
    if (this.reduceMotion && this.floaters) { this.floaters.clear('note', 'notes'); if (record) [0.3, 0.62].forEach((still, i) => this.sing('record', { still }, i)); this.wake(); }
  }

  sing(from, options, i = Math.floor(Math.random() * 4)) {
    const at = from === 'record' ? vec3(this.info.notes.c) : this.spots.boombox.box.getCenter(new THREE.Vector3()).add(new THREE.Vector3(0.1, 0.1, 0.08));
    at.x += (Math.random() - 0.5) * 0.16;
    this.floaters.add(i % 2 ? 'notes' : 'note', at, { color: [[1, 0.84, 0.36], [1, 0.52, 0.74], [0.5, 0.92, 1], [0.78, 0.98, 0.6]][i], size: 0.15 + Math.random() * 0.03, rise: 0.62, drift: from === 'record' ? -0.16 : 0.1, life: 3.4, ...options });
  }

  snore(options) { this.floaters.add('z', vec3(this.info.zzz.c), { color: [1, 0.97, 0.86], size: 0.15, rise: 0.46, drift: 0.2, life: 3.6, ...options }); }

  /** Stroke the cat: a few hearts instead of z's. */
  pet() {
    if (this.reduceMotion) return;
    this.floaters.clear('z', 'heart');
    this.sleepy = 2.4;
    const at = vec3(this.info.zzz.c);
    [0, 0.1, -0.09].forEach((x, i) => this.floaters.add('heart', at.clone().add(new THREE.Vector3(x, i * 0.05 - 0.04, 0)), { color: [1, 0.42, 0.52], size: 0.13 - i * 0.015, rise: 0.36 + i * 0.05, drift: x, life: 1.7 + i * 0.3 }));
  }

  /** Next rhythm for the light on the breadboard. Returns its number, or true or false when it is only switched on or off (reduced motion). */
  tinker() {
    if (this.reduceMotion) { this.lit = this.lit === 0 ? 1 : 0; this.wake(); return this.lit === 1; }
    this.rhythm = ((this.rhythm || 0) + 1) % BLINK.length; this.blinkFrom = this.time;
    return this.rhythm;
  }

  kick() { if (!this.bounce) this.bounce = 0.0001; }

  /** Picks the basketball up from the floor, or puts it back. */
  playBall(on) {
    this.hoops?.play(on);
    if (!on) this.parts.hoopball?.forEach((m) => { m.position.set(...this.hoops.home); m.updateMatrix(); m.updateMatrixWorld(true); });
  }

  /** Lets go of the basketball. Returns false when there is none in hand. */
  shoot() { return !!this.hoops?.throw(); }

  /** Turns the aim: side is to the right, power is harder. */
  aim(side, power) { this.hoops?.move(side, power); }

  /** Flies to a named spot. */
  focus(name) {
    const s = this.spots?.[name];
    if (!s?.cam || this.focused === name) return;
    if (!this.focused) this.home = { position: this.camera.position.clone(), target: this.controls.target.clone() };
    this.focused = name;
    this.controls.enabled = false;
    this.mac.active = name === 'mac';
    this.tv.active = name === 'tv';
    this.playBall(name === 'hoop');
    if (name === 'mac') this.on.onScreen?.(this.mac.view()); else this.mac.point(null);
    if (name !== 'globe') this.globe.rest();
    const { position, target } = this.closeUp(s);
    this.fly(position, target);
    this.on.onHover?.(null);
    this.on.onFocus?.(name);
  }

  /** Camera for a close-up, further back when the screen is narrow. */
  closeUp(s) {
    const look = vec3(s.look), away = vec3(s.cam).sub(look), screen = s === this.spots.mac, wide = screen ? 0.62 : s === this.spots.board ? 1.12 /* with the medals */ : s.max[0] - s.min[0] > 1 ? 1.35 : 0.9;
    let back = Math.max(screen ? 0.88 : 1, wide / this.camera.aspect); // the computer has to be readable
    if (away.y < 0) back = Math.min(back, (look.y - 0.35) / -away.y); // looking up: stay above the floor
    return { target: look, position: away.multiplyScalar(back).add(look) };
  }

  leave() {
    if (!this.focused) return;
    this.focused = null;
    this.mac.leave();
    this.tv.active = false;
    this.playBall(false);
    this.globe.rest();
    const home = this.moved && this.home ? this.home : this.startView();
    this.fly(home.position, home.target, () => { this.controls.enabled = true; });
    this.on.onFocus?.(null);
  }

  reset() {
    this.moved = false;
    if (this.focused) { this.leave(); return; }
    const { position, target } = this.startView();
    this.controls.enabled = false;
    this.fly(position, target, () => { this.controls.enabled = true; });
  }

  fly(position, target, done) {
    if (this.reduceMotion) { this.camera.position.copy(position); this.controls.target.copy(target); this.camera.lookAt(target); this.flight = null; this.wake(); done?.(); return; }
    this.flight = { t: 0, from: { p: this.camera.position.clone(), l: this.controls.target.clone() }, to: { p: position.clone(), l: target.clone() }, done };
  }

  /** The first look: the camera rolls in from a little further away. */
  enter() { this.print.uniforms.uReveal.value = this.reduceMotion || this.focused ? 1 : 0; }

  /** Prints the room onto the page in growing dots, over the drawing of the loading screen. */
  uncover() { this.revealing = true; }

  // ------------------------------------------------------------ camera
  /** Pulls back on narrow screens so the room stays in frame. */
  startView() {
    const { away, turn } = opening(this.config.camera, this.camera.aspect, this);
    return { target: this.target.clone(), position: new THREE.Vector3().setFromSphericalCoords(away, deg(this.config.camera.polar), deg(turn)).add(this.target) };
  }

  /** Chooses the resolution and sizes everything that is drawn into. */
  fit() {
    const { w, h } = this.size, screen = window.devicePixelRatio || 1, most = this.turning ? TURNING_PIXELS : MAX_PIXELS;
    const dpr = Math.min(screen, this.dprCap, this.turning ? this.turnCap : MAX_DPR, Math.max(1, Math.sqrt(most / (w * h))));
    this.wake();
    // Resolving 4x antialiasing costs more than drawing the room. Sharp screens do not need it: the ink covers the edges.
    const samples = screen >= 1.5 ? 0 : 4, bw = Math.floor(w * dpr), bh = Math.floor(h * dpr);
    if (bw === this.buffer.width && bh === this.buffer.height && samples === this.buffer.samples && dpr === this.dpr) return;
    this.dpr = dpr;
    this.renderer.setDrawingBufferSize(w, h, dpr);
    if (samples !== this.buffer.samples) { this.buffer.samples = samples; this.buffer.dispose(); }
    this.buffer.setSize(bw, bh);
    this.haloBuffer.setSize(Math.ceil(bw / 8), Math.ceil(bh / 8));
    this.haloRaw.setSize(Math.ceil(bw / 8), Math.ceil(bh / 8));
    this.print.uniforms.uRes.value.set(bw, bh);
    this.print.uniforms.uDpr.value = dpr;
    this.dotSize.value = 7 * dpr;
  }

  resize() {
    if (!this.container) return;
    const w = Math.max(1, this.container.clientWidth), h = Math.max(1, this.container.clientHeight);
    this.size = { w, h };
    Object.assign(this.canvas.style, { width: `${w}px`, height: `${h}px` });
    this.fit();
    this.camera.aspect = w / h;
    this.applyShift();
    const start = this.startView();
    this.controls.minDistance = this.config.camera.min;
    this.controls.maxDistance = Math.max(this.config.camera.max, start.position.distanceTo(start.target) * 1.25);
    if (this.focused) { const v = this.closeUp(this.spots[this.focused]); this.flight = null; this.camera.position.copy(v.position); this.controls.target.copy(v.target); this.camera.lookAt(v.target); } else if (!this.moved && !this.flight) { this.camera.position.copy(start.position); this.controls.target.copy(start.target); this.camera.lookAt(start.target); }
    this.wake();
  }

  applyShift() {
    const { w, h } = this.size;
    const drop = this.shift ? 0 : this.drop;
    this.camera.setViewOffset(w, h, -this.shiftNow * w, -drop * h, w, h);
    this.print.uniforms.uCentre.value.set(0.5 + this.shiftNow, 0.5 - drop);
  }

  /** Is this wall between the camera and the room? */
  blocks(name) {
    const plane = this.info?.walls[name], { x, y, z } = this.camera.position;
    if (!plane) return false;
    if (name === 'C') { const [height, slope, left, right] = plane; return y > height + slope * (THREE.MathUtils.clamp(x, left, right) - left); }
    return x * plane[0] - z * plane[1] > plane[2] + 0.05;
  }

  updateWalls(step) {
    for (const name in this.walls) {
      const { fade, meshes } = this.walls[name], goal = this.blocks(name) ? 0 : 1;
      if (fade.value === goal) continue;
      fade.value = goal > fade.value ? Math.min(goal, fade.value + step) : Math.max(goal, fade.value - step);
      for (const m of meshes) m.visible = fade.value > 0;
      this.wake();
    }
  }

  // ------------------------------------------------------------ pointer
  listen() {
    const c = this.canvas;
    const at = (e) => { const r = c.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top, touch: e.pointerType === 'touch' }; };
    // A paper plane is taken before the camera controls hear of it.
    c.addEventListener('pointerdown', (e) => {
      if (!this.loaded || this.flight || this.pull || e.button > 0) return;
      const p = at(e), hit = this.look(p);
      if (hit?.name !== 'plane') return;
      this.pull = { id: e.pointerId, from: p, far: 0, sheet: new THREE.Plane().setFromNormalAndCoplanarPoint(this.camera.getWorldDirection(new THREE.Vector3()), this.planes.planes[hit.detail].at) };
      this.controls.enabled = false;
      this.planes.grab(hit.detail);
      c.setPointerCapture(e.pointerId);
      c.style.cursor = 'grabbing';
      this.on.onHover?.(null);
    }, { capture: true });
    c.addEventListener('pointerdown', (e) => {
      if (this.pull) return;
      this.press = { ...at(e), moved: 0, id: e.pointerId };
      if (this.focused === 'globe') { c.setPointerCapture(e.pointerId); this.globe.velocity = 0; }
      if (this.focused === 'hoop') c.setPointerCapture(e.pointerId);
      if (this.focused === 'mac' && !this.flight && this.look(at(e))) { this.clicked = true; this.on.onSound?.('press'); }
      if (this.focused === 'tv' && !this.flight) { // games react when the finger comes down, not when it lifts
        const hit = this.look(at(e));
        if (hit) { this.press = null; this.on.onPick?.(hit.name, hit.detail, at(e)); }
      }
    });
    c.addEventListener('pointermove', (e) => {
      const p = at(e);
      if (this.pull) {
        if (this.pull.id !== e.pointerId) return;
        this.pull.far = Math.max(this.pull.far, Math.hypot(p.x - this.pull.from.x, p.y - this.pull.from.y));
        this.ray.setFromCamera(new THREE.Vector2((p.x / this.size.w) * 2 - 1, 1 - (p.y / this.size.h) * 2), this.camera);
        const point = this.ray.ray.intersectPlane(this.pull.sheet, new THREE.Vector3());
        if (point) this.planes.drag(point);
        return;
      }
      if (this.press && this.press.id === e.pointerId) {
        const dx = p.x - this.press.x, dy = p.y - this.press.y;
        this.press.moved += Math.abs(dx) + Math.abs(dy);
        Object.assign(this.press, p);
        if (this.focused === 'globe') { this.globe.drag(dx, dy); this.wake(); }
        if (this.focused === 'hoop' && !this.flight) this.aim((dx * 3) / this.size.h, (-dy * 1.3) / this.size.h); // the curve follows the finger
      }
      if (e.pointerType !== 'touch') this.pointer = { ...p, inside: true, fresh: true };
    });
    const end = (e) => {
      if (this.pull) {
        if (this.pull.id !== e.pointerId) return;
        this.planes.release(this.pull.far < 6);
        this.on.onSound?.('flap');
        this.pull = null;
        this.controls.enabled = !this.focused && !this.flight;
        c.style.cursor = '';
        this.pointer.fresh = true;
        return;
      }
      const { press } = this;
      this.press = null;
      if (this.clicked) { this.clicked = false; this.on.onSound?.('release'); }
      if (!press || e.type === 'pointercancel' || this.flight || !this.loaded) return;
      const hit = press.moved > 8 ? null : this.look(at(e));
      if (this.focused === 'hoop' && !hit) this.shoot();
      if (hit) this.on.onPick?.(hit.name, hit.detail, at(e));
      else if (e.pointerType === 'touch') this.on.onHover?.(null); // tapping beside things puts their notes away
    };
    c.addEventListener('pointerup', end);
    c.addEventListener('pointercancel', end);
    c.addEventListener('dblclick', (e) => { if (this.loaded && !this.focused && !this.flight && !this.look(at(e))) this.reset(); }); // back to the first view
    c.addEventListener('pointerleave', (e) => { if (e.pointerType === 'touch') return; this.pointer.inside = false; this.pointer.fresh = true; });
  }

  /** What is under a point on the canvas? */
  look({ x, y }) {
    this.ray.setFromCamera(new THREE.Vector2((x / this.size.w) * 2 - 1, 1 - (y / this.size.h) * 2), this.camera);
    const { ray } = this.ray;
    if (this.focused === 'mac') {
      const hit = this.ray.intersectObject(this.screen)[0];
      return hit ? { name: 'screen', detail: this.mac.at(hit.uv), uv: hit.uv } : null;
    }
    if (this.focused === 'tv') { const hit = this.ray.intersectObject(this.television)[0]; return hit ? { name: 'game', detail: [hit.uv.x, hit.uv.y] } : null; }
    if (this.focused === 'board') { const card = this.cards.find(({ box }) => ray.intersectsBox(box)); if (card) return { name: 'card', detail: card.name }; const medal = ['medal_maths', 'medal_physics'].find((n) => this.spots[n] && ray.intersectsBox(this.spots[n].box)); return medal ? { name: medal } : null; }
    if (this.focused === 'window' && this.pigeon.mesh.visible) { const hit = this.ray.intersectObject(this.pigeon.mesh)[0]; if (hit && Math.abs(hit.uv.x - 0.5) < 0.34) return { name: 'pigeon' }; }
    if (this.focused === 'globe') { const pin = this.globe.hit(ray); return pin === null ? null : { name: 'pin', detail: pin }; }
    let best = null, near = Infinity;
    for (const [name, s] of Object.entries(this.spots)) {
      if (this.focused === name || (this.focused === 'hoop' && name === 'hoopball') || (this.walls[s.wall]?.fade.value ?? 1) < 0.5) continue;
      if (!ray.intersectBox(s.box, this.boxHit)) continue;
      const d = this.boxHit.distanceTo(ray.origin);
      if (d < near) { near = d; best = name; }
    }
    if (this.focused !== 'hoop' && this.walls.C.fade.value > 0.5) { const plane = this.planes.hit(ray); if (plane && plane.distance < near) return { name: 'plane', detail: plane.index }; }
    return best && { name: best };
  }

  hover() {
    if (!this.pointer.fresh || this.flight || this.press || this.pull) return;
    this.pointer.fresh = false;
    const hit = this.pointer.inside ? this.look(this.pointer) : null;
    if (this.focused === 'mac') { const before = this.mac.hover; this.mac.point(hit?.uv || null); if (hit?.uv || before) this.wake(); }
    const live = hit && !(hit.name === 'screen' && !hit.detail);
    this.canvas.style.cursor = (this.focused === 'globe' && hit) || (this.focused === 'hoop' && !live) ? 'grab' : hit?.name === 'screen' ? 'none' : hit?.name === 'plane' ? 'grab' : live ? 'pointer' : this.focused ? '' : 'grab';
    this.on.onHover?.(live ? hit.name : null, hit?.detail, this.pointer);
  }

  /** Where a spot appears on the page, in CSS pixels. */
  project(point) {
    const v = point.clone().project(this.camera);
    return { x: (v.x * 0.5 + 0.5) * this.size.w, y: (0.5 - v.y * 0.5) * this.size.h, front: v.z < 1 };
  }

  /** The edges of a card on the corkboard, in CSS pixels. */
  cardEdges(name) {
    const box = this.cards?.find((card) => card.name === name)?.box;
    if (!box) return null;
    const a = this.project(new THREE.Vector3(box.min.x, box.max.y, box.max.z)), b = this.project(new THREE.Vector3(box.max.x, box.min.y, box.max.z));
    return { left: a.x, top: a.y, right: b.x, bottom: b.y };
  }

  marker(name) {
    const s = this.spots?.[name];
    if (!s) return null;
    const p = this.project(s.box.getCenter(new THREE.Vector3()));
    return { ...p, visible: p.front && !this.blocks(s.wall) };
  }

  // ------------------------------------------------------------ frames
  tick(ms) {
    const dt = Math.min(0.25, (ms - (this.last ?? ms)) / 1000);
    this.last = ms;
    if (!this.onScreen || !this.loaded) return;
    const before = this.camera.position.clone(), turned = this.camera.quaternion.clone();
    if (this.flight) this.advance(dt);
    else if (this.controls.enabled) this.controls.update();
    const cameraMoved = !before.equals(this.camera.position) || !turned.equals(this.camera.quaternion);
    if (cameraMoved) this.wake();
    const eased = Math.min(0.05, dt);
    for (const k in this.goal) {
      const d = this.goal[k] - this.now[k];
      if (d === 0) continue;
      this.now[k] = Math.abs(d) < 0.004 || this.reduceMotion ? this.goal[k] : this.now[k] + d * (1 - Math.exp(-eased * 6));
      this.wake();
    }
    const shift = this.focused ? 0 : this.shift;
    if (shift !== this.shiftNow) {
      const d = shift - this.shiftNow;
      this.shiftNow = Math.abs(d) < 0.0006 || this.reduceMotion ? shift : this.shiftNow + d * (1 - Math.exp(-eased * 5));
      this.applyShift();
      this.wake();
    }
    const fill = this.focused === 'globe' ? 1 : 0;
    if (this.globeFill.value !== fill) { this.globeFill.value += THREE.MathUtils.clamp(fill - this.globeFill.value, -eased * 1.5, eased * 1.5); this.wake(); }
    this.updateWalls(this.reduceMotion ? 1 : eased / 0.35);
    if (this.globe.update(eased, this.reduceMotion)) this.wake();
    this.hover();
    this.adapt(dt, before.distanceTo(this.camera.position) > 0.0006); // less than a tenth of a pixel looks like standing still

    if (!this.reduceMotion) {
      this.time += dt;
      const beat = Math.floor(this.time * LIFE_FPS) / LIFE_FPS;
      if (beat !== this.clock.value) { this.live(beat - this.clock.value); this.clock.value = beat; this.wake(); }
      // The ink is redrawn 6 times a second.
      const frame = Math.floor(ms / 166) % 4;
      if (this.now.comic > 0 && frame !== this.print.uniforms.uFrame.value) { this.print.uniforms.uFrame.value = frame; this.printDirty = true; }
    }
    const { uReveal } = this.print.uniforms;
    if (this.revealing && uReveal.value < 1) { uReveal.value = Math.min(1, uReveal.value + eased / 1.15); this.printDirty = true; }
    if (this.tv.active && this.tv.update(dt)) this.wake();
    this.moveArm(eased);
    if (this.bounce) this.roll(eased);
    if (this.ringing) this.shake(eased);
    if (this.hoops && this.hoops.state !== 'home') this.playHoops(eased);
    if (this.net?.moving) { const { at, rim, state } = this.hoops; this.net.update(eased, state === 'air' ? at.map((v, i) => v - rim[i]) : null); this.wake(); }
    if (this.planes.update(eased, this.clock.value)) this.wake();
    if (this.sceneDirty || this.printDirty) this.render();
  }

  /** Small things that move on their own. */
  live(dt) {
    this.mac.update(dt);
    this.fan?.update(dt, this.goal.fan, this.time);
    if (!this.tv.active) this.tv.update(dt);
    this.lit = +BLINK[this.rhythm || 0][Math.floor(Math.max(0, this.time - (this.blinkFrom || 0)) * (this.rhythm === 2 ? 5 : 1.6)) % BLINK[this.rhythm || 0].length];
    this.sleepy = (this.sleepy ?? 1) - dt;
    if (this.sleepy <= 0) { this.sleepy = 1.25; this.snore(); }
    this.humming = (this.humming || 0) - dt;
    if (this.humming <= 0) { this.humming = 0.8; if (this.spinGoal) this.sing('record'); if (this.beating) this.sing('boombox', { size: 0.13, rise: 0.4 }); }
    this.floaters.update(dt);
    this.pigeon.update(dt, this.time, this.now.night < 0.5 && !this.blocks('N'), this.focused === 'window' && this.camera.aspect > 1.2 ? 0.83 : 0.42); // clear of the buttons in the close-up, and of the Macintosh from further away
    this.spin += ((this.spinGoal || 0) - this.spin) * Math.min(1, dt * 1.6);
    if (this.spin > 0.01) this.parts.vinyl?.forEach((m) => { m.rotation.y -= this.spin * dt * 3.49; m.updateMatrix(); m.updateMatrixWorld(true); });
  }

  /** The arm of the record player: over to the edge of the record, slowly inwards while it plays, and back to its rest. */
  moveArm(dt) {
    const goal = this.spinGoal ? 1 : 0, from = this.arm;
    if (this.arm !== goal) this.arm = this.reduceMotion ? goal : THREE.MathUtils.clamp(this.arm + Math.sign(goal - this.arm) * dt / 1.2, 0, 1);
    if (this.arm === 0) this.played = 0; else if (goal) this.played += dt;
    if (this.arm === from && !(goal && !this.reduceMotion)) return;
    const over = this.arm * this.arm * (3 - 2 * this.arm);
    this.parts.arm?.forEach((m) => { this.armHeight ??= m.position.y; m.position.y = this.armHeight + Math.sin(Math.PI * this.arm) * 0.008; });
    this.turn('arm', 'y', -over * (0.32 + 0.24 * Math.min(1, this.played / 200)));
    if (this.arm !== from) this.wake();
  }

  /** The football: three bounces on the spot. */
  roll(dt) {
    this.bounce += dt;
    let t = this.bounce, y = 0;
    for (const [length, height] of [[0.52, 0.55], [0.36, 0.24], [0.24, 0.09]]) {
      if (t < length) { const k = (t / length) * 2 - 1; y = height * (1 - k * k); break; }
      t -= length;
    }
    if (this.bounce > 1.12 || this.reduceMotion) { this.bounce = 0; y = 0; }
    this.parts.ball?.forEach((m) => { m.position.y = this.ballHome.y + y; m.rotation.x -= dt * 5 * (y > 0); m.updateMatrix(); m.updateMatrixWorld(true); });
    this.wake();
  }

  /** The basketball while somebody stands in front of the hoop. */
  playHoops(dt) {
    const { hoops } = this, was = hoops.state, news = hoops.update(dt);
    if (was !== 'hand' || hoops.state !== was) {
      this.parts.hoopball.forEach((m) => { m.position.set(...hoops.at); if (hoops.state === 'air') m.rotation.x -= dt * 7; m.updateMatrix(); m.updateMatrixWorld(true); });
      this.wake();
    }
    this.on.onAim?.(this.flight ? null : hoops.path()?.map((p) => this.project(vec3(p))));
    for (const what of news) {
      const [x, , z] = hoops.v || [0, 0, 0];
      if (what === 'in') this.net?.kick([x * 0.7, 0, z * 0.7], 1.5);
      if (what === 'rim') this.net?.kick([x * 0.25, 0, z * 0.25], 0.8);
    }
    for (const what of news) this.on.onHoop?.(what, hoops, this.project(vec3(this.info.rim.c)));
  }

  advance(dt) {
    const f = this.flight;
    f.t = Math.min(1, f.t + dt / (f.length || FLIGHT));
    const k = ease(f.t), look = this.controls.target.lerpVectors(f.from.l, f.to.l, k);
    this.camera.position.lerpVectors(f.from.p, f.to.p, k);
    this.camera.lookAt(look);
    if (f.t === 1) { this.flight = null; this.pointer.fresh = true; f.done?.(); }
  }

  /** Draws a little less sharply while the camera moves, and even less if that is still slow. */
  adapt(dt, moving) {
    this.stillFor = moving ? 0 : this.stillFor + dt;
    this.movedFor = moving ? (this.movedFor || 0) + 1 : 0;
    const turning = this.turning ? this.stillFor < 0.25 : this.movedFor > 2;
    if (turning !== this.turning) { this.turning = turning; this.fit(); return; }
    if (this.movedFor < 2 || dt > 0.2) return; // standing still, tab switch or hiccup
    this.pace = (this.pace || 0.0167) * 0.92 + dt * 0.08;
    this.slow = this.pace > 0.0195 ? this.slow + 1 : Math.max(0, this.slow - 1);
    this.smooth = dt < 0.0185 ? (this.smooth || 0) + 1 : Math.max(0, (this.smooth || 0) - 4);
    const sharp = Math.min(MAX_DPR, window.devicePixelRatio || 1);
    if (this.slow > 24 && this.dpr > 1) this.scale('turnCap', Math.max(1, this.dpr - 0.15));
    else if (this.slow > 60 && this.pace > 0.028 && this.dprCap > 1) this.scale('dprCap', 1); // so slow that standing still is heavy too
    else if (this.smooth > 240 && !this.raised) { // one try at getting sharpness back, in case the computer was only busy
      const cap = this.dprCap < sharp ? 'dprCap' : 'turnCap';
      if (this[cap] < sharp) { this.raised = true; this.scale(cap, this[cap] + 0.25); }
    }
  }

  scale(cap, value) {
    this[cap] = value;
    this.slow = this.smooth = 0;
    this.pace = 0;
    this.fit();
  }

  syncLights() {
    const { now, config, lighting } = this, p = this.print.uniforms, u = this.shared, night = now.night, { day, low, dawn } = now, mix = THREE.MathUtils.lerp;
    this.dayMix.value = day;
    this.lowMix.value = low;
    this.dawnMix.value = dawn;
    this.nightMix.value = p.uNightMix.value = night;
    u.uComic.value = p.uComic.value = now.comic;
    p.uGlow.value = config.halo * lighting.glow * mix(mix(2.4, 2.8, night), mix(0.28, 0.6, low), day);
    p.uDots.value.forEach((c, i) => c.lerpVectors(vec3(config.dots[i]), vec3(config.sunDots[i]).lerp(vec3(config.low.late.dots[i]).lerp(vec3(config.low.dawn.dots[i]), dawn), low), day));
    const clouds = Math.max(0, 1 - 0.85 * now.rain - 0.6 * now.snow);
    u.uSunGain.value.set(config.sky * lighting.brightness * (0.75 + 0.25 * clouds), ...lighting.color('day').map((c) => c * clouds));
    const morning = lighting.low('dawn');
    lighting.low('late').forEach((c, i) => u.uLowGain.value[i].fromArray(c).lerp(vec3(morning[i]), dawn).multiplyScalar([clouds, clouds, 0.7 + 0.3 * clouds, 1, clouds][i]));
    u.uGain.value.lerpVectors(vec3(lighting.color('dusk')), vec3(lighting.color('night')), night);
    u.uEach.value = now.each;
    config.lights.forEach((l, i) => this.lights.value[i].fromArray(lighting.color(l.name)).multiplyScalar(mix(1, l.night ?? 1, night) * mix(1, mix(l.day ?? 1, mix(l.late ?? 1, l.dawn ?? 1, dawn), low), day)));
    this.switches.forEach(({ name, group }, i) => this.own.value[i].copy(this.lights.value[group]).multiplyScalar(now[name]));
    config.lights.forEach(({ on }, i) => { if (on) this.lights.value[i].multiplyScalar([on].flat().filter((name) => config.start[name]).reduce((sum, name, _, all) => sum + now[name] / all.length, 0)); });
    for (const { settings, uniforms } of this.glows) { uniforms.uOn.value = settings.blink ? this.lit ?? 1 : now[settings.on] * lighting.lit(settings.group || settings.on); uniforms.uColor?.value.fromArray(lighting.bulb(settings)); } // the lava lamp has colors of its own
    this.turn('vent', 'x', -0.85 * now.ac); // the flap of the air conditioner
    for (const u2 of this.weatherOn) { u2.uRain.value = now.rain; u2.uSnow.value = now.snow; }
  }

  render() {
    const { renderer } = this;
    renderer.info.reset();
    if (this.sceneDirty) {
      this.syncLights();
      this.steam.quaternion.setFromAxisAngle(THREE.Object3D.DEFAULT_UP, Math.atan2(this.camera.position.x - this.steam.position.x, this.camera.position.z - this.steam.position.z));
      this.steam.updateMatrixWorld(true);
      this.camera.updateMatrixWorld();
      this.floaters.face(this.camera);
      this.print.uniforms.uFocus.value = Math.max(this.focused ? 0.5 : 2.5, this.camera.position.distanceTo(this.controls.target));
      this.mirror?.render(renderer, this.scene, this.camera, this.walls);
      renderer.setRenderTarget(this.buffer);
      renderer.render(this.scene, this.camera);
      for (const [material, target] of [[this.halo, this.haloRaw], [this.haloSoft, this.haloBuffer]]) {
        this.printQuad.material = material;
        renderer.setRenderTarget(target);
        renderer.render(this.printScene, this.printCamera);
      }
      this.printQuad.material = this.print;
    }
    renderer.setRenderTarget(null);
    renderer.render(this.printScene, this.printCamera);
    if (this.sceneDirty) this.on.onFrame?.();
    this.sceneDirty = this.printDirty = false;
  }

  dispose() {
    this.disposed = true;
    this.detach();
    this.controls.dispose();
    this.globe?.dispose();
    this.mac?.dispose();
    this.tv?.dispose();
    this.mirror?.dispose();
    this.polaroids?.dispose();
    this.calendar?.dispose();
    this.floaters?.dispose();
    this.pigeon?.dispose();
    this.textures?.forEach((t) => t.dispose());
    this.scene.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); o.material.dispose(); } });
    this.printQuad.geometry.dispose();
    [this.print, this.halo, this.haloSoft, this.haloRaw, this.haloBuffer, this.noise, this.buffer.depthTexture, this.buffer].forEach((x) => x.dispose());
    this.renderer.dispose();
  }
}
