/**
 * Progress, scoring, unlocking and persistence for PyQuest.
 * Pure logic: no DOM access, so it can be unit-tested with Node.
 */

export const STORAGE_KEY = 'pyquest.v2';
const STATE_VERSION = 1;

const LEVEL_DEFAULTS = Object.freeze({
  completed: false,
  bestStars: 0,
  code: null,
  hintsRevealed: 0,
  solutionSeen: false,
  failedSubmits: 0,
  lastPassedAt: null,
});

function clampInt(value, min, max, fallback = 0) {
  const number = typeof value === 'number' ? value : Number.NaN;
  if (!Number.isFinite(number)) return fallback;
  return Math.min(max, Math.max(min, Math.trunc(number)));
}

function cloneLevel(record) {
  return { ...LEVEL_DEFAULTS, ...record };
}

function normalizeLevel(raw) {
  if (!raw || typeof raw !== 'object') return cloneLevel({});
  return {
    completed: raw.completed === true,
    bestStars: clampInt(raw.bestStars, 0, 3, 0),
    code: typeof raw.code === 'string' ? raw.code : null,
    hintsRevealed: clampInt(raw.hintsRevealed, 0, 3, 0),
    solutionSeen: raw.solutionSeen === true,
    failedSubmits: clampInt(raw.failedSubmits, 0, 100000, 0),
    lastPassedAt: typeof raw.lastPassedAt === 'string' ? raw.lastPassedAt : null,
  };
}

function freshState() {
  return { version: STATE_VERSION, freeMode: false, levels: {} };
}

function normalizeState(raw) {
  const state = freshState();
  if (!raw || typeof raw !== 'object') return state;
  state.freeMode = raw.freeMode === true;
  if (raw.levels && typeof raw.levels === 'object' && !Array.isArray(raw.levels)) {
    for (const [id, value] of Object.entries(raw.levels)) {
      if (value && typeof value === 'object') state.levels[id] = normalizeLevel(value);
    }
  }
  return state;
}

/**
 * Compute the star rating for one successful attempt.
 * 3★: no hint and no earlier failed submit; 2★: no solution viewed;
 * 1★: solution was viewed.
 */
export function rateStars({ hintsRevealed = 0, solutionSeen = false, failedSubmits = 0, passed = true } = {}) {
  if (!passed) return 0;
  if (solutionSeen) return 1;
  if (hintsRevealed === 0 && failedSubmits === 0) return 3;
  return 2;
}

/** Total XP contributed by a level record. Completed levels only. */
export function xpForLevel(record) {
  if (!record || record.completed !== true) return 0;
  const stars = clampInt(record.bestStars ?? record.stars, 0, 3, 0);
  return 10 + stars * 5;
}

/**
 * Levels currently reachable. Sequential by default: the first unfinished
 * level is the frontier, while already-completed levels stay reachable.
 * Free mode reveals every level but never mutates stored progress.
 */
export function getUnlockedIds(levels, snapshot = freshState()) {
  if (!Array.isArray(levels) || levels.length === 0) return new Set();
  const ids = levels
    .map((level) => Number(level.id))
    .filter((id) => Number.isFinite(id))
    .sort((a, b) => a - b);
  if (snapshot?.freeMode === true) return new Set(ids);

  const completed = (id) => {
    const record = snapshot?.levels?.[id] ?? snapshot?.levels?.[String(id)];
    return record?.completed === true;
  };

  const unlocked = new Set();
  let frontierOpen = true;
  for (const id of ids) {
    const done = completed(id);
    if (frontierOpen || done) unlocked.add(id);
    if (frontierOpen && !done) frontierOpen = false;
  }
  return unlocked;
}

export class ProgressStore {
  constructor(storage = globalThis.localStorage, key = STORAGE_KEY) {
    this.storage = storage;
    this.key = key;
    this.state = this._load();
  }

  _load() {
    try {
      const raw = this.storage?.getItem(this.key);
      if (!raw) return freshState();
      return normalizeState(JSON.parse(raw));
    } catch {
      return freshState();
    }
  }

  _save() {
    try {
      this.storage?.setItem(this.key, JSON.stringify(this.state));
    } catch {
      // Storage can be unavailable or full (private mode). The session still
      // works in memory; losing persistence should not break the app.
    }
  }

  getSnapshot() {
    return {
      version: this.state.version,
      freeMode: this.state.freeMode,
      levels: Object.fromEntries(
        Object.entries(this.state.levels).map(([id, record]) => [id, normalizeLevel(record)])
      ),
    };
  }

  getLevel(id) {
    return cloneLevel(this.state.levels[id]);
  }

  setCode(id, code) {
    const next = { ...this.getLevel(id), code: typeof code === 'string' ? code : null };
    this.state.levels[id] = next;
    this._save();
    return cloneLevel(next);
  }

  revealHint(id, index) {
    const clamped = clampInt(index, 0, 2, 0);
    const current = this.getLevel(id);
    const next = { ...current, hintsRevealed: Math.max(current.hintsRevealed, clamped + 1) };
    this.state.levels[id] = next;
    this._save();
    return next.hintsRevealed;
  }

  recordFailedSubmit(id) {
    const current = this.getLevel(id);
    const next = { ...current, failedSubmits: current.failedSubmits + 1 };
    this.state.levels[id] = next;
    this._save();
    return next.failedSubmits;
  }

  markSolutionSeen(id) {
    const next = { ...this.getLevel(id), solutionSeen: true };
    this.state.levels[id] = next;
    this._save();
    return cloneLevel(next);
  }

  completeLevel(id) {
    const previous = this.getLevel(id);
    const attemptStars = rateStars(previous);
    const bestStars = Math.max(previous.bestStars, attemptStars);
    const next = {
      ...previous,
      completed: true,
      bestStars,
      lastPassedAt: new Date().toISOString(),
    };
    this.state.levels[id] = next;
    this._save();
    return {
      attemptStars,
      bestStars,
      firstCompletion: previous.completed !== true,
      xpGained: xpForLevel(next) - xpForLevel(previous),
    };
  }

  isFreeMode() {
    return this.state.freeMode === true;
  }

  setFreeMode(enabled) {
    this.state.freeMode = enabled === true;
    this._save();
    return this.state.freeMode;
  }

  getUnlockedIds(levels) {
    return getUnlockedIds(levels, this.state);
  }

  getTotals(levels) {
    const list = Array.isArray(levels) ? levels : [];
    let completed = 0;
    let stars = 0;
    let xp = 0;
    for (const level of list) {
      const record = this.getLevel(level.id);
      if (record.completed) {
        completed += 1;
        stars += record.bestStars;
        xp += xpForLevel(record);
      }
    }
    return {
      completed,
      stars,
      xp,
      availableLevels: list.length,
      totalStars: list.length * 3,
    };
  }

  reset() {
    this.state = freshState();
    this._save();
  }
}
