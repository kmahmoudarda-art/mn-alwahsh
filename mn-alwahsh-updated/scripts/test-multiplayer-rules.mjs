import assert from 'node:assert/strict';
import * as R from '../src/utils/multiplayerRules.js';

const base = {
  numCategories: 6,
  trapTiles: { '0-5': 600 },
  bonusTiles: {},
  giftTiles: {},
  teamLifelines: { 1: { trap: true }, 2: { trap: true } }, // double already spent
  usedLucky: { 1: true, 2: true },
  luckyUsed: true,
  luckyCell: null,
};
const allBut = (keep) => {
  const s = new Set();
  for (let c = 0; c < 6; c++) for (let r = 0; r < 6; r++) s.add(`${c}-${r}`);
  keep.forEach(k => s.delete(k));
  return s;
};

// The reported bug: one trap tile left, gap under 1000 — the trailing team can
// still cover it (+600 for them, -600 for the leader who missed it).
for (const gap of [100, 600, 999, 1200]) {
  assert.ok(R.canTrailingTeamStillWin({ ...base, scores: { 1: 5000 + gap, 2: 5000 }, answeredTiles: allBut(['0-5']) }), `trap, gap ${gap}`);
}
// …but not a gap bigger than the trap can swing.
assert.ok(!R.canTrailingTeamStillWin({ ...base, scores: { 1: 6201, 2: 5000 }, answeredTiles: allBut(['0-5']) }));
// One ordinary 600 tile left: a gap of 700 is out of reach.
assert.ok(!R.canTrailingTeamStillWin({ ...base, scores: { 1: 5700, 2: 5000 }, answeredTiles: allBut(['1-4']) }));
assert.ok(R.canTrailingTeamStillWin({ ...base, scores: { 1: 5600, 2: 5000 }, answeredTiles: allBut(['1-4']) })); // tie still possible
// Bonus tile pays more than its face value (200 × 1.5 = 300).
assert.ok(R.canTrailingTeamStillWin({ ...base, bonusTiles: { '1-0': 200 }, scores: { 1: 5300, 2: 5000 }, answeredTiles: allBut(['1-0']) }));
assert.ok(!R.canTrailingTeamStillWin({ ...base, bonusTiles: { '1-0': 200 }, scores: { 1: 5301, 2: 5000 }, answeredTiles: allBut(['1-0']) }));
// A positive gift on the last tile counts, a negative one does not.
assert.ok(R.canTrailingTeamStillWin({ ...base, giftTiles: { '1-0': { kind: 'points', value: 200 } }, scores: { 1: 5400, 2: 5000 }, answeredTiles: allBut(['1-0']) }));
assert.ok(!R.canTrailingTeamStillWin({ ...base, giftTiles: { '1-0': { kind: 'points', value: -150 } }, scores: { 1: 5300, 2: 5000 }, answeredTiles: allBut(['1-0']) }));
// An unspent luck card keeps the trailing team alive.
assert.ok(R.canTrailingTeamStillWin({ ...base, usedLucky: { 1: true, 2: false }, scores: { 1: 7000, 2: 5000 }, answeredTiles: allBut(['1-0']) }));
// Unspent "double" keeps a 600-pt swing alive.
assert.ok(R.canTrailingTeamStillWin({ ...base, teamLifelines: { 1: {}, 2: {} }, scores: { 1: 5800, 2: 5000 }, answeredTiles: allBut(['1-0']) }));
// Tied / empty board never ends early.
assert.ok(R.canTrailingTeamStillWin({ ...base, scores: { 1: 5, 2: 5 }, answeredTiles: allBut(['1-0']) }));
assert.ok(R.canTrailingTeamStillWin({ ...base, scores: { 1: 9, 2: 5 }, answeredTiles: allBut([]) }));

