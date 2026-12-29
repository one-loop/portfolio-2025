'use client';
import React, { useEffect, useMemo, useRef, useState } from 'react';
import FooterMain from '../components/FooterMain';
import PhotoItem from './PhotoItem';
import PhotoViewer from './PhotoViewer';
import useRemovePhotos from './useRemovePhotos';
import './ComicPage.css';
import './Photos.css';

// Number of images to load per scroll/page
const IMAGES_PER_PAGE = 48;

/** "Paris, France 🇫🇷" → place "Paris", country "France", flag "🇫🇷". Photos taken from a plane have no country. */
const readPhoto = (photo, index) => {
  const location = (photo.location || '').trim();
  const comma = location.lastIndexOf(',');
  const [, name, flag] = location.slice(comma + 1).trim().match(/^(.*?)\s*(\p{RI}\p{RI})?$/u);
  if (comma < 0 || !flag) return { ...photo, index, location, place: location, country: '', flag: '' };
  const country = name.replace(/(^|\s)\p{Ll}/gu, (letter) => letter.toUpperCase()); // "Sri lanka" is also Sri Lanka
  return { ...photo, index, location: `${location.slice(0, comma)}, ${country} ${flag}`, place: location.slice(0, comma), country, flag };
};

/** Neighbouring photos from the same season, in order. A lone photo in the middle of another season stays with it. */
const bySeason = (photos) => {
  const groups = [];
  photos.forEach((photo, i) => {
    const last = groups[groups.length - 1];
    if (last && (last.season === photo.season || photos[i + 1]?.season === last.season)) last.photos.push(photo);
    else groups.push({ season: photo.season, photos: [photo] });
  });
  return groups;
};

const Photos = () => {
  const [allPhotos, setAllPhotos] = useState([]);
  const [country, setCountry] = useState('');
  const [visibleCount, setVisibleCount] = useState(IMAGES_PER_PAGE);
  const [open, setOpen] = useState(null); // position of the opened photo in `photos`
  const end = useRef(null);

  // Fetch gallery.json once on mount, latest images first
  useEffect(() => {
    fetch('/gallery.json')
      .then((res) => res.json())
      .then((data) => setAllPhotos(data.slice().reverse().map(readPhoto)));
  }, []);

  const countries = useMemo(() => {
    const found = new Map();
    allPhotos.forEach(({ country: name, flag }) => {
      if (name) found.set(name, { name, flag, count: (found.get(name)?.count || 0) + 1 });
    });
    return [...found.values()].sort((a, b) => b.count - a.count);
  }, [allPhotos]);

  const photos = useMemo(() => (country ? allPhotos.filter((photo) => photo.country === country) : allPhotos), [allPhotos, country]);
  const positions = useMemo(() => new Map(photos.map((photo, i) => [photo.index, i])), [photos]);
  const groups = useMemo(() => {
    let left = visibleCount;
    return bySeason(photos).map((group) => {
      const shown = group.photos.slice(0, Math.max(0, left));
      left -= group.photos.length;
      return { ...group, shown };
    }).filter((group) => group.shown.length);
  }, [photos, visibleCount]);

  // Show more photos shortly before the end of the list comes into view
  useEffect(() => {
    if (visibleCount >= photos.length) return undefined;
    const watcher = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) setVisibleCount((count) => count + IMAGES_PER_PAGE);
    }, { rootMargin: '900px 0px' });
    watcher.observe(end.current);
    return () => watcher.disconnect();
  }, [visibleCount, photos.length]);

  const choose = (name) => {
    setCountry(name);
    setVisibleCount(IMAGES_PER_PAGE);
  };

  // Localhost only: take photos out of the gallery
  const { canRemove, remove, notice } = useRemovePhotos(allPhotos, setAllPhotos);
  useEffect(() => {
    if (open !== null && open >= photos.length) setOpen(photos.length ? photos.length - 1 : null); // the last one was removed
    if (country && allPhotos.length && !photos.length) setCountry('');
  }, [open, photos, country, allPhotos.length]);

  return (
    <div className="cpage cpage-photos">
      <div className="gradient photos"></div>
      <main>
        <header className="cpage-hero">
          <p className="cpage-tag">Gallery</p>
          <h1>Photos</h1>
          <p className="cpage-lead">
            {allPhotos.length ? `${allPhotos.length} flicks from ${countries.length} countries, newest first.` : 'Flicks from my travels, newest first.'}
          </p>
        </header>

        <div className="photos-filter" role="group" aria-label="Filter by country">
          {countries.length > 0 && [{ name: '', count: allPhotos.length }, ...countries].map(({ name, flag, count }) => (
            <button key={name} type="button" className={name === country ? 'is-on' : ''} aria-pressed={name === country} onClick={() => choose(name)}>
              {flag && <span aria-hidden="true">{flag}</span>} {name || 'Everywhere'} <small>{count}</small>
            </button>
          ))}
        </div>

        <div className="photos-list">
          {groups.map((group) => (
            <section key={`${group.season}-${group.photos[0].index}`}>
              <h2><span>{group.season}</span> <small>{group.photos.length} {group.photos.length === 1 ? 'photo' : 'photos'}</small></h2>
              <div className="photos-grid">
                {group.shown.map((photo) => (
                  <PhotoItem key={photo.filename} photo={photo} onOpen={() => setOpen(positions.get(photo.index))} onRemove={canRemove ? () => remove(photo) : undefined} />
                ))}
              </div>
            </section>
          ))}
          <div ref={end}></div>
        </div>
      </main>
      {open !== null && photos[open]
        ? <PhotoViewer photos={photos} index={open} onMove={setOpen} onClose={() => setOpen(null)} onRemove={canRemove ? remove : undefined}>{notice}</PhotoViewer>
        : notice}
      <FooterMain />
    </div>
  );
};

export default Photos;
