# The old room (2025–2026)

Files for the previous home page room (based on Bruno Simon's *My Room in 3D*),
its write-up demos, and the unused 3D Macintosh model. They live here instead of
`public/` so the website doesn't serve them.

The code never left the project, but no page loads it:
`src/Experience`, `src/components/ExperienceCanvas.js`, `src/components/portfolio2026`.

## Bring it back

1. Put the files back where the code expects them:

   ```bash
   cp -R archive/old-room/public/. public/
   ```

2. Restore the old home page (this replaces the current one):

   ```bash
   git checkout 9c3b50e -- src/views/Home.js src/views/Home.css
   ```

3. For the old write-up, restore its page and remove the
   `/projects/portfolio-2026` redirect from `next.config.js`:

   ```bash
   git checkout 9c3b50e -- src/views/Portfolio2026.js src/views/Portfolio2026.css src/components/portfolio2026 app/projects/portfolio-2026
   ```

Commit `9c3b50e` is the last version of the site with the old room.
`public/draco/gltf` stayed in `public/` because the new room uses it.
