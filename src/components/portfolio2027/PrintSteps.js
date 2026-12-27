'use client';
import React, { useState } from 'react';

const STEPS = [
  { file: 'albedo', label: 'Paint', text: 'The flat color of everything, with no light at all. This is one texture.' },
  { file: 'lit', label: 'Light', text: 'The baked light is multiplied in. It already looks like a room, but a smooth, computer-made one.' },
  { file: 'steps', label: 'Brush', text: 'Light now falls off in rough steps instead of a gradient. Shadows drift toward violet and highlights toward cream.' },
  { file: 'ink', label: 'Ink', text: 'Lines go wherever the depth, the angle or the object changes, and hatching fills the darkest corners. The lines wobble a little and are redrawn six times a second.' },
  { file: 'full', label: 'Print', text: 'Dots in the highlights and shadows, a colored glow around the lamps, and red and blue plates that slip apart away from the focus, like a cheap print.' },
];

export default function PrintSteps() {
  const [step, setStep] = useState(STEPS.length - 1);
  return (
    <div className="ub-figure pf-print">
      <div className="pf-print-stage">
        {STEPS.map((s, i) => <img key={s.file} src={`/projects/portfolio-2027/print-${s.file}.webp`} width="1320" height="825" alt={i === step ? `The desk corner of the room after step ${i + 1}: ${s.label.toLowerCase()}` : ''} aria-hidden={i !== step} className={i <= step ? 'is-on' : ''} loading="lazy" />)}
      </div>
      <div className="pf-print-bar">
        <div className="ub-tabs" role="group" aria-label="Drawing step">
          {STEPS.map((s, i) => <button key={s.file} type="button" className={`ub-tab ${i === step ? 'is-on' : ''}`} aria-pressed={i === step} onClick={() => setStep(i)}>{s.label}</button>)}
        </div>
      </div>
      <p className="pf-print-text" aria-live="polite">{STEPS[step].text}</p>
    </div>
  );
}
