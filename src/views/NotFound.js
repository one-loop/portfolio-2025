'use client';
import React, { useEffect, useRef, useState } from 'react';
import Link from 'next/link';
import MacPage, { Pixels } from '../components/MacPage';

const FACES = {
  dead: [
    'X...X.............X...X',
    '.X.X...............X.X.',
    '..X.................X..',
    '.X.X...............X.X.',
    'X...X.............X...X',
    '.......................',
    '.......................',
    '.......................',
    '.......XXXXXXXXX.......',
    '......X....X...XX......',
    '.....X.....X...X.X.....',
    '...........X...X.......',
    '............XXX........',
  ],
  happy: [
    '.......................',
    '...XX.............XX...',
    '...XX.............XX...',
    '...XX.............XX...',
    '...XX.............XX...',
    '.......................',
    '.......................',
    '.......................',
    '.....X...........X.....',
    '......X.........X......',
    '.......XXXXXXXXX.......',
    '.......................',
    '.......................',
  ],
};
const SAYS = { dead: 'I looked everywhere…', booting: 'Wait, I can do this!', happy: 'I’m okay!', again: 'Never mind.' };

const NotFound = () => {
  const [mood, setMood] = useState('dead');
  const [path, setPath] = useState('');
  const timers = useRef([]);

  useEffect(() => {
    try { setPath(decodeURI(window.location.pathname)); } catch { setPath(window.location.pathname); } // a stray % cannot be decoded
    return () => timers.current.forEach(clearTimeout);
  }, []);

  // A click restarts the computer. It never lasts.
  const restart = () => {
    if (mood === 'booting' || mood === 'happy') return;
    timers.current.forEach(clearTimeout);
    setMood('booting');
    timers.current = [['happy', 1100], ['again', 2900]].map(([next, ms]) => setTimeout(() => setMood(next), ms));
  };

  return (
    <MacPage
      kind="lost"
      tag="Error 404"
      title="This page doesn’t exist"
      bubble={SAYS[mood]}
      onPoke={restart}
      pokeLabel="Restart the computer"
      screen={mood === 'booting' ? <span className="is-booting" /> : (
        <>
          <Pixels rows={FACES[mood === 'happy' ? 'happy' : 'dead']} className={`macpage-face ${mood === 'happy' ? 'is-happy' : 'is-dead'}`} />
          {mood !== 'happy' && <b>404</b>}
        </>
      )}
      actions={(
        <>
          <Link href="/" className="cpage-btn is-primary">Go to the home page</Link>
          <Link href="/projects" className="cpage-btn">See my projects</Link>
        </>
      )}
    >
      <p className="cpage-lead">
        {path ? <>There’s nothing at <span className="macpage-path">{path}</span>.</> : 'There’s nothing at this address.'} The link may be old, or it has a typo in it.
      </p>
    </MacPage>
  );
};

export default NotFound;
