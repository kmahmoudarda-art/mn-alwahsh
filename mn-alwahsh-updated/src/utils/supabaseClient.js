import { platformLabel } from './platform.js';

const SUPABASE_URL = import.meta.env.VITE_SUPABASE_URL || 'https://cqqeyvhofbnvjemoihca.supabase.co';
const SUPABASE_ANON_KEY = import.meta.env.VITE_SUPABASE_ANON_KEY || 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImNxcWV5dmhvZmJudmplbW9paGNhIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzY5MDg5ODIsImV4cCI6MjA5MjQ4NDk4Mn0.y_1B1Gy8EIEFpVrJu9TKX1fPSBfR1jFVrcgO1PA1-hs';
export { SUPABASE_URL, SUPABASE_ANON_KEY };

const countCache = new Map(); // "table|category|points" → { total, usedFilter }

const TABLE_MAIN = 'Sin-Jim1';
const TABLE_FLAGS = 'Flags';
const TABLE_FANAN = 'Fanan';
const TABLE_FAM = 'Fam';
const TABLE_FALSAFA = 'falsafa';
const TABLE_LOGO1 = 'logo1';
const TABLE_LOGOO = 'logoo';
const TABLE_KIDS = 'kids';


const BASE_HEADERS = {
  apikey: SUPABASE_ANON_KEY,
  Authorization: `Bearer ${SUPABASE_ANON_KEY}`,
  Accept: 'application/json',
};

// On startup: clear only question/session caches — preserve game saves (mn_alwahsh_v3_* keys)
try {
  const GAME_SAVE_PREFIX = 'mn_alwahsh_v3_';
  const keysToRemove = [];
  for (let i = 0; i < localStorage.length; i++) {
    const k = localStorage.key(i);
    if (k && !k.startsWith(GAME_SAVE_PREFIX)) keysToRemove.push(k);
  }
  keysToRemove.forEach(k => localStorage.removeItem(k));
  sessionStorage.clear();
} catch (e) { /* ignore */ }

// On startup: reset all tables, log row counts per table
(async () => {
  try {
    await resetAllQuestions();
    console.log('[Supabase] All 4 tables reset on startup');

    // Log row counts for all 4 tables
    const allTables = [TABLE_MAIN, TABLE_FLAGS, TABLE_FANAN, TABLE_FAM, TABLE_FALSAFA, TABLE_LOGO1, TABLE_LOGOO, TABLE_KIDS];
    const counts = await Promise.all(allTables.map(async (table) => {
      const res = await fetch(
        `${SUPABASE_URL}/rest/v1/${table}?select=*&limit=1`,
        { cache: 'no-store', headers: { ...BASE_HEADERS, 'Cache-Control': 'no-cache', Prefer: 'count=exact' } }
      );
      const count = res.ok ? parseInt(res.headers.get('content-range')?.split('/')[1] || '0', 10) : 0;
      return { table, count };
    }));
    console.log('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━');
    counts.forEach(({ table, count }) => console.log(`${table}: ${count} questions`));
    console.log('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━');
  } catch (e) {
    console.error('[Supabase] Startup init error:', e);
  }
})();

// Reset used=false in all tables
export async function resetAllQuestions() {
  const reset = async (table) => {
    const res = await fetch(
      `${SUPABASE_URL}/rest/v1/${table}?used=not.is.null`,
      {
        method: 'PATCH',
        headers: { ...BASE_HEADERS, 'Content-Type': 'application/json', Prefer: 'return=minimal' },
        body: JSON.stringify({ used: false }),
      }
    );
    if (!res.ok) {
      const txt = await res.text();
      console.warn(`[Supabase] Reset failed for ${table}:`, res.status, txt);
    }
  };
  await Promise.all([reset(TABLE_MAIN), reset(TABLE_FLAGS), reset(TABLE_FANAN), reset(TABLE_FAM), reset(TABLE_FALSAFA), reset(TABLE_LOGO1), reset(TABLE_LOGOO), reset(TABLE_KIDS)]);
  console.log('[Supabase] All 7 tables reset successfully');
}

