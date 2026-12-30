'use client';
import React, { useCallback, useEffect, useRef, useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useExperience } from '../../context/ExperienceContext';
import currentDetails from '../../data/currentDetails';
import pinned from '../../data/pinnedProjects';
import places from '../../ComicRoom/places';
import Sound from '../../ComicRoom/Sound';
import Footer from '../Footer';
import LoadingScreen from './LoadingScreen';
import { breathe, layout, SIDE_BY_SIDE } from '../../ComicRoom/framing';
import LightPanel from './LightPanel';
import { hourNow, localDay, localTime } from './daytime';
import { SoundOn, SoundOff, Rain, Snow, Clear, Moon, Sunset, Sunrise, LowSun, Sun, Sliders, Back } from './Icons';
import './RoomHero.css';

const PAGES = ['/about', '/projects', '/experience', '/photos', '/contact']; // where the apps on the computer lead
const WEATHER = [['rain', 'Rain', Rain], ['snow', 'Snow', Snow], ['clear', 'Clear', Clear]];
const TIMES = [['dawn', 'Early morning', Sunrise], ['day', 'Midday', Sun], ['late', 'Afternoon', LowSun], ['dusk', 'Dusk', Sunset], ['night', 'Late night', Moon]];
const LAMPS = { sconce: 'sconce', floorlamp: 'floorlamp', desklamp: 'desklamp', salt: 'salt', mushroom: 'mushroom', lava: 'lava', neon: 'neon', fairyswitch: 'fairy' };
const GROUPS = { lamps: ['sconce', 'desklamp', 'floorlamp'], bedside: ['salt', 'mushroom', 'lava'] }; // for the lighting panel
// Places the camera can go. Each has a button on top of the room, which also makes them reachable by keyboard.
const STOPS = { mac: 'Use the computer', globe: 'Spin the globe', window: 'Look outside', turntable: 'Play a record', tv: 'Play a game', board: 'See my projects', skylight: 'Look up', cities: 'See the posters', polaroids: 'See my photos', hoop: 'Shoot some hoops' };
const LABELS = { ...STOPS, ps2: STOPS.tv, ac: 'Air conditioner', hoopball: STOPS.hoop, floorlamp: 'Floor lamp', sconce: 'Wall lamp', desklamp: 'Desk lamp', mushroom: 'Mushroom lamp', lava: 'Lava lamp', salt: 'Salt lamp', neon: 'Neon loop', fairyswitch: 'Fairy lights', boombox: 'Add a beat', cat: 'Pet the cat', ball: 'Kick the ball', tuktuk: 'Tuk-tuk from Sri Lanka', pigeon: 'Say hi', plane: 'Pull the plane', fan: 'Fan', jet: 'Model airplane', cube: 'Rubik’s cube', penny: 'Penny board' };
const MEDALS = { medal_maths: 'A-Level Mathematics', medal_physics: 'A-Level Physics' };
// The games on the television: button, how to play, and what a click on the picture does.
const GAMES = {
  penalties: { name: 'Penalties', how: 'Stop the target where you want the ball to go. Five penalties each round.', action: 'Shoot' },
  race: { name: 'Night race', how: 'Change lanes and pass as many cars as you can.', action: 'Steer', keys: [['left', 'Left'], ['right', 'Right']] },
  pigeon: { name: 'City pigeon', how: 'Flap to stay between the rooftops and the billboards.', action: 'Flap' },
  snake: { name: 'Snake', how: 'Catch the mice without biting your tail. The edges are open.', action: 'Turn', keys: [['left', 'Left'], ['up', 'Up'], ['down', 'Down'], ['right', 'Right']] },
};
const AIM = { left: ['Left', -0.06, 0], right: ['Right', 0.06, 0], down: ['Softer', 0, -0.02], up: ['Harder', 0, 0.02] }; // one press, for people who do not drag
const ARROWS = { ArrowLeft: 'left', ArrowRight: 'right', ArrowUp: 'up', ArrowDown: 'down', a: 'left', d: 'right', w: 'up', s: 'down' };
const SHORT = { dawn: 'Morning', night: 'Night' }; // on the buttons
const sunny = (time) => time !== 'dusk' && time !== 'night';
const spokenTime = () => new Intl.DateTimeFormat('en-US', { timeZone: currentDetails.timeZone, hour: 'numeric', minute: '2-digit' }).format(new Date());


