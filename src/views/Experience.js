'use client';
import React from 'react';
import Link from 'next/link';
import './ComicPage.css';
import './Experience.css';
import experienceData from '../data/experienceData';
import FooterMain from '../components/FooterMain';
import SEOBreadcrumbs from '../components/SEOBreadcrumbs';
import ArrowOut from '../components/ArrowOut';
import FadeIn from '../components/FadeIn';

const COLORS = ['#ff8fa3', '#46dcb4', '#9d8cff', '#f7c12b', '#ffa45c', '#8fd3ff'];

/** Makes the results in a sentence stand out: 80%, 250k+, 900+ */
const withNumbers = (text) => text.split(/(\d+(?:%|k?\+))/).map((part, i) => (i % 2 ? <strong key={i}>{part}</strong> : part));

const Experience = () => {
  return (
    <div className="cpage cpage-experience">
      <SEOBreadcrumbs items={[
        { name: 'Home', url: '/' },
        { name: 'Experience', url: '/experience' }
      ]} />

      <div className="gradient experiences"></div>
      <main>
        <header className="cpage-hero">
          <p className="cpage-tag">Work &amp; research</p>
          <h1>Experience</h1>
          <p className="cpage-lead">Research labs, a startup community and client work, newest first.</p>
          <div className="cpage-actions">
            <a href="/sifar-resume.pdf" target="_blank" rel="nofollow noreferrer" className="cpage-btn is-primary">
              View full resume <ArrowOut />
            </a>
            <Link href="/projects" className="cpage-btn">See my projects</Link>
          </div>
        </header>

        <ol className="xp-list">
          {experienceData.map((exp, index) => {
            const now = /present/i.test(exp.date);
            return (
              <li key={index} className={`xp-item ${now ? 'is-now' : ''}`} style={{ '--job': COLORS[index % COLORS.length] }}>
                <div className="xp-when">
                  <p className="xp-date">{exp.date}</p>
                  <p className="xp-where">{exp.location}</p>
                  {now && <span className="xp-now">Now</span>}
                </div>
                <FadeIn className="xp-panel" y={24} duration={0.45}>
                  <h2>{exp.role}</h2>
                  <p className="xp-company">{exp.company}</p>
                  <ul className="xp-points">
                    {exp.description.map((point, i) => <li key={i}>{withNumbers(point)}</li>)}
                  </ul>
                  {exp.skills.length > 0 && (
                    <ul className="xp-skills" aria-label="Skills">
                      {exp.skills.map((skill) => <li key={skill}>{skill}</li>)}
                    </ul>
                  )}
                </FadeIn>
              </li>
            );
          })}
        </ol>
      </main>
      <FooterMain />
    </div>
  );
};

export default Experience;