// Fetch all rows from a single table with pagination
async function fetchAllRows(table, select = 'category') {
  const batchSize = 1000;
  let allRows = [];
  let from = 0;
  while (true) {
    const url = `${SUPABASE_URL}/rest/v1/${table}?select=${select}&offset=${from}&limit=${batchSize}`;
    // Retry a failed page instead of silently returning a truncated list (that
    // made categories vanish from the picker); throw if it still fails.
    let res = null;
    for (let attempt = 0; attempt < 3; attempt++) {
      try {
        res = await fetch(url, { cache: 'no-store', headers: { ...BASE_HEADERS, 'Cache-Control': 'no-cache', Pragma: 'no-cache' } });
        if (res.ok) break;
      } catch { res = null; }
      await new Promise(r => setTimeout(r, 400 * (attempt + 1)));
    }
    if (!res || !res.ok) throw new Error(`تعذّر تحميل الفئات (${table})`);
    const data = await res.json();
    if (!data || data.length === 0) break;
    allRows = [...allRows, ...data];
    if (data.length < batchSize) break;
    from += batchSize;
  }
  return allRows;
}

// category (lowercase) → owning table — built once at fetchCategories time
const categoryTableMap = new Map();

// Categories whose questions (text + image ones) live in a later table although an earlier table
// still holds an older copy of the text rows. The override wins, so image questions can be asked.
const CATEGORY_TABLE_OVERRIDE = { 'علوم الحاسوب': TABLE_FAM };
const ownerOf = (key, table) => CATEGORY_TABLE_OVERRIDE[key] || table;

// Fetch distinct categories from ALL tables merged — always fresh, no cache
export async function fetchCategories() {
  const tableSets = [
    [TABLE_MAIN, 'category'],
    [TABLE_FLAGS, 'category'],
    [TABLE_FANAN, 'category'],
    [TABLE_FAM, 'category'],
    [TABLE_FALSAFA, 'category'],
    [TABLE_LOGO1, 'category'],
    [TABLE_LOGOO, 'category'],
    [TABLE_KIDS, 'category'],
  ];
  const results = await Promise.all(tableSets.map(([table, col]) => fetchAllRows(table, col).then(rows => ({ table, rows }))));

  categoryTableMap.clear();
  const seen = new Set();
  const unique = [];
  for (const { table, rows } of results) {
    for (const r of rows) {
      const cat = r.category;
      if (!cat || cat.startsWith('_hidden_')) continue;
      // Map category → first table that owns it (priority order)
      const key = cat.toLowerCase().trim();
      if (!categoryTableMap.has(key) || CATEGORY_TABLE_OVERRIDE[key]) categoryTableMap.set(key, ownerOf(key, table));
      if (!seen.has(cat)) { seen.add(cat); unique.push(cat); }
    }
  }
  console.log('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━');
  console.log('Total categories loaded:', unique.length);
  console.log('Category→Table map built:', categoryTableMap.size, 'entries');
  console.log('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━');
  return unique;
}

// Which table owns a category (set by fetchCategories). Used to keep whole tables out of a mode.
export function getCategoryTable(name) {
  return categoryTableMap.get(String(name || '').toLowerCase().trim()) || null;
}

// Lets a saved copy of the category → table map be reused without re-reading every row
// (see categoryCache.js). Entries are [lowercased name, table]; existing entries win.
export function seedCategoryTableMap(entries) {
  for (const [name, table] of entries || []) {
    const key = String(name).toLowerCase().trim();
    if (!categoryTableMap.has(key) || CATEGORY_TABLE_OVERRIDE[key]) categoryTableMap.set(key, ownerOf(key, table));
  }
}
export function getCategoryTableEntries() {
  return [...categoryTableMap.entries()];
}

// Per-table cache of the working "used" filter string — resolved once, reused forever
// Values: '&used=not.is.true' | '&used=neq.true' | '' (no filter)
const tableUsedFilterCache = new Map();

// Questions this device has reported (see reportQuestion below) never get
// served again to it — same localStorage list QuestionModal.jsx uses to
// stop someone reporting the same question twice, reused here to actually
// exclude those ids from selection. Keyed "table:id" per entry.
const REPORTED_KEY = 'mn_alwahsh_reported_qs';

function getReportedIdsForTable(table) {
  try {
    const all = JSON.parse(localStorage.getItem(REPORTED_KEY) || '[]');
    return all.filter(e => e.startsWith(`${table}:`)).map(e => e.slice(table.length + 1));
  } catch {
    return [];
  }
}

// PostgREST id=not.in.(...) fragment excluding this device's reported ids
// for the table. Empty for Fam, whose rows have no real id column (see
// normalizeRow/reportQuestion) — Fam is excluded via client-side filtering
// instead, in fetchOneRandom/fetchRowsFromTable below.
function reportedIdFilter(table) {
  // Composite "category|points|slot" ids (see normalizeRow) can't be
  // expressed in an id=not.in.(...) filter against a real bigint id
  // column — sending one throws a 400, and since this filter applies to
  // every fetch from the table (not just the reported row), one reported
  // slot-based question used to break ALL future fetches for that table.
  // Skip composite ids by shape; only real ids get excluded this way.
  const ids = getReportedIdsForTable(table).filter(id => !String(id).includes('|'));
  if (!ids.length) return '';
  return `&id=not.in.(${ids.map(encodeURIComponent).join(',')})`;
}

