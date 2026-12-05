import test from 'node:test';
import assert from 'node:assert/strict';
import { buildFourCharts, checkBirth, faganAtJ2000, summarize } from '../src/four-charts.mjs';
import { findPlace } from '../src/place-lookup.mjs';

// Vernal equinox 2000: 2000-03-20 07:35 UTC, the Sun at 0° Aries tropical.
const equinox = { date: '2000-03-20', time: '07:35', zone: 'UTC' };

test('Evolution uses Fagan-Bradley at the Swiss Ephemeris value (24.7403° at J2000)', () => {
  assert.ok(Math.abs(faganAtJ2000() - 24.7403) < 0.001, String(faganAtJ2000()));
  const r = buildFourCharts(equinox);
  assert.equal(r.charts.Evolution.system, 'Sidereal (Fagan-Bradley)');
  assert.equal(r.ayanamsa.name, 'Fagan-Bradley');
});

test('the four charts map to the confirmed dimensions', () => {
  const r = buildFourCharts(equinox);
  assert.deepEqual(Object.keys(r.charts).sort(), ['Being', 'Design', 'Evolution', 'Movement']);
  assert.match(r.charts.Movement.system, /mean node/);
  assert.match(r.charts.Design.system, /true node/);
  assert.equal(r.charts.Being.system, 'Tropical');
  for (const c of Object.values(r.charts)) { assert.equal(c.personality.length, 13); assert.equal(c.design.length, 13); assert.equal(c.personality[0].body, 'Sun'); }
});

test('hand-worked check: equinox Sun is gate 25 line 2 tropical and gate 55 line 6 on Fagan', () => {
  // 0° Aries: (360-302)/5.625 = 10.31 → wheel[10] = 25, line 2. Fagan: 360-24.74 = 335.26 → wheel[5] = 55, line 6.
  const r = buildFourCharts(equinox);
  assert.deepEqual([r.charts.Being.personality[0].gate, r.charts.Being.personality[0].line], [25, 2]);
  assert.deepEqual([r.charts.Evolution.personality[0].gate, r.charts.Evolution.personality[0].line], [55, 6]);
  assert.match(summarize(r).Being, /Sun 25\.2/);
});

test('birth time is read in the birth place time zone', () => {
  const la = buildFourCharts({ date: '1990-06-15', time: '08:00', zone: 'America/Los_Angeles' });
  assert.equal(la.utc, '1990-06-15T15:00:00.000Z');
  const utc = buildFourCharts({ date: '1990-06-15', time: '15:00', zone: 'UTC' });
  assert.deepEqual(la.charts.Evolution.personality, utc.charts.Evolution.personality);
});

test('bad birth data is refused', () => {
  assert.throws(() => checkBirth({ date: '15/06/1990' }), RangeError);
  assert.throws(() => checkBirth({ date: '1990-06-15', time: '25:00' }), RangeError);
  assert.throws(() => checkBirth({ date: '1990-06-15', zone: 'Mars/Olympus' }), RangeError);
});

test('place lookup finds the time zone offline', () => {
  assert.equal(findPlace('Los Angeles')[0].zone, 'America/Los_Angeles');
  assert.equal(findPlace('lagos')[0].zone, 'Africa/Lagos');
  assert.equal(findPlace('São Paulo')[0].zone, 'America/Sao_Paulo');
  assert.deepEqual(findPlace(''), []);
  assert.ok(findPlace('Atlantis').length === 0);
});