// A 200-tier trap is worth 200 both ways.
assert.ok(R.canTrailingTeamStillWin({ ...base, trapTiles: { '0-1': 200 }, scores: { 1: 5400, 2: 5000 }, answeredTiles: allBut(['0-1']) }));
assert.ok(!R.canTrailingTeamStillWin({ ...base, trapTiles: { '0-1': 200 }, scores: { 1: 5401, 2: 5000 }, answeredTiles: allBut(['0-1']) }));
// A golden tile left: the trailing team can steal it for 1000.
assert.ok(R.canTrailingTeamStillWin({ ...base, goldenTile: '1-4', scores: { 1: 6000, 2: 5000 }, answeredTiles: allBut(['1-4']) }));
assert.ok(!R.canTrailingTeamStillWin({ ...base, goldenTile: '1-4', scores: { 1: 6001, 2: 5000 }, answeredTiles: allBut(['1-4']) }));

// Trap tiles: exactly one per tier, valued at the tier's points, avoiding excluded tiles.
for (let i = 0; i < 200; i++) {
  const excluded = { '0-5': 1, '2-4': 1, '3-0': 1 };
  const t = R.pickTrapTiles(6, excluded);
  const keys = Object.keys(t);
  assert.equal(keys.length, 3);
  assert.deepEqual(Object.values(t).sort((a, b) => a - b), [200, 400, 600]);
  assert.ok(keys.every(k => !excluded[k] && R.rowPoints(Number(k.split('-')[1])) === t[k]));
}
// Golden: always a 600-tier tile.
for (let i = 0; i < 100; i++) {
  const k = R.pickGoldenTile(6, { '0-4': 1 });
  assert.ok(k && !['0-4'].includes(k) && Number(k.split('-')[1]) >= 4);
}
// Golden availability: owner only — until it is the last tile on its side.
const none = new Set();
const gArgs = { goldenTile: '1-4', numCategories: 6, answeredTiles: none };
assert.ok(R.goldenAvailable({ ...gArgs, goldenOwner: 1, team: 1 }));
assert.ok(!R.goldenAvailable({ ...gArgs, goldenOwner: 1, team: 2 }));
assert.ok(!R.goldenAvailable({ ...gArgs, goldenOwner: null, team: 1 }));
const allDone = allBut(['1-4']); // everything but the golden answered
assert.ok(R.goldenAvailable({ ...gArgs, answeredTiles: allDone, goldenOwner: null, team: 2 }));
assert.ok(R.goldenAvailable({ ...gArgs, answeredTiles: allDone, goldenOwner: 1, team: 2 }));
const almost = allBut(['1-4', '0-0']); // one other tile still open
assert.ok(!R.goldenAvailable({ ...gArgs, answeredTiles: almost, goldenOwner: null, team: 2 }));
// a whole side finished is NOT enough
const side1 = new Set();
for (let c = 0; c < 3; c++) for (let r = 0; r < 6; r++) if (`${c}-${r}` !== '1-4') side1.add(`${c}-${r}`);
assert.ok(!R.goldenAvailable({ ...gArgs, answeredTiles: side1, goldenOwner: null, team: 2 }));

// Gifts: 8 marked tiles, exactly 4 hold a gift, never on excluded tiles.
for (let i = 0; i < 200; i++) {
  const excluded = { '0-5': 1, '2-4': 1, '3-0': 1 };
  const g = R.pickGiftTiles(6, excluded);
  const keys = Object.keys(g);
  assert.equal(keys.length, 8);
  assert.ok(keys.every(k => !excluded[k]));
  const real = keys.filter(k => g[k]);
  assert.equal(real.length, 4);
  assert.ok(real.every(k => R.GIFT_TABLE.some(t => t.kind === g[k].kind && t.value === g[k].value && t.id === g[k].id)));
}
// every gift in the table is reachable
const seen = new Set();
for (let i = 0; i < R.GIFT_TABLE.length; i++) seen.add(JSON.stringify(R.rollGift(() => (i + 0.5) / R.GIFT_TABLE.length)));
assert.equal(seen.size, R.GIFT_TABLE.length);
assert.equal(R.giftLabel({ kind: 'points', value: -150 }), '-150 نقطة');
assert.equal(R.giftLabel({ kind: 'points', value: 50 }), '+50 نقطة');

console.log('multiplayer rules: all tests passed');
