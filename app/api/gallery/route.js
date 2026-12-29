import { NextResponse } from 'next/server';
import fs from 'fs';
import path from 'path';

const galleryPath = path.join(process.cwd(), 'public', 'gallery.json');
const backupPath = path.join(process.cwd(), 'public', 'gallery.backup.json');

/** These change files in the project, so they only answer on this computer while developing. The live site has no gallery API. */
const isLocal = (request) => process.env.NODE_ENV === 'development' && /^(localhost|127\.0\.0\.1|\[::1\])(:\d+)?$/.test(request.headers.get('host') || '');
const notHere = () => NextResponse.json({ error: 'Not found' }, { status: 404 });

const readGallery = () => JSON.parse(fs.readFileSync(galleryPath, 'utf8'));
const writeGallery = (images) => fs.writeFileSync(galleryPath, JSON.stringify(images, null, 4), 'utf8');

export async function GET(request) {
  if (!isLocal(request)) return notHere();
  try {
    if (!fs.existsSync(backupPath) && fs.existsSync(galleryPath)) {
      fs.copyFileSync(galleryPath, backupPath);
    }
    const data = fs.readFileSync(galleryPath, 'utf8');
    const images = JSON.parse(data);
    return NextResponse.json({
      images,
      total: images.length,
      hasBackup: fs.existsSync(backupPath),
    });
  } catch (error) {
    return NextResponse.json({ error: error.message }, { status: 500 });
  }
}

export async function POST(request) {
  // another website open in the browser cannot send this content type here
  if (!isLocal(request) || !request.headers.get('content-type')?.startsWith('application/json')) return notHere();
  try {
    const body = await request.json();
    const { action, images } = body;

    // Ensure backup exists before any modifying action
    if (!fs.existsSync(backupPath) && fs.existsSync(galleryPath)) {
      fs.copyFileSync(galleryPath, backupPath);
    }

    if (action === 'restore') {
      if (!fs.existsSync(backupPath)) {
        return NextResponse.json({ error: 'No backup found' }, { status: 404 });
      }
      fs.copyFileSync(backupPath, galleryPath);
      const restoredData = JSON.parse(fs.readFileSync(galleryPath, 'utf8'));
      return NextResponse.json({
        success: true,
        message: 'Restored successfully from original backup',
        images: restoredData,
        total: restoredData.length,
      });
    }

    // One photo out of the list, or back in where it was. The picture itself stays in public/gallery.
    if (action === 'remove') {
      const list = readGallery(), at = list.findIndex(({ filename }) => filename === body.filename);
      if (at < 0) return NextResponse.json({ error: 'That photo is not in the gallery data' }, { status: 404 });
      const [photo] = list.splice(at, 1);
      writeGallery(list);
      return NextResponse.json({ success: true, photo, at, total: list.length });
    }

    if (action === 'putBack' && body.photo?.filename && Number.isInteger(body.at)) {
      const list = readGallery();
      if (!list.some(({ filename }) => filename === body.photo.filename)) {
        list.splice(body.at, 0, body.photo);
        writeGallery(list);
      }
      return NextResponse.json({ success: true, total: list.length });
    }

    if (action === 'save' && Array.isArray(images)) {
      writeGallery(images);
      return NextResponse.json({
        success: true,
        message: `Saved ${images.length} images to gallery.json`,
        total: images.length,
      });
    }

    return NextResponse.json({ error: 'Invalid action or payload' }, { status: 400 });
  } catch (error) {
    return NextResponse.json({ error: error.message }, { status: 500 });
  }
}
