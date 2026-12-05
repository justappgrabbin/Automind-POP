// Accounts on the existing Supabase project "SynthAi Foundry Official", glued Nov 26.
// Sign-in is Supabase Auth with an emailed code (no passwords). An account links to a participant row
// (synthia_sync_participants, kind "human") and a public card (ynv_users), both keyed by auth_user_id,
// which docs/accounts/accounts_migration_DRAFT.sql adds. That migration is NOT applied.
//
// Nothing here writes unless the caller passes { live: true }. Without it every write comes back as the exact
// request it would send, so the plan can be shown and approved first. Only the shareable layer leaves the device:
// birth date, time and place are never sent.
import { shareableLayer } from './signup-core.mjs';

export const NETWORK_WORKSPACE_KEY = 'resonance-network';

function config({ url, anonKey, fetchImpl = globalThis.fetch } = {}) {
  if (typeof url !== 'string' || !/^https:\/\/[a-z0-9-]+\.supabase\.co$/.test(url)) throw new TypeError('Expected the project URL, https://<ref>.supabase.co');
  if (typeof anonKey !== 'string' || !anonKey) throw new TypeError('Expected the publishable (anon) key');
  return { url, anonKey, fetchImpl };
}

async function send(cfg, req, live) {
  if (!live) return { planned: true, request: req };
  const res = await cfg.fetchImpl(cfg.url + req.path, { method: req.method, headers: req.headers, body: req.body === undefined ? undefined : JSON.stringify(req.body) });
  const text = await res.text(); const body = text ? JSON.parse(text) : null;
  if (!res.ok) throw new Error(`Supabase ${req.method} ${req.path} failed (${res.status}): ${body?.msg ?? body?.message ?? text}`);
  return { planned: false, status: res.status, body };
}

const headers = (cfg, token, extra = {}) => ({ apikey: cfg.anonKey, authorization: 'Bearer ' + (token ?? cfg.anonKey), 'content-type': 'application/json', ...extra });

// 1. Ask Supabase to email a sign-in code. Creates the auth user on first use.
export function requestSignInCode(options, email, { live = false } = {}) {
  const cfg = config(options);
  if (typeof email !== 'string' || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) throw new TypeError('Expected an email address');
  return send(cfg, { method: 'POST', path: '/auth/v1/otp', headers: headers(cfg), body: { email, create_user: true } }, live);
}

// 2. Trade the emailed code for a session.
export function verifySignInCode(options, email, code, { live = false } = {}) {
  const cfg = config(options);
  if (typeof code !== 'string' || !/^\d{6,10}$/.test(code)) throw new TypeError('Expected the numeric code from the email');
  return send(cfg, { method: 'POST', path: '/auth/v1/verify', headers: headers(cfg), body: { type: 'email', email, token: code } }, live);
}

const handleOf = name => (name || 'member').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 30) || 'member';

// The rows an account writes, from the personal record's shareable layer.
export function accountRows(record, { authUserId, workspaceId }) {
  if (typeof authUserId !== 'string' || !authUserId) throw new TypeError('Sign in first');
  if (typeof workspaceId !== 'string' || !workspaceId) throw new TypeError('Expected the network workspace id');
  const share = shareableLayer(record);
  if (!share.profileId) throw new Error('Sign up first');
  return {
    participant: {
      workspace_id: workspaceId,
      participant_ref: 'human:' + share.profileId,
      participant_kind: 'human',
      display_name: share.handle ?? 'Member',
      auth_user_id: authUserId,
      metadata: { source: 'automind-pop signup', charts: share.charts },
    },
    card: { handle: handleOf(share.handle), display_name: share.handle, auth_user_id: authUserId },
  };
}

// 3. Join the network: upsert the participant row and the public card, keyed by auth_user_id.
export async function joinNetwork(options, record, { session, workspaceId, live = false }) {
  const cfg = config(options);
  const authUserId = session?.user?.id, token = session?.access_token;
  const rows = accountRows(record, { authUserId, workspaceId });
  const upsert = { Prefer: 'resolution=merge-duplicates,return=representation' };
  return {
    participant: await send(cfg, { method: 'POST', path: '/rest/v1/synthia_sync_participants?on_conflict=auth_user_id', headers: headers(cfg, token, upsert), body: rows.participant }, live),
    card: await send(cfg, { method: 'POST', path: '/rest/v1/ynv_users?on_conflict=auth_user_id', headers: headers(cfg, token, upsert), body: rows.card }, live),
  };
}
