'use client';
import React, { useState } from 'react';

const STATES = {
  home: {
    page: '/',
    title: 'On the home page',
    rows: [
      ['The room', 'loaded', true],
      ['Drawing', 'running', true],
      ['Canvas', 'on the page', true],
      ['Drag and zoom', 'listening', true],
    ],
    note: 'The room redraws in full when something moves. If you leave it alone, plants, snow and the cat move 12 times a second, which is also all the work it does.',
  },
  away: {
    page: '/about',
    title: 'On any other page',
    rows: [
      ['The room', 'kept in memory', true],
      ['Drawing', 'stopped', false],
      ['Canvas', 'taken off the page', false],
      ['Drag and zoom', 'gone with the canvas', false],
    ],
    note: 'detach() stops the loop and removes the canvas. Every touch and wheel listener sits on that canvas, so nothing is left behind to steal a scroll. On phones the whole room is thrown away instead, to give the memory back.',
  },
  back: {
    page: '/',
    title: 'Back on the home page',
    rows: [
      ['The room', 'the same one', true],
      ['Drawing', 'running again', true],
      ['Canvas', 'back on the page', true],
      ['Drag and zoom', 'listening again', true],
    ],
    note: 'attach() puts the same canvas into the new page and starts the loop. Nothing is downloaded or compiled again, and the loading screen is skipped. A phone has to load the room again.',
  },
};

const ORDER = ['home', 'away', 'back'];

export default function RouteLifecycle() {
  const [state, setState] = useState('home');
  const s = STATES[state];
  const idx = ORDER.indexOf(state);

  return (
    <div className="ub-figure pf-route">
      <div className="pf-route-browser">
        <div className="pf-route-bar">
          <span className="pf-dot" /><span className="pf-dot" /><span className="pf-dot" />
          <span className="pf-route-url">saadsifar.com{s.page === '/' ? '' : s.page}</span>
        </div>
        <div className={`pf-route-view is-${state}`}>
          <div className="pf-route-room" aria-hidden="true">
            <img src="/projectthumbnails/portfolioroom-2027.webp" alt="" />
          </div>
          <div className="pf-route-page" aria-hidden="true">
            <span /><span /><span /><span />
          </div>
        </div>
      </div>

      <div className="pf-route-side">
        <p className="pf-route-title">{s.title}</p>
        <ul className="pf-route-rows">
          {s.rows.map(([k, v, on]) => (
            <li key={k}>
              <span className={`pf-led ${on ? 'is-on' : ''}`} />
              <span className="pf-route-k">{k}</span>
              <span className="pf-route-v">{v}</span>
            </li>
          ))}
        </ul>
        <p className="pf-route-note">{s.note}</p>
        <button type="button" className="ub-button" onClick={() => setState(ORDER[(idx + 1) % ORDER.length])}>
          {state === 'home' ? 'Navigate to About' : state === 'away' ? 'Go back home' : 'Start over'}
        </button>
      </div>
    </div>
  );
}