// Composite key for a Fam/Kids row, matching how reportQuestion() and
// QuestionModal's reportedIds set identify a question — used to filter
// reported rows out of the client-side batch these two tables fetch.
function rowReportKey(table, row) {
  if (table === TABLE_FAM) return `${row.category}|${row.points}|${row.slot}`;
  return String(row.id ?? row.question_id ?? row.ID ?? row.rowid ?? '');
}

// Resolve the correct "used" filter for a table, trying not.is.true then neq.true
async function resolveUsedFilter(table, encodedCategory, intPoints) {
  if (tableUsedFilterCache.has(table)) return tableUsedFilterCache.get(table);

  for (const candidate of ['&used=not.is.true', '&used=neq.true']) {
    const url = `${SUPABASE_URL}/rest/v1/${table}?select=*&points=eq.${intPoints}&category=eq.${encodedCategory}${candidate}&limit=1`;
    const res = await fetch(url, { cache: 'no-store', headers: { ...BASE_HEADERS, 'Cache-Control': 'no-cache', Prefer: 'count=exact' } });
    if (res.ok) {
      tableUsedFilterCache.set(table, candidate);
      return candidate;
    }
    // 400 = bad filter syntax for this column type — try next candidate
  }
  // Table has no usable used filter
  tableUsedFilterCache.set(table, '');
  return '';
}

// Get count via Content-Range header — returns { total, usedFilter }
async function getRowCount(table, category, points, idFilter = '') {
  const intPoints = parseInt(points, 10);
  const encodedCategory = encodeURIComponent(category);
  const usedFilter = await resolveUsedFilter(table, encodedCategory, intPoints);

  const url = `${SUPABASE_URL}/rest/v1/${table}?select=*&points=eq.${intPoints}&category=eq.${encodedCategory}${usedFilter}${idFilter}&limit=1`;
  const res = await fetch(url, { cache: 'no-store', headers: { ...BASE_HEADERS, 'Cache-Control': 'no-cache', Prefer: 'count=exact' } });
  if (!res.ok) return { total: 0, usedFilter };
  const cr = res.headers.get('content-range');
  const total = cr ? parseInt(cr.split('/')[1], 10) : 0;
  return { total: isNaN(total) ? 0 : total, usedFilter };
}

// Fetch exactly 1 random unused row from a specific table
async function fetchOneRandom(table, category, points) {
  const intPoints = parseInt(points, 10);
  const encodedCategory = encodeURIComponent(category);

  // FAM/KIDS: server-side used filter unreliable — fetch batch and filter client-side
  if (table === TABLE_FAM || table === TABLE_KIDS) {
    const url = `${SUPABASE_URL}/rest/v1/${table}?select=*&points=eq.${intPoints}&category=eq.${encodedCategory}&limit=50`;
    const res = await fetch(url, { cache: 'no-store', headers: { ...BASE_HEADERS, 'Cache-Control': 'no-cache' } });
    if (!res.ok) return null;
    const data = await res.json();
    if (!Array.isArray(data)) return null;
    const reportedIds = new Set(getReportedIdsForTable(table));
    const unused = data.filter(r => r.used !== true && !reportedIds.has(rowReportKey(table, r)));
    if (unused.length === 0) return null;
    return unused[Math.floor(Math.random() * unused.length)];
  }

  // All other tables: resolve the correct used filter, then count + fetch 1 row at random offset.
  // The count is remembered per table/category/points: it only shrinks as rows get used, so a
  // remembered count is a safe upper bound for the random offset. If the offset lands past the
  // end (empty result) we recount once. This removes one network round trip from most questions.
  const idFilter = reportedIdFilter(table);
  const cacheKey = `${table}|${category}|${intPoints}`;
  const cached = countCache.get(cacheKey);
  if (cached && cached.total > 0) {
    const off = Math.floor(Math.random() * cached.total);
    const row = await fetchRowAt(table, encodedCategory, intPoints, cached.usedFilter, idFilter, off);
    if (row) { cached.total = Math.max(1, cached.total - 1); return row; }
    countCache.delete(cacheKey);
  }
  const { total, usedFilter } = await getRowCount(table, category, points, idFilter);
  if (total > 0) countCache.set(cacheKey, { total: total - 1, usedFilter });

  if (total === 0) {
    // Check if category is truly absent or just exhausted
    const noFilterUrl = `${SUPABASE_URL}/rest/v1/${table}?select=*&points=eq.${intPoints}&category=eq.${encodedCategory}&limit=1`;
    const noFilterRes = await fetch(noFilterUrl, { cache: 'no-store', headers: { ...BASE_HEADERS, 'Cache-Control': 'no-cache', Prefer: 'count=exact' } });
    if (noFilterRes.ok) {
      const cr = noFilterRes.headers.get('content-range');
      const noFilterTotal = cr ? parseInt(cr.split('/')[1], 10) : 0;
      if (noFilterTotal === 0) return null; // truly absent
    }
    return null; // exhausted — caller handles reset
  }

  return fetchRowAt(table, encodedCategory, intPoints, usedFilter, idFilter, Math.floor(Math.random() * total));
}

