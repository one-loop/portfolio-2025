'use client';
import React from 'react';
import Link from 'next/link';
import MacPage from '../components/MacPage';
import ArrowOut from '../components/ArrowOut';

// The only "Read more" that leads here is the capstone's (ReFHEne), in Projects.js.
const PREPRINT = 'https://www.researchgate.net/publication/419521946_ReFHEne_Optimizing_FHE_Code_Using_LLM-Guided_Compiler_Feedback';
const LINES = [46, 100, 88, 96, 62];

const UnderConstruction = () => (
  <MacPage
    kind="writing"
    tag="Coming soon"
    title="Still being written"
    bubble="Just one more paragraph…"
    screen={(
      <span className="macpage-lines">
        {LINES.map((width, i) => <span key={i} style={{ width: `${width}%`, animationDelay: `${i * 0.8}s` }} />)}
      </span>
    )}
    actions={(
      <>
        <a href={PREPRINT} target="_blank" rel="noreferrer" className="cpage-btn is-primary">Read the preprint <ArrowOut /></a>
        <Link href="/projects" className="cpage-btn">← All projects</Link>
      </>
    )}
  >
    <p className="cpage-lead">
      The write-up for my capstone on optimizing encrypted code isn’t finished yet. The preprint is already out, so you can read the full paper in the meantime.
    </p>
  </MacPage>
);

export default UnderConstruction;
