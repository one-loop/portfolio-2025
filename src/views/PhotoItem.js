'use client';
import React, { useState } from 'react';

/** One photo in the gallery: a smaller copy of the picture, with its place underneath. Clicking it opens the whole photo. */
const PhotoItem = ({ photo, onOpen }) => {
  const original = `/gallery/${photo.filename}`;
  const [src, setSrc] = useState(`/_next/image?url=${encodeURIComponent(original)}&w=640&q=75`);
  const [loaded, setLoaded] = useState(false);

  return (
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
};

export default PhotoItem;
