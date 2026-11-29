// Pure rules for the two-team (multiplayer) game — kept free of React and of
// imports so they can be unit-tested with plain node
// (scripts/test-multiplayer-rules.mjs).

export const TOTAL_ROWS = 6;
export const POINT_VALUES = [200, 400, 600];

// Row → points: rows 0-1 are 200, 2-3 are 400, 4-5 are 600.
export const rowPoints = (row) => POINT_VALUES[Math.floor(row / 2)];

// Bonus tiles: a correct answer is multiplied, a miss costs the picking team.
export const BONUS_CONF = {
  200: { mult: 1.5, penalty: 50,  label: '×1.5', penaltyLabel: '-50'  },
  400: { mult: 1.3, penalty: 100, label: '×1.3', penaltyLabel: '-100' },
  600: { mult: 1.2, penalty: 200, label: '×1.2', penaltyLabel: '-200' },
};

// Trap tiles: one per tier (a 200, a 400 and a 600 tile). A trap is worth the
// tile's own points and costs the picking team the same amount unless they
// answer it themselves.
const TIER_ROWS = [[0, 1], [2, 3], [4, 5]];

// { "col-row": points } — one random tile in each tier, never on `excluded`.
export function pickTrapTiles(numCategories, excluded = {}, rng = Math.random) {
  const result = {};
  TIER_ROWS.forEach(([a, b]) => {
    const pool = [];
    for (let col = 0; col < numCategories; col++) {
      [a, b].forEach(row => { if (!excluded[`${col}-${row}`]) pool.push(`${col}-${row}`); });
    }
    if (pool.length) result[pool[Math.floor(rng() * pool.length)]] = rowPoints(a);
  });
  return result;
}

// ── Golden question ────────────────────────────────────────────────────────
// One 600-tier tile. It opens only for the team that reaches GOLDEN_UNLOCK_SCORE
// first (or for both teams once it is the last question left on its team's
// side of the board). No helps. Correct = GOLDEN_REWARD; if the team that
// opened it fails, the other team gets one chance worth GOLDEN_STEAL_REWARD.
export const GOLDEN_UNLOCK_SCORE = 4000;
export const GOLDEN_REWARD = 800;
export const GOLDEN_STEAL_REWARD = 1000;
const CATS_PER_TEAM = 3;

export function pickGoldenTile(numCategories, excluded = {}, rng = Math.random) {
  const pool = [];
  for (let col = 0; col < numCategories; col++) {
    [4, 5].forEach(row => { if (!excluded[`${col}-${row}`]) pool.push(`${col}-${row}`); });
  }
  return pool.length ? pool[Math.floor(rng() * pool.length)] : null;
}

// Can `team` open the golden tile right now?
export function goldenAvailable({ goldenTile, goldenOwner, team, answeredTiles, numCategories }) {
  if (!goldenTile) return false;
  if (goldenOwner === team) return true;
  // Last question of its side of the board (or of the whole board) → open to both.
  const goldenCol = Number(goldenTile.split('-')[0]);
  const half = Math.floor(goldenCol / CATS_PER_TEAM);
  const lastCol = Math.min(numCategories, (half + 1) * CATS_PER_TEAM);
  for (let col = half * CATS_PER_TEAM; col < lastCol; col++) {
    for (let row = 0; row < TOTAL_ROWS; row++) {
      const key = `${col}-${row}`;
      if (key !== goldenTile && !answeredTiles.has(key)) return false;
    }
  }
  return true;
}

// ── Gifts ──────────────────────────────────────────────────────────────────
// GIFT_CANDIDATES tiles are marked 🎁 for everybody, but only GIFT_COUNT of
// them really hold a gift. The team that answers a marked tile correctly is
// shown a surprise box and chooses to open it or skip it without knowing what
// is inside (like the solo box). A gift is either points or one extra use of a help. Help ids are
// the same ids the question modal uses: 'friend' = 📞 call a friend,
// 'callFriend' = 🗑️ scratch a wrong answer (that id is a legacy name — saved
// games already store it, so it stays).
export const GIFT_COUNT = 4;
export const GIFT_CANDIDATES = 8;
export const GIFT_TABLE = [
  { kind: 'points', value: 100 },
  { kind: 'points', value: 200 },
  { kind: 'points', value: 50 },
  { kind: 'points', value: -50 },
  { kind: 'points', value: -150 },
  { kind: 'help', id: 'friend' },
  { kind: 'help', id: 'callFriend' },
];

export function rollGift(rng = Math.random) {
  return { ...GIFT_TABLE[Math.floor(rng() * GIFT_TABLE.length)] };
}