async function fetchRowsAt(table, encodedCategory, intPoints, usedFilter, idFilter, offset, limit) {
  const rowUrl = `${SUPABASE_URL}/rest/v1/${table}?select=*&points=eq.${intPoints}&category=eq.${encodedCategory}${usedFilter}${idFilter}&limit=${limit}&offset=${offset}`;
  const res = await fetch(rowUrl, { cache: 'no-store', headers: { ...BASE_HEADERS, 'Cache-Control': 'no-cache' } });
  if (!res.ok) return [];
  const data = await res.json();
  return Array.isArray(data) ? data : [];
}
async function fetchRowAt(table, encodedCategory, intPoints, usedFilter, idFilter, offset) {
  const rows = await fetchRowsAt(table, encodedCategory, intPoints, usedFilter, idFilter, offset, 1);
  return rows[0] || null;
}

// ── Local question buffer ───────────────────────────────────────────────────
// One network round trip (~0.8s on a phone) per question made the next question slow to appear.
// Instead we download a batch of random rows for a category/points once, and serve the following
// questions from memory instantly. Rows are still marked used only when actually served.
const rowBuffer = new Map(); // "table|category|points" → rows[]
const BUFFER_SIZE = 12;
const shuffleInPlace = (a) => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const inFlightFill = new Map();

async function fillBuffer(table, category, points) {
  const intPoints = parseInt(points, 10);
  const encodedCategory = encodeURIComponent(category);
  if (table === TABLE_FAM || table === TABLE_KIDS) {
    const url = `${SUPABASE_URL}/rest/v1/${table}?select=*&points=eq.${intPoints}&category=eq.${encodedCategory}&limit=50`;
    const res = await fetch(url, { cache: 'no-store', headers: { ...BASE_HEADERS, 'Cache-Control': 'no-cache' } });
    if (!res.ok) return [];
    const data = await res.json();
    if (!Array.isArray(data)) return [];
    const reportedIds = new Set(getReportedIdsForTable(table));
    return shuffleInPlace(data.filter(r => r.used !== true && !reportedIds.has(rowReportKey(table, r))));
  }
  const idFilter = reportedIdFilter(table);
  const ck = `${table}|${category}|${intPoints}`;
  let info = countCache.get(ck);
  if (!info || !(info.total > 0)) {
    const { total, usedFilter } = await getRowCount(table, category, points, idFilter);
    if (!(total > 0)) return [];
    info = { total, usedFilter };
    countCache.set(ck, info);
  }
  const maxStart = Math.max(0, info.total - BUFFER_SIZE);
  let rows = await fetchRowsAt(table, encodedCategory, intPoints, info.usedFilter, idFilter, Math.floor(Math.random() * (maxStart + 1)), BUFFER_SIZE);
  if (!rows.length) { // count was stale (rows got used): recount once
    countCache.delete(ck);
    const { total, usedFilter } = await getRowCount(table, category, points, idFilter);
    if (!(total > 0)) return [];
    countCache.set(ck, { total, usedFilter });
    rows = await fetchRowsAt(table, encodedCategory, intPoints, usedFilter, idFilter, 0, BUFFER_SIZE);
  }
  return shuffleInPlace(rows);
}

async function fetchBuffered(table, category, points) {
  const key = `${table}|${category}|${parseInt(points, 10)}`;
  let buf = rowBuffer.get(key);
  if (!buf || !buf.length) {
    let p = inFlightFill.get(key);
    if (!p) { p = fillBuffer(table, category, points).finally(() => inFlightFill.delete(key)); inFlightFill.set(key, p); }
    const rows = await p;
    buf = rowBuffer.get(key) || [];
    buf.push(...rows);
    rowBuffer.set(key, buf);
  }
  const row = buf.shift() || null;
  return row;
}

