import test from 'node:test';
import assert from 'node:assert/strict';
import {
  ProgressStore,
  rateStars,
  xpForLevel,
  getUnlockedIds,
} from '../js/store.mjs';

class MemoryStorage {
  constructor(initial = {}) {
    this.map = new Map(Object.entries(initial));
  }
  getItem(key) {
    return this.map.has(key) ? this.map.get(key) : null;
  }
  setItem(key, value) {
    this.map.set(key, String(value));
  }
  removeItem(key) {
    this.map.delete(key);
  }
}

const LEVELS = [1, 2, 3, 4, 5].map((id) => ({ id }));

test('rateStars: no hints, no failures, not seen solution => 3', () => {
  assert.equal(rateStars({ hintsRevealed: 0, solutionSeen: false, failedSubmits: 0 }), 3);
});

test('rateStars: using a hint caps at 2', () => {
  assert.equal(rateStars({ hintsRevealed: 1, solutionSeen: false, failedSubmits: 0 }), 2);
});

test('rateStars: a failed submit caps at 2', () => {
  assert.equal(rateStars({ hintsRevealed: 0, solutionSeen: false, failedSubmits: 1 }), 2);
});

test('rateStars: seeing the reference answer gives 1 star', () => {
  assert.equal(rateStars({ hintsRevealed: 3, solutionSeen: true, failedSubmits: 4 }), 1);
});

test('rateStars: not passed gives 0', () => {
  assert.equal(rateStars({ passed: false }), 0);
});

test('xpForLevel: only completed levels give XP, 10 + 5 per star', () => {
  assert.equal(xpForLevel(null), 0);
  assert.equal(xpForLevel({ completed: false, bestStars: 3 }), 0);
  assert.equal(xpForLevel({ completed: true, bestStars: 3 }), 25);
  assert.equal(xpForLevel({ completed: true, bestStars: 2 }), 20);
  assert.equal(xpForLevel({ completed: true, bestStars: 1 }), 15);
  assert.equal(xpForLevel({ completed: true, bestStars: 99, stars: 2 }), 25);
});

test('fresh store starts empty and has safe defaults', () => {
  const store = new ProgressStore(new MemoryStorage());
  assert.deepEqual(store.getLevel(1), {
    completed: false,
    bestStars: 0,
    code: null,
    hintsRevealed: 0,
    solutionSeen: false,
    failedSubmits: 0,
    lastPassedAt: null,
  });
  assert.equal(store.isFreeMode(), false);
  assert.deepEqual([...store.getUnlockedIds(LEVELS)], [1]);
});

test('corrupted saved state falls back to an empty state', () => {
  const store = new ProgressStore(new MemoryStorage({ 'pyquest.v2': '{not json' }));
  assert.deepEqual([...store.getUnlockedIds(LEVELS)], [1]);
  assert.equal(store.getTotals(LEVELS).xp, 0);
});

test('saved state with wrong shapes is sanitised', () => {
  const raw = JSON.stringify({
    version: 1,
    freeMode: 'yes',
    levels: {
      1: { completed: true, bestStars: 9, hintsRevealed: -4, failedSubmits: '2', code: 42 },
    },
  });
  const store = new ProgressStore(new MemoryStorage({ 'pyquest.v2': raw }));
  const level = store.getLevel(1);
  assert.equal(level.completed, true);
  assert.equal(level.bestStars, 3);
  assert.equal(level.hintsRevealed, 0);
  assert.equal(level.failedSubmits, 0);
  assert.equal(level.code, null);
  assert.equal(store.isFreeMode(), false);
});

test('code drafts are saved and restored', () => {
  const storage = new MemoryStorage();
  const store = new ProgressStore(storage);
  store.setCode(1, 'print("draft")');
  const restored = new ProgressStore(storage);
  assert.equal(restored.getLevel(1).code, 'print("draft")');
});

test('hints reveal incrementally and are persisted', () => {
  const storage = new MemoryStorage();
  const store = new ProgressStore(storage);
  assert.equal(store.revealHint(1, 0), 1);
  assert.equal(store.revealHint(1, 0), 1);
  assert.equal(store.revealHint(1, 1), 2);
  assert.equal(store.revealHint(1, 2), 3);
  assert.equal(store.getLevel(1).hintsRevealed, 3);
  assert.equal(new ProgressStore(storage).getLevel(1).hintsRevealed, 3);
});

test('failed submits increment a persistent counter', () => {
  const storage = new MemoryStorage();
  const store = new ProgressStore(storage);
  store.recordFailedSubmit(1);
  store.recordFailedSubmit(1);
  assert.equal(new ProgressStore(storage).getLevel(1).failedSubmits, 2);
});

test('marking solution seen is persistent', () => {
  const storage = new MemoryStorage();
  const store = new ProgressStore(storage);
  store.markSolutionSeen(1);
  assert.equal(new ProgressStore(storage).getLevel(1).solutionSeen, true);
});

