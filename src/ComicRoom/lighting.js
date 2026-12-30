// Live adjustments on top of the lighting in room.js. Nothing here is saved; asText() writes the numbers to paste back.
export const KEYS = ['dusk', 'night', 'day', 'late', 'dawn', 'lamps', 'fairy', 'bedside', 'fill', 'neon', 'screens'];
const LOW = ['sun', 'bounce', 'window', 'corners', 'wash']; // as the shader expects them
const round = (n) => Math.round(n * 1000) / 1000;
const fromHex = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255);
const list = (color) => `[${color.map(round).join(', ')}]`;

export default class Lighting {
  constructor(config) { this.config = config; this.reset(); }

  reset() {
    this.brightness = 1; // all lights together
    this.glow = 1; // printed glow around the bulbs
    this.lights = Object.fromEntries(KEYS.map((k) => [k, { level: 1, color: null }]));
  }

  original(key) {
    const outside = KEYS.indexOf(key);
    if (outside < 3) return this.config.gain[outside];
    if (this.config.low[key]) return this.config.low[key].sun;
    return this.config.lights.find((l) => l.name === key).color;
  }

  /** The color picker's value. How strong the light is stays out of it. */
  hex(key) {
    const c = this.original(key), top = Math.max(...c);
    return this.lights[key].color || `#${c.map((v) => Math.round((v / top) * 255).toString(16).padStart(2, '0')).join('')}`;
  }

  color(key) {
    const c = this.original(key), { level, color } = this.lights[key], top = Math.max(...c);
    return (color ? fromHex(color).map((v) => v * top) : c).map((v) => v * level * this.brightness);
  }

  /** The lights of the afternoon ('late') or early morning ('dawn'). They are adjusted together, through the color of the sun. */
  low(key) {
    const { sun } = this.config.low[key], now = this.color(key);
    return LOW.map((k) => this.config.low[key][k]).map((c) => c.map((v, i) => (v * now[i]) / sun[i]));
  }

  /** Bulbs take on a picked color, a little paler than the light they give. */
  bulb({ on, group = on, color }) {
    const picked = this.lights[group]?.color;
    return picked ? fromHex(picked).map((v) => v * 0.85 + 0.15) : color;
  }

  /** How lit a bulb looks. It only fades in the lower half, so a dimmed lamp still reads as on. */
  lit(key) { return this.lights[key] ? Math.min(1, this.lights[key].level * 2) : 1; }

  asText() {
    const { config } = this;
    const bulbs = Object.entries(config.glow).filter(([, g]) => this.lights[g.group || g.on]?.color).map(([k, g]) => `//   ${k}: color: ${list(this.bulb(g))}`);
    return [
      '// Paste over the same settings in src/ComicRoom/room.js',
      `gain: [${list(this.color('dusk'))}, ${list(this.color('night'))}, ${list(this.color('day'))}],`,
      `sky: ${round(config.sky * this.brightness)},`,
      'low: {',
      ...Object.entries(config.low).map(([key, { dots }]) => `  ${key}: { ${LOW.map((k, i) => `${k}: ${list(this.low(key)[i])}`).join(', ')}, dots: [${dots.map(list).join(', ')}] },`),
      '},',
      `halo: ${round(config.halo * this.glow)},`,
      'lights: [',
      ...config.lights.map((l) => `  { name: '${l.name}', color: ${list(this.color(l.name))}${l.on ? `, on: '${l.on}'` : ''}${l.night === undefined ? '' : `, night: ${l.night}`}${l.day === undefined ? '' : `, day: ${l.day}`}${l.late === undefined ? '' : `, late: ${l.late}`}${l.dawn === undefined ? '' : `, dawn: ${l.dawn}`} },`),
      '],',
      ...(bulbs.length ? ['// and these colors inside glow:', ...bulbs] : []),
    ].join('\n');
  }
}
