// Per-room settings. Positions are in three.js space (Y up); wall planes match blender/<room>/build_room.py.
const DAY_SKY = [[0.99, 0.62, 0.44], [0.27, 0.36, 0.62], [0.96, 0.36, 0.4]];
const NIGHT_SKY = [[0.42, 0.1, 0.42], [0.09, 0.06, 0.24], [0.78, 0.13, 0.47]];

export const nyc = {
  base: '/room/',
  light: ['light_day', 'light_night'],
  sky: [...DAY_SKY, ...NIGHT_SKY],
  gain: [[1.25, 1.25, 1.25], [0.95, 1.05, 1.5]],
  lampGain: [0.12, 0.85],
  lamps: { lamp: [1.5, 0.82, 0.36], screen: [0.34, 1.14, 1.62], warm: [0.99, 0.43, 0.19] },
  glow: {
    city: { maps: ['city_day', 'city_night'], quiet: true },
    screen: { maps: ['screen_main'], lamp: 'screen' },
    laptop: { maps: ['screen_laptop'], lamp: 'screen' },
    bulbs: { color: [1, 0.9, 0.62], off: [0.86, 0.8, 0.76], lamp: 'warm', noInk: true, grow: 0.012 },
    lamp: { color: [1, 0.93, 0.7], off: [0.8, 0.76, 0.78], lamp: 'lamp' },
  },
  camera: { fov: 28, target: [0.05, 0.98, -0.1], distance: 12.4, polar: 67, azimuth: 40, fitAspect: 1.42, min: 3.2, azimuthLimits: [4, 84], polarLimits: [35, 86] },
  start: { night: 0, lamp: 0, warm: 1, screen: 1 },
};

export const cozy = {
  base: '/room-cozy/',
  light: ['light_base'],
  sky: [[0.36, 0.16, 0.36], [0.1, 0.12, 0.3], [0.8, 0.3, 0.38], [0.14, 0.08, 0.26], [0.04, 0.04, 0.13], [0.36, 0.14, 0.42]],
  gain: [[0.8, 0.82, 1.0], [0.18, 0.27, 0.6]],
  lampGain: [1, 1],
  lamps: { lamps: [1.4, 0.8, 0.28], fairy: [1.15, 0.5, 0.18], bedside: [1.35, 0.5, 0.25] },
  glow: {
    city: { maps: ['city_dusk'], quiet: true, parallax: 0.16, dim: true },
    screen: { maps: ['screen_laptop'] },
    fairy: { color: [1, 0.78, 0.42], off: [0.5, 0.36, 0.34], lamp: 'fairy', noInk: true, grow: 0.004 },
    lamps: { color: [1, 0.94, 0.68], off: [0.6, 0.56, 0.62], lamp: 'lamps' },
    bedside: { color: [1, 0.66, 0.4], off: [0.62, 0.4, 0.38], lamp: 'bedside' },
  },
  // Outward normal and offset: a wall dissolves once the camera is on its far side.
  walls: { N: [0, -1, 1.9], E: [1, 0, 1.55], S: [0, 1, 2.0], W: [-1, 0, 1.55] },
  ceiling: { left: 3.25, right: 2.62, x: 1.55 },
  camera: { fov: 42, target: [0, 1.4, -0.45], distance: 5.5, polar: 86.5, azimuth: 1, fitAspect: 0.95, min: 0.9, max: 10, polarLimits: [12, 92] },
  start: { night: 0, lamps: 1, fairy: 1, bedside: 1 },
};