// Kept only for fetchSwapQuestion (needs a small set to exclude one id)
async function fetchRowsFromTable(table, category, points) {
  const intPoints = parseInt(points, 10);
  const encodedCategory = encodeURIComponent(category);
  // Use the same resolved filter as fetchOneRandom so text-column tables work too
  const usedFilter = (table === TABLE_FAM || table === TABLE_KIDS)
    ? ''
    : await resolveUsedFilter(table, encodedCategory, intPoints);
  const idFilter = reportedIdFilter(table);
  const url = `${SUPABASE_URL}/rest/v1/${table}?select=*&points=eq.${intPoints}&category=eq.${encodedCategory}${usedFilter}${idFilter}&limit=20`;
  const res = await fetch(url, { cache: 'no-store', headers: { ...BASE_HEADERS, 'Cache-Control': 'no-cache' } });
  if (!res.ok) return [];
  const data = await res.json();
  if (table === TABLE_FAM || table === TABLE_KIDS) {
    const reportedIds = new Set(getReportedIdsForTable(table));
    return data.filter(r => r.used !== true && !reportedIds.has(rowReportKey(table, r)));
  }
  return data;
}

// Mark a question as used in the correct table
async function markQuestionUsed(row, table) {
  // Match normalizeRow()'s own fallback: use a real id if the row has one,
  // regardless of which table it's in — some Sin-Jim1/kids rows have no real
  // id and rely on slot, just like Fam always does. Checking by table name
  // alone missed those rows (silently never marked used).
  let filter;
  const id = row.id ?? row.question_id ?? row.ID ?? row.rowid;
  if (id != null) {
    filter = `id=eq.${encodeURIComponent(id)}`;
  } else if (row.slot != null) {
    filter = `category=eq.${encodeURIComponent(row.category)}&points=eq.${row.points}&slot=eq.${encodeURIComponent(row.slot)}`;
  } else {
    return;
  }
  // slot is only A/B (about 30 rows each), so without the text one question marked them all used.
  if (id == null) {
    const col = row.question != null ? 'question' : 'questions';
    if (row[col] != null) filter += `&${col}=eq.${encodeURIComponent(row[col])}`;
    if (row.image_url) filter += `&image_url=eq.${encodeURIComponent(row.image_url)}`;
  }
  await fetch(`${SUPABASE_URL}/rest/v1/${table}?${filter}`, {
    method: 'PATCH',
    headers: { ...BASE_HEADERS, 'Content-Type': 'application/json', Prefer: 'return=minimal' },
    body: JSON.stringify({ used: true }),
  });
}

// Reset used=false for a single table
async function resetTable(table) {
  for (const k of [...countCache.keys()]) if (k.startsWith(table + '|')) countCache.delete(k);
  for (const k of [...rowBuffer.keys()]) if (k.startsWith(table + '|')) rowBuffer.delete(k);
  const res = await fetch(
    `${SUPABASE_URL}/rest/v1/${table}?used=not.is.null`,
    {
      method: 'PATCH',
      headers: { ...BASE_HEADERS, 'Content-Type': 'application/json', Prefer: 'return=minimal' },
      body: JSON.stringify({ used: false }),
    }
  );
  if (!res.ok) console.warn(`[Supabase] resetTable failed for ${table}:`, res.status);
  else console.log(`[Supabase] ${table} reset (exhausted — recycling)`);
}

// Check if a table has ANY rows for this category (used or not) — used to detect exhaustion vs absence
async function tableHasCategory(table, category, points) {
  const intPoints = parseInt(points, 10);
  const encodedCategory = encodeURIComponent(category);
  const url = `${SUPABASE_URL}/rest/v1/${table}?select=*&points=eq.${intPoints}&category=eq.${encodedCategory}&limit=1`;
  const res = await fetch(url, { cache: 'no-store', headers: { ...BASE_HEADERS, 'Cache-Control': 'no-cache' } });
  if (!res.ok) return false;
  const data = await res.json();
  return Array.isArray(data) && data.length > 0;
}

