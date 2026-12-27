'use client';
import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import './ProjectWriteup.css';
import './Portfolio2027.css';
import FooterMain from '../components/FooterMain';
import SEOBreadcrumbs from '../components/SEOBreadcrumbs';
import LightLab from '../components/portfolio2027/LightLab';
import PrintSteps from '../components/portfolio2027/PrintSteps';
import RouteLifecycle from '../components/portfolio2027/RouteLifecycle';
import Timeline from '../components/portfolio2027/Timeline';

const REPO = 'https://github.com/one-loop/portfolio-2025';
const BASE = '/projects/portfolio-2027';

const SECTIONS = [
  { id: 'the-room', label: 'The room' },
  { id: 'scripts', label: 'Rebuilt by script' },
  { id: 'baking', label: 'Baking the light' },
  { id: 'printing', label: 'Printing each frame' },
  { id: 'touch', label: 'Things to touch' },
  { id: 'speed', label: 'Keeping it fast' },
  { id: 'history', label: 'How it evolved' },
  { id: 'next', label: 'What’s next' },
];

const LIGHT_SHADER = `vec3 lamps = decode(texture(uLamps, vUv).rgb);
vec3 extra = decode(texture(uExtra, vUv).rgb);

vec3 light = decode(texture(uBase, vUv).rgb) * uGain
  + lamps.r * uLight[0]   // lamps
  + lamps.g * uLight[1]   // fairy lights
  + lamps.b * uLight[2]   // salt lamp
  + extra.r * uLight[3]   // soft fill
  + extra.g * uLight[4]   // neon
  + extra.b * uLight[5];  // Macintosh and TV`;

