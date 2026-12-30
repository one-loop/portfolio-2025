'use client';
import React from 'react';
import FooterMain from './FooterMain';
import '../views/ComicPage.css';
import './MacPage.css';

/** Pixel art for the Macintosh's screen: one string per row, X is ink. */
export const Pixels = ({ rows, className }) => (
  <svg className={className} viewBox={`0 0 ${rows[0].length} ${rows.length}`} shapeRendering="crispEdges" fill="currentColor">
    {rows.flatMap((row, y) => [...row.matchAll(/X+/g)].map((run) => (
      <rect key={`${run.index}-${y}`} x={run.index} y={y} width={run[0].length} height="1" />
    )))}
  </svg>
);

/**
 * A short page with something to say and the Macintosh in a comic panel next to it.
 * screen: what the Macintosh shows. bubble: what it says. onPoke: makes the Macintosh a button, named by pokeLabel.
 */
const MacPage = ({ kind, tag, title, children, actions, screen, bubble, onPoke, pokeLabel }) => {
  const Mac = onPoke ? 'button' : 'div';
  return (
    <div className={`cpage macpage macpage-${kind}`}>
      <div className="gradient" />
      <main>
        <div className="macpage-text">
          <p className="cpage-tag">{tag}</p>
          <h1>{title}</h1>
          {children}
          <div className="cpage-actions">{actions}</div>
        </div>

        <div className="macpage-panel">
          <p className="macpage-bubble" aria-live={onPoke ? 'polite' : undefined} aria-hidden={onPoke ? undefined : true}>{bubble}</p>
          <Mac className="macpage-mac" {...(onPoke ? { type: 'button', onClick: onPoke, 'aria-label': pokeLabel } : { 'aria-hidden': true })}>
            <img src="/computers/computer-1.webp" alt="" width="1400" height="1600" />
            <span className="macpage-screen">{screen}</span>
          </Mac>
        </div>
      </main>
      <FooterMain />
    </div>
  );
};

export default MacPage;
