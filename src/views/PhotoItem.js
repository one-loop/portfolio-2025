'use client';
import React, { useState } from 'react';

export const Bin = () => (
  <svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M3 5h12M7 5V3h4v2M4.5 5l.7 10h7.6l.7-10M7.5 8v4.5M10.5 8v4.5" /></svg>
);

/** One photo in the gallery: a smaller copy of the picture, with its place underneath. Clicking it opens the whole photo.
    On localhost it also gets `onRemove`, for a button that takes it out of the gallery. */
const PhotoItem = ({ photo, onOpen, onRemove }) => {
  const original = `/gallery/${photo.filename}`;
  const [src, setSrc] = useState(`/_next/image?url=${encodeURIComponent(original)}&w=640&q=75`);
  const [loaded, setLoaded] = useState(false);

  const tile = (
    <button type="button" className="photo-tile" onClick={onOpen} aria-label={`Open photo: ${photo.location}, ${photo.season}`}>
      <span className="photo-frame">
        <span className="photo-blur" style={{ backgroundImage: photo.placeholder && `url("${photo.placeholder}")` }} />
        <img
          className={loaded ? 'is-loaded' : ''}
          src={src}
          alt=""
          loading="lazy"
          decoding="async"
          referrerPolicy="no-referrer"
          ref={(img) => { if (img?.complete && img.naturalWidth) setLoaded(true); }}
          onLoad={() => setLoaded(true)}
          onError={() => setSrc(original)}
        />
      </span>
      <span className="photo-place">
        <span>{photo.place}</span>
        {photo.flag && <span aria-hidden="true">{photo.flag}</span>}
      </span>
    </button>
  );
  if (!onRemove) return tile;
  return (
    <div className="photo-cell">
      {tile}
      <button type="button" className="photo-remove" onClick={onRemove} aria-label={`Remove photo: ${photo.location}, ${photo.season}`} title="Remove from the gallery"><Bin /></button>
    </div>
  );
};

export default PhotoItem;
