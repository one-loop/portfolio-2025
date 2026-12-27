'use client';
import React, { useEffect, useRef, useState } from 'react';
import ComicRoom from '../ComicRoom/ComicRoom';
import * as rooms from '../ComicRoom/rooms';
import './RoomDraft.css';

const VIEWS = {
  nyc: {
    title: 'Bedroom, first draft',
    description: '3D comic-style New York bedroom with a desk, bed, bookcase, closet and hobby items',
    lights: { lamp: 'Desk lamp', warm: 'String lights', screen: 'Screens' },
    night: 'Night',
    // The desk lamp follows the time of day until you switch it yourself.
    follow: 'lamp',
  },
  cozy: {
    title: 'Cozy bedroom at dusk',
    description: '3D comic-style attic bedroom at dusk with a bed under the window, a lamp-lit desk, walls of books and trailing plants. Drag to look around.',
    lights: { lamps: 'Desk lamps', fairy: 'Fairy lights', bedside: 'Bedside lamp' },
    night: 'Late night',
  },
};

export default function RoomDraft({ room: name = 'nyc' }) {
  const view = VIEWS[name];
  const stage = useRef(null);
  const room = useRef(null);
  const [state, setState] = useState({ comic: 1, ...rooms[name].start });
  const [progress, setProgress] = useState(0);
  const [status, setStatus] = useState('loading');

  useEffect(() => {
    try {
      room.current = new ComicRoom(stage.current, rooms[name], {
        onProgress: (p) => setProgress((old) => Math.max(old, p)),
        onReady: () => setStatus('ready'),
        onError: (e) => { console.error(e); setStatus('error'); },
      });
      if (process.env.NODE_ENV === 'development') window.__room = room.current;
    } catch (e) {
      console.error(e);
      setStatus('error');
    }
    return () => { room.current?.dispose(); room.current = null; };
  }, [name]);

  useEffect(() => { room.current?.set(state); }, [state]);

  const toggle = (key) => setState((s) => {
    const on = s[key] ? 0 : 1;
    return key === 'night' && view.follow ? { ...s, night: on, [view.follow]: on } : { ...s, [key]: on };
  });
  const button = ([key, label]) => (
    <button key={key} type="button" aria-pressed={!!state[key]} onClick={() => toggle(key)}>{label}</button>
  );

  return (
    <main className={`room-draft room-draft-${name}`}>
      <h1 className="room-draft-title">{view.title}</h1>
      <div ref={stage} className="room-draft-stage" role="img" aria-label={view.description} />
      {status !== 'ready' && (
        <div className="room-draft-status" role="status">
          {status === 'error' ? 'The room could not load. Refresh to try again.' : `Loading room ${Math.round(progress * 100)}%`}
        </div>
      )}
      <div className="room-draft-controls" role="group" aria-label="Room settings">
        {[['night', view.night], ...Object.entries(view.lights), ['comic', 'Comic print']].map(button)}
        <button type="button" onClick={() => room.current?.resetView()}>Reset view</button>
      </div>
    </main>
  );
}
