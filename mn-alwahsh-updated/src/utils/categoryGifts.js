// "Pick a free premium category" gifts — see supabase-migrations/category_gifts.sql.
// The server decides who has a gift and spends it; this only reads and asks.
import { SUPABASE_URL, SUPABASE_ANON_KEY } from './supabaseClient';
import { getValidSession } from './authClient';

const headersFor = (session) => ({
  apikey: SUPABASE_ANON_KEY,
  Authorization: `Bearer ${session.access_token}`,
  'Content-Type': 'application/json',
});

// { player_name, remaining } or null (no gift, signed out, offline, table not created yet).
export async function fetchMyGift() {
  try {
    const session = await getValidSession();
    if (!session?.access_token || !session?.user?.id) return null;
    const res = await fetch(
      `${SUPABASE_URL}/rest/v1/category_gifts?select=player_name,remaining&remaining=gt.0&user_id=eq.${session.user.id}`,
      { headers: headersFor(session) }
    );
    if (!res.ok) return null;
    const rows = await res.json();
    return rows?.[0] || null;
  } catch {
    return null;
  }
}

// Opens the category permanently. Returns how many gifts are left; throws if it wasn't opened.
export async function claimGift(category) {
  const session = await getValidSession();
  if (!session?.access_token) throw new Error('not-signed-in');
  const res = await fetch(`${SUPABASE_URL}/rest/v1/rpc/claim_category_gift`, {
    method: 'POST',
    headers: headersFor(session),
    body: JSON.stringify({ p_category: category }),
  });
  const data = await res.json().catch(() => null);
  if (!res.ok) throw new Error(data?.message || 'claim-failed');
  return data;
}
