'use client';
import React, { useEffect, useRef, useState } from 'react';

const ROWS = [['lamps', 'Lamps'], ['fairy', 'Fairy lights'], ['bedside', 'Bedside lamps'], ['neon', 'Neon loop'], ['screens', 'Screens'], ['fill', 'Soft fill']];
const percent = (v) => Math.round(v * 100);

/** Debug panel for the room's lights. `on` says which lamps are switched on, `turnOn` switches one on. */
export default function LightPanel({ room, time, on, turnOn, onClose }) {
  const { lighting } = room;
  const first = useRef(null);
  const [, redraw] = useState(0);
  const [note, setNote] = useState('');
  useEffect(() => { first.current?.focus({ preventScroll: true }); }, []);
  useEffect(() => {
    if (!note) return undefined;
    const t = setTimeout(() => setNote(''), 1800);
    return () => clearTimeout(t);
  }, [note]);

  const show = () => { room.wake(); redraw((n) => n + 1); };
  const change = (key, next) => {
    Object.assign(lighting.lights[key], next);
    if (on[key] === 0) turnOn(key);
    show();
  };
  const copy = async () => {
    try { await navigator.clipboard.writeText(lighting.asText()); setNote('Copied'); } catch { setNote('Copy failed'); }
  };
  const slider = (label, value, set, ref) => <input ref={ref} type="range" min="0" max="200" step="5" value={percent(value)} aria-label={label} onChange={(e) => set(e.target.value / 100)} />;

  return (
    <section className="room-lights" aria-label="Lighting" onKeyDown={(e) => { if (e.key === 'Escape') { e.stopPropagation(); onClose(); } }}>
      <header>
        <h2>Lighting</h2>
        <button type="button" onClick={() => { lighting.reset(); show(); }}>Reset</button>
        <button type="button" onClick={copy}><span role="status">{note || 'Copy values'}</span></button>
        <button type="button" className="room-lights-close" onClick={onClose} aria-label="Close the lighting panel">×</button>
      </header>
      <div className="room-light"><span>Brightness</span>{slider('Brightness', lighting.brightness, (v) => { lighting.brightness = v; show(); }, first)}<output>{percent(lighting.brightness)}%</output></div>
      <div className="room-light"><span>Bulb glow</span>{slider('Bulb glow', lighting.glow, (v) => { lighting.glow = v; show(); })}<output>{percent(lighting.glow)}%</output></div>
      {[[time, { day: 'Sunlight', late: 'Low sun', dawn: 'Morning sun', dusk: 'Window, dusk', night: 'Window, night' }[time]], ...ROWS].map(([key, label]) => (
        <div className="room-light" key={key}>
          <span>{label}</span>
          {slider(label, lighting.lights[key].level, (level) => change(key, { level }))}
          <output>{on[key] === 0 ? 'Off' : `${percent(lighting.lights[key].level)}%`}</output>
          <input type="color" value={lighting.hex(key)} aria-label={`${label} color`} onChange={(e) => change(key, { color: e.target.value })} />
        </div>
      ))}
    </section>
  );
}