// { "col-row": gift | null } for GIFT_CANDIDATES random tiles — GIFT_COUNT of
// them hold a gift, the rest are empty. Never on an excluded tile (bonus, trap,
// golden already carry their own twist).
export function pickGiftTiles(numCategories, excluded = {}, rng = Math.random) {
  const pool = [];
  for (let col = 0; col < numCategories; col++) {
    for (let row = 0; row < TOTAL_ROWS; row++) {
      const key = `${col}-${row}`;
      if (!excluded[key]) pool.push(key);
    }
  }
  for (let i = pool.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [pool[i], pool[j]] = [pool[j], pool[i]];
  }
  const result = {};
  pool.slice(0, GIFT_CANDIDATES).forEach((k, i) => { result[k] = i < GIFT_COUNT ? rollGift(rng) : null; });
  return result;
}

export function giftLabel(gift) {
  if (!gift) return '';
  if (gift.kind === 'points') return gift.value >= 0 ? `+${gift.value} نقطة` : `${gift.value} نقطة`;
  if (gift.id === 'friend') return '📞 اتصل بصديق إضافي';
  if (gift.id === 'callFriend') return '🗑️ حذف إجابة إضافي';
  return '';
}

// ── Early end: can the trailing team still catch up? ───────────────────────
// Luck card (SpecialCards): best spin is the 1% jackpot (+500) doubled by the
// 5% double-luck (+1000); the opponent loses what the spinner gains, so one
// spin swings the gap by twice that. The worst spin costs 250 (swing 500).
// Extra re-spins (a 1-in-10 outcome) are not counted.
export const LUCK_MAX_GAIN = 1000;
export const LUCK_MAX_LOSS = 250;

// The most the gap can close on one unanswered tile.
function tileSwing(key, row, { trapTiles, goldenTile, bonusTiles, giftTiles }) {
  const base = rowPoints(row);
  let swing;
  if (trapTiles?.[key]) {
    // The trailing team answers it (+points) — and if the leader is the one who
    // picked it and missed, the leader also loses the same amount.
    swing = trapTiles[key] * 2;
  } else if (key === goldenTile) {
    swing = GOLDEN_STEAL_REWARD; // the leader opens it, misses, the trailing team steals
  } else if (bonusTiles?.[key]) {
    swing = Math.round(base * BONUS_CONF[bonusTiles[key]].mult);
  } else {
    swing = base;
  }
  const gift = giftTiles?.[key];
  if (gift?.kind === 'points' && gift.value > 0) swing += gift.value;
  return swing;
}

// True while the trailing team could still reach (at least) a tie. The game
// is only ended early when this is false — so every bound errs on the side
// of "keep playing".
export function canTrailingTeamStillWin({
  scores,                // { 1: n, 2: n }
  numCategories,
  answeredTiles,         // Set of "col-row"
  trapTiles = {},
  goldenTile = null,
  bonusTiles = {},
  giftTiles = {},
  teamLifelines = {},    // { 1: { trap: true, ... }, 2: {...} }
  usedLucky = {},        // { 1: bool, 2: bool }
  luckyUsed = false,     // lucky-double tile already cashed in
  luckyCell = null,      // { col, row, losingTeam } | null
}) {
  if (scores[1] === scores[2]) return true;
  const leader = scores[1] > scores[2] ? 1 : 2;
  const loser = leader === 1 ? 2 : 1;
  const deficit = scores[leader] - scores[loser];

  let swing = 0;
  let tilesLeft = 0;
  for (let col = 0; col < numCategories; col++) {
    for (let row = 0; row < TOTAL_ROWS; row++) {
      const key = `${col}-${row}`;
      if (answeredTiles.has(key)) continue;
      tilesLeft++;
      swing += tileSwing(key, row, { trapTiles, goldenTile, bonusTiles, giftTiles });
    }
  }
  if (tilesLeft === 0) return true; // board is done — the normal handler finishes it

  if (!usedLucky[loser]) swing += 2 * LUCK_MAX_GAIN;
  if (!usedLucky[leader]) swing += 2 * LUCK_MAX_LOSS;

  // "دبل يا كبير": a correct answer also takes the tile's points off the leader.
  if (!teamLifelines[loser]?.trap) swing += POINT_VALUES[POINT_VALUES.length - 1];

  // Lucky double doubles one tile's points for the losing team.
  const luckyDouble = luckyUsed ? 0
    : luckyCell !== null && luckyCell !== undefined ? (luckyCell.losingTeam === loser ? 600 : 0)
    : 600; // not assigned yet — could still go to the trailing team
  swing += luckyDouble;

  return swing >= deficit;
}
