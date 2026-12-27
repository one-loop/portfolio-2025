// Renders sheet.html (all artwork placed side by side) to one PNG with headless Chrome.
import { spawnSync } from 'node:child_process';
const [html, png, w, h, profile] = process.argv.slice(2);
const r = spawnSync('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run', '--default-background-color=00000000', `--user-data-dir=${profile}`, '--force-device-scale-factor=1', `--window-size=${w},${h}`, `--screenshot=${png}`, `file://${html}`], { encoding: 'utf8', timeout: 90000 });
if (r.status !== 0) { console.error(r.stderr.slice(-800)); process.exit(1); }
