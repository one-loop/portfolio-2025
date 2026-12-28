// How the first view is framed. The loading screen needs this before the room itself has been downloaded, so nothing heavy belongs here.
export const camera = { fov: 42, target: [0, 1.4, 0], distance: 7.25, polar: 81, azimuth: 8, fitAspect: 0.86, min: 0.9, max: 9, polarLimits: [14, 91.5] };

export const SIDE_BY_SIDE = '(min-width: 900px) and (min-aspect-ratio: 5/4)'; // the name beside the room instead of above it
export const layout = (wide) => (wide ? { shift: 0.165, drop: 0 } : { shift: 0, drop: 0.05 }); // how far the room moves right or down, as a share of the screen

/** Lets the browser show a frame before the next heavy job. A hidden page shows none, so it does not wait long. */
export const breathe = () => new Promise((go) => { requestAnimationFrame(() => setTimeout(go)); setTimeout(go, 250); });

/** Where the camera starts: its distance and how far it is turned, in degrees. */
export function opening({ distance, azimuth, fitAspect }, aspect, { shift, drop }) {
  const usable = aspect * (1 - Math.abs(shift) * 1.1), away = Math.max(distance * Math.max(1, fitAspect / usable), drop ? 9.7 : 0); // upright pages keep the top for text
  return { away, turn: Math.min(azimuth, (Math.asin(1.45 / away) * 180) / Math.PI) }; // stay in front of the right wall, so it does not dissolve
}
