import currentDetails from '../../data/currentDetails';

const { timeZone, latitude, longitude } = currentDetails;
const rad = Math.PI / 180;

/** Hours since midnight where I live, wherever the visitor is. */
export const localTime = (date = new Date()) => {
  const [h, m] = new Intl.DateTimeFormat('en-GB', { timeZone, hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).format(date).split(':').map(Number);
  return h + m / 60;
};

/** The date where I live, months counted from 0. */
export const localDay = (date = new Date()) => {
  const [year, month, day] = new Intl.DateTimeFormat('en-CA', { timeZone, year: 'numeric', month: '2-digit', day: '2-digit' }).format(date).split('-').map(Number);
  return { year, month: month - 1, day };
};

/** Sunrise and sunset in the same hours, right to a few minutes. */
export const sunTimes = (date = new Date()) => {
  const day = (date - Date.UTC(date.getUTCFullYear(), 0, 0)) / 864e5, b = (2 * Math.PI * (day - 81)) / 365;
  const tilt = -23.44 * rad * Math.cos((2 * Math.PI * (day + 10)) / 365.25), early = 9.87 * Math.sin(2 * b) - 7.53 * Math.cos(b) - 1.5 * Math.sin(b); // minutes the sun is ahead of the clock
  const half = Math.acos((Math.sin(-0.833 * rad) - Math.sin(latitude * rad) * Math.sin(tilt)) / (Math.cos(latitude * rad) * Math.cos(tilt))) / rad / 15;
  const ahead = Math.round((localTime(date) - (date.getUTCHours() + date.getUTCMinutes() / 60)) * 4) / 4, noon = (12 - longitude / 15 - early / 60 + ahead + 24) % 24;
  return { rise: noon - half, set: noon + half };
};

/** Which light the room should be in now. */
export const hourNow = (date = new Date()) => {
  const t = localTime(date), { rise, set } = sunTimes(date);
  if (t < rise - 0.67 || t >= set + 1.25) return 'night';
  if (t < rise + 3) return 'dawn';
  if (t < set - 3) return 'day';
  return t < set - 0.5 ? 'late' : 'dusk';
};
