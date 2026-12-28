// Look and behaviour of the bedroom. Positions are in three.js space (y up); measurements come from room.json, which blender/cozy-room/bake.py writes.
const room = {
  base: '/room-cozy/',
  dots: [[0.86, 0.32, 0.62], [0.36, 0.36, 0.86]], // printed cloud behind the room, bottom and top
  gain: [[0.62, 0.65, 0.88], [0.16, 0.24, 0.56]], // window light at dusk and late at night
  halo: 1, // strength of the printed glow around bulbs
  // Colour of each lamp group and which switch controls it. The first three live in light_lamps, the rest in light_extra.
  lights: [
    { name: 'lamps', color: [1.4, 0.8, 0.28], on: 'lamps' },
    { name: 'fairy', color: [1.15, 0.5, 0.18], on: 'fairy' },
    { name: 'bedside', color: [1.35, 0.5, 0.25], on: 'bedside' },
    { name: 'fill', color: [0.3, 0.38, 0.86], night: 0.4 },
    { name: 'neon', color: [1.5, 0.22, 0.72], on: 'neon' },
    { name: 'screens', color: [0.62, 0.86, 1.15] },
  ],
  glow: {
    neon: { color: [1, 0.3, 0.66], hot: 0.6, off: [0.5, 0.34, 0.48], on: 'neon' },
    fairy: { color: [1, 0.8, 0.4], hot: 0.75, off: [0.5, 0.36, 0.34], on: 'fairy', noInk: true, grow: 0.005, twinkle: 0.2 },
    lamps: { color: [1, 0.94, 0.68], off: [0.6, 0.56, 0.62], on: 'lamps' },
    shade: { color: [1, 0.76, 0.36], hot: 0.5, off: [0.66, 0.58, 0.6], on: 'lamps' },
    bedside: { color: [1, 0.62, 0.34], hot: 0.4, off: [0.62, 0.4, 0.38], on: 'bedside' },
  },
  camera: { fov: 42, target: [0, 1.4, 0], distance: 7.25, polar: 81, azimuth: 8, fitAspect: 0.86, min: 0.9, max: 9, polarLimits: [14, 91.5] },
  // Things you can touch, and the wall each hangs on. A spot is ignored while its wall is dissolved.
  spots: {
    window: 'N', boombox: 'N', clock: 'N', neon: 'N', sconce: 'N', polaroids: 'N', cities: 'W', hoop: 'S', skylight: 'C',
    mac: 'core', globe: 'core', turntable: 'core', desklamp: 'core', salt: 'core', cat: 'core', ball: 'core', tv: 'core', ps2: 'core', floorlamp: 'core', hoopball: 'core',
  },
  polaroids: { size: [3072, 3024], rect: [2124, 2660, 800, 240], order: [1, 3, 0] }, // where they are in the artwork (atlas.json), and which three hang on the wall, left to right
  start: { night: 0, lamps: 1, fairy: 1, bedside: 1, neon: 1, comic: 1, rain: 1, snow: 0 },
};
export default room;
