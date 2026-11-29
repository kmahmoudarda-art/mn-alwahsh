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

// The trap tile is worth 600 and costs the picking team 600 unless they
// answer it themselves.
export const TRAP_POINTS = 600;

// ── Gifts ──────────────────────────────────────────────────────────────────
// Two random ordinary tiles hold a gift for the team that answers them
// correctly. A gift is either points or one extra use of a help. Help ids are
// the same ids the question modal uses: 'friend' = 📞 call a friend,
// 'callFriend' = 🗑️ scratch a wrong answer (that id is a legacy name — saved
// games already store it, so it stays).
export const GIFT_COUNT = 2;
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

// { "col-row": gift } for GIFT_COUNT random tiles, never on a bonus or trap
// tile (those already carry their own twist).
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
  pool.slice(0, GIFT_COUNT).forEach(k => { result[k] = rollGift(rng); });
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
function tileSwing(key, row, { trapTile, bonusTiles, giftTiles }) {
  const base = rowPoints(row);
  let swing;
  if (key === trapTile) {
    // The trailing team answers it (+600) — and if the leader is the one who
    // picked it and missed, the leader also loses 600.
    swing = TRAP_POINTS * 2;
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
  trapTile = null,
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
      swing += tileSwing(key, row, { trapTile, bonusTiles, giftTiles });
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