export default function RoomHero() {
  const router = useRouter();
  const kept = useExperience(); // holds the room between page visits
  const stage = useRef(null);
  const tip = useRef(null);
  const pinLabel = useRef(null);
  const noteBox = useRef(null);
  const markers = useRef({});
  const back = useRef(null);
  const controls = useRef(null);
  const dots = useRef(null); // the start of the ball's path
  const cameFrom = useRef(null);
  const sound = useRef(null);
  const [progress, setProgress] = useState(0);
  const [covered, setCovered] = useState(() => !kept.current?.loaded); // until the drawing is complete
  const [sketching, setSketching] = useState(covered); // a moment longer, while the colour goes on
  const percent = useRef(null);
  const [failed, setFailed] = useState(false);
  const [focus, setFocus] = useState(null);
  const [hover, setHover] = useState(null);
  const [pointed, setPointed] = useState(null); // the corkboard card under the pointer
  const [tapped, setTapped] = useState(0); // when it was tapped, on touch screens: a second tap opens the project
  const [listed, setListed] = useState(null); // or the one picked out in the list beside it
  const [pop, setPop] = useState(null);
  const [screen, setScreen] = useState({ app: null, text: '', targets: [] }); // what the computer shows, in words
  const screenKeys = useRef(null);
  const keyed = useRef(false);
  const [place, setPlace] = useState(-1);
  const [on, setOn] = useState(() => Object.fromEntries(Object.values(LAMPS).map((k) => [k, 1])));
  const [time, setTime] = useState('dusk');
  const [weather, setWeather] = useState('rain');
  const [audible, setAudible] = useState(false);
  const [music, setMusic] = useState(false);
  const [beat, setBeat] = useState(false);
  const [cooling, setCooling] = useState(true); // the air conditioner
  const [fanning, setFanning] = useState(true); // the fan on the desk
  const [hoops, setHoops] = useState({ streak: 0, best: 0 });
  const [game, setGame] = useState('penalties');
  const [photos, setPhotos] = useState([]); // places on the polaroids
  const [shuffling, setShuffling] = useState(false);

  const [debug, setDebug] = useState(false); // the lighting panel is a tool for me, so visitors do not get the button
  const [tuning, setTuning] = useState(false);
  const lightsButton = useRef(null);

  useEffect(() => { setDebug(process.env.NODE_ENV === 'development' || new URLSearchParams(window.location.search).has('debug')); }, []);

  const room = () => kept.current;
  const act = useRef({});

  /** Random gallery photos for the polaroids. If it fails, the ones already there stay. */
  const shuffle = useCallback(async () => {
    const r = kept.current;
    setShuffling(true);
    try {
      const reply = await fetch('/api/polaroids', { cache: 'no-store' });
      if (!reply.ok) throw new Error(`Photos: ${reply.status}`);
      await r.hangPhotos(await reply.json());
      if (kept.current === r) setPhotos(r.photos);
    } catch (e) { console.warn(e); }
    setShuffling(false);
  }, [kept]);

  // ---------------------------------------------------------------- the room itself
  useEffect(() => {
    let gone = false;
    const wide = window.matchMedia(SIDE_BY_SIDE);
    const arrange = () => { const { shift, drop } = layout(wide.matches); kept.current?.place(shift, drop); };
    const events = {
      onProgress: (p) => setProgress((old) => Math.max(old, p * 0.99)),
      onReady: () => { setProgress(1); kept.current.setClock(localTime(), localDay()); },
      onError: (e) => { console.error(e); setFailed(true); setCovered(false); },
      onFocus: (name) => { if (name === 'tv') setGame(kept.current.tv.name); setFocus(name); if (name !== 'globe') setPlace(-1); },
      onSound: (name) => sound.current?.play(name),
      onScreen: setScreen,
      onAim: (path) => act.current.aim(path),
      onHoop: (...news) => act.current.hoop(...news),
      onHover: (name, detail, at) => act.current.hover(name, detail, at),
      onPick: (name, detail, at) => act.current.pick(name, detail, at),
      onFrame: () => act.current.frame(),
    };
    (async () => {
      try {
        if (!kept.current) {
          const [{ default: ComicRoom }, { default: config }] = await Promise.all([import('../../ComicRoom/ComicRoom'), import('../../ComicRoom/room'), breathe()]);
          if (gone) return;
          kept.current ??= new ComicRoom(config, hourNow());
        }
        kept.current.attach(stage.current, events);
        if (process.env.NODE_ENV === 'development') window.__room = kept.current;
        arrange();
        if (kept.current.photos) setPhotos(kept.current.photos); else shuffle();
        const { goal } = kept.current;
        setTime(kept.current.hour);
        setOn(Object.fromEntries(Object.values(LAMPS).map((k) => [k, goal[k]])));
        setCooling(!!goal.ac);
        setFanning(!!goal.fan);
        const month = new Date().getMonth();
        if (!kept.current.weather) {
          const season = month === 11 || month === 0 ? 'snow' : 'rain'; // snow around the new year
          kept.current.weather = sunny(kept.current.hour) ? 'clear' : season;
          if (sunny(kept.current.hour)) kept.current.weatherBefore = season; // for the evening
        }
        const first = kept.current.weather;
        setWeather(first);
        kept.current.set({ rain: +(first === 'rain'), snow: +(first === 'snow') });
        Object.assign(kept.current.now, { rain: kept.current.goal.rain, snow: kept.current.goal.snow });
        act.current.follow();
      } catch (e) { events.onError(e); }
    })();
    wide.addEventListener('change', arrange);
    const minute = setInterval(() => { if (kept.current?.loaded) { kept.current.setClock(localTime(), localDay()); act.current.follow(); } }, 20000);
    return () => {
      gone = true;
      wide.removeEventListener('change', arrange);
      clearInterval(minute);
      sound.current?.dispose();
      sound.current = null;
      const r = kept.current;
      if (!r) return;
      r.play(false);
      if (r.lite) { r.dispose(); kept.current = null; } else r.detach(); // phones get their memory back
    };
  }, [kept, shuffle]);

  // ---------------------------------------------------------------- lights, weather, sound
  const toggleLamp = (key) => { const next = on[key] ? 0 : 1; setOn({ ...on, [key]: next }); room()?.set({ [key]: next }); sound.current?.play('click'); };
  const turnOn = (key) => { const lit = Object.fromEntries((GROUPS[key] || [key]).map((k) => [k, 1])); setOn((old) => ({ ...old, ...lit })); room()?.set(lit); };
  const groupsOn = { ...on, ...Object.fromEntries(Object.entries(GROUPS).map(([k, all]) => [k, +all.some((l) => on[l])])) };
  const closeTuning = () => { setTuning(false); lightsButton.current?.focus({ preventScroll: true }); };
  const chooseTime = async (next) => {
    const r = room(), before = r?.hour, now = r?.weather;
    if (!r || next === before) return;
    setTime(next);
    // Sunshine comes with a clear sky. The weather from before returns with the evening, unless it was changed by hand.
    if (sunny(next) && !sunny(before) && now !== 'clear') { chooseWeather('clear'); r.weatherBefore = now; }
    if (sunny(before) && !sunny(next) && r.weatherBefore) chooseWeather(r.weatherBefore);
    if (!(await r.setTime(next)) && kept.current === r && r.hour === next) { r.hour = before; setTime(before); }
  };
  /** Picked by hand, so the room stops following the clock, until the pick is what the clock says anyway. */
  const pickTime = (next) => { if (room()) room().picked = next !== hourNow(); chooseTime(next); };
  const chooseWeather = (w) => { if (room()) room().weatherBefore = null; setWeather(w); if (room()) room().weather = w; room()?.set({ rain: +(w === 'rain'), snow: +(w === 'snow') }); sound.current?.set({ weather: w }); };
  const tune = ({ audible: a = audible, music: m = music, beat: b = beat, cooling: c = cooling, fan: f = fanning }) => {
    if (a && !sound.current) sound.current = new Sound();
    sound.current?.set({ weather, music: m, drums: b, cooling: c, fan: f });
    if (a !== audible) { if (a) sound.current.start(); else sound.current.stop(); }
    setAudible(a); setMusic(m); setBeat(b); setCooling(c); setFanning(f);
    room()?.set({ ac: +c, fan: +f });
    room()?.play(a && m, a && b);
  };
  // Music needs sound, so starting a record also turns the sound on.
  const toggleMusic = () => tune(audible && music ? { music: false } : { audible: true, music: true });
  const toggleBeat = () => tune(audible && beat ? { beat: false } : { audible: true, beat: true });
  const toggleCooling = () => { tune(cooling ? { cooling: false } : { audible: true, cooling: true, music: audible && music, beat: audible && beat }); sound.current?.play('beep'); };
  const toggleFan = () => { tune(fanning ? { fan: false } : { audible: true, fan: true, music: audible && music, beat: audible && beat }); sound.current?.play('click'); };
  const toggleSound = () => tune(audible ? { audible: false } : { audible: true, music: true });

  useEffect(() => {
    const hush = () => { if (!sound.current || !audible) return; if (document.hidden) sound.current.stop(); else sound.current.start(); };
    document.addEventListener('visibilitychange', hush);
    return () => document.removeEventListener('visibilitychange', hush);
  }, [audible]);

  // ---------------------------------------------------------------- pointing and clicking
  const go = (name, from) => { if (name === 'hoop') setHoops((h) => ({ ...h, streak: 0 })); cameFrom.current = from || null; setHover(null); room()?.focus(name); };
  const leave = useCallback(() => kept.current?.leave(), [kept]);
  const visit = (i) => { setPlace(i); room()?.globe?.flyTo(i); room()?.wake(); };
  const play = (name) => { room()?.tv.choose(name); setGame(name); setTimeout(() => controls.current?.focus({ preventScroll: true })); }; // so the space bar plays the game instead of picking it again
  useEffect(() => { if (focus === 'mac') PAGES.forEach((page) => router.prefetch(page)); }, [focus, router]); // its buttons are not links, so nothing else fetches their pages early
  const openPage = (href) => { if (href.startsWith('/')) router.push(href); else window.open(href, '_blank', 'noopener,noreferrer'); };
  const openCard = (card) => { if (card) openPage(card.href); };
  const pressScreen = (id) => {
    const { mac } = room(), before = mac.app, href = mac.press(id);
    if (mac.app !== before) sound.current?.play(mac.app ? 'open' : 'close');
    if (href) openPage(href);
  };
  const note = listed || pointed;
  const noted = focus === 'board' && pinned.find((p) => p.key === note);
  const placeNote = (el) => { // under its card, overlapping it a little when there is no room below, or above it when even that is too low
    noteBox.current = el;
    const r = room(), card = el && r?.cardEdges(note);
    if (!card) return;
    const { w, h } = r.size, width = Math.min(Math.max(card.right - card.left, 270), 300, w - 24);
    el.style.width = `${width}px`;
    const x = Math.min(Math.max((card.left + card.right - width) / 2, 12), w - width - 12);
    const panel = el.parentElement.querySelector('.room-panel'), beside = panel.offsetTop < card.top; // on narrow screens the panel is at the bottom
    const tall = el.offsetHeight, y = Math.min(card.bottom + 8, (beside ? h : panel.offsetTop) - 12 - tall);
    el.style.transform = `translate(${x}px, ${y < card.bottom - (card.bottom - card.top) / 3 ? card.top - tall - 12 : y}px)`;
  };
  useEffect(() => { setPointed(null); setListed(null); }, [focus]);
  const say = (text, at) => { setPop({ text, at, key: Date.now() }); };

  act.current = {
    follow: () => { if (room() && !room().picked) chooseTime(hourNow()); },
    aim: (path) => {
      [...(dots.current?.children || [])].forEach((el, i) => {
        const p = path?.[i];
        el.style.opacity = p ? 1 : 0;
        if (p) el.style.transform = `translate(${p.x}px, ${p.y}px) scale(${1 - i * 0.06})`;
      });
    },
    hoop: (what, { touched, streak, best }, at) => {
      sound.current?.play({ floor: 'dribble', in: 'swish' }[what] || what);
      if (what !== 'in' && what !== 'miss') return;
      setHoops({ streak, best });
      say(what === 'in' ? { rim: 'it dropped in!', board: 'off the board!' }[touched] || 'swish!' : { rim: 'off the rim', board: 'so close' }[touched] || 'airball', at);
    },
    hover: (name, detail, at) => {
      const text = !name ? null : name === 'clock' || name === 'alarm' ? `${spokenTime()} in ${currentDetails.cityLong}` : name === 'pin' ? places[detail]?.name : name === 'screen' ? null : name === 'game' ? GAMES[game].action : name === 'ac' ? `${LABELS.ac}: ${cooling ? 'on' : 'off'}` : name === 'fan' ? `${LABELS.fan}: ${fanning ? 'on' : 'off'}` : MEDALS[name] ? <><b>Highest mark in the world</b>{MEDALS[name]}</> : LABELS[name]; // cards have their own note
      setPointed(name === 'card' ? detail : null);
      setTapped(0);
      setHover(text || null);
      if (text && tip.current && at) tip.current.style.transform = `translate(${Math.max(0, Math.min(at.x, room().size.w - (MEDALS[name] ? 250 : String(text).length * 8 + 48)))}px, ${at.y}px)`; // stays on the page
    },
    pick: (name, detail, at) => {
      if (name === 'screen') { if (detail) pressScreen(detail); return; }
      if (name === 'card' && at?.touch && note !== detail) { setPointed(detail); setListed(null); setTapped(Date.now()); return; }
      if (name === 'card') { openCard(pinned.find((p) => p.key === detail)); return; }
      if (name === 'pigeon') { if (room().pigeon.scare()) { sound.current?.play('coo'); say('coo!', at); } return; }
      if (name === 'tuktuk') { sound.current?.play('horn'); say('toot toot!', at); return; }
      if (name === 'circuit') { sound.current?.play('click'); room().tinker(); return; }
      if (name === 'pin') { if (detail !== 'ball') visit(detail); return; }
      if (LAMPS[name]) { toggleLamp(LAMPS[name]); return; }
      if (name === 'cat') { room().pet(); sound.current?.play('purr'); say('purrrr', at); return; }
      if (name === 'ball') { room().kick(); sound.current?.play('ball'); return; }
      if (name === 'boombox') { toggleBeat(); say(audible && beat ? 'click' : 'boom bap', at); return; }
      if (name === 'clock') { say(`${spokenTime()} in ${currentDetails.cityLong}`, at); return; }
      if (name === 'game') { room().tv.tap(...detail); return; }
      if (name === 'ac') { toggleCooling(); setHover(`${LABELS.ac}: ${cooling ? 'off' : 'on'}`); return; }
      if (name === 'fan') { toggleFan(); setHover(`${LABELS.fan}: ${fanning ? 'off' : 'on'}`); return; }
      if (MEDALS[name]) { act.current.hover(name, detail, at); return; } // for touch screens, which cannot hover
      if (name === 'alarm') { room().ring(); sound.current?.play('ring'); say('brrring!', at); return; }
      if (name === 'cube') { say('one day...', at); return; }
      if (name === 'penny') { say('kickflip?', at); return; }
      if (name === 'jet') { say('now boarding!', at); return; }
      if (name === 'hoopball') { go('hoop'); return; }
      if (name === 'ps2') { go('tv'); return; }
      if (STOPS[name]) go(name);
    },
    frame: () => {
      const r = room();
      if (r.fan) sound.current?.face(r.fan.facing);
      if (!focus) for (const [name, el] of Object.entries(markers.current)) {
        if (!el) continue;
        const m = r.marker(name);
        if (m) { el.style.transform = `translate(${m.x}px, ${m.y}px)`; el.dataset.hidden = !m.visible; }
      }
      if (pinLabel.current && place >= 0 && r.globe) {
        const { point, visible } = r.globe.locate(place, r.camera), p = r.project(point);
        pinLabel.current.style.transform = `translate(${p.x}px, ${p.y}px)`;
        pinLabel.current.dataset.hidden = !visible;
      }
      if (noteBox.current) placeNote(noteBox.current);
    },
  };

  useEffect(() => {
    if (!focus) { cameFrom.current?.focus({ preventScroll: true }); cameFrom.current = null; return undefined; }
    const playing = focus === 'tv' || focus === 'hoop';
    (playing ? controls : back).current?.focus({ preventScroll: true });
    // Arrow keys steer and space presses the game's button, unless another button is selected.
    const ours = (e) => playing && e.key === ' ' && (!e.target.closest?.('a, button') || e.target.closest('.room-controls'));
    const key = (e) => {
      if (e.key === 'Escape') { if (focus === 'mac' && kept.current.mac.app) { kept.current.mac.close(); sound.current?.play('close'); } else leave(); return; }
      if (!playing || e.metaKey || e.ctrlKey || e.altKey) return;
      const { tv } = kept.current, way = ARROWS[e.key.length === 1 ? e.key.toLowerCase() : e.key];
      if (!way && !(ours(e) && !e.target.dataset?.way)) return;
      e.preventDefault();
      if (focus === 'hoop' && way) { kept.current.aim(AIM[way][1], AIM[way][2]); return; }
      if (e.repeat) return;
      if (focus === 'hoop') { kept.current.shoot(); return; }
      if (way && GAMES[tv.name].keys) tv.steer(way); else if (!way || way === 'up') tv.press();
    };
    const lift = (e) => { if (ours(e) && !e.target.dataset?.way) e.preventDefault(); }; // or the button would count the same press again
    window.addEventListener('keydown', key);
    window.addEventListener('keyup', lift);
    return () => { window.removeEventListener('keydown', key); window.removeEventListener('keyup', lift); };
  }, [focus, leave, kept]);

  useEffect(() => { // the button just used may be gone, so go to the first one in the window, or its icon
    if (!keyed.current) return;
    keyed.current = false;
    const keys = [...(screenKeys.current?.querySelectorAll('button') || [])];
    if (!keys.includes(document.activeElement)) (keys[6] || keys[0])?.focus({ preventScroll: true });
  }, [screen]);

  useEffect(() => {
    if (!pop) return undefined;
    const t = setTimeout(() => setPop(null), 1500);
    return () => clearTimeout(t);
  }, [pop]);

  const reveal = useCallback(() => { setCovered(false); kept.current?.uncover(); }, [kept]);
  const forget = useCallback(() => setSketching(false), []);
  const [, timeName, TimeIcon] = TIMES.find(([k]) => k === time);
  const nextTime = TIMES[(TIMES.findIndex(([k]) => k === time) + 1) % TIMES.length];
  const WeatherIcon = WEATHER.find(([k]) => k === weather)[2];
  const nextWeather = WEATHER[(WEATHER.findIndex(([k]) => k === weather) + 1) % WEATHER.length];

  return (
    <div className={`room ${focus ? `room-close room-${focus}` : ''} ${covered ? 'room-covered' : ''}`}>
      <div ref={stage} className="room-stage" role="img" aria-label="3D comic-style bedroom: a bed under a wide window with a tree, a house with glowing windows and the lights of a city outside, a desk with an old Macintosh, a small fan with paper strips and a half-built circuit, a globe at the foot of the bed, a corkboard of projects with two medals beside it, a wall calendar, walls of books with a lava lamp, an old television with a game console, film and travel posters, a skylight, plants and a sleeping cat." />
      {failed && <img className="room-still" src="/room-cozy/still.webp" alt="" />}

      <div className="room-intro" aria-hidden={focus ? 'true' : undefined}>
        <h1 className="room-name"><span>Saad </span><span>Sifar</span></h1>
        <p className="room-line">AI researcher and computer science student at NYU Abu Dhabi.</p>
        {!failed && (
          <div className="room-hint">
            <p>This is my room. Drag to look around and try things out.</p>
            {covered && <p className="room-caption room-loading" role="status" aria-label="Loading the room"><span aria-hidden="true">Sketching the room <b ref={percent}>0%</b></span></p>}
          </div>
        )}
      </div>
      <div className="room-cta">
        <Link className="room-more" href="/projects">See my projects</Link>
        <Link href="/contact">Get in touch</Link>
      </div>

      {!failed && (
        <div className="room-markers" hidden={!!focus || covered}>
          {Object.entries(STOPS).map(([name, label]) => (
            <button key={name} ref={(el) => { markers.current[name] = el; }} type="button" className="room-marker" data-hidden="true" onClick={(e) => go(name, e.currentTarget)}>
              <span className="room-marker-dot" /><span className="room-caption">{label}</span>
            </button>
          ))}
        </div>
      )}

      <div ref={tip} className="room-tip" aria-hidden="true">{hover && <span className="room-caption">{hover}</span>}</div>
      {pop && <div key={pop.key} className="room-pop" role="status" style={{ left: pop.at?.x, top: pop.at?.y }}>{pop.text}</div>}

      {focus && (
        <>
          <button ref={back} type="button" className="room-back" onClick={leave}><Back />Back to the room</button>
          <div className="room-panel" data-spot={focus} role="group" aria-label={STOPS[focus]}>
            {focus === 'mac' && (<>
              {!screen.app && <p>Pick an icon on the screen to open it.</p>}
              {/* the screen is a picture, so the keyboard and screen readers get the same buttons here */}
              <div ref={screenKeys} className="room-keys" role="group" aria-label="On the screen">
                <span role="status">{screen.text}</span>
                {screen.targets.map(({ id, say, href }) => <button key={id} type="button" role={href ? 'link' : undefined} onFocus={() => { room()?.mac.highlight(id); room()?.wake(); }} onBlur={() => { room()?.mac.highlight(null); room()?.wake(); }} onClick={() => { keyed.current = true; sound.current?.play('tap'); pressScreen(id); }}>{say}</button>)}
              </div>
            </>)}
            {focus === 'globe' && (<>
              <p>Places I have been. Drag the globe or pick a city.</p>
              <div className="room-row room-places">{places.map((p, i) => <button key={p.name} type="button" aria-pressed={i === place} onClick={() => visit(i)}>{p.name}</button>)}</div>
              <Link className="room-more" href="/photos">See the photos</Link>
            </>)}
            {focus === 'tv' && (<>
              <p>{GAMES[game].how}</p>
              <div className="room-row room-controls">
                {GAMES[game].keys
                  ? GAMES[game].keys.map(([way, label], i) => <button key={way} ref={i ? undefined : controls} type="button" data-way={way} onClick={() => room()?.tv.steer(way)}>{label}</button>)
                  : <button ref={controls} type="button" className="room-more" onClick={() => room()?.tv.press()}>{GAMES[game].action}</button>}
              </div>
              <div className="room-row">{Object.entries(GAMES).map(([k, { name }]) => <button key={k} type="button" aria-pressed={k === game} onClick={() => play(k)}>{name}</button>)}</div>
            </>)}
            {focus === 'hoop' && (<>
              <p>Drag to line up the shot, then let go. {hoops.best > 0 && <span className="room-score">Streak {hoops.streak}, best {hoops.best}</span>}</p>
              <div className="room-row room-controls">
                {Object.entries(AIM).map(([way, [label, side, power]]) => <button key={way} type="button" data-way={way} onClick={() => room()?.aim(side, power)}>{label}</button>)}
                <button ref={controls} type="button" className="room-more" onClick={() => room()?.shoot()}>Throw</button>
              </div>
            </>)}
            {(focus === 'window' || focus === 'skylight') && (
              <>
                <div className="room-row">
                  {TIMES.map(([k, label, Icon]) => <button key={k} type="button" aria-pressed={k === time} onClick={() => pickTime(k)}><Icon />{SHORT[k] || label}</button>)}
                </div>
                <div className="room-row">
                  {WEATHER.map(([k, label, Icon]) => <button key={k} type="button" aria-pressed={k === weather} onClick={() => chooseWeather(k)}><Icon />{label}</button>)}
                  {focus === 'window' && <button type="button" aria-pressed={cooling} onClick={toggleCooling}>A/C</button>}
                </div>
              </>
            )}
            {focus === 'turntable' && (
              <div className="room-row">
                <button type="button" aria-pressed={audible && music} onClick={toggleMusic}>{audible && music ? 'Stop the record' : 'Play the record'}</button>
                <button type="button" aria-pressed={audible && beat} onClick={toggleBeat}>Add a beat</button>
              </div>
            )}
            {focus === 'polaroids' && (<>
              <p aria-live="polite">{photos.length ? `Random photos from my gallery: ${photos.slice(0, -1).join(', ')} and ${photos[photos.length - 1]}.` : 'Photos from my trips.'}</p>
              <div className="room-row"><button type="button" onClick={shuffle} aria-disabled={shuffling}>{shuffling ? 'Shuffling' : 'Shuffle'}</button><Link className="room-more" href="/photos">See the gallery</Link></div>
            </>)}
            {focus === 'board' && (<>
              <p>Things I have built. Pick a card to read about it.</p>
              <div className="room-row room-places">
                {pinned.map((p) => {
                  const describe = { onPointerEnter: (e) => { if (e.pointerType === 'mouse') setListed(p.key); }, onPointerLeave: () => setListed(null), onFocus: () => setListed(p.key), onBlur: () => setListed(null), 'aria-describedby': note === p.key ? 'room-note' : undefined };
                  return p.href.startsWith('/') ? <Link key={p.key} href={p.href} {...describe}>{p.name}</Link> : <a key={p.key} href={p.href} target="_blank" rel="noreferrer" {...describe}>{p.name}</a>;
                })}
                <Link className="room-more" href="/projects">All projects</Link>
              </div>
            </>)}
            {focus === 'cities' && (<><p>Cities I have photographed.</p><Link className="room-more" href="/photos">Open the gallery</Link></>)}
          </div>
          {focus === 'hoop' && <div ref={dots} className="room-aim" aria-hidden="true">{Array.from({ length: 9 }, (_, i) => <i key={i} />)}</div>}
          {noted && <div key={noted.key} ref={placeNote} id="room-note" className="room-note" role="tooltip">
            {tapped && !listed
              ? <button type="button" className="room-caption" onClick={() => { if (Date.now() - tapped > 400) openCard(noted); }}><b>{noted.name}</b>{noted.about}<i>Tap again to open</i></button> // not on the tap that brought it up
              : <div className="room-caption"><b>{noted.name}</b>{noted.about}</div>}
          </div>}
          {focus === 'globe' && place >= 0 && <div ref={pinLabel} className="room-pin" aria-hidden="true"><span className="room-caption">{places[place].name}, {places[place].country}</span></div>}
        </>
      )}

      {!failed && (
        <div className="room-tools" role="group" aria-label="Room settings">
          <button type="button" aria-pressed={audible} onClick={toggleSound}>{audible ? <SoundOn /> : <SoundOff />}<span>{audible ? 'Sound on' : 'Sound off'}</span></button>
          <button type="button" aria-label={`Weather: ${weather}. Change to ${nextWeather[1].toLowerCase()}`} onClick={() => chooseWeather(nextWeather[0])}><WeatherIcon /><span>{weather === 'clear' ? 'Clear' : weather === 'rain' ? 'Rain' : 'Snow'}</span></button>
          <button type="button" aria-label={`${timeName}. Change to ${nextTime[1].toLowerCase()}`} onClick={() => pickTime(nextTime[0])}><TimeIcon /><span>{SHORT[time] || timeName}</span></button>
          {debug && <button ref={lightsButton} type="button" className="room-lights-button" aria-expanded={tuning} aria-label="Lighting panel" onClick={() => setTuning(!tuning)}><Sliders /><span>Lighting</span></button>}
        </div>
      )}
      {tuning && !covered && room()?.loaded && <LightPanel room={room()} time={time} on={groupsOn} turnOn={turnOn} onClose={closeTuning} />}
      <Footer>engineering • research • design</Footer>
      {sketching && !failed && <LoadingScreen progress={progress} percent={percent} onReveal={reveal} onDone={forget} />}
    </div>
  );
}
