// What opens when you pick an icon on the Macintosh. Each app draws itself with the tools MacScreen.js hands it, and links to its full page.
import experience from '../data/experienceData';
import projects from '../data/pinnedProjects';
import { loadPhoto, shortPlace } from './Polaroids';

const L = 24, R = 390, WIDE = R - L; // the inside of the window
const FOOT = 293; // the row of buttons at the bottom

const STORY = [
  ['The past', 'It started with taking apart remote controls and old laptops. At 12 I found a dusty Python book, taught myself to code, and never really stopped.'],
  ['The present', 'I’m an AI researcher and computer science student at NYU Abu Dhabi, working on language models and the security of machine learning.'],
  ['The future', 'I don’t have a rigid 10-year plan. I do have curiosity, discipline and a very long list of countries I still want to see.'],
];

const pager = (ui, page, pages, turn) => {
  ui.button('back', '<', L, FOOT, 30, { say: 'Previous', act: () => turn((page + pages - 1) % pages) });
  ui.text(`${page + 1} of ${pages}`, L + 62, FOOT + 4, { centre: true });
  ui.button('next', '>', L + 94, FOOT, 30, { say: 'Next', act: () => turn((page + 1) % pages) });
};

const APPS = {
  About: {
    title: 'About Saad',
    draw(ui, state) {
      const page = state.page || 0, [heading, text] = STORY[page];
      ui.picture('/images/profile.jpeg', L, 62, 128, 128);
      ui.text('Saad Sifar', L + 64, 198, { bold: true, centre: true });
      const y = ui.text(heading, L + 142, 60, { bold: true });
      ui.text(text, L + 142, y + 6, { width: WIDE - 142 });
      pager(ui, page, STORY.length, (n) => { state.page = n; });
      ui.button('more', 'Read my story', R, FOOT, 0, { href: '/about' });
    },
  },

  Projects: {
    title: 'Projects',
    draw(ui, state) {
      const open = projects.find((p) => p.key === state.open);
      if (!open) {
        projects.forEach((p, i) => ui.file(`project-${p.key}`, p.name, L - 8 + (i % 2) * 194, 58 + Math.floor(i / 2) * 46, 188, 42, () => { state.open = p.key; }));
        ui.text(`${projects.length} items`, L, FOOT + 4);
        ui.button('more', 'See all projects', R, FOOT, 0, { href: '/projects' });
        return;
      }
      let y = 60;
      const x = open.upright ? L + 186 : L; // upright pictures have the text beside them, wide ones have it below
      if (open.upright) ui.picture(open.picture, L, y, 172, 218, { top: true }); else if (open.picture) { ui.picture(open.picture, L, y, WIDE, 146); y += 152; }
      y = ui.text(open.name, x, y, { bold: true, width: R - x });
      ui.text(open.about, x, y + 2, { width: R - x });
      ui.button('list', 'Back', L, FOOT, 70, { say: 'Back to all projects', act: () => { state.open = null; } });
      ui.button('more', open.href.startsWith('/') ? 'Read more' : 'Play it', R, FOOT, 0, { href: open.href });
    },
  },

  Experience: {
    title: 'Experience',
    draw(ui, state) {
      const page = state.page || 0, job = experience[page];
      let y = ui.text(job.role, L, 60, { bold: true, width: WIDE });
      y = ui.text(job.company, L, y, { width: WIDE });
      y = ui.text(job.date, L, y, { width: WIDE });
      ui.line(L, y + 6, WIDE);
      ui.text(job.description[0], L, y + 13, { width: WIDE, most: Math.floor((FOOT - 8 - y - 13) / 20) });
      pager(ui, page, experience.length, (n) => { state.page = n; });
      ui.button('more', 'Full experience', R, FOOT, 0, { href: '/experience' });
    },
  },

  Gallery: {
    title: 'Gallery',
    draw(ui, state) {
      const photo = state.photos?.[state.page || 0];
      if (!state.photos && !state.failed) this.fetch(ui, state);
      if (photo) ui.picture(photo.filename, L, 58, WIDE, 204, { load: loadPhoto });
      ui.text(photo ? shortPlace(photo.location) : state.failed ? 'The photos did not load.' : 'Developing the photos…', L + WIDE / 2, 266, { bold: !!photo, centre: true });
      ui.button('next', state.failed ? 'Try again' : 'Next photo', L, FOOT, 0, { act: () => { if (state.photos && (state.page || 0) + 1 < state.photos.length) state.page = (state.page || 0) + 1; else this.fetch(ui, state); } });
      ui.button('more', 'Open the gallery', R, FOOT, 0, { href: '/photos' });
    },
    /** Four more random photos. */
    async fetch(ui, state) {
      if (state.busy) return;
      state.busy = true;
      state.failed = false;
      try {
        const reply = await fetch('/api/polaroids', { cache: 'no-store' });
        if (!reply.ok) throw new Error(`Gallery photos: ${reply.status}`);
        state.photos = await reply.json();
        state.page = 0;
      } catch (e) { console.error(e); state.failed = !state.photos; }
      state.busy = false;
      ui.refresh();
    },
  },

  Contact: {
    title: 'New message',
    draw(ui) {
      let y = 60;
      for (const [label, value] of [['To:', 'Saad Sifar'], ['Subject:', 'Hello!']]) { ui.text(label, L, y, { bold: true }); ui.text(value, L + 78, y); ui.line(L, y + 22, WIDE); y += 30; }
      y = ui.text('Got a question, an idea, or just want to say hi? I’d love to hear from you.', L, y + 6, { width: WIDE });
      ui.text('You can also find me here:', L, y + 16);
      ui.button('linkedin', 'LinkedIn', L, y + 44, 100, { href: 'https://www.linkedin.com/in/saad-sifar', left: true });
      ui.button('github', 'GitHub', L + 112, y + 44, 90, { href: 'https://github.com/one-loop', left: true });
      ui.button('more', 'Write a message', R, FOOT, 0, { href: '/contact' });
    },
  },
};
export default APPS;
