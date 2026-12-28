import React, { useEffect, useRef, useState } from 'react';
import { camera, layout, opening, SIDE_BY_SIDE } from '../../ComicRoom/framing';

// Line drawings of the first view, made by blender/cozy-room/sketch.py: how far away the camera was, and its angle of view.
const SKETCHES = { wide: { src: '/room-cozy/sketch_wide.webp', away: 7.25, fov: 42 }, tall: { src: '/room-cozy/sketch_tall.webp', away: 12.5, fov: 26 } };
const FIRST = 15, STEPS = 60; // the shades of grey in the drawing say when each line is drawn
const PAPER = [255, 244, 220];
const COLOURING = 1300; // ms, a little longer than the room takes to print itself over the drawing
const half = (fov) => Math.tan((fov * Math.PI) / 360);

/** Gets a drawing ready to be drawn bit by bit: the pixels of every step, in order. */
async function open(src) {
  const image = new Image();
  image.src = src;
  await image.decode();
  const { width, height } = image, canvas = Object.assign(document.createElement('canvas'), { width, height }), context = canvas.getContext('2d', { willReadFrequently: true });
  context.drawImage(image, 0, 0);
  const { data } = context.getImageData(0, 0, width, height), steps = Array.from({ length: STEPS + 1 }, () => []);
  for (let i = 0; i < data.length; i += 4) if (data[i] > FIRST - 3) steps[Math.min(STEPS, Math.max(0, Math.round((data[i] - FIRST) / 4)))].push(i);
  return { width, height, steps };
}

/**
 * Sketches the room, exactly where it is about to appear, as far as `progress` (0 to 1) has come. Then calls onReveal,
 * so that the room can print itself over the drawing, and onDone once the drawing can go.
 */
export default function LoadingScreen({ progress, percent, onReveal, onDone }) {
  const canvas = useRef(null);
  const latest = useRef({});
  const [leaving, setLeaving] = useState(false);
  Object.assign(latest.current, { goal: progress, onReveal, onDone });

  useEffect(() => {
    const el = canvas.current, still = window.matchMedia('(prefers-reduced-motion: reduce)').matches, wide = window.matchMedia(SIDE_BY_SIDE);
    let gone = false, sketch, pixels, drawn = 0, shape, frame, end, last = 0, value = 0, beat = -1, had = 0, quiet = 0;

    const fit = async () => {
      const { clientWidth: w, clientHeight: h } = el.parentElement, place = layout(wide.matches), { away } = opening(camera, w / h, place);
      const next = away > 9 ? 'tall' : 'wide', { src, away: from, fov } = SKETCHES[next], size = (h * from * half(fov)) / (away * half(camera.fov));
      Object.assign(el.style, { width: `${size}px`, height: `${size}px`, left: `${w * (0.5 + place.shift) - size / 2}px`, top: `${h * (0.5 + place.drop) - size / 2}px` });
      if (next === shape) return;
      shape = next;
      try {
        const opened = await open(src);
        if (gone || shape !== next) return;
        el.width = opened.width; el.height = opened.height;
        pixels = el.getContext('2d').createImageData(opened.width, opened.height);
        drawn = 0;
        sketch = opened;
      } catch (e) { console.warn(e); } // the room comes without its drawing
    };
    const draw = (to) => {
      if (!sketch || to <= drawn) return;
      for (; drawn < to; drawn += 1) for (const i of sketch.steps[drawn]) { [pixels.data[i], pixels.data[i + 1], pixels.data[i + 2]] = PAPER; pixels.data[i + 3] = 255; }
      el.getContext('2d').putImageData(pixels, 0, 0);
    };
    const step = (t) => {
      const dt = Math.min(0.1, (t - (last || t)) / 1000), { goal } = latest.current;
      last = t;
      // The files are large and tend to finish together, so between them the pen keeps moving, slower and slower.
      quiet = goal > had ? 0 : quiet + dt;
      had = goal;
      const aim = goal < 1 ? goal + (0.96 - goal) * 0.7 * (1 - Math.exp(-quiet / 5)) : 1;
      value += Math.max(0, aim - value) * (1 - Math.exp(-dt * (goal < 1 ? 2.5 : 8)));
      if (value > 0.994) value = 1;
      const now = Math.floor(t / 83); // drawn "on twos", 12 times a second, like everything else in the room
      if (now !== beat) {
        beat = now;
        draw(still ? STEPS + 1 : Math.min(drawn + (goal < 1 ? 3 : 8), Math.round(value * (STEPS + 1)))); // never all at once
        if (percent.current) percent.current.textContent = `${Math.round(value * 100)}%`;
      }
      if (value < 1 || (sketch && drawn <= STEPS)) { frame = requestAnimationFrame(step); return; }
      setLeaving(true);
      latest.current.onReveal();
      end = setTimeout(() => latest.current.onDone(), still ? 300 : COLOURING);
    };
    fit();
    const resized = new ResizeObserver(fit);
    resized.observe(el.parentElement);
    frame = requestAnimationFrame(step);
    return () => { gone = true; cancelAnimationFrame(frame); clearTimeout(end); resized.disconnect(); };
  }, [percent]);

  return (
    <>
      <link rel="preload" as="image" href={SKETCHES.wide.src} media={SIDE_BY_SIDE} />
      <link rel="preload" as="image" href={SKETCHES.tall.src} media={`not all and ${SIDE_BY_SIDE}`} />
      <canvas ref={canvas} className={`room-sketch ${leaving ? 'room-sketch-done' : ''}`} width="1" height="1" aria-hidden="true" />
    </>
  );
}
