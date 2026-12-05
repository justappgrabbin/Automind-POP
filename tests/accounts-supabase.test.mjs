import test from 'node:test';
import assert from 'node:assert/strict';
import { createPersonalRecord } from '../src/personal-core.mjs';
import { signUp } from '../src/signup-core.mjs';
import { requestSignInCode, verifySignInCode, joinNetwork, accountRows } from '../src/accounts-supabase.mjs';

const opts = { url: 'https://example-ref.supabase.co', anonKey: 'publishable-test-key', fetchImpl: () => { throw new Error('no network in a dry run'); } };
const record = signUp(createPersonalRecord(), { displayName: 'Sky Rivers', birth: { date: '1990-06-15', time: '08:00', location: 'Los Angeles', timezone: 'America/Los_Angeles' }, goals: ['Launch my studio'] });
const session = { access_token: 'user-jwt', user: { id: '00000000-0000-4000-8000-000000000001' } };

test('without live, nothing is sent: every step returns the request it would make', async () => {
  const code = await requestSignInCode(opts, 'sky@example.com');
  assert.equal(code.planned, true); assert.equal(code.request.path, '/auth/v1/otp');
  const verify = await verifySignInCode(opts, 'sky@example.com', '123456');
  assert.equal(verify.planned, true); assert.equal(verify.request.body.type, 'email');
  const joined = await joinNetwork(opts, record, { session, workspaceId: 'ws-1' });
  assert.equal(joined.participant.planned, true); assert.equal(joined.card.planned, true);
  assert.match(joined.participant.request.path, /synthia_sync_participants\?on_conflict=auth_user_id/);
});

test('only the shareable layer is written: no birth data, no goals', () => {
  const rows = accountRows(record, { authUserId: session.user.id, workspaceId: 'ws-1' });
  const text = JSON.stringify(rows);
  for (const secret of ['1990', '08:00', 'Los Angeles', 'Launch my studio']) assert.equal(text.includes(secret), false, secret);
  assert.equal(rows.participant.participant_kind, 'human');
  assert.equal(rows.card.handle, 'sky-rivers');
  assert.equal(rows.participant.metadata.charts.Evolution, 'Sidereal (Fagan-Bradley)');
});

test('live mode sends exactly the planned requests and reports failures', async () => {
  const sent = [];
  const fetchImpl = async (url, init) => { sent.push({ url, init }); return { ok: true, status: 201, text: async () => '[{"ok":true}]' }; };
  await joinNetwork({ ...opts, fetchImpl }, record, { session, workspaceId: 'ws-1', live: true });
  assert.equal(sent.length, 2);
  assert.equal(sent[0].init.headers.authorization, 'Bearer user-jwt');
  assert.equal(JSON.parse(sent[0].init.body).auth_user_id, session.user.id);
  const failing = async () => ({ ok: false, status: 400, text: async () => '{"message":"no unique constraint"}' });
  await assert.rejects(joinNetwork({ ...opts, fetchImpl: failing }, record, { session, workspaceId: 'ws-1', live: true }), /no unique constraint/);
});

test('refuses bad config, bad codes and joining before sign-in or sign-up', async () => {
  assert.throws(() => requestSignInCode({ ...opts, url: 'http://evil.example' }, 'sky@example.com'), TypeError);
  assert.throws(() => verifySignInCode(opts, 'sky@example.com', 'abc'), TypeError);
  await assert.rejects(joinNetwork(opts, record, { session: null, workspaceId: 'ws-1' }), /Sign in first/);
  await assert.rejects(joinNetwork(opts, createPersonalRecord(), { session, workspaceId: 'ws-1' }), /Sign up first/);
});
