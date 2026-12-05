-- DRAFT ONLY. Not applied. Needs Celestial's yes before it runs.
-- Project: SynthAi Foundry Official. Written Nov 26 2026.
-- Purpose: make Supabase Auth the account, link it to the existing
-- participant and profile rows, and make profile deletion impossible
-- by turning delete cascades into restricts and adding archive columns.
-- Row security: untouched. Their call (Nov 26): it stays off until the project is done.
-- Nothing is dropped. The birth columns on synthia_resonance_profiles stay
-- in place; the app simply does not write them (birth data stays on the phone).

begin;

-- 1. Link a person's account to their participant row (kind = human).
alter table public.synthia_sync_participants
  add column if not exists auth_user_id uuid references auth.users(id) on delete restrict,
  add column if not exists archived_at timestamptz;
create unique index if not exists synthia_sync_participants_auth_user_uidx
  on public.synthia_sync_participants(auth_user_id) where auth_user_id is not null;

-- 2. Public profile card tied to the same account.
alter table public.ynv_users
  add column if not exists auth_user_id uuid references auth.users(id) on delete restrict,
  add column if not exists archived_at timestamptz;
create unique index if not exists ynv_users_auth_user_uidx
  on public.ynv_users(auth_user_id) where auth_user_id is not null;

-- 3. Never-delete: deleting a workspace, participant, profile or account
--    must fail instead of wiping what hangs off it. Archive instead.
alter table public.synthia_sync_participants
  drop constraint synthia_sync_participants_workspace_id_fkey,
  add constraint synthia_sync_participants_workspace_id_fkey
    foreign key (workspace_id) references public.synthia_workspaces(workspace_id) on delete restrict;

alter table public.synthia_resonance_profiles
  drop constraint synthia_resonance_profiles_participant_id_fkey,
  add constraint synthia_resonance_profiles_participant_id_fkey
    foreign key (participant_id) references public.synthia_sync_participants(participant_id) on delete restrict;

alter table public.synthia_resonance_events
  drop constraint synthia_resonance_events_profile_id_fkey,
  add constraint synthia_resonance_events_profile_id_fkey
    foreign key (profile_id) references public.synthia_resonance_profiles(profile_id) on delete restrict;

alter table public.synthia_sync_access_tokens
  drop constraint synthia_sync_access_tokens_participant_id_fkey,
  add constraint synthia_sync_access_tokens_participant_id_fkey
    foreign key (participant_id) references public.synthia_sync_participants(participant_id) on delete restrict;

alter table public.synthia_sync_receipts
  drop constraint synthia_sync_receipts_participant_id_fkey,
  add constraint synthia_sync_receipts_participant_id_fkey
    foreign key (participant_id) references public.synthia_sync_participants(participant_id) on delete restrict;

-- Evolution memory already keys to auth.users; deleting an account would wipe it.
alter table public.synthia_context_memory
  drop constraint synthia_context_memory_user_id_fkey,
  add constraint synthia_context_memory_user_id_fkey
    foreign key (user_id) references auth.users(id) on delete restrict;

alter table public.synthia_context_links
  drop constraint synthia_context_links_user_id_fkey,
  add constraint synthia_context_links_user_id_fkey
    foreign key (user_id) references auth.users(id) on delete restrict;

alter table public.synthia_context_checkpoints
  drop constraint synthia_context_checkpoints_user_id_fkey,
  add constraint synthia_context_checkpoints_user_id_fkey
    foreign key (user_id) references auth.users(id) on delete restrict;

commit;

-- At release (not now, per their call): enable row security on the five
-- public job-ticket tables, and narrow the read-all policies on ynv_users,
-- gallery_users, earnings_ledger and platform_config.
