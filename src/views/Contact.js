'use client';
import React, { useEffect, useState } from 'react';
import FadeIn from '../components/FadeIn';
import FooterMain from '../components/FooterMain';
import SEOBreadcrumbs from '../components/SEOBreadcrumbs';
import ArrowOut from '../components/ArrowOut';
// import { World as GithubGlobe } from '../components/GithubGlobe';
import './ComicPage.css';
import './Contact.css';

const LINKS = [
  { name: 'LinkedIn', href: 'https://www.linkedin.com/in/saad-sifar' },
  { name: 'GitHub', href: 'https://github.com/one-loop' },
  { name: 'Resume', href: '/sifar-resume.pdf' },
];

/** The time in Abu Dhabi. Empty until the page runs in the browser, so it never shows the time of the build. */
const useMyTime = () => {
  const [time, setTime] = useState('');
  useEffect(() => {
    const clock = new Intl.DateTimeFormat('en-US', { timeZone: 'Asia/Dubai', hour: 'numeric', minute: '2-digit' });
    const tick = () => setTime(clock.format(new Date()));
    tick();
    const timer = setInterval(tick, 10000);
    return () => clearInterval(timer);
  }, []);
  return time;
};

const Contact = () => {
  const [status, setStatus] = useState('writing'); // writing, sending, sent or failed
  const time = useMyTime();

  const onSubmit = async (e) => {
    e.preventDefault();
    if (status === 'sending') return;
    setStatus('sending');
    const formData = new FormData(e.target);

    formData.append("access_key", "a7b0c097-9f32-4675-8c06-ebd65f0be824");

    try {
      const res = await fetch("https://api.web3forms.com/submit", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Accept": "application/json"
        },
        body: JSON.stringify(Object.fromEntries(formData))
      });
      const data = await res.json();
      setStatus(data.success ? 'sent' : 'failed');
    } catch {
      setStatus('failed');
    }
  };

  return (
    <div className="cpage cpage-contact">
      <SEOBreadcrumbs items={[
        { name: 'Home', url: '/' },
        { name: 'Contact', url: '/contact' }
      ]} />

      <div className="gradient contact"></div>
      <main>
        <div className="contact-intro">
          <p className="cpage-tag">Contact</p>
          <h1>Get in touch</h1>
          <p className="cpage-lead">Have a question, proposal, or just want to say hello? Send me a message!</p>

          <dl className="contact-facts">
            <div>
              <dt>Based in</dt>
              <dd>Abu Dhabi, UAE</dd>
            </div>
            <div>
              <dt>My time</dt>
              <dd>{time || '\u00a0'}</dd>
            </div>
          </dl>

          <h2>Or find me here</h2>
          <ul className="contact-links">
            {LINKS.map(({ name, href }) => (
              <li key={name}>
                <a href={href} target="_blank" rel="nofollow noreferrer" className="cpage-btn">{name} <ArrowOut /></a>
              </li>
            ))}
          </ul>
        </div>

        <FadeIn y={24} duration={0.45} className="contact-letter">
          <div className="contact-stamp" aria-hidden="true">
            <svg viewBox="0 0 120 80" fill="none" stroke="currentColor" strokeWidth="2">
              <circle cx="38" cy="40" r="30" />
              <circle cx="38" cy="40" r="20" />
              <path d="M70 24q8-6 16 0t16 0 16 0M71 35q8-6 16 0t16 0 16 0M71 46q8-6 16 0t16 0 16 0M70 57q8-6 16 0t16 0 16 0" />
            </svg>
            <span><img src="/videos/memoji.webp" alt="" width="64" height="64" /></span>
          </div>

          {status === 'sent' ? (
            <div className="contact-sent" role="status">
              <h2>Message sent!</h2>
              <p>Thank you for reaching out! I will get back to you as soon as possible.</p>
              <button type="button" className="cpage-btn" onClick={() => setStatus('writing')}>Write another</button>
            </div>
          ) : (
            <form onSubmit={onSubmit} action="https://formspree.io/f/moqyqzqz" method="POST">
              <h2>Dear Saad,</h2>
              <div>
                <label htmlFor="message">Message</label>
                <textarea id="message" name="message" placeholder="Type your message" required data-gramm="false" data-gramm_editor="false" data-enable-grammarly="false"></textarea>
              </div>
              <div className="contact-from">
                <div>
                  <label htmlFor="name">Full name</label>
                  <input type="text" id="name" name="name" placeholder="Enter your full name" autoComplete="name" required />
                </div>
                <div>
                  <label htmlFor="email">Email</label>
                  <input type="email" id="email" name="email_id" placeholder="Enter your email" autoComplete="email" required />
                </div>
              </div>
              <div className="contact-send">
                <button type="submit" className="cpage-btn" disabled={status === 'sending'}>
                  {status === 'sending' ? 'Sending…' : 'Send message'}
                  <svg width="16" height="16" viewBox="0 0 18 18" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                    <path d="M2 9.4h14M11 4.4l5 5-5 5" />
                  </svg>
                </button>
                {status === 'failed' && <p role="alert">That didn’t send. Please try again, or message me on LinkedIn.</p>}
              </div>
            </form>
          )}
        </FadeIn>
      </main>
      <FooterMain />
    </div>
  );
};

export default Contact;
