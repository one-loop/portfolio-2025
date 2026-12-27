import React, { useEffect, useRef, useState } from 'react';
import currentDetails from '../../data/currentDetails';
import MiniClock from '../MiniClock';
import { GlobeIcon } from './Icons';
import '../ExperienceCanvas.css';

/** Covers the page until `progress` reaches 1, then slides up and calls onDone. */
export default function LoadingScreen({ progress, onDone }) {
  const [shown, setShown] = useState(0);
  const [dots, setDots] = useState('.');
  const [leaving, setLeaving] = useState(false);
  const goal = useRef(0);
  const done = useRef(onDone);
  goal.current = progress * 100;
  done.current = onDone;

  useEffect(() => {
    let frame, last = 0, value = 0;
    const step = (t) => {
      const dt = Math.min(0.1, (t - (last || t)) / 1000);
      last = t;
      value += (goal.current - value) * (1 - Math.exp(-dt * 7));
      if (goal.current - value < 0.6) value = goal.current;
      setShown(Math.round(value));
      if (value < 100) frame = requestAnimationFrame(step);
    };
    frame = requestAnimationFrame(step);
    const typing = setInterval(() => setDots((d) => (d.length === 3 ? '.' : `${d}.`)), 400);
    return () => { cancelAnimationFrame(frame); clearInterval(typing); };
  }, []);

  useEffect(() => {
    if (shown < 100) return undefined;
    const slide = setTimeout(() => { setLeaving(true); }, 350);
    const end = setTimeout(() => done.current(), 1000);
    return () => { clearTimeout(slide); clearTimeout(end); };
  }, [shown]);

  return (
    <div className={`loading-overlay ${leaving ? 'slide-up' : ''}`} role="status" aria-label="Loading the room">
      <div className="loading-container" aria-hidden="true">
        <div className="loading-top-row">
          <div className="loading-name"><span>Saad</span><span>Sifar.</span></div>
          <div className="loading-computer-image">
            <img src="/computers/computer-1.webp" alt="" />
            <svg className="draw-svg" width="60" height="20" viewBox="0 0 150 50" fill="none">
              <path d="M2 44.5C27.5 31 37.1632 3.00004 27 3.00004C17.5 0.500019 16 46.5 16 46.5C16 46.5 15.8647 25.5 28 25.5C40.1352 25.5 25.9092 45.8381 36.5 46.5C55.5 47.1576 66.5 26.5 55 24.5C43.9679 24.0587 42.2171 46.3381 57 47C78.5 47.9627 94 5.00001 83.5 3.00002C71.5 3.00003 67.7615 46.1175 81 47C96.5 48.0333 116 12.5 107 3.50002C96.5 -1.99999 88.5 45.5 103 47C106.125 47 111.5 46.5 118 34.5L118 34.5C120 23.5 128 24.5 128 24.5C137.5 25 136 35.5 136 35.5C135.5 43 131.599 47 125 47C116.5 46.5 118 34.5 118 34.5L118 34.5C118.667 30.6667 123.1 23.0755 129.5 24.6755C137.5 26.6755 139 30.5 146 24" stroke="#4B4B4B" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </div>
        </div>
        <div className="loading-bottom-row">
          <div className="loading-text"><span>LOADING<span className="loading-dots">{dots}</span></span></div>
          <div className="loading-percentage">{shown}%</div>
        </div>
      </div>
      <div className="loading-footer" aria-hidden="true">
        <div className="loading-footer-left"><GlobeIcon /><div className="loading-footer-left-text">{currentDetails.cityLong}, {currentDetails.country}</div></div>
        <div className="loading-footer-center"><MiniClock /></div>
        <div className="loading-footer-right">engineering • research • design</div>
      </div>
    </div>
  );
}
