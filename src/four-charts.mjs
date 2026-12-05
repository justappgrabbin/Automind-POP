// Four charts from birth data, glued in from v64 (vendor/v64-charts, copied unchanged).
// Movement = Draconic mean node, Design = Draconic true node, Being = Tropical, Evolution = Sidereal Fagan-Bradley.
// Runs the same in Node (runtime capability) and in the browser (offline sign-up page). No network.
import { fourCharts, AYANAMSA, fagan } from '../vendor/v64-charts/charts.js';
import { BODIES } from '../vendor/v64-charts/address.js';

export const fourChartsCapability = 'four_charts';
export const fourChartsProvider = 'v64:charts.js';
export const DIMENSION_CHART = Object.freeze({
  Movement: 'Draconic (mean node)',
  Design: 'Draconic (true node)',
  Being: 'Tropical',
  Evolution: 'Sidereal (Fagan-Bradley)',
});

export function isTimeZone(zone) {
  if (typeof zone !== 'string' || !zone) return false;
  try { new Intl.DateTimeFormat('en-US', { timeZone: zone }); return true; } catch { return false; }
}

export function checkBirth(input) {
  const { date, time = '12:00', zone = 'UTC' } = input ?? {};
  if (typeof date !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(date) || !Number.isFinite(Date.parse(date + 'T00:00:00Z'))) {
    throw new RangeError('Expected birth date as YYYY-MM-DD');
  }
  if (typeof time !== 'string' || !/^([01]\d|2[0-3]):[0-5]\d$/.test(time)) throw new RangeError('Expected birth time as HH:MM');
  if (!isTimeZone(zone)) throw new RangeError('Unknown time zone: ' + zone);
  return { date, time, zone };
}

// The ayanamsa actually used at a moment, so a reader can see it is Fagan-Bradley.
export const faganAtJ2000 = () => fagan({ tt: 0 });

export function buildFourCharts(input) {
  const birth = checkBirth(input);
  if (AYANAMSA.use !== 'fagan') throw new Error('Evolution must use Fagan-Bradley');
  const raw = fourCharts(birth);
  const charts = {};
  for (const [dimension, chart] of Object.entries(raw.charts)) {
    const side = (from) => chart.addresses.slice(from, from + BODIES.length).map((a, i) => ({ body: BODIES[i], ...a }));
    charts[dimension] = { system: chart.system, personality: side(0), design: side(BODIES.length) };
  }
  return {
    birth,
    utc: raw.utc,
    designUtc: raw.designUtc,
    ayanamsa: { name: 'Fagan-Bradley', degreesAtJ2000: faganAtJ2000() },
    mapping: DIMENSION_CHART,
    charts,
  };
}

// A short line per chart: the Personality Sun and the Design Sun as gate.line.
export function summarize(result) {
  return Object.fromEntries(Object.entries(result.charts).map(([d, c]) =>
    [d, `${c.system}: Sun ${c.personality[0].gate}.${c.personality[0].line} / Design Sun ${c.design[0].gate}.${c.design[0].line}`]));
}
