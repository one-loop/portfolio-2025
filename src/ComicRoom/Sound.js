// Everything you hear is made here: rain on the window, a crackling record with slow chords, a purring cat, a humming air conditioner, a small fan.
const CHORDS = [[220, 261.63, 329.63, 392], [174.61, 220, 261.63, 329.63], [130.81, 196, 246.94, 329.63], [146.83, 196, 220, 293.66]]; // Am7 Fmaj7 Cmaj7 Dsus
const SCALE = [440, 523.25, 587.33, 659.25, 783.99, 880];
const BEAT = 60 / 66;

export default class Sound {
  constructor() {
    this.weather = 'rain';
    this.music = false;
    this.drums = false;
    this.cooling = false;
    this.fan = false;
  }

  get on() { return !!this.ctx && this.playing; }

  start() {
    if (!this.ctx) this.build();
    this.playing = true;
    this.ctx.resume();
    this.master.gain.setTargetAtTime(0.55, this.ctx.currentTime, 0.6);
    this.mix();
    clearInterval(this.timer);
    this.next = Math.max(this.next || 0, this.ctx.currentTime + 0.1);
    this.timer = setInterval(() => this.schedule(), 200);
  }

  stop() {
    if (!this.ctx) return;
    this.playing = false;
    clearInterval(this.timer);
    this.master.gain.setTargetAtTime(0, this.ctx.currentTime, 0.15);
    clearTimeout(this.sleeping);
    this.sleeping = setTimeout(() => { if (!this.playing) this.ctx?.suspend(); }, 900);
  }

  build() {
    const ctx = this.ctx = new (window.AudioContext || window.webkitAudioContext)();
    this.master = ctx.createGain();
    this.master.gain.value = 0;
    const limit = ctx.createDynamicsCompressor();
    this.master.connect(limit).connect(ctx.destination);
    // pink-ish noise loop, the raw material for rain, wind and crackle
    const n = ctx.sampleRate * 4, buf = ctx.createBuffer(2, n, ctx.sampleRate);
    for (let ch = 0; ch < 2; ch += 1) {
      const d = buf.getChannelData(ch); let a = 0, b = 0;
      for (let i = 0; i < n; i += 1) { const w = Math.random() * 2 - 1; a = 0.985 * a + w * 0.12; b = 0.7 * b + w * 0.3; d[i] = (a + b * 0.45) * 0.5; }
      for (let i = 0; i < 2000; i += 1) { const k = i / 2000; d[i] = d[i] * k + d[n - 2000 + i] * (1 - k); }
    }
    this.noise = buf;
    const drops = ctx.createBuffer(2, n, ctx.sampleRate); // taps on the glass
    for (let k = 0; k < 170; k += 1) {
      const d = drops.getChannelData(k % 2), at = Math.floor(Math.random() * (n - 2500)), f = 1400 + Math.random() * 3200, v = 0.03 + Math.random() ** 3 * 0.22;
      for (let i = 0; i < 2200; i += 1) d[at + i] += Math.sin((i / ctx.sampleRate) * f * 6.283) * Math.exp(-i / (90 + Math.random() * 4)) * v;
    }
    const dust = ctx.createBuffer(1, n, ctx.sampleRate), s = dust.getChannelData(0); // record crackle
    for (let k = 0; k < 60; k += 1) { const at = Math.floor(Math.random() * (n - 60)), v = Math.random() ** 2 * 0.5; for (let i = 0; i < 40; i += 1) s[at + i] += (Math.random() * 2 - 1) * v * Math.exp(-i / 7); }
    this.rain = this.loop(buf, 'highpass', 380, 0.5);
    this.taps = this.loop(drops, 'lowpass', 5200, 0.4);
    this.wind = this.loop(buf, 'bandpass', 260, 1.2);
    this.dust = this.loop(dust, 'highpass', 900, 0.5);
    const lfo = ctx.createOscillator(), depth = ctx.createGain(); // wind rises and falls
    lfo.frequency.value = 0.07; depth.gain.value = 140; lfo.connect(depth).connect(this.wind.filter.frequency); lfo.start();
    // the air conditioner: a low mains hum under a soft rush of air
    this.air = this.loop(buf, 'lowpass', 430, 0.3);
    // the fan: blades chopping the air and a small motor. Both come from where the fan is looking.
    this.side = ctx.createStereoPanner(); this.side.connect(this.master);
    this.breeze = this.loop(buf, 'bandpass', 620, 0.55, this.side);
    this.motor = ctx.createGain(); this.motor.gain.value = 0;
    const soft = ctx.createBiquadFilter(); soft.type = 'lowpass'; soft.frequency.value = 700; this.motor.connect(soft).connect(this.side);
    this.turns = [[1, 0.5], [2, 0.34], [2.01, 0.2], [3, 0.16]].map(([k, v]) => { const o = ctx.createOscillator(), g = ctx.createGain(); o.type = 'triangle'; o.frequency.value = 40 * k; g.gain.value = v; o.connect(g).connect(this.motor); o.start(); return { pitch: o.frequency, k }; });
    const blades = ctx.createOscillator(), chop = ctx.createGain(), whirr = ctx.createGain(); // three blades pass 17 times a second
    blades.frequency.value = 17; chop.gain.value = 0; whirr.gain.value = 0; blades.connect(chop).connect(this.breeze.gain); blades.connect(whirr).connect(this.motor.gain); this.chop = chop.gain; this.whirr = whirr.gain; blades.start();
    this.hum = ctx.createGain(); this.hum.gain.value = 0; this.hum.connect(this.master);
    [[60, 0.28], [120, 0.32], [120.6, 0.2], [180, 0.12], [240, 0.08]].forEach(([f, v]) => { const o = ctx.createOscillator(), g = ctx.createGain(); o.frequency.value = f; g.gain.value = v; o.connect(g).connect(this.hum); o.start(); });
    this.band = ctx.createGain();
    this.band.gain.value = 0;
    const warm = ctx.createBiquadFilter(); warm.type = 'lowpass'; warm.frequency.value = 1500;
    const echo = ctx.createDelay(1), feed = ctx.createGain(); echo.delayTime.value = BEAT * 0.75; feed.gain.value = 0.28;
    this.band.connect(warm); warm.connect(this.master); warm.connect(echo); echo.connect(feed).connect(echo); feed.connect(this.master);
    this.kit = ctx.createGain(); this.kit.gain.value = 0; this.kit.connect(this.master);
    this.step = 0;
  }

