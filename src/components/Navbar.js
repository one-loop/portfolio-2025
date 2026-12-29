// src/components/Navbar.js
import React, { useEffect, useRef, useState } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import './Navbar.css';
import currentDetails from '../data/currentDetails';

// Every section has its own comic colour, which the navbar takes on.
const PAGES = [
  { href: '/', label: 'Home', color: '#7d6bff' },
  { href: '/about', label: 'About', color: '#9d8cff' },
  { href: '/projects', label: 'Projects', color: '#f7c12b' },
  { href: '/experience', label: 'Experience', color: '#8fd3ff' },
  { href: '/photos', label: 'Gallery', color: '#ff8fa3' },
  { href: '/contact', label: 'Contact', color: '#46dcb4' },
];

// `hidden` keeps the resume out of search results
const LINKEDIN = { href: 'https://www.linkedin.com/in/saad-sifar', label: 'LinkedIn' };
const GITHUB = { href: 'https://github.com/one-loop', label: 'GitHub' };
const RESUME = { href: '/sifar-resume.pdf', label: 'Resume', hidden: true };

const Outside = ({ to, className, onClick }) => (
  <a href={to.href} target="_blank" rel={to.hidden ? 'nofollow noreferrer' : 'noreferrer'} className={className} onClick={onClick}>
    {to.label}
    <svg width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M2.5 9.5l7-7M4 2.5h5.5V8" /></svg>
  </a>
);

const Navbar = () => {
  const pathname = usePathname();
  const [going, setGoing] = useState(null); // the page just clicked, so its link reacts before the page is there
  const [scrolled, setScrolled] = useState(false);
  const [open, setOpen] = useState(false);
  const nav = useRef(null);
  const toggle = useRef(null);

  // Nested pages (e.g. /projects/unlearning-backdoor) belong to their top-level section.
  const active = going ?? `/${pathname.split('/')[1]}`;

  useEffect(() => { setOpen(false); setGoing(null); }, [pathname]);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 20);
    onScroll(); // the page can open partway down
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, [pathname]);

  useEffect(() => {
    if (!open) return undefined;
    const onClick = (e) => { if (!nav.current?.contains(e.target)) setOpen(false); };
    const onKey = (e) => { if (e.key === 'Escape') { setOpen(false); toggle.current?.focus(); } };
    document.addEventListener('click', onClick);
    window.addEventListener('keydown', onKey);
    return () => {
      document.removeEventListener('click', onClick);
      window.removeEventListener('keydown', onKey);
    };
  }, [open]);

  const follow = (href) => (e) => {
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; // opens in another tab
    setOpen(false);
    if (href !== pathname) setGoing(href);
  };
  const close = () => setOpen(false);

  return (
    <nav
      ref={nav}
      aria-label="Main"
      className={`navbar${scrolled ? ' is-scrolled' : ''}${open ? ' is-open' : ''}`}
      style={{ '--comic': PAGES.find(({ href }) => href === active)?.color }}
    >
      <Link href="/" className="nav-brand" onClick={follow('/')} aria-label="Saad Sifar, home">
        <span className="nav-face"><img src="/videos/memoji.webp" alt="" width="64" height="64" /></span>
        <span className="nav-who">
          <strong>Saad Sifar</strong>
          <small>
            CS @ NYU
            <svg width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M10 5c0 2.5-2.77 5.1-3.7 5.9a.5.5 0 0 1-.6 0C4.77 10.1 2 7.5 2 5a4 4 0 0 1 8 0Z" /><circle cx="6" cy="5" r="1.5" /></svg>
            {currentDetails.cityShort}
          </small>
        </span>
      </Link>

      <div className="nav-menu" id="nav-menu">
        <div className="nav-links">
          {PAGES.map(({ href, label, color }) => (
            <Link key={href} href={href} onClick={follow(href)} className="nav-link" aria-current={active === href ? 'page' : undefined} style={{ '--c': color }}>
              <span>{label}</span>
            </Link>
          ))}
        </div>
        <div className="nav-menu-more">
          {[LINKEDIN, GITHUB, RESUME].map((to) => <Outside key={to.label} to={to} className="nav-button" onClick={close} />)}
        </div>
      </div>

      <div className="nav-side">
        <Outside to={LINKEDIN} className="nav-plain" />
        <Outside to={RESUME} className="nav-button" />
      </div>

      <button ref={toggle} type="button" className="nav-toggle" onClick={() => setOpen(!open)} aria-label="Menu" aria-expanded={open} aria-controls="nav-menu">
        <i /><i />
      </button>
    </nav>
  );
};

export default Navbar;