// Fetch question — 2 tiny requests (count + 1 row) instead of fetching limit=1000
export async function fetchQuestion(category, points) {
  const ALL_TABLES = [TABLE_MAIN, TABLE_FLAGS, TABLE_FANAN, TABLE_FAM, TABLE_FALSAFA, TABLE_LOGO1, TABLE_LOGOO, TABLE_KIDS];

  // Fast path: go directly to the owning table via categoryTableMap
  const ownerTable = categoryTableMap.get(category.toLowerCase().trim());
  const tablesToTry = ownerTable ? [ownerTable] : ALL_TABLES;

  for (const table of tablesToTry) {
    let row = await fetchBuffered(table, category, points);

    if (!row) {
      // Could be exhausted or absent — only reset if the table owns this category
      const hasIt = ownerTable ? true : await tableHasCategory(table, category, points);
      if (hasIt) {
        await resetTable(table);
        row = await fetchBuffered(table, category, points);
      } else {
        continue;
      }
    }

    if (row) {
      markQuestionUsed(row, table).catch(() => {});
      return normalizeRow(row, table);
    }
  }

  console.warn(`[fetchQuestion] No questions found for "${category}" at ${parseInt(points, 10)}pts`);
  return null;
}

// Fetch a swap question from the same table the original came from.
// Uses the same random-offset path as fetchQuestion (not a fixed first-20
// batch, which kept returning the same rows and could come back stale from
// the Android WebView HTTP cache), excludes the current question, marks the
// replacement used so it can't repeat, and recycles the table if exhausted.
// Finds a replacement row WITHOUT marking it used. Split out so the question
// modal can look one up in the background while the current question is on
// screen, then use it instantly when "change repeated question" is pressed.
// allowReset=false for those background lookups: recycling an exhausted table
// wipes every used-flag, which must only ever happen on a real swap.
async function findSwapCandidate(category, points, excludeId, sourceTable, allowReset) {
  const table = sourceTable || TABLE_MAIN;
  const rowKey = r => r.id ?? r.question_id ?? r.ID ?? r.rowid
    ?? (r.slot ? `${r.category}|${r.points}|${r.slot}` : null);
  const isExcluded = r => excludeId != null && String(rowKey(r)) === String(excludeId);

  try {
    for (let attempt = 0; attempt < 2; attempt++) {
      for (let i = 0; i < 4; i++) {
        const row = await fetchOneRandom(table, category, points);
        if (!row) break;
        if (isExcluded(row)) continue;
        return { row, table };
      }
      // Fallback: small batch, pick any row that isn't the current one
      const rows = (await fetchRowsFromTable(table, category, points)).filter(r => !isExcluded(r));
      if (rows.length) return { row: rows[Math.floor(Math.random() * rows.length)], table };
      if (!allowReset) return null;
      if (attempt === 0) await resetTable(table); // exhausted — recycle once
    }
  } catch (e) {
    console.warn('[Swap] failed', e);
  }
  return null;
}

// Background lookup for the modal — marks nothing, never resets the table.
export function prefetchSwapCandidate(category, points, excludeId, sourceTable) {
  return findSwapCandidate(category, points, excludeId, sourceTable, false);
}

// Turns a candidate into the question actually shown: marks it used (in the
// background, as before) and shuffles its options.
export function commitSwapCandidate(candidate) {
  markQuestionUsed(candidate.row, candidate.table).catch(() => {});
  return normalizeRow(candidate.row, candidate.table);
}

export async function fetchSwapQuestion(category, points, excludeId, sourceTable) {
  const candidate = await findSwapCandidate(category, points, excludeId, sourceTable, true);
  return candidate ? commitSwapCandidate(candidate) : null;
}

function normalizeRow(row, sourceTable) {
  if (!normalizeRow._logged) { console.log('[Supabase] row keys:', Object.keys(row)); normalizeRow._logged = true; }

  const correctAnswer = (row.correct_answer || '').toUpperCase();
  const values = [row.option_a, row.option_b, row.option_c, row.option_d];
  const correctKeyMap = { A: 0, B: 1, C: 2, D: 3 };
  const correctValue = values[correctKeyMap[correctAnswer] ?? 0];

  const keys = ['A', 'B', 'C', 'D'];
  const correctPos = Math.floor(Math.random() * 4);
  const wrongValues = values.filter(v => v !== correctValue);
  for (let i = wrongValues.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [wrongValues[i], wrongValues[j]] = [wrongValues[j], wrongValues[i]];
  }

  const shuffledOptions = {};
  let wrongIdx = 0;
  for (let i = 0; i < 4; i++) {
    if (i === correctPos) {
      shuffledOptions[keys[i]] = correctValue;
    } else {
      shuffledOptions[keys[i]] = wrongValues[wrongIdx++];
    }
  }

  // For Fam: use composite key as id; for others use numeric id
  const rowId = row.id ?? row.question_id ?? row.ID ?? row.rowid
    ?? (row.slot ? `${row.category}|${row.points}|${row.slot}` : null);

  // Sound questions keep their clip's address in image_url.
  const isSound = /\.(mp3|m4a)(\?|$)/i.test(row.image_url || '');

  return {
    id: rowId,
    source_table: sourceTable || TABLE_MAIN,
    question: row.question || row.questions || '',
    options: shuffledOptions,
    correct: keys[correctPos],
    explanation: row.explanation || '',
    points: row.points,
    image_url: isSound ? null : (row.image_url || null),
    audio_url: isSound ? row.image_url : null,
    itunes_id: row.itunes_id || null,
  };
}

