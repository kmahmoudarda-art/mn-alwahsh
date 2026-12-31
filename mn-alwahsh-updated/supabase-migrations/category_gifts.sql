-- Run this once in the Supabase SQL Editor (Supabase dashboard -> SQL Editor -> New query).
-- "Pick a free premium category" gifts. A row says how many categories a player
-- may still open for free; the app shows them a picker until it reaches 0.
--
-- To gift another player later, run only this (User ID is in Authentication -> Users):
--   insert into public.category_gifts (user_id, player_name, remaining)
--   values ('USER-ID', 'الاسم', 1)
--   on conflict (user_id) do update
--     set remaining = public.category_gifts.remaining + excluded.remaining,
--         player_name = excluded.player_name;

create table if not exists public.category_gifts (
  user_id     uuid primary key references auth.users(id) on delete cascade,
  player_name text,
  remaining   integer not null default 1 check (remaining >= 0),
  created_at  timestamptz not null default now()
);

-- Players can only read their own gift. Nobody can write from the app:
-- the only way to spend a gift is claim_category_gift() below.
alter table public.category_gifts enable row level security;
revoke all on public.category_gifts from anon, authenticated;
grant select on public.category_gifts to authenticated;

drop policy if exists "Users can view own gift" on public.category_gifts;
create policy "Users can view own gift"
  on public.category_gifts for select using (auth.uid() = user_id);

-- Spends one gift and opens one category, both or neither. The update locks the
-- row, so two taps / two devices can never spend the same gift twice.
create or replace function public.claim_category_gift(p_category text)
returns integer
language plpgsql
security definer
set search_path = ''
as $$
declare
  v_left integer;
begin
  -- '__ALL__' is the whole-bundle marker, never a category.
  if p_category is null or btrim(p_category) = '' or p_category = '__ALL__'
     or char_length(p_category) > 100 then
    raise exception 'invalid-category';
  end if;

  update public.category_gifts
     set remaining = remaining - 1
   where user_id = auth.uid() and remaining > 0
  returning remaining into v_left;
  if not found then
    raise exception 'no-gift';
  end if;

  insert into public.purchases (user_id, category, platform)
  values (auth.uid(), p_category, 'gift')
  on conflict (user_id, category) do nothing;
  if not found then
    raise exception 'already-owned'; -- rolls the spend back
  end if;

  return v_left;
end;
$$;

revoke all on function public.claim_category_gift(text) from public, anon;
grant execute on function public.claim_category_gift(text) to authenticated;

-- First gift: one category. Running this file again does not add another.
insert into public.category_gifts (user_id, player_name, remaining)
values ('49a887ea-2c0b-4d25-a5a2-97aeabba7de5', 'يوسف', 1)
on conflict (user_id) do nothing;
