'use client';
import React, { useCallback, useEffect, useRef, useState } from 'react';

const DEVELOPING = process.env.NODE_ENV === 'development';

const send = async (body) => {
  const reply = await fetch('/api/gallery', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  const data = await reply.json();
  if (!data.success) throw new Error(data.error || 'That did not work');
  return data;
};

/** Takes photos out of public/gallery.json, and puts them back. Only on localhost: the live site never shows it, and has no API for it. */
const useRemovePhotos = (photos, setPhotos) => {
  const [canRemove, setCanRemove] = useState(false);
  const [removed, setRemoved] = useState([]); // the last one is the first to come back
  const [error, setError] = useState('');
  const busy = useRef(false);

  useEffect(() => { setCanRemove(DEVELOPING && ['localhost', '127.0.0.1', '[::1]'].includes(window.location.hostname)); }, []);

  const oneAtATime = useCallback(async (job) => {
    if (busy.current) return;
    busy.current = true;
    setError('');
    try { await job(); } catch (e) { setError(e.message); }
    busy.current = false;
  }, []);

  const remove = useCallback((photo) => oneAtATime(async () => {
    const { photo: entry, at } = await send({ action: 'remove', filename: photo.filename });
    setRemoved((list) => [...list, { photo, entry, at, position: photos.indexOf(photo) }]);
    setPhotos((list) => list.filter((p) => p !== photo));
  }), [photos, setPhotos, oneAtATime]);

  const undo = useCallback(() => oneAtATime(async () => {
    const last = removed[removed.length - 1];
    if (!last) return;
    await send({ action: 'putBack', photo: last.entry, at: last.at });
    setRemoved((list) => list.slice(0, -1));
    setPhotos((list) => [...list.slice(0, last.position), last.photo, ...list.slice(last.position)]);
  }), [removed, setPhotos, oneAtATime]);

  useEffect(() => {
    if (!removed.length) return undefined;
    const onKey = (e) => {
      if ((e.metaKey || e.ctrlKey) && !e.shiftKey && e.key === 'z') { e.preventDefault(); undo(); }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [removed.length, undo]);

  const last = removed[removed.length - 1];
  const notice = (last || error) && (
    <div className="photo-removed" role="status">
      <span>{error || `Removed ${last.photo.place}. ${removed.length} so far.`}</span>
      {last && <button type="button" onClick={undo}>Undo</button>}
    </div>
  );

  return { canRemove, remove, notice };
};

export default useRemovePhotos;
