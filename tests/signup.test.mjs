import test from 'node:test';
import assert from 'node:assert/strict';
import { createPersonalRecord, validateRecord } from '../src/personal-core.mjs';
import { signUp, isSignedUp, updateResonance, shareableLayer } from '../src/signup-core.mjs';

const birth = { date: '1990-06-15', time: '08:00', location: 'Los Angeles', timezone: 'America/Los_Angeles' };

test('sign-up writes the synthai2 profile shape into the personal record', () => {
  const r = signUp(createPersonalRecord(), { displayName: 'Sky', birth, goals: ['Launch my studio', ' ', 'Find two collaborators'] });
  validateRecord(r);
  assert.ok(isSignedUp(r));
  assert.equal(r.displayName, 'Sky');
  const p = r.birthProfile;
  for (const key of ['id', 'birthData', 'fieldAssignments', 'resonanceHistory', 'preferences', 'createdAt', 'updatedAt']) assert.ok(key in p, key);
  assert.deepEqual(p.birthData, { date: '1990-06-15', time: '08:00', location: 'Los Angeles', latitude: null, longitude: null, timezone: 'America/Los_Angeles' });
  assert.equal(p.fieldAssignments.Evolution.chart, 'Sidereal (Fagan-Bradley)');
  assert.equal(p.fieldAssignments.Movement.chart, 'Draconic (mean node)');
  assert.deepEqual(r.goals.map(g => g.text), ['Launch my studio', 'Find two collaborators']);
});

test('signing up again keeps the id, old goals and resonance, and skips repeated goals', () => {
  let r = signUp(createPersonalRecord(), { birth, goals: ['Launch my studio'] });
  r = updateResonance(r, 'Being', 1);
  const again = signUp(r, { birth: { ...birth, time: '09:30' }, goals: ['launch my studio', 'Teach a class'] });
  assert.equal(again.birthProfile.id, r.birthProfile.id);
  assert.equal(again.birthProfile.birthData.time, '09:30');
  assert.equal(again.birthProfile.resonanceHistory.Being, 0.5 * 0.8 + 1 * 0.2);
  assert.deepEqual(again.goals.map(g => g.text), ['Launch my studio', 'Teach a class']);
});

test('bad birth data is refused and the record is untouched', () => {
  const r = createPersonalRecord();
  assert.throws(() => signUp(r, { birth: { ...birth, timezone: 'Nowhere/Land' } }), RangeError);
  assert.equal(r.birthProfile, undefined);
});

test('the shareable layer never carries birth data, and goals only when the person allows it', () => {
  const r = signUp(createPersonalRecord(), { displayName: 'Sky', birth, goals: ['Launch my studio'] });
  const s = shareableLayer(r);
  assert.equal(JSON.stringify(s).includes('1990'), false);
  assert.equal(JSON.stringify(s).includes('Los Angeles'), false);
  assert.deepEqual(s.goals, []);
  assert.equal(shareableLayer(r, { shareGoals: true }).goals.length, 1);
});
