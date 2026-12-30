// Look and behaviour of the bedroom. Positions are in three.js space (y up); measurements come from room.json, which blender/cozy-room/bake.py writes.
import { camera } from './framing';

const room = {
  base: '/room-cozy/',
  dots: [[0.86, 0.32, 0.62], [0.36, 0.36, 0.86]], // printed cloud behind the room, bottom and top
  gain: [[0.52, 0.42, 0.62], [0.09, 0.13, 0.34], [5, 4.5, 3.4]], // light through the window at dusk and late at night, and the sun at midday
  sky: 1.4, // daylight around the sun at midday
  sunDots: [[1, 0.6, 0.34], [1, 0.8, 0.46]], // the printed cloud at midday
  // Low sun, in the afternoon and in the early morning: straight in, bounced around the room, the glow of the window, a little light for every corner, and
  // the color it washes things out to
  low: {
    late: { sun: [5.6, 3.3, 1.2], bounce: [5.6, 2.9, 1], window: [1.4, 1.0, 0.46], corners: [0.72, 0.56, 0.26], wash: [1.32, 1.29, 0.37], dots: [[1, 0.46, 0.24], [1, 0.68, 0.3]] },
    dawn: { sun: [5.6, 3.2, 1.9], bounce: [7.4, 3.8, 2.5], window: [0.95, 0.78, 0.8], corners: [0.66, 0.42, 0.44], wash: [1.6, 1.16, 0.78], dots: [[1, 0.56, 0.5], [0.98, 0.74, 0.62]] },
  },
  halo: 1, // strength of the printed glow around bulbs
  // Colour of each lamp group and which switch controls it, and how strong it stays at night, at midday, in the afternoon and in the early morning. The first three live in light_lamps, the rest in light_extra.
  // A group with several switches also has every lamp alone, in light_each1 and light_each2. Those are fetched once the room is showing.
  // light_lamps only holds the lamps that `start` switches on.
  lights: [
    { name: 'lamps', color: [1.4, 0.8, 0.34], on: ['sconce', 'desklamp', 'floorlamp'], night: 0.95, day: 0.22, late: 0.22, dawn: 0.3 },
    { name: 'fairy', color: [1.05, 0.45, 0.15], on: 'fairy', night: 0.72, day: 0.35, late: 0.6, dawn: 0.9 },
    { name: 'bedside', color: [1.6, 0.62, 0.22], on: ['salt', 'mushroom', 'lava'], day: 0.3, late: 0.5, dawn: 0.9 },
    { name: 'fill', color: [0.24, 0.2, 0.36], night: 0.45, day: 0.45, late: 0.2, dawn: 0.16 },
    { name: 'neon', color: [1.2, 0.2, 0.55], on: 'neon', night: 0.7, day: 0.35, late: 0.45, dawn: 0.4 },
    { name: 'screens', color: [0.6, 0.72, 0.9], night: 0.7, day: 0.4, late: 0.35, dawn: 0.35 },
  ],
  glow: {
    neon: { color: [1, 0.36, 0.7], hot: 0.65, noInk: true, off: [0.5, 0.34, 0.48], on: 'neon' },
    fairy: { color: [1, 0.8, 0.4], hot: 0.75, off: [0.5, 0.36, 0.34], on: 'fairy', noInk: true, grow: 0.005, twinkle: 0.2 },
    lamps: { color: [1, 0.94, 0.68], off: [0.6, 0.56, 0.62], on: { N: 'sconce', core: 'desklamp' }, group: 'lamps' },
    shade: { color: [1, 0.72, 0.34], hot: 0.6, off: [0.66, 0.58, 0.6], on: 'floorlamp', group: 'lamps' },
    bedside: { color: [1, 0.52, 0.24], hot: 0.35, off: [0.62, 0.4, 0.38], on: 'salt', group: 'bedside' },
    amber: { color: [1, 0.58, 0.2], hot: 0.4, off: [0.66, 0.46, 0.4], on: 'mushroom', group: 'bedside' }, // the mushroom lamp on the ladder shelf
    led: { color: [1, 0.26, 0.2], hot: 0.35, off: [0.42, 0.12, 0.14], blink: true }, // on the breadboard, not a lamp
    acled: { color: [0.49, 1, 0.6], hot: 0.4, off: [0.2, 0.3, 0.34], on: 'ac' },
  },
  camera,
  // Things you can touch, and the wall each hangs on. A spot is ignored while its wall is dissolved.
  spots: {
    window: 'N', boombox: 'N', clock: 'N', neon: 'N', sconce: 'N', polaroids: 'N', board: 'N', tuktuk: 'N', ac: 'N', alarm: 'N', medal_maths: 'N', medal_physics: 'N', cities: 'W', mushroom: 'W', lava: 'W', hoop: 'S', fairyswitch: 'S', skylight: 'C',
    mac: 'core', globe: 'core', turntable: 'core', desklamp: 'core', salt: 'core', cat: 'core', ball: 'core', tv: 'core', ps2: 'core', floorlamp: 'core', hoopball: 'core', circuit: 'core', fan: 'core', jet: 'S', cube: 'E', penny: 'S',
  },
  pigeonDepth: -1.963, // between the window frame and the glass
  polaroids: { size: [3072, 3936], rect: [2124, 2660, 800, 240], order: [1, 3, 0, 2] }, // where they are in the artwork (atlas.json), and in which order they hang on the wall, left to right
  calendar: { size: [3072, 3936], rect: [2820, 3424, 244, 300] }, // its page in the artwork
  start: { night: 0, day: 0, low: 0, dawn: 0, sconce: 1, desklamp: 1, floorlamp: 0, salt: 1, mushroom: 1, lava: 1, each: 0, fairy: 1, neon: 1, ac: 1, fan: 1, comic: 1, rain: 1, snow: 0 },
};
export default room;