// ─── Game Session Analytics ───────────────────────────────────────────────────

let _ipInfoCache = null;
async function getIpInfo() {
  if (_ipInfoCache) return _ipInfoCache;
  try {
    // Never let a slow/blocked IP lookup delay (or lose) the game-session row —
    // the games-played counter depends on that insert.
    const res = await fetch('https://ipapi.co/json/', { signal: AbortSignal.timeout(3000) });
    if (!res.ok) return null;
    const data = await res.json();
    _ipInfoCache = {
      ip: data.ip || null,
      city: data.city || null,
      region: data.region || null,
      country: data.country_name || null,
    };
    return _ipInfoCache;
  } catch { return null; }
}

export async function insertGameSession({ game_name, team1_name, team2_name, categories }) {
  const ipInfo = await getIpInfo().catch(() => null);
  // id is text NOT NULL with no database default — must be supplied here,
  // or every insert fails on a NOT NULL violation (this was happening
  // silently before; see the comment in game_sessions_missing_columns.sql).
  const id = (typeof crypto !== 'undefined' && crypto.randomUUID)
    ? crypto.randomUUID()
    : `${Date.now()}-${Math.random().toString(36).slice(2)}`;
  const payload = {
    id,
    game_name,
    team1_name,
    team2_name,
    categories,
    status: 'started',
    team1_score: 0,
    team2_score: 0,
    ip_address: ipInfo?.ip ?? null,
    city: ipInfo?.city ?? null,
    region: ipInfo?.region ?? null,
    country: ipInfo?.country ?? null,
    started_at: new Date().toISOString(),
  };
  try {
    const res = await fetch(`${SUPABASE_URL}/rest/v1/game_sessions`, {
      method: 'POST',
      headers: { ...BASE_HEADERS, 'Content-Type': 'application/json', Prefer: 'return=representation' },
      body: JSON.stringify(payload),
    });
    if (!res.ok) {
      console.error('[insertGameSession] failed', res.status, await res.text().catch(() => ''));
      return null;
    }
    const rows = await res.json();
    return rows?.[0]?.id ?? null;
  } catch (e) { console.error('[insertGameSession] error', e); return null; }
}

export async function updateGameSession(id, { status, winner, team1_score, team2_score }) {
  if (!id) return;
  try {
    const res = await fetch(`${SUPABASE_URL}/rest/v1/game_sessions?id=eq.${encodeURIComponent(id)}`, {
      method: 'PATCH',
      headers: { ...BASE_HEADERS, 'Content-Type': 'application/json', Prefer: 'return=minimal' },
      body: JSON.stringify({ status, winner, team1_score, team2_score, ended_at: new Date().toISOString() }),
    });
    if (!res.ok) console.error('[updateGameSession] failed', res.status, await res.text().catch(() => ''));
  } catch (e) { console.error('[updateGameSession] error', e); }
}

// ─── Question reporting ────────────────────────────────────────────────────
// A question gets a "report_count" column (added via SQL migration, see
// /supabase-migrations/report_questions.sql). Once a question hits 50
// reports it's deleted outright rather than just hidden — Khalid asked for
// bad questions gone, not flagged.
//
// Fam's rows have no real primary key (see normalizeRow) — its "id" is a
// composite "category|points|slot" string, so it needs its own filter
// instead of the normal id=eq. lookup.
const REPORT_THRESHOLD = 50;

