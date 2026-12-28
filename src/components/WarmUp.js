'use client';
import { useEffect } from 'react';
import { usePathname } from 'next/navigation';

const asked = new Set(); // pages and stylesheets already fetched

/**
 * Next.js fetches the code of linked pages early, but not their stylesheets, and a page is not shown before its stylesheet
 * is there. So every click used to wait for a download. This reads which stylesheets the linked pages need, and puts them
 * in the browser's cache while nothing else is going on.
 */
export default function WarmUp() {
  const pathname = usePathname();
  useEffect(() => {
    if (process.env.NODE_ENV !== 'production' || navigator.connection?.saveData) return undefined;
    let gone = false;
    const warm = async () => {
      const pages = [...document.querySelectorAll('a[href^="/"]')].map((a) => a.pathname).filter((p) => !/\.\w+$/.test(p) && p !== pathname);
      for (const page of new Set(pages)) {
        if (gone) return;
        if (asked.has(page)) continue;
        asked.add(page);
        try {
          const reply = await fetch(`${page}?_rsc=styles`, { headers: { RSC: '1' }, priority: 'low' });
          for (const [href] of (await reply.text()).matchAll(/\/_next\/static\/css\/[\w./-]+\.css/g)) {
            if (asked.has(href) || document.querySelector(`link[href^="${href}"]`)) continue;
            asked.add(href);
            await (await fetch(href, { priority: 'low' })).text(); // not <link rel="prefetch">, which Safari does not know
          }
        } catch { asked.delete(page); } // offline or cancelled: the click will fetch it as before
      }
    };
    const idle = window.requestIdleCallback ? (f) => window.requestIdleCallback(f, { timeout: 2500 }) : (f) => setTimeout(f, 800);
    const cancel = window.cancelIdleCallback || clearTimeout;
    let ticket;
    const begin = () => { ticket = idle(warm); };
    if (document.readyState === 'complete') begin(); else window.addEventListener('load', begin, { once: true });
    return () => { gone = true; window.removeEventListener('load', begin); if (ticket) cancel(ticket); };
  }, [pathname]);
  return null;
}
