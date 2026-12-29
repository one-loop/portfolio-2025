'use client';
import React, { useState, useEffect } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import ArrowOut from './ArrowOut';
import MiniClock from './MiniClock';
import { GlobeIcon } from './Room/Icons';
import currentDetails from '../data/currentDetails';
import './FooterMain.css';

const PAGES = [['Home', '/'], ['About', '/about'], ['Projects', '/projects'], ['Experience', '/experience'], ['Gallery', '/photos'], ['Contact', '/contact']];
const LINKS = [['LinkedIn', 'https://linkedin.com/in/saad-sifar'], ['GitHub', 'https://github.com/one-loop'], ['Resume', '/sifar-resume.pdf']];

/** 9 AM to 9 PM in Abu Dhabi */
const isDaytime = () => {
  const hour = Number(new Intl.DateTimeFormat('en-US', { timeZone: currentDetails.timeZone, hour: 'numeric', hourCycle: 'h23' }).format(new Date()));
  return hour >= 9 && hour < 21;
};

const FooterMain = () => {
  const path = usePathname();
  const [isAvailable, setIsAvailable] = useState(true);
  const [year, setYear] = useState(2026);

  useEffect(() => {
    const update = () => {
      setIsAvailable(isDaytime());
      setYear(new Date().getFullYear());
    };
    update();
    const interval = setInterval(update, 60000);
    return () => clearInterval(interval);
  }, []);

  return (
    <footer className="main-footer">
      <div className="main-footer-inner">
        <div className="footer-top">
          <div className="footer-me">
            <div className="footer-brand">
              <img src="/images/profile.jpeg" alt="" width="96" height="96" loading="lazy" className="footer-avatar" />
              <div>
                <div className="footer-name">
                  <h2>Saad Sifar</h2>
                  <button type="button" className={`footer-status${isAvailable ? ' is-available' : ''}`}>
                    <span>{isAvailable ? 'Available until 9 PM' : 'Away until 9 AM'}, {currentDetails.cityLong} time</span>
                  </button>
                </div>
                <p>Computer Science &amp; Economics at NYU Abu Dhabi</p>
              </div>
            </div>
            <div className="footer-here">
              <span><GlobeIcon />{currentDetails.cityLong}, {currentDetails.country}</span>
              <MiniClock color="currentColor" />
            </div>
          </div>

          <nav className="footer-nav" aria-label="Footer">
            <div>
              <h3>Explore</h3>
              <ul className="is-wide">
                {PAGES.map(([name, href]) => (
                  <li key={href}><Link href={href} aria-current={path === href ? 'page' : undefined}>{name}</Link></li>
                ))}
              </ul>
            </div>
            <div>
              <h3>Connect</h3>
              <ul>
                {LINKS.map(([name, href]) => (
                  <li key={href}><a href={href} target="_blank" rel="nofollow noreferrer">{name} <ArrowOut /></a></li>
                ))}
              </ul>
            </div>
          </nav>
        </div>

        <div className="footer-bottom">
          <p>© {year} Saad Sifar. All rights reserved.</p>
          <p>Designed and built with care, fueled by croissants &amp; caffeine.</p>
        </div>
      </div>
    </footer>
  );
};

export default FooterMain;