export async function reportQuestion(question) {
  if (!question || question.id == null || !question.source_table) return { ok: false };
  const { id, source_table } = question;

  // Rows without a real primary key (Fam always, and some Sin-Jim1/kids rows —
  // see normalizeRow()) use a composite "category|points|slot" id. Detect this
  // by the id's shape, not by which table it came from — a "|" id sent as
  // id=eq.<value> to a table with a real integer id column throws a 400
  // (type mismatch), which is what was breaking reports on those rows.
  let filter;
  if (typeof id === 'string' && id.includes('|')) {
    const [fCategory, fPoints, fSlot] = id.split('|');
    filter = `category=eq.${encodeURIComponent(fCategory)}&points=eq.${encodeURIComponent(fPoints)}&slot=eq.${encodeURIComponent(fSlot)}`;
  } else {
    filter = `id=eq.${encodeURIComponent(id)}`;
  }

  try {
    const getRes = await fetch(`${SUPABASE_URL}/rest/v1/${source_table}?select=report_count&${filter}&limit=1`, {
      cache: 'no-store',
      headers: { ...BASE_HEADERS, 'Cache-Control': 'no-cache' },
    });
    if (!getRes.ok) {
      console.error('[reportQuestion] GET failed', source_table, getRes.status, await getRes.text().catch(() => ''));
      return { ok: false };
    }
    const rows = await getRes.json();
    if (!rows.length) {
      console.error('[reportQuestion] no matching row', source_table, filter);
      return { ok: false };
    }

    const nextCount = (rows[0].report_count || 0) + 1;

    if (nextCount >= REPORT_THRESHOLD) {
      const delRes = await fetch(`${SUPABASE_URL}/rest/v1/${source_table}?${filter}`, {
        method: 'DELETE',
        headers: { ...BASE_HEADERS, Prefer: 'return=representation' },
      });
      // return=minimal reports 204 even when RLS silently matched 0 rows —
      // ask for the rows back so a blocked write is reported as a failure.
      const deletedRows = delRes.ok ? await delRes.json().catch(() => []) : [];
      const deleted = Array.isArray(deletedRows) && deletedRows.length > 0;
      if (delRes.ok && !deleted) console.error('[reportQuestion] DELETE matched 0 rows (RLS?)', source_table, filter);
      return { ok: deleted, deleted, count: nextCount };
    }

    const patchRes = await fetch(`${SUPABASE_URL}/rest/v1/${source_table}?${filter}`, {
      method: 'PATCH',
      headers: { ...BASE_HEADERS, 'Content-Type': 'application/json', Prefer: 'return=representation' },
      body: JSON.stringify({ report_count: nextCount }),
    });
    const updatedRows = patchRes.ok ? await patchRes.json().catch(() => []) : [];
    const updated = Array.isArray(updatedRows) && updatedRows.length > 0;
    if (!patchRes.ok) console.error('[reportQuestion] PATCH failed', source_table, patchRes.status);
    else if (!updated) console.error('[reportQuestion] PATCH matched 0 rows (RLS?)', source_table, filter);
    return { ok: updated, deleted: false, count: nextCount };
  } catch (e) {
    console.error('[reportQuestion] failed', e);
    return { ok: false };
  }
}

export async function fetchGameCount() {
  try {
    const res = await fetch(`${SUPABASE_URL}/rest/v1/game_sessions?select=id`, {
      headers: { ...BASE_HEADERS, Prefer: 'count=exact', 'Range-Unit': 'items', Range: '0-0' },
    });
    const contentRange = res.headers.get('Content-Range');
    if (contentRange) {
      const total = contentRange.split('/')[1];
      if (total && total !== '*') return parseInt(total, 10);
    }
    if (!res.ok) return null;
    const data = await res.json();
    return Array.isArray(data) ? data.length : null;
  } catch { return null; }
}

// Logs one row per real app launch — a first-party, honest engagement
// signal that isn't dependent on Play Console's own dashboards (which can
// under-report for TWA apps) or any third-party testing service's claims.
// Fire-and-forget: never blocks app startup, never surfaces an error to
// the user if it fails. See supabase-migrations/app_opens.sql for the
// table this writes to.
export async function logAppOpen() {
  try {
    await fetch(`${SUPABASE_URL}/rest/v1/app_opens`, {
      method: 'POST',
      headers: { ...BASE_HEADERS, 'Content-Type': 'application/json', Prefer: 'return=minimal' },
      body: JSON.stringify({
        platform: platformLabel(),
        user_agent: navigator.userAgent,
      }),
    });
  } catch {}
}

// Logs which platform a sign-in came from, tied to the email — separate
// from logAppOpen() (anonymous, no email) since this one identifies who
// signed in. Called from authClient.js right after a successful sign-in.
// See supabase-migrations/login_events.sql for the table and the query to
// check "did my testers sign in from Android or web".
export async function logLoginEvent(email) {
  try {
    await fetch(`${SUPABASE_URL}/rest/v1/login_events`, {
      method: 'POST',
      headers: { ...BASE_HEADERS, 'Content-Type': 'application/json', Prefer: 'return=minimal' },
      body: JSON.stringify({
        email,
        platform: platformLabel(),
      }),
    });
  } catch {}
}
