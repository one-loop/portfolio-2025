'use client';
import React, { useEffect, useRef } from 'react';
import { Bin } from './PhotoItem';

/** The whole photo on top of the page. Arrow keys, buttons and swipes move through `photos`; Escape closes it.
    On localhost, `onRemove` takes the photo out of the gallery (also with the Delete key) and the children say so. */
const PhotoViewer = ({ photos, index, onMove, onClose, onRemove, children }) => {
  const dialog = useRef(null);
  const touch = useRef(null);
  const photo = photos[index];
  const go = (step) => onMove((index + step + photos.length) % photos.length);

  useEffect(() => {
    const box = dialog.current, page = document.documentElement, before = page.style.overflow;
    if (!box.open) box.showModal();
    page.style.overflow = 'hidden';
    return () => { page.style.overflow = before; };
  }, []);

  // have the neighbours ready
  useEffect(() => {
    [index + 1, index - 1].forEach((i) => {
      if (photos[i]) new Image().src = `/gallery/${photos[i].filename}`;
    });
  }, [photos, index]);

  const onKeyDown = (e) => {
    if (e.key === 'ArrowRight') go(1);
    else if (e.key === 'ArrowLeft') go(-1);
    else if (onRemove && !e.repeat && (e.key === 'Delete' || e.key === 'Backspace')) onRemove(photo);
  };

  const onTouchEnd = (e) => {
    if (!touch.current) return;
    const x = e.changedTouches[0].clientX - touch.current.x, y = e.changedTouches[0].clientY - touch.current.y;
    touch.current = null;
    if (Math.abs(x) > 50 && Math.abs(x) > Math.abs(y) * 1.5) go(x < 0 ? 1 : -1);
  };

  return (
    <dialog
      ref={dialog}
      className="photo-viewer"
      aria-label="Photo"
      onClose={onClose}
      onKeyDown={onKeyDown}
      onClick={(e) => { if (!e.target.closest('figure, button, .photo-removed')) dialog.current.close(); }}
      onTouchStart={(e) => { touch.current = e.touches.length === 1 ? { x: e.touches[0].clientX, y: e.touches[0].clientY } : null; }}
      onTouchEnd={onTouchEnd}
    >
      <figure>
        <div className="photo-full">
          <span className="photo-blur" style={{ backgroundImage: photo.placeholder && `url("${photo.placeholder}")` }} />
          <img
            key={photo.filename}
            src={`/gallery/${photo.filename}`}
            alt={`${photo.location}, ${photo.season}`}
            referrerPolicy="no-referrer"
          />
        </div>
        <figcaption>
          <span>{photo.location}</span>
          <span>{photo.season}</span>
        </figcaption>
      </figure>

      <div className="photo-viewer-bar">
        <button type="button" onClick={() => go(-1)} aria-label="Previous photo">
          <svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M11 3L5 9l6 6" /></svg>
        </button>
        <span aria-live="polite">{index + 1} / {photos.length}</span>
        <button type="button" onClick={() => go(1)} aria-label="Next photo">
          <svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M7 3l6 6-6 6" /></svg>
        </button>
        {onRemove && <button type="button" onClick={() => onRemove(photo)} aria-label="Remove photo from the gallery" title="Remove from the gallery (Delete key)"><Bin /></button>}
      </div>
      {children}
      <button type="button" className="photo-viewer-close" onClick={() => dialog.current.close()} aria-label="Close photo">
        <svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true"><path d="M4 4l10 10M14 4L4 14" /></svg>
      </button>
    </dialog>
  );
};

export default PhotoViewer;
