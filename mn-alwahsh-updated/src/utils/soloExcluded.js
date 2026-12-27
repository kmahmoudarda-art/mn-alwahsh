// Children's categories never appear in solo mode (multiplayer still offers them).
// Matched by name, not by table: the Supabase `kids` table also holds categories
// for everyone (e.g. أفلام احمد حلمي).
const EXACT = new Set(['أطفال', 'عالم الأطفال', 'سبيستون', 'رسوم متحركة', 'كرتون', 'من الشخصية ؟']);
const KEYWORDS = /kids|أطفال|اطفال|سبيستون/i;

export function isSoloExcluded(category) {
  const key = String(category || '').toLowerCase().trim();
  return EXACT.has(key) || KEYWORDS.test(key);
}
