// Sign-up, glued from synthai2 (client/src/lib/userProfileService.ts: id, birthData, fieldAssignments,
// resonanceHistory with its 80/20 blend, preferences, createdAt/updatedAt) into AutoMind's own personal record
// (personal-core.mjs), so the person has one record, one consent switch and one export.
// synthai2's FIELD_CHART_MAPPING used the old nine field names; here it is the four confirmed charts.
import { validateRecord, addGoal } from './personal-core.mjs';
import { checkBirth, DIMENSION_CHART } from './four-charts.mjs';

export const DIMENSIONS = Object.freeze(['Movement', 'Design', 'Being', 'Evolution']);

const newId = () => globalThis.crypto?.randomUUID?.() ?? 'p-' + Date.now().toString(36) + Math.random().toString(36).slice(2, 8);

export function createBirthProfile(birth, existing = null) {
  const { date, time, zone } = checkBirth({ date: birth?.date, time: birth?.time, zone: birth?.timezone ?? birth?.zone });
  const location = typeof birth?.location === 'string' ? birth.location.trim() : '';
  const now = new Date().toISOString();
  return {
    schema: 'automind.birth-profile.v1',
    id: existing?.id ?? newId(),
    birthData: { date, time, location, latitude: null, longitude: null, timezone: zone },
    fieldAssignments: Object.fromEntries(DIMENSIONS.map(d => [d, { chart: DIMENSION_CHART[d] }])),
    resonanceHistory: existing?.resonanceHistory ?? Object.fromEntries(DIMENSIONS.map(d => [d, 0.5])),
    preferences: {
      autoActivatePrograms: existing?.preferences?.autoActivatePrograms ?? true,
      notificationsEnabled: existing?.preferences?.notificationsEnabled ?? true,
      defaultView: existing?.preferences?.defaultView ?? 'simple',
    },
    createdAt: existing?.createdAt ?? now,
    updatedAt: now,
  };
}

// Sign up (or update): name, birth data and any goals, written into the personal record. Goals already there stay.
export function signUp(record, { displayName = '', birth, goals = [] } = {}) {
  validateRecord(record);
  if (typeof displayName !== 'string') throw new TypeError('Name must be text');
  if (!Array.isArray(goals) || !goals.every(g => typeof g === 'string')) throw new TypeError('Goals must be a list of text');
  let next = structuredClone(record);
  if (displayName.trim()) next.displayName = displayName.trim();
  next.birthProfile = createBirthProfile(birth, record.birthProfile ?? null);
  const have = new Set(next.goals.map(g => g.text.toLowerCase()));
  for (const text of goals.map(g => g.trim()).filter(Boolean)) {
    if (have.has(text.toLowerCase())) continue;
    next = addGoal(next, text); have.add(text.toLowerCase());
  }
  next.updatedAt = new Date().toISOString();
  return next;
}

export const isSignedUp = record => Boolean(record?.birthProfile?.birthData?.date);

// synthai2's running average, kept as it was: 80% what was there, 20% the new value.
export function updateResonance(record, dimension, value) {
  validateRecord(record);
  if (!DIMENSIONS.includes(dimension)) throw new RangeError('Unknown dimension');
  if (typeof value !== 'number' || value < 0 || value > 1) throw new RangeError('Resonance must be in [0,1]');
  if (!record.birthProfile) throw new Error('Sign up first');
  const next = structuredClone(record), h = next.birthProfile.resonanceHistory;
  h[dimension] = (h[dimension] ?? 0.5) * 0.8 + value * 0.2;
  next.birthProfile.updatedAt = next.updatedAt = new Date().toISOString();
  return next;
}

// What an account may share with the network. Birth date, time and place never leave the device,
// and goals stay private unless the person turns on sharing them.
export function shareableLayer(record, { shareGoals = false } = {}) {
  validateRecord(record);
  return {
    handle: record.displayName || null,
    profileId: record.birthProfile?.id ?? null,
    charts: record.birthProfile ? { ...DIMENSION_CHART } : null,
    goals: shareGoals ? record.goals.map(g => ({ text: g.text, status: g.status })) : [],
  };
}