export default function Portfolio2027() {
  const [active, setActive] = useState(SECTIONS[0].id);

  useEffect(() => {
    const els = SECTIONS.map((s) => document.getElementById(s.id)).filter(Boolean);
    const io = new IntersectionObserver(
      (entries) => entries.forEach((e) => e.isIntersecting && setActive(e.target.id)),
      { rootMargin: '-35% 0px -60% 0px' }
    );
    els.forEach((el) => io.observe(el));
    return () => io.disconnect();
  }, []);

  return (
    <div className="ub pf">
      <SEOBreadcrumbs items={[{ name: 'Projects', url: '/projects' }, { name: '2027 Portfolio', url: '/projects/portfolio-2027' }]} />
      <div className="ub-glow pf-glow" aria-hidden="true" />

      <nav className="ub-toc" aria-label="On this page">
        <Link href="/projects" className="ub-back">← Projects</Link>
        <ol>
          {SECTIONS.map((s) => (
            <li key={s.id}>
              <a href={`#${s.id}`} className={active === s.id ? 'is-active' : ''}>{s.label}</a>
            </li>
          ))}
        </ol>
      </nav>

      <article className="ub-article">
        <header className="ub-header">
          <Link href="/projects" className="ub-back ub-back-inline">← Projects</Link>
          <div className="ub-tag"><span className="ub-tag-dot pf-dot-glow" />Website · 2025 – 2027</div>
          <h1 className="ub-title">2027 Port<i>folio</i></h1>
          <p className="ub-subtitle">
            A small bedroom in New York, drawn like a comic book, that you can spin around and poke at.
          </p>
          <dl className="ub-meta">
            <div><dt>Stack</dt><dd>Next.js, Three.js, GLSL, Blender</dd></div>
            <div><dt>Started</dt><dd>February 2025</dd></div>
            <div><dt>Live</dt><dd><Link href="/">saadsifar.com</Link></dd></div>
            <div><dt>Code</dt><dd><a href={REPO} target="_blank" rel="noreferrer">GitHub ↗</a></dd></div>
          </dl>
        </header>

        <aside className="ub-tldr">
          <p className="ub-tldr-label">The short version</p>
          <ul>
            <li>The home page is a real-time 3D bedroom. I modeled the original in Blender over about a month in 2023, then worked with Claude to rebuild, improve and optimize it for the web.</li>
            <li>Its light is worked out once, ahead of time, and stored lamp by lamp. That’s why you can still switch every light on and off.</li>
            <li>The comic look is drawn live. A second pass goes over every frame and adds ink lines, hatching and printed dots.</li>
          </ul>
        </aside>

        <figure className="ub-fig">
          <LightLab />
          <figcaption><span>Figure 1.</span> The room’s real light, before any ink goes on. Fade the lamps, change their colors, or look at the paint and the light on their own.</figcaption>
        </figure>

        <section id="the-room" className="ub-section">
          <h2><span>01</span>The room</h2>
          <p>
            I wanted the home page to feel like a place rather than a résumé with a nice font. The first version did that with somebody else’s room. This one is mine, and it’s meant to say something about me: the badminton rackets, the football, the globe, the NYU pennant, the books and the mess are all there on purpose.
          </p>
          <p>
            The look comes from the Spider-Verse films, which I love for how much they look like a printed page that happens to move. The room is about 3 by 4 meters, and I kept it that size, because a small room full of things feels cozier than a big one.
          </p>
          <p>
            I modeled the original room myself in Blender, over about a month in the summer of 2023: the sloped roof, the window above the desk, the bed under the shelves, and the clutter.
          </p>
          <figure className="ub-fig">
            <div className="pf-pair">
              <div><img src={`${BASE}/room-before.webp`} alt="The original room in Blender: a sloped roof, a wardrobe, long shelves over the bed and a desk under the window" width="820" height="900" loading="lazy" /><span>2023, my Blender model</span></div>
              <div><img src={`${BASE}/room-after.webp`} alt="The same room now, drawn like a comic, with city posters, a tall bookcase, a rug and a floor lamp" width="820" height="900" loading="lazy" /><span>Now, on the home page</span></div>
            </div>
            <figcaption><span>Figure 2.</span> The original room and the one it became, from the same side. The posters in the 2023 version are left blank here.</figcaption>
          </figure>
          <p>
            To bring it to this site, I gave Claude, Anthropic’s AI model, a picture of my room and asked it to build on it. It rebuilt the room in the same layout, added detail, gave it the comic look and made it light enough to run in a browser. I decided what to add and change, and kept sending it back until it felt right. Claude wrote the Blender scripts, the shaders and most of the code around them.
          </p>
        </section>

        <section id="scripts" className="ub-section">
          <h2><span>02</span>Rebuilt by script</h2>
          <p>
            The new version isn’t a file somebody sculpts. Every object is made by a Python script that Blender runs from start to finish: the walls, the cat, the record player, each leaf on the plants. The posters, book spines, record sleeves and the city outside are drawn in code too, then packed together into one big picture.
          </p>
          <p>
            It sounds like a slow way to work, but it makes changes cheap. When I decided the door belonged on a different wall, that meant changing a few numbers and running the script again, and the room came back with everything else still in place.
          </p>
          <p>
            The walls come from the same script, each one with its own furniture attached. When a wall gets between you and the room, it breaks up into dots and disappears, along with whatever is hanging on it. You can see it happen by dragging the room around on the <Link href="/">home page</Link>.
          </p>
        </section>

        <section id="baking" className="ub-section">
          <h2><span>03</span>Baking the light</h2>
          <p>
            Soft shadows and light bouncing off walls are too expensive to work out 60 times a second, especially on a phone. So Blender does it once, which takes up to half an hour on my laptop, and saves the result as textures. This is called <em>baking</em>.
          </p>
          <figure className="ub-fig ub-fig-plain">
            <img src={`${BASE}/maps.webp`} alt="Three square textures: the paint, the light from the window, and the lamps stored as red, green and blue" className="pf-atlas" width="1600" height="520" loading="lazy" />
            <div className="pf-atlas-labels" aria-hidden="true">
              <span>Paint</span><span>Window light</span><span>Lamps</span>
            </div>
            <figcaption><span>Figure 3.</span> The room unwrapped onto flat squares. In the last one, red is the lamps, green is the fairy lights and blue is the salt lamp.</figcaption>
          </figure>
          <p>
            Paint and light are baked separately, and each group of lamps is stored on its own, only as brightness. The color is added in the browser. That leaves a very short sum:
          </p>
          <pre className="ub-code" aria-label="The sum of all lights in the room’s shader"><code>{LIGHT_SHADER}</code></pre>
          <p>
            Switching off a lamp just means multiplying it by zero. Figure 1 does the same sum with the same numbers.
          </p>
        </section>

        <section id="printing" className="ub-section">
          <h2><span>04</span>Printing each frame</h2>
          <p>
            The comic look isn’t painted onto the room. It’s added to every frame, after the 3D part is done. The first pass saves more than color: it also keeps the depth, the direction each surface faces, and a number for every object. The second pass reads those and draws over them, the way an artist inks a pencil sketch.
          </p>
          <figure className="ub-fig">
            <PrintSteps />
            <figcaption><span>Figure 4.</span> One frame, taken from the site and stopped after each step.</figcaption>
          </figure>
          <p>
            Two details do a lot of the work. Most things in the room move 12 times a second instead of 60, which animators call animating “on twos” and which the films use as well. And there is no lens blur. Things outside the focus have their red and blue slip apart, like a comic printed slightly out of line.
          </p>
        </section>

        <section id="touch" className="ub-section">
          <h2><span>05</span>Things to touch</h2>
          <p>
            A room you can only look at gets old quickly, so a lot of it does something. The Macintosh scrolls through code and has icons that open the other pages. The globe has a pin for each city in my photo gallery. You can put on a record, pet the cat, kick the ball, and turn off any lamp by clicking it.
          </p>
          <figure className="ub-fig">
            <div className="pf-things">
              <img src={`${BASE}/tv.webp`} alt="The small TV showing a penalty shootout, with a PS2 plugged into it" width="880" height="550" loading="lazy" />
              <img src={`${BASE}/window.webp`} alt="Rain running down the window, with the New York skyline behind it" width="880" height="550" loading="lazy" />
              <img src={`${BASE}/hoop.webp`} alt="A basketball hoop hanging on the bedroom door" width="880" height="550" loading="lazy" />
              <img src={`${BASE}/skylight.webp`} alt="The moon and stars through the skylight" width="880" height="550" loading="lazy" />
            </div>
            <figcaption><span>Figure 5.</span> A penalty shootout on the TV, rain on the window, a hoop on the door, and the moon through the skylight.</figcaption>
          </figure>
          <p>
            The sound is made on the spot as well. There are no audio files: the rain, the record and the purring are all generated in the browser. It stays silent until you turn it on.
          </p>
        </section>

        <section id="speed" className="ub-section">
          <h2><span>06</span>Keeping it fast</h2>
          <p>
            The whole room is about 54,000 triangles in 30 pieces. The version I exported in 2023 had about 81,000. Before exporting, the script checks which surfaces no camera could ever see, such as the back of the bookshelf, and deletes them. The download is about 5 MB on a computer. Phones get smaller textures and need about half that.
          </p>
          <p>
            In the browser, the room only does work when it has to. If nothing moves, it doesn’t draw at 60 frames a second. If your computer can’t keep up while you turn the room, it lowers the resolution a little, which is hard to notice under all that ink.
          </p>
          <p>
            It also has to share the site with ordinary pages. React likes to throw things away when you change pages, and a 3D scene is slow to set up again. So the room lives above the pages, and the home page only borrows it.
          </p>
          <figure className="ub-fig">
            <RouteLifecycle />
            <figcaption><span>Figure 6.</span> What happens to the room as you move around the site.</figcaption>
          </figure>
        </section>

        <section id="history" className="ub-section">
          <h2><span>07</span>How it evolved</h2>
          <p>
            Through 2025 and 2026, the home page showed a different room. Its model, its baked light and the structure of its engine came from Bruno Simon’s <em>My Room in 3D</em>, the project at the end of his Three.js Journey course. I spent almost two years building the rest of the site around it.
          </p>
          <figure className="ub-fig ub-fig-plain pf-before">
            <img src="/projects/portfolio-2026/room-render.webp" alt="The previous room: a desk with monitors, a TV, a couch and shelves" width="957" height="735" loading="lazy" />
            <figcaption><span>Figure 7.</span> The room that used to be here, by Bruno Simon.</figcaption>
          </figure>
          <p>
            The rest of the site was rebuilt in small pieces along the way, and the commit history reads like a diary. Here are the main chapters.
          </p>
          <figure className="ub-fig">
            <Timeline />
            <figcaption><span>Figure 8.</span> The site’s history, grouped from the commit log. Open a chapter to see some of its commits.</figcaption>
          </figure>
          <p>
            Before all of this there was the <a href="https://saadsifar-old.vercel.app/" target="_blank" rel="noreferrer">2024 portfolio</a>, which is still up if you’re curious where I started.
          </p>
        </section>

        <section id="next" className="ub-section">
          <h2><span>08</span>What’s next</h2>
          <p>There are a few things in the repo I’d still like to clean up:</p>
          <ul className="ub-todo">
            <li>The textures are small to download but get unpacked on the graphics card, where they take up well over 100 MB on a computer. Compressed GPU textures would shrink that a lot.</li>
            <li>The old room’s code, models and videos are still in the repo, even though nothing on the home page uses them anymore.</li>
            <li>The pins on the globe are a list I keep by hand. They should come from the photo gallery, so a new city shows up by itself.</li>
          </ul>
          <p>
            If you want to dig into any of it, the code is on <a href={REPO} target="_blank" rel="noreferrer">GitHub</a>.
          </p>
        </section>

        <footer className="ub-notes">
          <p className="ub-notes-label">Credits</p>
          <ol>
            <li>The previous room and its engine structure are by Bruno Simon, from <em>My Room in 3D</em> (Three.js Journey).</li>
            <li>The map on the globe uses public domain data from Natural Earth.</li>
            <li>Original room modeled by me in Blender, 2023. The rebuilt version’s scripts, shaders and artwork were made with Claude by Anthropic.</li>
          </ol>
          <div className="ub-end-links">
            <Link href="/projects" className="ub-button ub-button-ghost">← All projects</Link>
            <Link href="/" className="ub-button">Visit the room</Link>
          </div>
        </footer>
      </article>

      <FooterMain />
    </div>
  );
}
