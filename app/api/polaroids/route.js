import { NextResponse } from 'next/server';
import gallery from '../../../public/gallery.json';

export const dynamic = 'force-dynamic'; // new photos on every request

/** Three random gallery photos from three different places. The full list is too big for the home page to load. */
export async function GET() {
  const photos = [], places = new Set();
  for (let tries = 0; photos.length < 3 && tries < 300; tries += 1) {
    const { filename, location = '' } = gallery[Math.floor(Math.random() * gallery.length)];
    const city = location.split(',')[0].trim().toLowerCase(); // the country is not always spelled the same way
    if (places.has(city)) continue;
    places.add(city);
    photos.push({ filename, location });
  }
  return NextResponse.json(photos, { headers: { 'Cache-Control': 'no-store' } });
}