  loop(buffer, type, frequency, q, out = this.master) {
    const { ctx } = this, source = ctx.createBufferSource(), filter = ctx.createBiquadFilter(), gain = ctx.createGain();
    source.buffer = buffer; source.loop = true; filter.type = type; filter.frequency.value = frequency; filter.Q.value = q; gain.gain.value = 0;
    source.connect(filter).connect(gain).connect(out); source.start();
    return { filter, gain: gain.gain };
  }

  set(next) { Object.assign(this, next); if (this.ctx) this.mix(); }

  mix() {
    const t = this.ctx.currentTime, to = (p, v) => p.setTargetAtTime(v, t, 0.8), { weather, music, drums, cooling } = this;
    to(this.rain.gain, weather === 'rain' ? 0.1 : 0); to(this.taps.gain, weather === 'rain' ? 0.27 : 0);
    to(this.wind.gain, weather === 'snow' ? 0.075 : weather === 'clear' ? 0.0425 : 0.03);
    to(this.dust.gain, music ? 0.35 : 0); to(this.band.gain, music ? 0.5 : 0); to(this.kit.gain, drums ? 0.6 : 0);
    const fan = this.fan ? 1 : 0;
    to(this.breeze.gain, 0.075 * fan); to(this.chop, 0.015 * fan); to(this.motor.gain, 0.01 * fan); to(this.whirr, 0.002 * fan);
    this.turns.forEach(({ pitch, k }) => to(pitch, (fan ? 116 : 40) * k)); // winds up and runs down
    to(this.air.gain, cooling ? 0.13 : 0); to(this.hum.gain, cooling ? 0.05 : 0);
  }

  /** The fan looks from side to side: -1 is left, 1 is right. The rush of air is fullest when it blows into the room. */
  face(way) {
    if (!this.on || !this.fan) return;
    const t = this.ctx.currentTime;
    this.side.pan.setTargetAtTime(0.15 + way * 0.45, t, 0.15);
    this.breeze.filter.frequency.setTargetAtTime(760 - 260 * way * way, t, 0.15);
  }

  schedule() {
    const { ctx } = this;
    while (this.next < ctx.currentTime + 0.5) {
      const eighth = this.step % 64, chord = CHORDS[Math.floor(eighth / 16)], t = this.next + (this.step % 2 ? BEAT * 0.06 : 0);
      if (this.music) {
        if (eighth % 16 === 0) chord.forEach((f, i) => this.key(f, t + i * 0.035, 5.6, 0.10));
        if (eighth % 16 === 10) chord.slice(1).forEach((f, i) => this.key(f, t + i * 0.02, 2.4, 0.05));
        if (eighth % 8 === 0) this.key(chord[0] / 2, t, 2.6, 0.16);
        if (Math.random() < (eighth % 2 ? 0.10 : 0.26)) this.key(SCALE[Math.floor(Math.random() * SCALE.length)], t, 1.8, 0.045);
      }
      if (this.drums) {
        if (eighth % 8 === 0 || eighth % 16 === 11) this.kick(t);
        if (eighth % 8 === 4) this.hit(t, 1800, 0.13, 0.22);
        this.hit(t, 7500, 0.03, eighth % 2 ? 0.05 : 0.09);
      }
      this.step += 1;
      this.next += BEAT / 2;
    }
  }