test('completing on first try gives 3 stars and 25 XP', () => {
  const storage = new MemoryStorage();
  const store = new ProgressStore(storage);
  const outcome = store.completeLevel(1);
  assert.equal(outcome.attemptStars, 3);
  assert.equal(outcome.bestStars, 3);
  assert.equal(outcome.firstCompletion, true);
  assert.equal(outcome.xpGained, 25);
  const level = store.getLevel(1);
  assert.equal(level.completed, true);
  assert.equal(level.bestStars, 3);
  assert.ok(level.lastPassedAt);
});

test('a hint before completion limits the first pass to 2 stars', () => {
  const store = new ProgressStore(new MemoryStorage());
  store.revealHint(1, 0);
  const outcome = store.completeLevel(1);
  assert.equal(outcome.attemptStars, 2);
  assert.equal(outcome.bestStars, 2);
  assert.equal(outcome.xpGained, 20);
});

test('viewing the solution gives 1 star even with no hints', () => {
  const store = new ProgressStore(new MemoryStorage());
  store.markSolutionSeen(1);
  const outcome = store.completeLevel(1);
  assert.equal(outcome.attemptStars, 1);
  assert.equal(outcome.xpGained, 15);
});

test('best stars never go down and XP is not double-counted', () => {
  const storage = new MemoryStorage();
  const store = new ProgressStore(storage);
  store.completeLevel(1);
  const again = store.completeLevel(1);
  assert.equal(again.attemptStars, 3);
  assert.equal(again.bestStars, 3);
  assert.equal(again.firstCompletion, false);
  assert.equal(again.xpGained, 0);

  const store2 = new ProgressStore(new MemoryStorage());
  store2.recordFailedSubmit(2);
  assert.equal(store2.completeLevel(2).bestStars, 2);
  store2.markSolutionSeen(2);
  const worse = store2.completeLevel(2);
  assert.equal(worse.attemptStars, 1);
  assert.equal(worse.bestStars, 2);
  assert.equal(worse.xpGained, 0);
});

test('unlock is sequential and stops at the first unfinished level', () => {
  const store = new ProgressStore(new MemoryStorage());
  store.completeLevel(1);
  assert.deepEqual([...store.getUnlockedIds(LEVELS)], [1, 2]);
  store.completeLevel(2);
  assert.deepEqual([...store.getUnlockedIds(LEVELS)], [1, 2, 3]);
});

test('free mode unlocks all levels temporarily and closes cleanly', () => {
  const store = new ProgressStore(new MemoryStorage());
  store.completeLevel(1);
  store.setFreeMode(true);
  assert.deepEqual([...store.getUnlockedIds(LEVELS)], [1, 2, 3, 4, 5]);
  store.setFreeMode(false);
  assert.deepEqual([...store.getUnlockedIds(LEVELS)], [1, 2]);
});

test('completed levels remain reachable when free mode is switched off', () => {
  const store = new ProgressStore(new MemoryStorage());
  store.setFreeMode(true);
  store.completeLevel(3);
  store.setFreeMode(false);
  assert.deepEqual([...store.getUnlockedIds(LEVELS)], [1, 3]);
});

test('totals count completed levels, stars, and XP', () => {
  const store = new ProgressStore(new MemoryStorage());
  assert.deepEqual(store.getTotals(LEVELS), {
    completed: 0,
    stars: 0,
    xp: 0,
    availableLevels: 5,
    totalStars: 15,
  });
  store.completeLevel(1);
  store.revealHint(2, 0);
  store.completeLevel(2);
  assert.deepEqual(store.getTotals(LEVELS), {
    completed: 2,
    stars: 5,
    xp: 45,
    availableLevels: 5,
    totalStars: 15,
  });
});

test('reset clears progress and free mode', () => {
  const storage = new MemoryStorage();
  const store = new ProgressStore(storage);
  store.setFreeMode(true);
  store.completeLevel(1);
  store.setCode(1, 'x');
  store.reset();
  assert.equal(store.isFreeMode(), false);
  assert.equal(store.getLevel(1).completed, false);
  assert.equal(store.getLevel(1).code, null);
  assert.equal(new ProgressStore(storage).getLevel(1).completed, false);
});

test('unknown or invalid ids are tolerated', () => {
  const store = new ProgressStore(new MemoryStorage());
  const record = store.getLevel('nope');
  assert.equal(record.completed, false);
  store.setCode('nope', 'x');
  store.revealHint('nope', 5);
  assert.equal(store.getLevel('nope').hintsRevealed, 3);
});

test('getUnlockedIds handles an empty level list', () => {
  assert.deepEqual([...getUnlockedIds([], { freeMode: false, levels: {} })], []);
});
