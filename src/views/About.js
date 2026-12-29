'use client';
import React, { useRef, useEffect, useState } from 'react';
import './About.css';
import './AboutComic.css';
import FooterMain from '../components/FooterMain';
import Link from 'next/link';
import experienceData from '../data/experienceData';
import SEOBreadcrumbs from '../components/SEOBreadcrumbs';


const getRandomUnique = (arr, n) => {
  const result = [];
  const taken = new Set();
  while (result.length < n && arr.length > 0) {
    const idx = Math.floor(Math.random() * arr.length);
    if (!taken.has(idx)) {
      result.push(arr[idx]);
      taken.add(idx);
    }
  }
  return result;
};

const CHAPTERS = [
  { id: 'past-section', num: '01', label: 'Past' },
  { id: 'present-section', num: '02', label: 'Present' },
  { id: 'future-section', num: '03', label: 'Future' },
];

const About = () => {
  const [activeChapter, setActiveChapter] = useState(CHAPTERS[0].id);
  const pastRef = useRef(null);
  const presentRef = useRef(null);
  const futureRef = useRef(null);
  const comp1Ref = useRef(null);
  const comp2Ref = useRef(null);
  const comp3Ref = useRef(null);
  const gradient1 = useRef(null);
  const gradient2 = useRef(null);
  const gradient3 = useRef(null);
  const grid1 = useRef(null);
  const grid2 = useRef(null);
  const grid3 = useRef(null);
  const svgRef = useRef(null);
  const svgRef2 = useRef(null);

  // State for random gallery images
  const [galleryImages, setGalleryImages] = useState([]);
  const [allGalleryData, setAllGalleryData] = useState([]);
  // State for focused/enlarged polaroid photo modal (index in galleryImages, or null)
  const [selectedPhotoIndex, setSelectedPhotoIndex] = useState(null);
  const [isClosing, setIsClosing] = useState(false);

  // State for expanded experience (index or null)
  const [expandedExperienceIndex, setExpandedExperienceIndex] = useState(0);

  const scrollToFirstSection = () => {
    const pastSection = document.getElementById("past-section");
    if (pastSection) {
      pastSection.scrollIntoView({ behavior: 'smooth' });
    }
  };

  const scrollToChapter = (id) => {
    const el = document.getElementById(id);
    if (el) el.scrollIntoView({ behavior: 'smooth' });
  };

  // Fetch gallery.json once
  useEffect(() => {
    fetch('/gallery.json')
      .then(res => res.json())
      .then(data => {
        setAllGalleryData(data);
        setGalleryImages(getRandomUnique(data, 6));
      });
  }, []);

  // Handler to refresh random images
  const handleRefreshGallery = () => {
    setGalleryImages(getRandomUnique(allGalleryData, 6));
    setSelectedPhotoIndex(null);
    setIsClosing(false);
  };

  const handleOpenPhoto = (index) => {
    setIsClosing(false);
    setSelectedPhotoIndex(index);
  };

  const handleClosePhoto = () => {
    if (isClosing) return;
    setIsClosing(true);
    setTimeout(() => {
      setSelectedPhotoIndex(null);
      setIsClosing(false);
    }, 260);
  };

  const handleNextPhoto = (e) => {
    if (e) e.stopPropagation();
    setSelectedPhotoIndex((prev) => (prev !== null ? (prev + 1) % galleryImages.length : 0));
  };

  const handlePrevPhoto = (e) => {
    if (e) e.stopPropagation();
    setSelectedPhotoIndex((prev) => (prev !== null ? (prev - 1 + galleryImages.length) % galleryImages.length : 0));
  };

  // Keyboard navigation & body scroll lock when photo is enlarged
  useEffect(() => {
    if (selectedPhotoIndex === null) return;
    const handleKeyDown = (e) => {
      if (e.key === 'Escape') handleClosePhoto();
      if (e.key === 'ArrowRight') setSelectedPhotoIndex((prev) => (prev + 1) % galleryImages.length);
      if (e.key === 'ArrowLeft') setSelectedPhotoIndex((prev) => (prev - 1 + galleryImages.length) % galleryImages.length);
    };
    window.addEventListener('keydown', handleKeyDown);
    const originalOverflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    return () => {
      window.removeEventListener('keydown', handleKeyDown);
      document.body.style.overflow = originalOverflow;
    };
  }, [selectedPhotoIndex, galleryImages.length]);

  // Add a new useEffect to log the distance of each section title from the top
  useEffect(() => {
    const toggleDistance = 250; // trigger point
    const fadeDistance = 50; // scroll range over which fade occurs

    const logDistances = () => {
      if (pastRef.current && presentRef.current && futureRef.current) {
        // Default: first section active
        let op1 = 1, op2 = 0, op3 = 0;
        let chapter = 'past-section';

        if (presentRef.current.getBoundingClientRect().top < toggleDistance &&
          futureRef.current.getBoundingClientRect().top >= toggleDistance) {
          // Transition between first and second section
          const offset = Math.min(Math.max(toggleDistance - presentRef.current.getBoundingClientRect().top, 0), fadeDistance);
          op1 = 1 - offset / fadeDistance;
          // op2 = offset / fadeDistance;
          op2 = 1;
          op3 = 0;
          chapter = 'present-section';
        } else if (futureRef.current.getBoundingClientRect().top < toggleDistance) {
          // Transition between second and third section
          const offset = Math.min(Math.max(toggleDistance - futureRef.current.getBoundingClientRect().top, 0), fadeDistance);
          op2 = 1 - offset / fadeDistance;
          // op3 = offset / fadeDistance;
          op3 = 1;
          op1 = 0;
          chapter = 'future-section';
        }
        setActiveChapter(chapter);
        // Apply computed opacities to the image, gradient and grid elements
        if (comp1Ref.current) comp1Ref.current.style.opacity = op1;
        if (gradient1.current) gradient1.current.style.opacity = op1;
        if (grid1.current) grid1.current.style.opacity = op1;

        // set opacity for the second and third sections
        if (comp2Ref.current) comp2Ref.current.style.opacity = op2;
        if (gradient2.current) gradient2.current.style.opacity = op2;
        if (grid2.current) grid2.current.style.opacity = op2;

        if (comp3Ref.current) comp3Ref.current.style.opacity = op3;
        if (gradient3.current) gradient3.current.style.opacity = op3;
        if (grid3.current) grid3.current.style.opacity = op3;

        // Display hello svg animation once user scrolls down to the past section
        if (pastRef.current && pastRef.current.getBoundingClientRect().top <= 350) {
          if (svgRef.current) svgRef.current.style.display = 'block';
          if (svgRef2.current) svgRef2.current.style.display = 'block';
        } else {
          if (svgRef.current) svgRef.current.style.display = 'none';
          if (svgRef2.current) svgRef2.current.style.display = 'none';
        }
      }
    };

    window.addEventListener('scroll', logDistances);
    logDistances();
    return () => window.removeEventListener('scroll', logDistances);
  }, []);

  return (
    <div>
      <SEOBreadcrumbs items={[
        { name: 'Home', url: '/' },
        { name: 'About', url: '/about' }
      ]} />

      <div className="gradient about">
        {/* <h1>About</h1> */}
        <div className="about-gradient"></div>
        <div className="outer-container">
          <section className="hero">
            <div className="hero-left">
              <div className="header-tag">
                <div className="glow-circle animate-glow"></div>
                <span className="tag-header animate-text">About me</span>
              </div>
              <h1 className="animate-text">
                I love <span className="emphasize">building</span> things and <span className="emphasize">solving problems.</span>
              </h1>
              <p className="about-lede animate-text">This is my story, along with some flicks from my travels.</p>
              <dl className="about-facts animate-text">
                <div><dt>Studying</dt><dd>CS at NYU Abu Dhabi</dd></div>
                <div><dt>Researching</dt><dd>AI and machine learning</dd></div>
              </dl>
              <div className="about-cta animate-text">
                <a href="/sifar-resume.pdf" target="_blank" rel="nofollow noopener noreferrer" className="about-btn is-primary">
                  View resume
                  <svg width="14" height="14" viewBox="0 0 18 18" fill="none" aria-hidden="true"><path d="M3.7875 15L3 14.2125L12.3375 4.875H6.825V3.75H14.25V11.175H13.125V5.6625L3.7875 15Z" fill="currentColor" /></svg>
                </a>
                <Link href="/contact" className="about-btn">Get in touch</Link>
              </div>
              <button type="button" id="scroll-anim" onClick={scrollToFirstSection} aria-label="Scroll to my story">
                <p>Scroll Down</p>
                <div>
                  <div></div>
                  <div className="scroll-line-animation"></div>
                </div>
              </button>
            </div>
            <div className="hero-right">
              <figure className="about-portrait">
                <img src="/images/profilev3.webp" width="740" height="1194" alt="Saad by the water, with a city skyline behind" />
                <figcaption>Hi, I’m Saad!</figcaption>
              </figure>
            </div>
          </section>

          <main>
            <div className="right">
              <div ref={pastRef} id="past-section" className="about-story">
                <p className="about-chapter"><span>01</span>The past</p>
                <h2>I broke a lot of things first</h2>

                <div className="computer-mobile-container">
                  <img className="computer-1-mobile" src="/computers/computer-1.webp" alt="" />
                  <svg
                    ref={svgRef2}
                    className="draw-svg mobile"
                    width="150"
                    height="50"
                    viewBox="0 0 150 50"
                    fill="none"
                    style={{ display: 'none' }}
                  >
                    {/* <path d="M-293.58-104.62S-103.61-205.49-60-366.25c9.13-32.45,9-58.31,0-74-10.72-18.82-49.69-33.21-75.55,31.94-27.82,70.11-52.22,377.24-44.11,322.48s34-176.24,99.89-183.19c37.66-4,49.55,23.58,52.83,47.92a117.06,117.06,0,0,1-3,45.32c-7.17,27.28-20.47,97.67,33.51,96.86,66.93-1,131.91-53.89,159.55-84.49,31.1-36.17,31.1-70.64,19.27-90.25-16.74-29.92-69.47-33-92.79,16.73C62.78-179.86,98.7-93.8,159-81.63S302.7-99.55,393.3-269.92c29.86-58.16,52.85-114.71,46.14-150.08-7.44-39.21-59.74-54.5-92.87-8.7-47,65-61.78,266.62-34.74,308.53S416.62-58,481.52-130.31s133.2-188.56,146.54-256.23c14-71.15-56.94-94.64-88.4-47.32C500.53-375,467.58-229.49,503.3-127a73.73,73.73,0,0,0,23.43,33.67c25.49,20.23,55.1,16,77.46,6.32a111.25,111.25,0,0,0,30.44-19.87c37.73-34.23,29-36.71,64.58-127.53C724-284.3,785-298.63,821-259.13a71,71,0,0,1,13.69,22.56c17.68,46,6.81,80-6.81,107.89-12,24.62-34.56,42.72-61.45,47.91-23.06,4.45-48.37-.35-66.48-24.27a78.88,78.88,0,0,1-12.66-25.8c-14.75-51,4.14-88.76,11-101.41,6.18-11.39,37.26-69.61,103.42-42.24,55.71,23.05,100.66-23.31,100.66-23.31" transform="translate(311.08 476.02)" 
                  stroke="#4D79A5" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round"></path> */}
                    <path
                      // DON'T DELETE THESE COMMENTS
                      // d="M8.41992 38.8276C18.3488 38.8276 53.2408 3.01394 38.2373 2.79331C23.2337 2.57266 24.0267 46.5882 24.0267 46.5882C24.0267 46.5882 25.3407 26.0124 37.476 26.0124C49.6112 26.0124 34.4923 46.6059 45.0831 47.2678C55.6738 47.9298 70.7792 27.2565 59.7473 26.8153C48.7152 26.374 49.6467 45.9483 64.4296 46.6102C79.2124 47.2722 95.6273 4.93201 82.6099 4.04945C69.5922 3.1669 72.1486 45.4371 85.3871 46.3196C98.6256 47.2022 118.351 4.58221 104.892 3.92029C91.4323 3.25837 94.705 46.8977 106.312 46.6102C109.437 46.6102 114.962 41.8626 115.16 36.406C116.053 25.7504 124.073 26.4924 124.073 26.4924C133 27 132.5 36 132.5 36C132.5 42.5 129.767 46.3519 123.168 46.3519C116.57 46.3519 115.16 37.9165 115.16 37.9165"
                      // d="M8.41992 38.8276C18.3488 38.8276 53.2408 3.01394 38.2373 2.79331C23.2337 2.57266 24.0267 46.5882 24.0267 46.5882C24.0267 46.5882 25.3407 26.0124 37.476 26.0124C49.6112 26.0124 34.4923 46.6059 45.0831 47.2678C55.6738 47.9298 70.7792 27.2565 59.7473 26.8153C48.7152 26.374 49.6467 45.9483 64.4296 46.6102C79.2124 47.2722 95.6273 4.93201 82.6099 4.04945C69.5922 3.1669 72.1486 45.4371 85.3871 46.3196C98.6256 47.2022 118.351 4.58221 104.892 3.92029C91.4323 3.25837 94.705 46.8977 106.312 46.6102C109.437 46.6102 114.962 41.8626 115.16 36.406C116.053 25.7504 124.073 26.4924 124.073 26.4924C132.555 27.2152 133.179 33.5643 133.179 33.5643C133.974 37.0481 129.767 46.3519 123.168 46.3519C116.57 46.3519 115.16 37.9165 115.16 37.9165"
                      // d="M-293.58-104.62S-103.61-205.49-60-366.25c9.13-32.45,9-58.31,0-74-10.72-18.82-49.69-33.21-75.55,31.94-27.82,70.11-52.22,377.24-44.11,322.48s34-176.24,99.89-183.19c37.66-4,49.55,23.58,52.83,47.92a117.06,117.06,0,0,1-3,45.32c-7.17,27.28-20.47,97.67,33.51,96.86,66.93-1,131.91-53.89,159.55-84.49,31.1-36.17,31.1-70.64,19.27-90.25-16.74-29.92-69.47-33-92.79,16.73C62.78-179.86,98.7-93.8,159-81.63S302.7-99.55,393.3-269.92c29.86-58.16,52.85-114.71,46.14-150.08-7.44-39.21-59.74-54.5-92.87-8.7-47,65-61.78,266.62-34.74,308.53S416.62-58,481.52-130.31s133.2-188.56,146.54-256.23c14-71.15-56.94-94.64-88.4-47.32C500.53-375,467.58-229.49,503.3-127a73.73,73.73,0,0,0,23.43,33.67c25.49,20.23,55.1,16,77.46,6.32a111.25,111.25,0,0,0,30.44-19.87c37.73-34.23,29-36.71,64.58-127.53C724-284.3,785-298.63,821-259.13a71,71,0,0,1,13.69,22.56c17.68,46,6.81,80-6.81,107.89-12,24.62-34.56,42.72-61.45,47.91-23.06,4.45-48.37-.35-66.48-24.27a78.88,78.88,0,0,1-12.66-25.8c-14.75-51,4.14-88.76,11-101.41,6.18-11.39,37.26-69.61,103.42-42.24,55.71,23.05,100.66-23.31,100.66-23.31"
                      // d="M2 44.5C27.5 31 37.1632 3.00004 27 3.00004C17.5 0.500019 16 46.5 16 46.5C16 46.5 15.8647 25.5 28 25.5C40.1352 25.5 25.9092 45.8381 36.5 46.5C55.5 47.1576 66.5 26.5 55 24.5C43.9679 24.0587 42.2171 46.3381 57 47C78.5 47.9627 94 5.00001 83.5 3.00002C71.5 3.00003 67.7615 46.1175 81 47C96.5 48.0333 116 12.5 107 3.50002C96.5 -1.99999 88.5 45.5 103 47C106.125 47 111.5 47 118 35M118 35C120 24 128 24.5 128 24.5M118 35C118 35 116.5 46.5 125 47C131.599 47 135.5 43 136 35.5C136 35.5 137.5 25 128 24.5M128 24.5C138 27 139.5 30 146 23.5"

                      // d="M2 44.5C27.5 31 37.1632 3.00004 27 3.00004C17.5 0.500019 16 46.5 16 46.5C16 46.5 15.8647 25.5 28 25.5C40.1352 25.5 25.9092 45.8381 36.5 46.5C55.5 47.1576 66.5 26.5 55 24.5C43.9679 24.0587 42.2171 46.3381 57 47C78.5 47.9627 94 5.00001 83.5 3.00002C71.5 3.00003 67.7615 46.1175 81 47C96.5 48.0333 116 12.5 107 3.50002C96.5 -1.99999 88.5 45.5 103 47C106.125 47 111.5 47 118 35L118 35C120 24 128 24.5 128 24.5L118 35C118 35 116.5 46.5 125 47C131.599 47 135.5 43 136 35.5C136 35.5 137.5 25 128 24.5L128 24.5C138 27 139.5 30 146 23.5"
                      // d="M2 44.5C27.5 31 37.1632 3.00004 27 3.00004C17.5 0.500019 16 46.5 16 46.5C16 46.5 15.8647 25.5 28 25.5C40.1352 25.5 25.9092 45.8381 36.5 46.5C55.5 47.1576 66.5 26.5 55 24.5C43.9679 24.0587 42.2171 46.3381 57 47C78.5 47.9627 94 5.00001 83.5 3.00002C71.5 3.00003 67.7615 46.1175 81 47C96.5 48.0333 116 12.5 107 3.50002C96.5 -1.99999 88.5 45.5 103 47C106.125 47 111.5 47 118 35C120 24 128 24.5 128 24.5C118 35 116.5 46.5 125 47C131.599 47 135.5 43 136 35.5C136 35.5 137.5 25 128 24.5C138 27 139.5 30 146 23.5"
                      // d="M3.41992 38.8276C13.3488 38.8276 48.2408 3.01394 33.2373 2.79331C18.2337 2.57266 19.0267 46.5882 19.0267 46.5882C19.0267 46.5882 20.3407 26.0124 32.476 26.0124C44.6112 26.0124 29.4923 46.6059 40.0831 47.2678C50.6738 47.9298 65.7792 27.2565 54.7473 26.8153C43.7152 26.374 44.6467 45.9483 59.4296 46.6102C74.2124 47.2722 90.6273 4.93201 77.6099 4.04945C64.5922 3.1669 67.1486 45.4371 80.3871 46.3196C93.6256 47.2022 113.351 4.58221 99.892 3.92029C86.4323 3.25837 89.705 46.8977 101.312 46.6102C104.437 46.6102 109.962 41.8626 110.16 36.406C111.053 25.7504 119.073 26.4924 119.073 26.4924M119.073 26.4924C128 27 127.5 36 127.5 36C127.5 42.5 124.767 46.3519 118.168 46.3519C111.57 46.3519 110.16 37.9165 110.16 37.9165C110.322 34.0008 112.331 26.2341 119.073 26.4924Z"

                      // d="M2 44.5C27.5 31 37.1632 3.00004 27 3.00004C17.5 0.500019 16 46.5 16 46.5C16 46.5 15.8647 25.5 28 25.5C40.1352 25.5 25.9092 45.8381 36.5 46.5C55.5 47.1576 66.5 26.5 55 24.5C43.9679 24.0587 42.2171 46.3381 57 47C78.5 47.9627 94 5.00001 83.5 3.00002C71.5 3.00003 67.7615 46.1175 81 47C96.5 48.0333 116 12.5 107 3.50002C96.5 -1.99999 88.5 45.5 103 47C106.125 47 111.5 46.5 118 34.5M118 34.5C120 23.5 128 24.5 128 24.5C137.5 25 136 35.5 136 35.5C135.5 43 131.599 47 125 47C116.5 46.5 118 34.5 118 34.5ZM118 34.5C118.667 30.6667 123.1 23.0755 129.5 24.6755C137.5 26.6755 139 30.5 146 24"

                      // PERFECT
                      d="M2 44.5C27.5 31 37.1632 3.00004 27 3.00004C17.5 0.500019 16 46.5 16 46.5C16 46.5 15.8647 25.5 28 25.5C40.1352 25.5 25.9092 45.8381 36.5 46.5C55.5 47.1576 66.5 26.5 55 24.5C43.9679 24.0587 42.2171 46.3381 57 47C78.5 47.9627 94 5.00001 83.5 3.00002C71.5 3.00003 67.7615 46.1175 81 47C96.5 48.0333 116 12.5 107 3.50002C96.5 -1.99999 88.5 45.5 103 47C106.125 47 111.5 46.5 118 34.5L118 34.5C120 23.5 128 24.5 128 24.5C137.5 25 136 35.5 136 35.5C135.5 43 131.599 47 125 47C116.5 46.5 118 34.5 118 34.5L118 34.5C118.667 30.6667 123.1 23.0755 129.5 24.6755C137.5 26.6755 139 30.5 146 24"
                      stroke="#4D79A5"
                      strokeWidth="4"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                    ></path>
                    {/* <svg width="148" height="50" viewBox="0 0 148 50" fill="none" xmlns="http://www.w3.org/2000/svg">
  <path stroke="#4D79A5" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
  </svg> */}

                  </svg>
                </div>
                <p>
                  I’ve been <span className="about-accent">curious about how things work</span> for as long as I can remember. As a kid, that curiosity usually looked like unscrewing remote controls, tinkering with old laptops, and <span className="about-accent">breaking computers just to see if I could fix them again</span>. Computers felt like magic, but the kind of magic that rewarded <span className="about-accent">patience and persistence</span>.
                </p>
                <p>
                  Around the age of 12, I picked up a dusty <span className="about-accent">Python</span> book and started teaching myself how to code. I’d played with Scratch before, but Python felt different. <span className="about-accent">Real. Powerful.</span> I started small: tiny programs to automate parts of my life, simple games, and even a website that (questionably) unblocked games on school computers. Most of what I built barely worked at first, but <span className="about-accent">the feeling of finally seeing something run</span> kept me going.
                </p>
                <p>
                  That persistence wasn’t limited to code. I was never “naturally good” at math. In fact, I failed my first math exam in high school. But instead of accepting that as a limitation, I doubled down. I practiced relentlessly, asked questions, and refused to give up. That mindset paid off: by the end of high school, I achieved <span className="about-accent">the highest mark in the world</span> in not only A-Level Mathematics, but also Physics.
                </p>
                <p className="about-note">
                  That experience shaped how I approach everything I do. I learned that <span className="about-accent">talent matters far less than effort, consistency, and a willingness to sit with frustration</span>. Whether I’m debugging code or learning something entirely new, I believe in putting in the work and taking pride in the craft.
                </p>
              </div>
              <div ref={presentRef} id="present-section" className="about-story">
                <p className="about-chapter"><span>02</span>The present</p>
                <h2>School, research, and a lot of airports</h2>
                <div className="computer-mobile-container">
                  <img className="computer-2-mobile" src="/computers/computer-2.webp" alt="" />
                </div>
                {/* <p>
            Today, I’m a sophomore at NYU Abu Dhabi, studying Computer Science across continents, from the neon buzz of New York to the cobblestone charm of Florence, the tech hubs of Kigali to the art-soaked streets of Paris (where I’m currently eating a croissant at 1:00 AM while the Eiffel tower sparkles outside my dorm window for the last time tonight 🇫🇷). 
          </p> */}
                <p>
                  Today, I’m a <span className="about-accent">Computer Science junior at NYU Abu Dhabi</span>, with minors in <span className="about-accent">Economics and Applied Mathematics</span>. Over the past three years, my education has taken me to <span className="about-accent">more than 20 cities</span> across the world. Each one left a quiet but lasting mark on how I think.
                </p>
                {/* <p>
            When I’m not knee-deep in coding, you’ll find me devouring novels, playing badminton, or losing myself in RPGs (Elden Ring, anyone?). Travel’s my constant. Every new city teaches me how to see the world differently.
          </p> */}
                <p>
                  I’ve studied business and technology in <span className="about-accent">New York</span>, struggled my way through learning French in <span className="about-accent">Paris</span>, learned from inspiring young entrepreneurs in <span className="about-accent">Kigali</span>, explored Mediterranean foodways across <span className="about-accent">Italy</span>, and even tried <span className="about-accent">building a startup in San Francisco</span>. Each place taught me something different about people, systems, and the problems worth solving.
                </p>
                <p>
                  Academically, I’m deeply interested in <span className="about-accent">AI and machine learning</span>. I currently work as an AI research assistant focusing on <span className="about-accent">large language models</span>, particularly protein LLMs for drug discovery, and on fine-tuning models for real-world industrial and biological applications. Alongside research, I love building <span className="about-accent">clean, pixel-perfect interfaces</span> and thinking deeply about <span className="about-accent">human-computer interaction</span>: how technology feels, not just how it functions.
                </p>
                <p>
                  Outside of work, you’ll probably find me playing <span className="about-accent">badminton, backpacking through a new city</span> with nothing but a camera and some friends, discovering new foods, or reading fiction. I’m also trying (and mostly succeeding) to maintain a <span className="about-accent">700+ day Duolingo streak</span> in French.
                </p>
              </div>
              <div ref={futureRef} id="future-section" className="about-story">
                <p className="about-chapter"><span>03</span>The future</p>
                <h2>The future?</h2>
                <div className="computer-mobile-container">
                  <img className="computer-3-mobile" src="/computers/computer-3.webp" alt="" />
                </div>
                <p>
                  I don’t have a rigid 10-year plan, and I’m okay with that. What I do have are principles I trust: <span className="about-accent">curiosity, discipline</span>, and a belief that <span className="about-accent">technology should serve people, not the other way around</span>.          </p>
                <p>
                  Maybe I’ll join industry and build meaningful software. Maybe I’ll continue my <span className="about-accent">LLM research</span> into graduate school. Maybe I’ll found a startup. What I know for sure is that I want to use my skills to help others and keep adding countries to <span className="about-accent">a very long bucket list</span> along the way.
                </p>
                <p>
                  Whatever the future holds, I’ll keep chasing that familiar rush: <span className="about-accent">the moment when something finally works</span>. The quiet pride of learning something new. The satisfaction of leaving a system just a little better than I found it.
                </p>
                <p className="about-note">
                  The future’s <span className="about-accent">a blank canvas</span>, and I’ve still got a lot of paint left.
                </p>
              </div>
            </div>

            <div className="left">
              <div className="image-container">
                <img ref={comp1Ref} className="computer-1" src="/computers/computer-1.webp" alt="" />
                <svg
                  ref={svgRef}
                  className="draw-svg"
                  width="150"
                  height="50"
                  viewBox="0 0 150 50"
                  fill="none"
                  style={{ display: 'none' }}
                >
                  {/* <path d="M-293.58-104.62S-103.61-205.49-60-366.25c9.13-32.45,9-58.31,0-74-10.72-18.82-49.69-33.21-75.55,31.94-27.82,70.11-52.22,377.24-44.11,322.48s34-176.24,99.89-183.19c37.66-4,49.55,23.58,52.83,47.92a117.06,117.06,0,0,1-3,45.32c-7.17,27.28-20.47,97.67,33.51,96.86,66.93-1,131.91-53.89,159.55-84.49,31.1-36.17,31.1-70.64,19.27-90.25-16.74-29.92-69.47-33-92.79,16.73C62.78-179.86,98.7-93.8,159-81.63S302.7-99.55,393.3-269.92c29.86-58.16,52.85-114.71,46.14-150.08-7.44-39.21-59.74-54.5-92.87-8.7-47,65-61.78,266.62-34.74,308.53S416.62-58,481.52-130.31s133.2-188.56,146.54-256.23c14-71.15-56.94-94.64-88.4-47.32C500.53-375,467.58-229.49,503.3-127a73.73,73.73,0,0,0,23.43,33.67c25.49,20.23,55.1,16,77.46,6.32a111.25,111.25,0,0,0,30.44-19.87c37.73-34.23,29-36.71,64.58-127.53C724-284.3,785-298.63,821-259.13a71,71,0,0,1,13.69,22.56c17.68,46,6.81,80-6.81,107.89-12,24.62-34.56,42.72-61.45,47.91-23.06,4.45-48.37-.35-66.48-24.27a78.88,78.88,0,0,1-12.66-25.8c-14.75-51,4.14-88.76,11-101.41,6.18-11.39,37.26-69.61,103.42-42.24,55.71,23.05,100.66-23.31,100.66-23.31" transform="translate(311.08 476.02)" 
                stroke="#4D79A5" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round"></path> */}
                  <path
                    // DON'T DELETE THESE COMMENTS
                    // d="M8.41992 38.8276C18.3488 38.8276 53.2408 3.01394 38.2373 2.79331C23.2337 2.57266 24.0267 46.5882 24.0267 46.5882C24.0267 46.5882 25.3407 26.0124 37.476 26.0124C49.6112 26.0124 34.4923 46.6059 45.0831 47.2678C55.6738 47.9298 70.7792 27.2565 59.7473 26.8153C48.7152 26.374 49.6467 45.9483 64.4296 46.6102C79.2124 47.2722 95.6273 4.93201 82.6099 4.04945C69.5922 3.1669 72.1486 45.4371 85.3871 46.3196C98.6256 47.2022 118.351 4.58221 104.892 3.92029C91.4323 3.25837 94.705 46.8977 106.312 46.6102C109.437 46.6102 114.962 41.8626 115.16 36.406C116.053 25.7504 124.073 26.4924 124.073 26.4924C133 27 132.5 36 132.5 36C132.5 42.5 129.767 46.3519 123.168 46.3519C116.57 46.3519 115.16 37.9165 115.16 37.9165"
                    // d="M8.41992 38.8276C18.3488 38.8276 53.2408 3.01394 38.2373 2.79331C23.2337 2.57266 24.0267 46.5882 24.0267 46.5882C24.0267 46.5882 25.3407 26.0124 37.476 26.0124C49.6112 26.0124 34.4923 46.6059 45.0831 47.2678C55.6738 47.9298 70.7792 27.2565 59.7473 26.8153C48.7152 26.374 49.6467 45.9483 64.4296 46.6102C79.2124 47.2722 95.6273 4.93201 82.6099 4.04945C69.5922 3.1669 72.1486 45.4371 85.3871 46.3196C98.6256 47.2022 118.351 4.58221 104.892 3.92029C91.4323 3.25837 94.705 46.8977 106.312 46.6102C109.437 46.6102 114.962 41.8626 115.16 36.406C116.053 25.7504 124.073 26.4924 124.073 26.4924C132.555 27.2152 133.179 33.5643 133.179 33.5643C133.974 37.0481 129.767 46.3519 123.168 46.3519C116.57 46.3519 115.16 37.9165 115.16 37.9165"
                    // d="M-293.58-104.62S-103.61-205.49-60-366.25c9.13-32.45,9-58.31,0-74-10.72-18.82-49.69-33.21-75.55,31.94-27.82,70.11-52.22,377.24-44.11,322.48s34-176.24,99.89-183.19c37.66-4,49.55,23.58,52.83,47.92a117.06,117.06,0,0,1-3,45.32c-7.17,27.28-20.47,97.67,33.51,96.86,66.93-1,131.91-53.89,159.55-84.49,31.1-36.17,31.1-70.64,19.27-90.25-16.74-29.92-69.47-33-92.79,16.73C62.78-179.86,98.7-93.8,159-81.63S302.7-99.55,393.3-269.92c29.86-58.16,52.85-114.71,46.14-150.08-7.44-39.21-59.74-54.5-92.87-8.7-47,65-61.78,266.62-34.74,308.53S416.62-58,481.52-130.31s133.2-188.56,146.54-256.23c14-71.15-56.94-94.64-88.4-47.32C500.53-375,467.58-229.49,503.3-127a73.73,73.73,0,0,0,23.43,33.67c25.49,20.23,55.1,16,77.46,6.32a111.25,111.25,0,0,0,30.44-19.87c37.73-34.23,29-36.71,64.58-127.53C724-284.3,785-298.63,821-259.13a71,71,0,0,1,13.69,22.56c17.68,46,6.81,80-6.81,107.89-12,24.62-34.56,42.72-61.45,47.91-23.06,4.45-48.37-.35-66.48-24.27a78.88,78.88,0,0,1-12.66-25.8c-14.75-51,4.14-88.76,11-101.41,6.18-11.39,37.26-69.61,103.42-42.24,55.71,23.05,100.66-23.31,100.66-23.31"
                    // d="M2 44.5C27.5 31 37.1632 3.00004 27 3.00004C17.5 0.500019 16 46.5 16 46.5C16 46.5 15.8647 25.5 28 25.5C40.1352 25.5 25.9092 45.8381 36.5 46.5C55.5 47.1576 66.5 26.5 55 24.5C43.9679 24.0587 42.2171 46.3381 57 47C78.5 47.9627 94 5.00001 83.5 3.00002C71.5 3.00003 67.7615 46.1175 81 47C96.5 48.0333 116 12.5 107 3.50002C96.5 -1.99999 88.5 45.5 103 47C106.125 47 111.5 47 118 35M118 35C120 24 128 24.5 128 24.5M118 35C118 35 116.5 46.5 125 47C131.599 47 135.5 43 136 35.5C136 35.5 137.5 25 128 24.5M128 24.5C138 27 139.5 30 146 23.5"

                    // d="M2 44.5C27.5 31 37.1632 3.00004 27 3.00004C17.5 0.500019 16 46.5 16 46.5C16 46.5 15.8647 25.5 28 25.5C40.1352 25.5 25.9092 45.8381 36.5 46.5C55.5 47.1576 66.5 26.5 55 24.5C43.9679 24.0587 42.2171 46.3381 57 47C78.5 47.9627 94 5.00001 83.5 3.00002C71.5 3.00003 67.7615 46.1175 81 47C96.5 48.0333 116 12.5 107 3.50002C96.5 -1.99999 88.5 45.5 103 47C106.125 47 111.5 47 118 35L118 35C120 24 128 24.5 128 24.5L118 35C118 35 116.5 46.5 125 47C131.599 47 135.5 43 136 35.5C136 35.5 137.5 25 128 24.5L128 24.5C138 27 139.5 30 146 23.5"
                    // d="M2 44.5C27.5 31 37.1632 3.00004 27 3.00004C17.5 0.500019 16 46.5 16 46.5C16 46.5 15.8647 25.5 28 25.5C40.1352 25.5 25.9092 45.8381 36.5 46.5C55.5 47.1576 66.5 26.5 55 24.5C43.9679 24.0587 42.2171 46.3381 57 47C78.5 47.9627 94 5.00001 83.5 3.00002C71.5 3.00003 67.7615 46.1175 81 47C96.5 48.0333 116 12.5 107 3.50002C96.5 -1.99999 88.5 45.5 103 47C106.125 47 111.5 47 118 35C120 24 128 24.5 128 24.5C118 35 116.5 46.5 125 47C131.599 47 135.5 43 136 35.5C136 35.5 137.5 25 128 24.5C138 27 139.5 30 146 23.5"
                    // d="M3.41992 38.8276C13.3488 38.8276 48.2408 3.01394 33.2373 2.79331C18.2337 2.57266 19.0267 46.5882 19.0267 46.5882C19.0267 46.5882 20.3407 26.0124 32.476 26.0124C44.6112 26.0124 29.4923 46.6059 40.0831 47.2678C50.6738 47.9298 65.7792 27.2565 54.7473 26.8153C43.7152 26.374 44.6467 45.9483 59.4296 46.6102C74.2124 47.2722 90.6273 4.93201 77.6099 4.04945C64.5922 3.1669 67.1486 45.4371 80.3871 46.3196C93.6256 47.2022 113.351 4.58221 99.892 3.92029C86.4323 3.25837 89.705 46.8977 101.312 46.6102C104.437 46.6102 109.962 41.8626 110.16 36.406C111.053 25.7504 119.073 26.4924 119.073 26.4924M119.073 26.4924C128 27 127.5 36 127.5 36C127.5 42.5 124.767 46.3519 118.168 46.3519C111.57 46.3519 110.16 37.9165 110.16 37.9165C110.322 34.0008 112.331 26.2341 119.073 26.4924Z"

                    // d="M2 44.5C27.5 31 37.1632 3.00004 27 3.00004C17.5 0.500019 16 46.5 16 46.5C16 46.5 15.8647 25.5 28 25.5C40.1352 25.5 25.9092 45.8381 36.5 46.5C55.5 47.1576 66.5 26.5 55 24.5C43.9679 24.0587 42.2171 46.3381 57 47C78.5 47.9627 94 5.00001 83.5 3.00002C71.5 3.00003 67.7615 46.1175 81 47C96.5 48.0333 116 12.5 107 3.50002C96.5 -1.99999 88.5 45.5 103 47C106.125 47 111.5 46.5 118 34.5M118 34.5C120 23.5 128 24.5 128 24.5C137.5 25 136 35.5 136 35.5C135.5 43 131.599 47 125 47C116.5 46.5 118 34.5 118 34.5ZM118 34.5C118.667 30.6667 123.1 23.0755 129.5 24.6755C137.5 26.6755 139 30.5 146 24"

                    // PERFECT
                    d="M2 44.5C27.5 31 37.1632 3.00004 27 3.00004C17.5 0.500019 16 46.5 16 46.5C16 46.5 15.8647 25.5 28 25.5C40.1352 25.5 25.9092 45.8381 36.5 46.5C55.5 47.1576 66.5 26.5 55 24.5C43.9679 24.0587 42.2171 46.3381 57 47C78.5 47.9627 94 5.00001 83.5 3.00002C71.5 3.00003 67.7615 46.1175 81 47C96.5 48.0333 116 12.5 107 3.50002C96.5 -1.99999 88.5 45.5 103 47C106.125 47 111.5 46.5 118 34.5L118 34.5C120 23.5 128 24.5 128 24.5C137.5 25 136 35.5 136 35.5C135.5 43 131.599 47 125 47C116.5 46.5 118 34.5 118 34.5L118 34.5C118.667 30.6667 123.1 23.0755 129.5 24.6755C137.5 26.6755 139 30.5 146 24"
                    stroke="#4D79A5"
                    strokeWidth="4"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  ></path>
                  {/* <svg width="148" height="50" viewBox="0 0 148 50" fill="none" xmlns="http://www.w3.org/2000/svg">
<path stroke="#4D79A5" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
</svg> */}

                </svg>
                <img ref={comp2Ref} className="computer-2" src="/computers/computer-2.webp" alt="" />
                <img ref={comp3Ref} className="computer-3" src="/computers/computer-3.webp" alt="" />
                <div className="bg-mask"></div>
                <div ref={gradient1} className="bg-gradient bg-gradient-1"></div>
                <span ref={grid1} className="gradient-grid-1"></span>
                <div ref={gradient2} className="bg-gradient bg-gradient-2"></div>
                <span ref={grid2} className="gradient-grid-2"></span>
                <div ref={gradient3} className="bg-gradient bg-gradient-3"></div>
                <span ref={grid3} className="gradient-grid-3"></span>
                <nav className="about-chapters" aria-label="Story chapters">
                  {CHAPTERS.map((c) => (
                    <button
                      type="button"
                      key={c.id}
                      className={activeChapter === c.id ? 'is-on' : ''}
                      aria-current={activeChapter === c.id ? 'step' : undefined}
                      onClick={() => scrollToChapter(c.id)}
                    >
                      <span>{c.num}</span>{c.label}
                    </button>
                  ))}
                </nav>
              </div>
            </div>
          </main>

          <section className="about-section about-work" aria-labelledby="work-title">
            <p className="about-chapter"><span>04</span>Experience</p>
            <h2 id="work-title">Where I’ve worked</h2>
            <ol className="about-jobs">
              {experienceData.map((exp, index) => {
                const open = expandedExperienceIndex === index;
                return (
                  <li key={`${exp.company}-${exp.date}`} className={`about-job ${open ? 'is-open' : ''}`}>
                    <h3>
                      <button
                        type="button"
                        aria-expanded={open}
                        aria-controls={`job-${index}`}
                        onClick={() => setExpandedExperienceIndex(open ? null : index)}
                      >
                        <span className="about-job-date">{exp.date}</span>
                        <span className="about-job-role">{exp.role}</span>
                        <span className="about-job-place">{exp.company}</span>
                        <svg width="20" height="20" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                          <path d="M5 7.5L10 12.5L15 7.5" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                        </svg>
                      </button>
                    </h3>
                    <div id={`job-${index}`} className="about-job-body">
                      <div>
                        <ul className="about-job-points">
                          {exp.description.map((point) => <li key={point}>{point}</li>)}
                        </ul>
                        {exp.skills.length > 0 && (
                          <ul className="about-job-skills" aria-label="Skills">
                            {exp.skills.map((skill) => <li key={skill}>{skill}</li>)}
                          </ul>
                        )}
                      </div>
                    </div>
                  </li>
                );
              })}
            </ol>
            <a href="/sifar-resume.pdf" target="_blank" rel="nofollow noopener noreferrer" className="about-btn">
              View full resume
              <svg width="14" height="14" viewBox="0 0 18 18" fill="none" aria-hidden="true"><path d="M3.7875 15L3 14.2125L12.3375 4.875H6.825V3.75H14.25V11.175H13.125V5.6625L3.7875 15Z" fill="currentColor" /></svg>
            </a>
          </section>

          <section className="about-image-gallery-container" aria-labelledby="photos-title">
            <div className="about-section about-photos">
              <div>
                <p className="about-chapter"><span>05</span>Photos</p>
                <h2 id="photos-title">Some flicks from my travels</h2>
                <div className="about-cta">
                  <button type="button" className="about-btn is-primary" onClick={handleRefreshGallery}>
                    <svg width="17" height="16" aria-hidden="true" viewBox="0 0 102 94" fill="none" xmlns="http://www.w3.org/2000/svg">
                  <path d="M44.7891 9.40894C46.9798 2.5719 54.2986 -1.19548 61.1357 0.994873L92.5625 11.0642C99.3998 13.2549 103.166 20.5746 100.976 27.4119L91.2119 57.8855C89.0212 64.7227 81.7024 68.4891 74.8652 66.2986L62 62.1755V46.9998C61.9998 38.7157 55.2841 31.9998 47 31.9998H37.5508L44.7891 9.40894ZM77.6768 45.2937C75.0094 44.579 72.2674 46.1625 71.5527 48.8298C70.8382 51.4971 72.4216 54.2382 75.0889 54.9529C77.7561 55.6674 80.4972 54.085 81.2119 51.4177C81.9266 48.7504 80.3441 46.0084 77.6768 45.2937ZM68.418 29.2937C65.7506 28.579 63.0087 30.1625 62.2939 32.8298C61.5795 35.4969 63.1622 38.238 65.8291 38.9529C68.4964 39.6676 71.2384 38.0851 71.9531 35.4177C72.6678 32.7504 71.0852 30.0085 68.418 29.2937ZM60.6768 13.2937C58.0094 12.579 55.2674 14.1625 54.5527 16.8298C53.8382 19.4971 55.4216 22.2382 58.0889 22.9529C60.7561 23.6674 63.4972 22.085 64.2119 19.4177C64.9266 16.7504 63.3441 14.0084 60.6768 13.2937Z" fill="currentColor"></path>
                  <path d="M45 35C52.732 35 59 41.268 59 49V80C59 87.732 52.732 94 45 94H14C6.26801 94 0 87.732 0 80V49C0 41.268 6.26801 35 14 35H45ZM16.5 72C13.4624 72 11 74.4624 11 77.5C11 80.5376 13.4624 83 16.5 83C19.5376 83 22 80.5376 22 77.5C22 74.4624 19.5376 72 16.5 72ZM42.5 72C39.4624 72 37 74.4624 37 77.5C37 80.5376 39.4624 83 42.5 83C45.5376 83 48 80.5376 48 77.5C48 74.4624 45.5376 72 42.5 72ZM29.5 59C26.4624 59 24 61.4624 24 64.5C24 67.5376 26.4624 70 29.5 70C32.5376 70 35 67.5376 35 64.5C35 61.4624 32.5376 59 29.5 59ZM16.5 46C13.4624 46 11 48.4624 11 51.5C11 54.5376 13.4624 57 16.5 57C19.5376 57 22 54.5376 22 51.5C22 48.4624 19.5376 46 16.5 46ZM42.5 46C39.4624 46 37 48.4624 37 51.5C37 54.5376 39.4624 57 42.5 57C45.5376 57 48 54.5376 48 51.5C48 48.4624 45.5376 46 42.5 46Z" fill="currentColor"></path>
                </svg>
                    Shuffle
                  </button>
                  <Link href="/photos" className="about-btn">See all photos</Link>
                </div>
              </div>
              <div className="about-signoff">
                <p>Thanks for stopping by!</p>
                <img src="/images/signature 2.png" alt="Saad Sifar’s signature" width="150" />
              </div>
            </div>
            <div className="about-image-gallery">
              {galleryImages.map((img, i) => (
                <div
                  className="about-image-container"
                  key={i}
                  onClick={() => handleOpenPhoto(i)}
                  role="button"
                  tabIndex={0}
                  aria-label={`Enlarge photo from ${img.location || 'gallery'}`}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' || e.key === ' ') {
                      e.preventDefault();
                      handleOpenPhoto(i);
                    }
                  }}
                >
                  <div className="about-image-inner">
                    <img src={`/gallery/${img.filename}`} alt={img.title || img.location || `Gallery ${i + 1}`} />
                    <div className="about-image-glare"></div>
                  </div>
                  <div className="about-polaroid-footer">
                    {img.location && (
                      <span className="about-gallery-location">{img.location}</span>
                    )}
                    {img.season && (
                      <span className="about-gallery-season">{img.season}</span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </section>
        </div>
        <FooterMain />
      </div>

      {selectedPhotoIndex !== null && galleryImages[selectedPhotoIndex] && (
        <div
          className={`polaroid-modal-backdrop ${isClosing ? 'is-closing' : ''}`}
          onClick={handleClosePhoto}
          role="dialog"
          aria-modal="true"
          aria-label="Enlarged photo view"
        >
          <button
            type="button"
            className="polaroid-modal-close"
            onClick={handleClosePhoto}
            aria-label="Close enlarged photo"
          >
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
              <line x1="18" y1="6" x2="6" y2="18"></line>
              <line x1="6" y1="6" x2="18" y2="18"></line>
            </svg>
          </button>

          {galleryImages.length > 1 && (
            <>
              <button
                type="button"
                className="polaroid-modal-nav polaroid-modal-prev"
                onClick={handlePrevPhoto}
                aria-label="Previous photo"
              >
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                  <polyline points="15 18 9 12 15 6"></polyline>
                </svg>
              </button>
              <button
                type="button"
                className="polaroid-modal-nav polaroid-modal-next"
                onClick={handleNextPhoto}
                aria-label="Next photo"
              >
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                  <polyline points="9 18 15 12 9 6"></polyline>
                </svg>
              </button>
            </>
          )}

          <div
            key={selectedPhotoIndex}
            className={`polaroid-modal-container ${isClosing ? 'is-closing' : ''}`}
            onClick={(e) => e.stopPropagation()}
          >
            <div className="polaroid-modal-card">
              <div className="polaroid-modal-image-inner">
                <img
                  src={`/gallery/${galleryImages[selectedPhotoIndex].filename}`}
                  alt={galleryImages[selectedPhotoIndex].title || galleryImages[selectedPhotoIndex].location || 'Enlarged photo'}
                />
                <div className="about-image-glare"></div>
              </div>
              <div className="about-polaroid-footer modal-polaroid-footer">
                {galleryImages[selectedPhotoIndex].location && (
                  <span className="about-gallery-location modal-location">
                    {galleryImages[selectedPhotoIndex].location}
                  </span>
                )}
                {galleryImages[selectedPhotoIndex].season && (
                  <span className="about-gallery-season modal-season">
                    {galleryImages[selectedPhotoIndex].season}
                  </span>
                )}
              </div>
              {galleryImages[selectedPhotoIndex].title && (
                <p className="modal-polaroid-title">
                  {galleryImages[selectedPhotoIndex].title}
                </p>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default About;