  /** Soft electric piano note. */
  key(f, t, length, v) {
    const { ctx } = this, g = ctx.createGain(), o = ctx.createOscillator(), m = ctx.createOscillator(), mg = ctx.createGain();
    o.frequency.value = f; m.frequency.value = f * 2.002; o.detune.value = Math.random() * 8 - 4;
    mg.gain.setValueAtTime(f * 0.9, t); mg.gain.exponentialRampToValueAtTime(1, t + 0.7);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + 0.018); g.gain.exponentialRampToValueAtTime(0.0001, t + length);
    m.connect(mg).connect(o.frequency); o.connect(g).connect(this.band);
    o.start(t); m.start(t); o.stop(t + length); m.stop(t + length);
  }

  kick(t, out = this.kit, from = 105, v = 0.5) {
    const { ctx } = this, o = ctx.createOscillator(), g = ctx.createGain();
    o.frequency.setValueAtTime(from, t); o.frequency.exponentialRampToValueAtTime(42, t + 0.12);
    g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.28);
    o.connect(g).connect(out); o.start(t); o.stop(t + 0.3);
  }

  hit(t, f, length, v, out = this.kit) {
    const { ctx } = this, s = ctx.createBufferSource(), b = ctx.createBiquadFilter(), g = ctx.createGain();
    s.buffer = this.noise; b.type = 'highpass'; b.frequency.value = f;
    g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(0.0001, t + length);
    s.connect(b).connect(g).connect(out); s.start(t, Math.random() * 3, length + 0.02);
  }

  /** Beep of the game console. */
  blip(f, t, length, type = 'square') {
    const { ctx } = this, o = ctx.createOscillator(), g = ctx.createGain();
    o.type = type; o.frequency.value = f;
    g.gain.setValueAtTime(0.07, t); g.gain.exponentialRampToValueAtTime(0.0001, t + length);
    o.connect(g).connect(this.master); o.start(t); o.stop(t + length);
  }

  /** A switch inside a plastic case: the snap of the contact, and the thud of the case around it. Never twice exactly the same. */
  snap(t, { snap, v, body, thud, length }) {
    const { ctx } = this, vary = 0.95 + Math.random() * 0.1;
    [[0, 1], [0.0035, 0.45]].forEach(([d, k]) => { // the contact bounces once
      const s = ctx.createBufferSource(), b = ctx.createBiquadFilter(), g = ctx.createGain();
      s.buffer = this.noise; b.type = 'bandpass'; b.frequency.value = snap * vary; b.Q.value = 0.9;
      g.gain.setValueAtTime(v * k, t + d); g.gain.exponentialRampToValueAtTime(0.0001, t + d + 0.012);
      s.connect(b).connect(g).connect(this.master); s.start(t + d, Math.random() * 3, 0.02);
    });
    const o = ctx.createOscillator(), g = ctx.createGain();
    o.frequency.setValueAtTime(body * vary, t); o.frequency.exponentialRampToValueAtTime(body * vary * 0.6, t + length);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(thud, t + 0.0015); g.gain.exponentialRampToValueAtTime(0.0001, t + length);
    o.connect(g).connect(this.master); o.start(t); o.stop(t + length + 0.01);
  }

  /** Small one-off noises for things you touch. Silent unless sound is on. */
  play(name) {
    if (!this.on) return;
    const { ctx } = this, t = ctx.currentTime + 0.01;
    if (name === 'click') this.hit(t, 2600, 0.03, 0.35, this.master);
    // the computer: its mouse button going down and up, and windows growing out of their icon or folding back into it
    if (name === 'press' || name === 'tap') this.snap(t, { snap: 1900, v: 1.5, body: 210, thud: 0.42, length: 0.045 });
    if (name === 'release' || name === 'tap') this.snap(t + (name === 'tap' ? 0.075 : 0), { snap: 3300, v: 0.9, body: 340, thud: 0.16, length: 0.025 });
    if (name === 'open') [0, 1, 2, 3].forEach((i) => this.snap(t + 0.05 + i * 0.075, { snap: 1500 + i * 500, v: 0.3, body: 420 * 1.26 ** i, thud: 0.13 + i * 0.03, length: 0.05 }));
    if (name === 'close') [0, 1, 2].forEach((i) => this.snap(t + 0.05 + i * 0.05, { snap: 2300 - i * 500, v: 0.3, body: 660 / 1.35 ** i, thud: 0.15 + i * 0.04, length: 0.05 }));
    if (name === 'beep') [880, 1175].forEach((f, i) => this.blip(f, t + i * 0.11, 0.09, 'sine'));
    if (name === 'ring') { // two little bells and the hammer between them
      for (let i = 0; i < 26; i += 1) [1, 2.76, 5.4].forEach((k, j) => { const o = ctx.createOscillator(), g = ctx.createGain(), at = t + i * 0.047; o.type = 'sine'; o.frequency.value = (i % 2 ? 1480 : 1320) * k; g.gain.setValueAtTime(0.075 / (j * 1.6 + 1), at); g.gain.exponentialRampToValueAtTime(0.0001, at + 0.16 / (j + 1)); o.connect(g).connect(this.master); o.start(at); o.stop(at + 0.17); });
    }
    if (name === 'tick') this.blip(660, t, 0.05);
    if (name === 'flap') this.hit(t, 900, 0.07, 0.3, this.master);
    if (name === 'eat') [520, 780].forEach((f, i) => this.blip(f, t + i * 0.06, 0.06));
    if (name === 'crash') { this.hit(t, 500, 0.35, 0.4, this.master); [196, 147, 98].forEach((f, i) => this.blip(f, t + i * 0.12, 0.14)); }
    if (name === 'ball') [0, 0.52, 0.88, 1.12].forEach((d, i) => this.kick(t + d, this.master, 170, 0.9 * 0.6 ** i));
    if (name === 'swish') this.hit(t, 3200, 0.22, 0.3, this.master);
    if (name === 'rim') { this.blip(415, t, 0.12, 'triangle'); this.hit(t, 2400, 0.04, 0.25, this.master); }
    if (name === 'board') this.kick(t, this.master, 260, 0.45);
    if (name === 'dribble') this.kick(t, this.master, 210, 0.45);
    if (name === 'horn') [0, 0.24].forEach((d) => [392, 494].forEach((f) => this.blip(f, t + d, 0.17))); // two-tone tuk-tuk horn
    if (name === 'coo') [[0, 0.2], [0.28, 0.42]].forEach(([d, length]) => { // a pigeon: two soft, falling hoots
      const o = ctx.createOscillator(), g = ctx.createGain();
      o.frequency.setValueAtTime(300, t + d); o.frequency.linearRampToValueAtTime(355, t + d + length * 0.35); o.frequency.linearRampToValueAtTime(270, t + d + length);
      g.gain.setValueAtTime(0, t + d); g.gain.linearRampToValueAtTime(0.22, t + d + 0.05); g.gain.linearRampToValueAtTime(0, t + d + length);
      o.connect(g).connect(this.master); o.start(t + d); o.stop(t + d + length + 0.02);
    });
    if (name === 'shot') { this.kick(t, this.master, 190, 0.6); this.hit(t, 1400, 0.05, 0.25, this.master); }
    if (name === 'miss') [220, 175].forEach((f, i) => this.blip(f, t + i * 0.16, 0.15));
    if (name === 'cheer') {
      [523, 659, 784].forEach((f, i) => this.blip(f, t + i * 0.09, 0.12));
      const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain(); // the crowd
      s.buffer = this.noise; s.loop = true; f.type = 'bandpass'; f.frequency.value = 950; f.Q.value = 0.7;
      g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(0.4, t + 0.18); g.gain.exponentialRampToValueAtTime(0.001, t + 1.5);
      s.connect(f).connect(g).connect(this.master); s.start(t); s.stop(t + 1.6);
    }
    if (name === 'purr') {
      const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain(), am = ctx.createOscillator(), ag = ctx.createGain(), env = ctx.createGain();
      s.buffer = this.noise; s.loop = true; f.type = 'lowpass'; f.frequency.value = 210; am.frequency.value = 25; ag.gain.value = 0.7; g.gain.value = 0.7;
      env.gain.setValueAtTime(0, t); env.gain.linearRampToValueAtTime(1.2, t + 0.4); env.gain.linearRampToValueAtTime(0.35, t + 1.3); env.gain.linearRampToValueAtTime(1.1, t + 1.8); env.gain.linearRampToValueAtTime(0, t + 3);
      am.connect(ag).connect(g.gain); s.connect(f).connect(g).connect(env).connect(this.master); s.start(t); am.start(t); s.stop(t + 3.1); am.stop(t + 3.1);
    }
  }

  dispose() { clearInterval(this.timer); clearTimeout(this.sleeping); this.playing = false; this.ctx?.close(); this.ctx = null; }
}
