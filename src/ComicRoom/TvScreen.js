import * as THREE from 'three';
import { W, H, canvas, text } from './games/kit';
import Penalties from './games/Penalties';
import GrandPrix from './games/GrandPrix';
import Rooftops from './games/Rooftops';
import Snake from './games/Snake';

const FPS = 30;
const GAMES = { penalties: Penalties, race: GrandPrix, pigeon: Rooftops, snake: Snake };
const SHOWS = 24; // seconds before an empty console shows the next game

/** The console and its games. They play themselves until you sit down in front of the television. */
export default class TvScreen {
  constructor(onSound) {
    this.onSound = onSound;
    [this.canvas, this.ctx] = canvas();
    this.texture = new THREE.CanvasTexture(this.canvas);
    Object.assign(this.texture, { flipY: false, colorSpace: THREE.NoColorSpace, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.NearestFilter });
    this.games = {};
    this.time = 0;
    this.late = 0;
    this.playing = false;
    this.insert('penalties');
  }

  insert(name) {
    this.name = name;
    this.game = this.games[name] ??= new GAMES[name](this);
    this.game.live = this.playing;
    this.game.restart();
    this.shown = 0;
    this.draw();
  }

  /** Somebody picks a game. */
  choose(name) { if (GAMES[name]) this.insert(name); }

  get active() { return this.playing; }

  /** Sitting down starts a fresh round, standing up hands the controller back to the console. */
  set active(on) {
    if (on === this.playing) return;
    this.playing = on;
    this.insert(this.name);
  }

  press() { this.game.press(); }

  steer(direction) { this.game.steer(direction); }

  /** A click or tap on the picture. u and v go from 0 to 1, from the top left. */
  tap(u, v) { if (this.game.tap) this.game.tap(u, v); else this.game.press(); }

  /** Returns true when the picture changed. */
  update(dt) {
    this.late += dt;
    if (this.late < 1 / FPS) return false;
    const step = Math.min(this.late, 0.1);
    this.late = 0;
    this.time += step;
    this.shown += step;
    if (!this.playing && this.shown > SHOWS) { const names = Object.keys(GAMES); this.insert(names[(names.indexOf(this.name) + 1) % names.length]); }
    this.game.step(step);
    this.draw();
    return true;
  }

  draw() {
    this.game.paint(this.ctx);
    if (!this.playing && Math.floor(this.time * 1.6) % 2) text(this.ctx, 'PRESS START', W / 2, H - 20, 3, '#ffffff');
    this.texture.needsUpdate = true;
  }

  dispose() { this.texture.dispose(); }
}
