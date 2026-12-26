/**
 * PyQuest single-page app: routing, home, level workspace, engine wiring and
 * all interactive handlers. Kept framework-free so the site stays offline and
 * easy to host from any static server.
 */

import { ProgressStore } from './store.mjs';
import { Engine } from './engine.mjs';
import { CodeEditor, escapeHtml, highlightPython } from './editor.mjs';

const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

const HINT_TIERS = ['思路', '关键语法', '检查清单'];
const CN_NUMBERS = ['零', '一', '二', '三', '四', '五', '六', '七', '八', '九', '十'];
const LOCK_SVG =
  '<svg class="lock-mini" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="11" width="14" height="9" rx="2"></rect><path d="M8 11V8a4 4 0 0 1 8 0v3"></path></svg>';

const state = {
  data: null,
  meta: null,
  chapters: [],
  levels: [],
  chaptersById: new Map(),
  levelsById: new Map(),
  chapterLevels: new Map(),
  store: null,
  engine: null,
  editor: null,
  unlocked: new Set(),
  currentView: null,
  currentLevelId: null,
  busy: null,
  bootError: null,
  runSeq: 0,
};

let toastTimer = null;
let confirmResolver = null;

// ---------------------------------------------------------------------------
// Small helpers
// ---------------------------------------------------------------------------

function reducedMotion() {
  return window.matchMedia('(prefers-reduced-motion: reduce)').matches;
}

function memoryStorage() {
  const map = new Map();
  return {
    getItem: (key) => (map.has(key) ? map.get(key) : null),
    setItem: (key, value) => map.set(key, String(value)),
    removeItem: (key) => map.delete(key),
  };
}

function pad2(value) {
  return String(value).padStart(2, '0');
}

function chapterNumber(chapterId) {
  return CN_NUMBERS[chapterId] ?? String(chapterId);
}

function formatMs(ms) {
  const value = Number(ms);
  if (!Number.isFinite(value)) return '';
  if (value >= 1000) return `${(value / 1000).toFixed(2)} 秒`;
  return `${Math.round(value)} 毫秒`;
}

function showToast(message, tone = 'info') {
  const toast = $('#toast');
  if (!toast) return;
  toast.textContent = message;
  toast.classList.toggle('is-error', tone === 'error');
  toast.classList.add('is-visible');
  window.clearTimeout(toastTimer);
  toastTimer = window.setTimeout(() => toast.classList.remove('is-visible'), 3600);
}

function markdownToHtml(text) {
  const source = String(text ?? '');
  if (window.marked && typeof window.marked.parse === 'function') {
    return window.marked.parse(source, { gfm: true, breaks: false });
  }
  return source
    .split(/\n{2,}/)
    .map((chunk) => `<p>${escapeHtml(chunk).replace(/\n/g, '<br>')}</p>`)
    .join('');
}

/** Highlight Python fenced blocks returned by marked. */
function enhanceCodeBlocks(root) {
  if (!root) return;
  for (const code of $$('pre code', root)) {
    const classes = Array.from(code.classList);
    const languageClass = classes.find((name) => name.startsWith('language-'));
    const language = languageClass ? languageClass.slice('language-'.length).toLowerCase() : '';
    if (language && language !== 'python' && language !== 'py') continue;
    if (code.dataset.highlighted === 'true') continue;
    const source = code.textContent ?? '';
    code.innerHTML = highlightPython(source);
    code.dataset.highlighted = 'true';
  }
}

async function copyText(text) {
  try {
    if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
      await navigator.clipboard.writeText(text);
      return true;
    }
  } catch {
    // Fall through to the legacy path (for non-secure contexts).
  }
  try {
    const area = document.createElement('textarea');
    area.value = text;
    area.setAttribute('readonly', '');
    area.style.position = 'fixed';
    area.style.opacity = '0';
    area.style.pointerEvents = 'none';
    document.body.append(area);
    area.select();
    const ok = document.execCommand('copy');
    area.remove();
    return ok;
  } catch {
    return false;
  }
}

// ---------------------------------------------------------------------------
// Data loading + boot
// ---------------------------------------------------------------------------

async function loadData() {
  const response = await fetch('data/levels.json', { cache: 'no-store' });
  if (!response.ok) throw new Error(`无法读取关卡数据（HTTP ${response.status}）`);
  const data = await response.json();
  if (!data || !Array.isArray(data.levels) || !Array.isArray(data.chapters)) {
    throw new Error('关卡数据格式不正确。');
  }

  state.data = data;
  state.meta = data.meta || {};
  state.chapters = data.chapters.slice().sort((a, b) => a.id - b.id);
  state.levels = data.levels.slice().sort((a, b) => a.id - b.id);
  state.chaptersById = new Map(state.chapters.map((chapter) => [chapter.id, chapter]));
  state.levelsById = new Map(state.levels.map((level) => [level.id, level]));
  state.chapterLevels = new Map(state.chapters.map((chapter) => [chapter.id, []]));
  for (const level of state.levels) {
    if (!state.chapterLevels.has(level.chapterId)) state.chapterLevels.set(level.chapterId, []);
    state.chapterLevels.get(level.chapterId).push(level);
  }
  for (const levels of state.chapterLevels.values()) {
    levels.sort((a, b) => a.orderInChapter - b.orderInChapter);
  }
}

function renderLoadError(error) {
  const view = $('#view');
  if (!view) return;
  view.innerHTML = `
    <div class="boot-screen">
      <div class="brand-mark" aria-hidden="true">&gt;_</div>
      <strong>关卡数据没有加载成功</strong>
      <p>${escapeHtml(error?.message || '请确认页面是通过本地服务器打开的。')}</p>
      <button class="btn btn-primary" type="button" data-action="reload-page">重新加载</button>
    </div>
  `;
}

async function boot() {
  if (document.documentElement.classList.contains('file-protocol')) return;

  let storage = null;
  try {
    storage = window.localStorage;
  } catch {
    storage = null;
  }
  state.store = new ProgressStore(storage || memoryStorage());

  installEventListeners();
  installDialogListeners();

  try {
    await loadData();
  } catch (error) {
    renderLoadError(error);
    return;
  }

  state.unlocked = state.store.getUnlockedIds(state.levels);
  updateTopbar();
  startEngine();
  window.addEventListener('hashchange', handleRoute);
  handleRoute();
}

// ---------------------------------------------------------------------------
// Python engine lifecycle
// ---------------------------------------------------------------------------

function engineReadyMessage() {
  return 'Python 引擎还在启动，请稍等几秒再试。';
}

function engineProblemMessage() {
  if (state.engine?.status === 'error') return 'Python 引擎出错了，请先点击「重试引擎」。';
  return engineReadyMessage();
}

function startEngine() {
  const workerUrl = new URL('js/pyworker.js', document.baseURI).href;
  state.engine = new Engine({
    workerUrl,
    onStateChange: handleEngineState,
  });
  updateEngineUi(state.engine.status);
  updateIdleConsoleStatus();
  state.engine.start().catch((error) => {
    state.bootError = error;
    showEngineBanner(
      `${error?.message || 'Python 引擎启动失败。'} 请确认页面是通过启动脚本打开的，然后点击「重试引擎」。`
    );
    updateActionButtons();
  });
}

function handleEngineState(status) {
  updateEngineUi(status);
  if (status === 'error') {
    if (!state.bootError) {
      showEngineBanner('Python 引擎意外中断了。你的代码已经自动保存，点击「重试引擎」恢复。');
    }
  } else if (status === 'ready') {
    state.bootError = null;
    hideEngineBanner();
  } else {
    hideEngineBanner();
  }
  updateIdleConsoleStatus();
  updateActionButtons();
}

function updateEngineUi(status) {
  const chip = $('#engine-chip');
  const label = $('#engine-label');
  if (!chip || !label) return;

  chip.classList.remove('is-loading', 'is-ready', 'is-error', 'is-restarting');
  let className = 'is-loading';
  let text = '引擎启动中';
  let title = 'Python 运行环境启动中';

  if (status === 'ready') {
    className = 'is-ready';
    text = 'Python 就绪';
    const version = state.engine?.pythonVersion ? ` ${state.engine.pythonVersion}` : '';
    title = `Python${version} 已就绪（在浏览器本地运行）`;
  } else if (status === 'error') {
    className = 'is-error';
    text = '引擎异常';
    title = 'Python 引擎异常，请点击重试';
  } else if (status === 'restarting') {
    className = 'is-restarting';
    text = '正在重启';
    title = 'Python 引擎正在重启';
  } else if (status === 'idle') {
    text = '引擎待命';
  }

  chip.classList.add(className);
  chip.title = title;
  label.textContent = text;
}

function showEngineBanner(message) {
  const banner = $('#engine-banner');
  const detail = $('#engine-banner-detail');
  if (!banner) return;
  banner.hidden = false;
  if (detail) detail.textContent = message;
}

function hideEngineBanner() {
  const banner = $('#engine-banner');
  if (banner) banner.hidden = true;
}

function retryEngine() {
  if (!state.engine) {
    startEngine();
    return;
  }
  if (state.engine.status === 'ready') return;
  state.bootError = null;
  hideEngineBanner();
  state.engine.start().catch((error) => {
    state.bootError = error;
    showEngineBanner(
      `${error?.message || 'Python 引擎启动失败。'} 请确认页面是通过启动脚本打开的，然后点击「重试引擎」。`
    );
    updateActionButtons();
  });
}

function updateIdleConsoleStatus() {
  const statusEl = $('#console-status');
  if (!statusEl || statusEl.dataset.idle !== 'true') return;
  const engineStatus = state.engine?.status || 'loading';
  let text = '引擎启动中';
  let className = 'console-status is-running';
  if (engineStatus === 'ready') {
    text = '等待运行';
    className = 'console-status';
  } else if (engineStatus === 'error') {
    text = '引擎异常';
    className = 'console-status is-error';
  } else if (engineStatus === 'restarting') {
    text = '正在重启引擎';
    className = 'console-status is-running';
  } else if (engineStatus === 'idle') {
    text = '引擎待命';
    className = 'console-status';
  }
  statusEl.className = className;
  statusEl.textContent = text;
}

function setConsoleStatus(kind, text) {
  const statusEl = $('#console-status');
  if (!statusEl) return;
  statusEl.dataset.idle = 'false';
  statusEl.className = 'console-status';
  if (kind === 'ok') statusEl.classList.add('is-ok');
  if (kind === 'error') statusEl.classList.add('is-error');
  if (kind === 'running') statusEl.classList.add('is-running');
  statusEl.textContent = text;
}

// ---------------------------------------------------------------------------
// Top bar, routing and navigation
// ---------------------------------------------------------------------------

function updateTopbar() {
  if (!state.store) return;
  const totals = state.store.getTotals(state.levels);
  const progress = $('#stat-progress');
  const stars = $('#stat-stars');
  const xp = $('#stat-xp');
  if (progress) progress.textContent = `${totals.completed}/${totals.availableLevels}`;
  if (stars) stars.textContent = `${totals.stars}/${totals.totalStars}`;
  if (xp) xp.textContent = String(totals.xp);
}

function getRecommendedLevelId() {
  const firstIncomplete = state.levels.find((level) => !state.store.getLevel(level.id).completed);
  if (firstIncomplete) return firstIncomplete.id;
  return state.levels[0]?.id ?? null;
}

function getRecommendedChapterId() {
  const level = state.levelsById.get(getRecommendedLevelId());
  return level?.chapterId ?? null;
}

function chapterIsAccessible(chapterId) {
  return (state.chapterLevels.get(chapterId) || []).some((level) => state.unlocked.has(level.id));
}

function navigateToLevel(levelId) {
  const id = Number(levelId);
  const level = state.levelsById.get(id);
  if (!level) return;
  if (!state.unlocked.has(id)) {
    showToast('这一关还没解锁，先完成前面的关卡吧。也可以打开左侧「自由模式」预览全部关卡。');
    return;
  }
  setSidebarOpen(false);
  const targetHash = `#/level/${id}`;
  if (location.hash === targetHash) {
    if (state.currentView === 'level' && state.currentLevelId === id) return;
    handleRoute();
  } else {
    location.hash = targetHash;
  }
}

function navigateHome() {
  const hash = location.hash;
  if (hash === '#/home' || hash === '' || hash === '#') {
    if (state.currentView === 'home') renderHome();
    else location.hash = '#/home';
  } else {
    location.hash = '#/home';
  }
}

function navigateRecommended() {
  const id = getRecommendedLevelId();
  if (id === null) {
    showToast('还没有可用的关卡。');
    return;
  }
  navigateToLevel(id);
}

function handleRoute() {
  if (!state.store) return;

  const successDialog = $('#success-dialog');
  if (successDialog?.open) successDialog.close();
  setSidebarOpen(false);

  const hash = location.hash || '#/home';
  const match = /^#\/level\/(\d+)$/.exec(hash);

  if (match) {
    const id = Number(match[1]);
    const level = state.levelsById.get(id);
    if (!level) {
      showToast('找不到这一关。');
      if (location.hash !== '#/home') location.hash = '#/home';
      return;
    }
    state.unlocked = state.store.getUnlockedIds(state.levels);
    if (!state.unlocked.has(id)) {
      showToast('这一关还没解锁，先完成前面的关卡吧。');
      if (location.hash !== '#/home') location.hash = '#/home';
      else renderHome();
      return;
    }
    renderLevel(level);
  } else if (hash === '#/home' || hash === '#' || hash === '#/') {
    renderHome();
  } else {
    location.hash = '#/home';
  }
}

function setSidebarOpen(open) {
  if (state.currentView !== 'level') {
    document.body.classList.remove('sidebar-open');
    return;
  }
  document.body.classList.toggle('sidebar-open', Boolean(open));
  const button = $('.mobile-map-btn');
  if (button) button.setAttribute('aria-expanded', open ? 'true' : 'false');
}

// ---------------------------------------------------------------------------
// Home view
// ---------------------------------------------------------------------------

function heroCodeSample() {
  return [
    'name = "Python"',
    'level = 1',
    'print(f"Hello, {name}!")',
    'print(f"第 {level} 关，出发！")',
  ].join('\n');
}

function mapNodeHtml(level, recommendedId) {
  const record = state.store.getLevel(level.id);
  const locked = !state.unlocked.has(level.id);
  const isCurrent = level.id === recommendedId && !record.completed && !locked;
  const classes = ['map-node'];
  if (record.completed) classes.push('is-complete');
  if (isCurrent) classes.push('is-current');
  if (locked) classes.push('is-locked');

  let stateLabel = locked ? '未解锁' : record.completed ? `已完成，最佳 ${record.bestStars} 星` : isCurrent ? '当前关卡' : '已解锁';
  if (level.id === recommendedId && record.completed) stateLabel = '推荐复习';
  const label = `第 ${level.orderInChapter} 关 · ${level.title}（${stateLabel}）`;
  return `
    <button
      class="${classes.join(' ')}"
      type="button"
      data-level-id="${level.id}"
      title="${escapeHtml(label)}"
      aria-label="${escapeHtml(label)}"
      ${locked ? 'aria-disabled="true"' : ''}
    >
      ${pad2(level.orderInChapter)}
      ${locked ? '<span class="node-lock" aria-hidden="true">·</span>' : ''}
    </button>
  `;
}

function chapterFeatureHtml(chapter) {
  const levels = state.chapterLevels.get(chapter.id) || [];
  const records = levels.map((level) => state.store.getLevel(level.id));
  const completed = records.filter((record) => record.completed).length;
  const allDone = levels.length === chapter.totalLevels && completed === chapter.totalLevels;
  const percent = levels.length ? Math.round((completed / levels.length) * 100) : 0;
  const recommendedId = getRecommendedLevelId();
  const nextLevel = levels.find((level) => !state.store.getLevel(level.id).completed) || levels[0];
  const ctaLabel = allDone ? '复习本章' : completed > 0 ? '继续本章' : '进入本章';
  const statusLabel = allDone ? '本章通关' : completed > 0 ? '进行中' : '已开放';
  const nodes = levels.map((level) => mapNodeHtml(level, recommendedId)).join('');
  const stars = levels.reduce((sum, level) => sum + state.store.getLevel(level.id).bestStars, 0);
  const totalStars = levels.length * 3;

  return `
    <article class="chapter-feature" data-chapter="${pad2(chapter.id)}" style="--chapter-color:${escapeHtml(chapter.color || '#0F766E')}">
      <div class="chapter-feature-main">
        <div class="chapter-kicker">
          <span class="chapter-number">CHAPTER ${pad2(chapter.id)}</span>
          <span class="status-badge ${allDone ? 'is-done' : 'is-live'}">${statusLabel}</span>
        </div>
        <h3>${escapeHtml(chapter.title)}<span>${escapeHtml(chapter.subtitle)}</span></h3>
        <p>${escapeHtml(chapter.description)}</p>
        <div class="chapter-facts">
          <span>${levels.length} 个关卡</span>
          <span>约 ${levels.length * 6} 分钟</span>
          <span>最多 ${totalStars} ★</span>
          <span>已获得 ${stars} ★</span>
        </div>
        <div class="chapter-cta">
          <button class="btn btn-primary" type="button" data-action="chapter-start" data-level-id="${nextLevel.id}">
            ${ctaLabel} <span class="btn-glyph" aria-hidden="true">→</span>
          </button>
          <span class="chapter-progress-copy">已完成 <strong>${completed}</strong> / ${levels.length}</span>
        </div>
        <div class="progress-track chapter-track" aria-hidden="true">
          <div class="progress-fill" style="width:${percent}%"></div>
        </div>
      </div>
      <div class="chapter-feature-map">
        <div class="feature-map-head">
          <span>关卡节点</span>
          <span>${completed} / ${levels.length} 完成</span>
        </div>
        <div class="feature-map-grid">
          ${nodes}
        </div>
        <div class="map-legend" aria-hidden="true">
          <span class="legend-complete"><i></i>已完成</span>
          <span class="legend-current"><i></i>当前关卡</span>
          <span class="legend-locked"><i></i>未解锁</span>
        </div>
      </div>
    </article>
  `;
}

function futureChapterCardHtml(chapter) {
  return `
    <article class="chapter-card is-locked" style="--chapter-color:${escapeHtml(chapter.color || '#0F766E')}">
      <div class="chapter-card-top">
        <span class="chapter-index">CHAPTER ${pad2(chapter.id)}</span>
        <span class="lock-badge">即将开放</span>
      </div>
      <h3>${escapeHtml(chapter.title)}</h3>
      <div class="chapter-card-subtitle">${escapeHtml(chapter.subtitle)}</div>
      <p class="chapter-card-desc">${escapeHtml(chapter.description)}</p>
    </article>
  `;
}

function chapterCardHtml(chapter) {
  const levels = state.chapterLevels.get(chapter.id) || [];
  const records = levels.map((level) => state.store.getLevel(level.id));
  const total = levels.length;
  const completed = records.filter((record) => record.completed).length;
  const allDone = total === chapter.totalLevels && completed === total;
  const accessible = chapterIsAccessible(chapter.id);
  const nextLevel = levels.find((level) => !state.store.getLevel(level.id).completed) || levels[0];
  const percent = total ? Math.round((completed / total) * 100) : 0;
  const badge = accessible
    ? `<span class="status-badge ${allDone ? 'is-done' : 'is-live'}">${allDone ? '已通关' : completed > 0 ? `已完成 ${completed}/${total}` : '可进入'}</span>`
    : '<span class="lock-badge">未解锁</span>';
  const actionLabel = allDone ? '复习本章' : completed > 0 ? '继续本章' : '进入本章';
  const action = accessible
    ? `<button class="btn btn-ghost btn-sm" type="button" data-action="chapter-start" data-level-id="${nextLevel.id}">${actionLabel} <span class="btn-glyph" aria-hidden="true">→</span></button>`
    : '<button class="btn btn-ghost btn-sm" type="button" disabled>完成上一章后解锁</button>';

  return `
    <article class="chapter-card ${accessible ? '' : 'is-locked'}" style="--chapter-color:${escapeHtml(chapter.color || '#0F766E')}">
      <div class="chapter-card-top">
        <span class="chapter-index">CHAPTER ${pad2(chapter.id)}</span>
        ${badge}
      </div>
      <h3>${escapeHtml(chapter.title)}</h3>
      <div class="chapter-card-subtitle">${escapeHtml(chapter.subtitle)}</div>
      <p class="chapter-card-desc">${escapeHtml(chapter.description)}</p>
      <div class="chapter-card-progress">
        <div class="chapter-progress-copy"><span>本章进度</span><span><strong>${completed}</strong> / ${total}</span></div>
        <div class="progress-track" aria-hidden="true">
          <div class="progress-fill" style="width:${percent}%"></div>
        </div>
      </div>
      <div class="chapter-card-footer">${action}</div>
    </article>
  `;
}

function renderHome() {
  if (!state.store || !state.meta) return;

  state.runSeq += 1;
  state.currentView = 'home';
  state.currentLevelId = null;
  state.editor = null;
  state.busy = null;
  document.body.classList.remove('sidebar-open');

  const meta = state.meta;
  const totals = state.store.getTotals(state.levels);
  const availableChapters = state.chapters.filter((chapter) => (state.chapterLevels.get(chapter.id) || []).length > 0);
  const futureChapters = state.chapters.filter((chapter) => (state.chapterLevels.get(chapter.id) || []).length === 0);
  const recommendedId = getRecommendedLevelId();
  const allDone = totals.completed === totals.availableLevels && totals.availableLevels > 0;
  const allOpen = meta.availableLevels === meta.totalLevels;
  const heroCta = totals.completed === 0 ? '开始第 1 关' : allDone ? '回到第 1 关复习' : `继续第 ${recommendedId} 关`;
  const recommendedChapterId = getRecommendedChapterId();
  const featuredChapter =
    availableChapters.find((chapter) => chapter.id === recommendedChapterId) || availableChapters[0] || null;
  const featureHtml = featuredChapter ? chapterFeatureHtml(featuredChapter) : '';
  const compactChapters = availableChapters.filter((chapter) => chapter.id !== featuredChapter?.id);
  const roadmapCards = compactChapters
    .map((chapter) => chapterCardHtml(chapter))
    .concat(futureChapters.map((chapter) => futureChapterCardHtml(chapter)));
  const roadmapHtml = roadmapCards.length ? `<div class="roadmap-grid">${roadmapCards.join('')}</div>` : '';
  const stageLabel = meta.stageLabel || (allOpen ? '100 关完整版' : '阶段样板');

  $('#view').innerHTML = `
    <div class="home-view">
      <section class="hero" aria-labelledby="hero-title">
        <div class="hero-copy">
          <div class="eyebrow">
            <span class="eyebrow-dot"></span>
            PYTHON 百关闯关
            <span class="stage-badge">${escapeHtml(stageLabel)}</span>
          </div>
          <h1 class="hero-title" id="hero-title">从第一行代码开始，<br>把 <span class="accent">Python</span> 学扎实。</h1>
          <p class="hero-lead">每天 10 分钟：读懂一小块知识，亲手写几行代码，立刻运行验证。用 ${meta.totalLevels || 100} 个短关卡，把 Python 从入门到进阶串成一条路。</p>
          <div class="hero-actions">
            <button class="btn btn-primary btn-lg" type="button" data-action="start" data-level-id="${recommendedId ?? ''}">
              ${heroCta} <span class="btn-arrow" aria-hidden="true">→</span>
            </button>
            <button class="btn btn-ghost btn-lg" type="button" data-action="scroll-map">查看关卡地图</button>
          </div>
          <div class="hero-meta">
            <span><i></i>真实 Python 运行</span>
            <span><i></i>浏览器本地判题</span>
            <span><i></i>离线可用</span>
            <span><i></i>${allOpen ? `${meta.totalLevels || totals.availableLevels} 关完整版` : `${totals.availableLevels} 关现已开放`}</span>
          </div>
        </div>
        <div class="hero-visual" aria-label="关卡终端预览">
          <div class="hero-glow"></div>
          <div class="quest-terminal">
            <div class="terminal-bar">
              <span class="terminal-lights" aria-hidden="true"><i></i><i></i><i></i></span>
              <span class="terminal-file">level_01.py</span>
              <span class="terminal-badge">LIVE</span>
            </div>
            <pre class="terminal-code"><code>${highlightPython(heroCodeSample())}</code></pre>
            <div class="terminal-output"><span class="prompt">$</span> python level_01.py</div>
            <div class="terminal-output terminal-success">Hello, Python!<br>第 1 关，出发！</div>
            <div class="terminal-test">
              <span class="check">✓</span> 测试通过
              <span class="score">1 / 1</span>
            </div>
          </div>
          <div class="float-card float-label">${allOpen ? `10 章 · <b>${meta.totalLevels || 100} 关</b>` : '第 1 章 · <b>10 关</b>'}</div>
          <div class="float-card float-star">★ <span>3 / 3</span></div>
          <div class="float-card float-xp">+25 XP</div>
        </div>
      </section>

      <section class="journey" id="journey" aria-labelledby="journey-title">
        <div class="section-head">
          <div>
            <div class="eyebrow">ROADMAP</div>
            <h2 id="journey-title">十段旅程，${meta.totalLevels || 100} 个关卡</h2>
          </div>
          <p>${
            allOpen
              ? `全部 ${meta.chapterCount || state.chapters.length} 章内容已经完成：从第一行代码到综合项目，共 ${meta.totalLevels || 100} 个关卡。完成一章会解锁下一章。`
              : `第一章已经开放：${totals.availableLevels} 个关卡覆盖基础语法。后续章节会沿着同一条学习曲线陆续加入。`
          }</p>
        </div>
        ${featureHtml}
        ${roadmapHtml}
      </section>

      <section class="learning-loop" aria-labelledby="loop-title">
        <div class="loop-intro">
          <div class="eyebrow">HOW IT WORKS</div>
          <h2 id="loop-title">每一关，都是一个小闭环</h2>
          <p>不是只看懂，而是亲手写出来、运行起来、通过测试。卡住时再看提示，答案永远放在最后。</p>
        </div>
        <ol class="loop-steps">
          <li><span class="loop-num">01</span><div><h3>读一点</h3><p>知识卡只讲这一关需要的那一小块，马上就能用上。</p></div></li>
          <li><span class="loop-num">02</span><div><h3>写出来</h3><p>编辑器里写 Python，点运行就用真实解释器跑给你看。</p></div></li>
          <li><span class="loop-num">03</span><div><h3>通过它</h3><p>提交给隐藏测试逐条检查，通过后解锁下一关、拿星星。</p></div></li>
        </ol>
      </section>

      <footer class="site-footer">
        <div><strong>PyQuest</strong> · ${escapeHtml(meta.stageLabel || '100 关完整版')} · 本地 Pyodide 引擎</div>
        <div><span>代码与进度仅保存在本机</span><span>无需账号</span><span>无需联网</span></div>
      </footer>
    </div>
  `;
  document.title = 'PyQuest · Python 百关闯关';
  window.scrollTo(0, 0);
}

// ---------------------------------------------------------------------------
// Level view rendering
// ---------------------------------------------------------------------------

function metaRowHtml(level, record) {
  const concepts = (level.concepts && level.concepts.length ? level.concepts : [])
    .slice(0, 3)
    .map((concept) => `<span class="concept-chip">${escapeHtml(concept)}</span>`)
    .join('');
  const dots = '●'.repeat(Math.max(0, Math.min(3, level.difficulty))) + '○'.repeat(3 - Math.max(0, Math.min(3, level.difficulty)));
  const stars = [1, 2, 3].map((n) => (n <= record.bestStars ? '★' : '☆')).join('');
  return `
    ${concepts}
    <span class="difficulty" title="难度 ${level.difficulty} / 3">${dots}</span>
    <span class="stars-inline" title="历史最佳星级 ${record.bestStars} / 3">${stars}</span>
    ${record.completed ? '<span class="cleared-chip">已通关</span>' : ''}
  `;
}

function sampleIoHtml(level) {
  // Tasks already show an example for output-only levels; for input levels the
  // sample input/output pair is more useful because it matches the Run box.
  if (!level.needsInput) return '';
  const test = level.tests.find((item) => item.expected !== null && item.expected !== undefined);
  if (!test) return '';
  return `
    <div class="sample-io">
      <div class="sample-block ${test.input ? '' : 'is-empty'}">
        <div class="sample-block-label">样例输入</div>
        <pre>${escapeHtml(test.input || '（无需输入）')}</pre>
      </div>
      <div class="sample-block ${test.expected ? '' : 'is-empty'}">
        <div class="sample-block-label">样例输出</div>
        <pre>${escapeHtml(test.expected || '（无输出）')}</pre>
      </div>
    </div>
  `;
}

function sampleInputForLevel(level) {
  const test = level.tests.find((item) => (item.input || '') !== '');
  return test ? test.input : '';
}

function hintsPanelHtml(level) {
  const record = state.store.getLevel(level.id);
  const hints = Array.isArray(level.hints) ? level.hints : [];
  const revealed = record.hintsRevealed;

  let list = '';
  for (let index = 0; index < hints.length; index += 1) {
    if (index < revealed) {
      list += `
        <div class="hint-card">
          <div class="hint-card-head">
            <span class="hint-index">提示 ${index + 1}</span>
            <span class="hint-tier">${escapeHtml(HINT_TIERS[index] || '')}</span>
          </div>
          <div class="hint-body markdown">${markdownToHtml(hints[index])}</div>
        </div>
      `;
    }
  }
  if (revealed < hints.length) {
    list += `
      <button class="btn-hint" type="button" data-action="reveal-hint" data-hint-index="${revealed}">
        <span class="hint-btn-index">提示 ${revealed + 1}</span>
        <span>需要一点帮助？点击展开</span>
        <span class="hint-btn-arrow" aria-hidden="true">＋</span>
      </button>
    `;
  }
  for (let index = revealed + 1; index < hints.length; index += 1) {
    list += `
      <div class="hint-locked">
        <span class="hint-locked-label">提示 ${index + 1}</span>
        <span>先展开上一条提示</span>
      </div>
    `;
  }

  let solution = '';
  if (record.solutionSeen) {
    solution = `
      <div class="solution-box">
        <div class="solution-head">
          <div>
            <div class="solution-title">参考答案</div>
            <div class="solution-note">看懂后，最好合上答案自己再写一遍。</div>
          </div>
          <button class="btn btn-ghost btn-sm" type="button" data-action="copy-solution">复制代码</button>
        </div>
        <pre class="solution-pre"><code>${highlightPython(level.solution)}</code></pre>
      </div>
    `;
  } else {
    solution = `
      <div class="solution-box solution-locked">
        <div class="solution-copy">
          <strong>还是过不去？</strong>
          <span>查看参考答案后，本次通关最高只能获得 1★（历史最佳不受影响）。</span>
        </div>
        <button class="btn btn-ghost btn-sm" type="button" data-action="show-solution">查看参考答案</button>
      </div>
    `;
  }

  return `
    <div class="hints-head">
      <div class="panel-label">提示</div>
      <span class="hints-count">${revealed} / ${hints.length} 已展开</span>
    </div>
    <div class="hint-list">${list}</div>
    ${solution}
  `;
}

function refreshHints(level) {
  const panel = $('#hints-panel');
  if (!panel) return;
  panel.innerHTML = hintsPanelHtml(level);
  enhanceCodeBlocks(panel);
}

function sidebarInnerHtml(level) {
  const chapter = state.chaptersById.get(level.chapterId);
  const levels = state.chapterLevels.get(level.chapterId) || [];
  const completedCount = levels.filter((item) => state.store.getLevel(item.id).completed).length;
  const percent = levels.length ? Math.round((completedCount / levels.length) * 100) : 0;
  const freeMode = state.store.isFreeMode();
  const chapterOptions = state.chapters
    .filter((item) => (state.chapterLevels.get(item.id) || []).length > 0)
    .map((item) => {
      const chapterLevels = state.chapterLevels.get(item.id) || [];
      const accessible = chapterLevels.some((entry) => state.unlocked.has(entry.id));
      const selected = item.id === chapter.id;
      return `<option value="${item.id}"${selected ? ' selected' : ''}${accessible ? '' : ' disabled'}>第 ${item.id} 章 · ${escapeHtml(item.title)}${accessible ? '' : '（未解锁）'}</option>`;
    })
    .join('');

  const items = levels
    .map((item) => {
      const record = state.store.getLevel(item.id);
      const unlocked = state.unlocked.has(item.id);
      const locked = !unlocked;
      const isCurrent = item.id === level.id;
      const classes = ['level-item'];
      if (isCurrent) classes.push('is-current');
      if (record.completed) classes.push('is-complete');
      if (locked) classes.push('is-locked');

      const dotText = isCurrent ? pad2(item.orderInChapter) : record.completed ? '✓' : pad2(item.orderInChapter);
      let side = '';
      if (record.completed) side = `<span title="最佳 ${record.bestStars} 星">★${record.bestStars}</span>`;
      else if (locked) side = LOCK_SVG;
      else if (isCurrent) side = '<span class="current-mark">当前</span>';

      const title = `第 ${item.orderInChapter} 关 · ${item.title}${locked ? '（未解锁）' : record.completed ? `（已完成，${record.bestStars} 星）` : ''}`;
      return `
        <button
          class="${classes.join(' ')}"
          type="button"
          data-level-id="${item.id}"
          title="${escapeHtml(title)}"
          ${isCurrent ? 'aria-current="step"' : ''}
          ${locked ? 'aria-disabled="true"' : ''}
        >
          <span class="level-dot" aria-hidden="true">${record.completed && !isCurrent ? '✓' : dotText}</span>
          <span class="level-item-title">${escapeHtml(item.title)}</span>
          <span class="level-item-side">${side}</span>
        </button>
      `;
    })
    .join('');

  return `
    <div class="sidebar-head">
      <div class="sidebar-top">
        <a class="back-link" href="#/home">← 全部章节</a>
        <button class="icon-btn sidebar-close" type="button" data-action="close-sidebar" aria-label="关闭关卡地图">×</button>
      </div>
      <label class="chapter-switcher" for="chapter-switch">
        <span class="chapter-switcher-label">切换章节</span>
        <select id="chapter-switch" class="chapter-switcher-select" aria-label="切换章节">
          ${chapterOptions}
        </select>
      </label>
      <div class="sidebar-kicker">CHAPTER ${pad2(chapter.id)}</div>
      <h2>${escapeHtml(chapter.title)}</h2>
      <p class="sidebar-subtitle">${escapeHtml(chapter.subtitle)}</p>
      <div class="sidebar-progress-row">
        <span>本章进度</span>
        <strong>${completedCount} / ${levels.length}</strong>
      </div>
      <div class="progress-track" aria-hidden="true">
        <div class="progress-fill" style="width:${percent}%"></div>
      </div>
    </div>
    <nav class="level-map" aria-label="第 ${chapter.id} 章关卡列表">
      ${items}
    </nav>
    <div class="sidebar-foot">
      <label class="switch">
        <input type="checkbox" id="free-mode" ${freeMode ? 'checked' : ''}>
        <span class="switch-ui" aria-hidden="true"></span>
        <span class="switch-text">
          <strong>自由模式</strong>
          <small>解锁全部关卡，方便老师预览或复习</small>
        </span>
      </label>
    </div>
  `;
}

function refreshSidebar(level) {
  const sidebar = $('#level-sidebar');
  if (!sidebar) return;
  const scrollTop = sidebar.scrollTop;
  sidebar.innerHTML = sidebarInnerHtml(level);
  sidebar.scrollTop = scrollTop;
}

function refreshMetaRow(level) {
  const row = $('.meta-row');
  if (!row) return;
  row.innerHTML = metaRowHtml(level, state.store.getLevel(level.id));
}

function consolePlaceholderHtml() {
  return `
    <div class="console-placeholder">
      <div><span class="placeholder-cursor" aria-hidden="true"></span><strong>准备好就开始吧。</strong></div>
      <div>点击「运行」查看输出，点击「提交」让隐藏测试检查你的代码。</div>
    </div>
  `;
}

function renderLevel(level) {
  if (!state.store) return;

  state.runSeq += 1;
  state.currentView = 'level';
  state.currentLevelId = level.id;
  state.busy = null;
  state.bootError = state.bootError || null;
  document.body.classList.remove('sidebar-open');

  state.unlocked = state.store.getUnlockedIds(state.levels);
  const chapter = state.chaptersById.get(level.chapterId);
  const record = state.store.getLevel(level.id);
  const initialCode = record.code !== null ? record.code : level.starterCode;
  const sampleInput = sampleInputForLevel(level);

  $('#view').innerHTML = `
    <div class="level-layout" style="--chapter-color:${escapeHtml(chapter.color || '#0F766E')}">
      <aside class="level-sidebar" id="level-sidebar" aria-label="关卡地图">
        ${sidebarInnerHtml(level)}
      </aside>
      <button class="sidebar-scrim" type="button" data-action="close-sidebar" aria-label="关闭关卡地图" tabindex="-1"></button>

      <main class="level-main">
        <header class="level-head">
          <button class="btn btn-ghost btn-icon mobile-map-btn" type="button" data-action="open-sidebar" aria-label="打开关卡地图" aria-expanded="false">☰</button>
          <div class="level-heading">
            <div class="breadcrumb">
              <span>第 ${chapter.id} 章 · ${escapeHtml(chapter.title)}</span>
              <span class="sep">/</span>
              <span>第 ${level.orderInChapter} 关</span>
            </div>
            <h1>${escapeHtml(level.title)}</h1>
            <div class="meta-row">${metaRowHtml(level, record)}</div>
          </div>
          <a class="btn btn-ghost btn-sm overview-btn" href="#/home">总览</a>
        </header>

        <div class="level-columns">
          <section class="info-column" aria-label="学习内容">
            <article class="panel lesson-panel">
              <div class="panel-label">知识卡</div>
              <div id="lesson-content" class="markdown">${markdownToHtml(level.lesson)}</div>
            </article>

            <article class="panel task-panel">
              <div class="panel-label">任务</div>
              <div id="task-content" class="markdown">${markdownToHtml(level.task)}</div>
              ${sampleIoHtml(level)}
            </article>

            <article class="panel hints-panel" id="hints-panel">
              ${hintsPanelHtml(level)}
            </article>
          </section>

          <section class="workspace-column" aria-label="代码与判题">
            <div class="panel editor-panel">
              <div class="editor-top">
                <div class="file-tab"><span class="file-dot" aria-hidden="true"></span>solution.py</div>
                <button class="editor-reset" type="button" data-action="reset-code">↺ 重置代码</button>
              </div>
              <div id="editor-root" class="code-editor"></div>
              ${
                level.needsInput
                  ? `
                <div class="sample-box">
                  <div class="sample-label">
                    <span>运行输入（样例）</span>
                    <span class="sample-note">只影响「运行」；「提交」会使用隐藏测试</span>
                  </div>
                  <textarea id="sample-input" class="sample-input" rows="2" spellcheck="false" aria-label="运行时的样例输入"></textarea>
                </div>
              `
                  : ''
              }
              <div class="editor-actions">
                <button class="btn btn-secondary" id="btn-run" type="button" data-action="run">
                  <span class="btn-glyph" aria-hidden="true">▶</span> 运行
                </button>
                <button class="btn btn-primary" id="btn-submit" type="button" data-action="submit">
                  <span class="btn-glyph" aria-hidden="true">✓</span> 提交判题
                </button>
                <span class="shortcut-hint">Ctrl+Enter 运行 · Ctrl+Shift+Enter 提交</span>
              </div>
            </div>

            <div class="panel console-panel">
              <div class="console-top">
                <div class="console-title"><span class="console-dot" aria-hidden="true"></span>控制台</div>
                <div id="console-status" class="console-status" data-idle="true">等待运行</div>
              </div>
              <div id="console-output" class="console-output">${consolePlaceholderHtml()}</div>
              <div id="test-results" class="test-results" hidden></div>
            </div>
          </section>
        </div>
      </main>
    </div>
  `;

  enhanceCodeBlocks($('#lesson-content'));
  enhanceCodeBlocks($('#task-content'));
  enhanceCodeBlocks($('#hints-panel'));

  const sampleInputEl = $('#sample-input');
  if (sampleInputEl) sampleInputEl.value = sampleInput;

  const editorRoot = $('#editor-root');
  if (editorRoot) {
    state.editor = new CodeEditor(editorRoot, {
      value: initialCode,
      onChange: (code) => {
        if (state.currentView === 'level' && state.currentLevelId === level.id) {
          state.store.setCode(level.id, code);
        }
      },
      onRun: () => {
        runCode();
      },
      onSubmit: () => {
        submitCode();
      },
    });
  }

  updateIdleConsoleStatus();
  updateActionButtons();
  document.title = `${level.title} · PyQuest`;
  window.scrollTo(0, 0);
}

// ---------------------------------------------------------------------------
// Buttons and execution
// ---------------------------------------------------------------------------

function updateActionButtons() {
  const runBtn = $('#btn-run');
  const submitBtn = $('#btn-submit');
  if (!runBtn || !submitBtn) return;

  const ready = state.engine?.status === 'ready';
  const busy = state.busy !== null;
  const disabled = !ready || busy;

  runBtn.disabled = disabled;
  submitBtn.disabled = disabled;

  let reason = '';
  if (!ready) {
    reason =
      state.engine?.status === 'error'
        ? 'Python 引擎出错了，请先点击「重试引擎」。'
        : engineReadyMessage();
  }
  runBtn.title = reason;
  submitBtn.title = reason;

  runBtn.innerHTML =
    state.busy === 'run'
      ? '<span class="spinner" aria-hidden="true"></span> 运行中…'
      : '<span class="btn-glyph" aria-hidden="true">▶</span> 运行';
  submitBtn.innerHTML =
    state.busy === 'submit'
      ? '<span class="spinner" aria-hidden="true"></span> 判题中…'
      : '<span class="btn-glyph" aria-hidden="true">✓</span> 提交判题';
}

function currentLevel() {
  if (state.currentView !== 'level' || state.currentLevelId === null) return null;
  return state.levelsById.get(state.currentLevelId) || null;
}

function showRunningView(statusText, message) {
  const output = $('#console-output');
  const results = $('#test-results');
  if (results) results.hidden = true;
  if (output) {
    output.hidden = false;
    output.innerHTML = `<div class="console-running"><span class="spinner" aria-hidden="true"></span><span>${escapeHtml(message)}</span></div>`;
  }
  setConsoleStatus('running', statusText);
}

function scrollConsoleIntoView() {
  const panel = $('.console-panel');
  if (!panel) return;
  window.requestAnimationFrame(() => {
    panel.scrollIntoView({ behavior: reducedMotion() ? 'auto' : 'smooth', block: 'nearest' });
  });
}

function renderRunResult(result) {
  const output = $('#console-output');
  const results = $('#test-results');
  if (!output) return;
  if (results) results.hidden = true;
  output.hidden = false;

  const stdout = result.stdout || '';
  const stderr = result.stderr || '';
  const error = result.error || '';
  const hasError = Boolean(error);
  setConsoleStatus(hasError ? 'error' : 'ok', hasError ? '运行出错' : '运行成功');

  let body = '';
  body += `<div class="console-run-head"><b>运行结果</b><span>用时 ${escapeHtml(formatMs(result.durationMs))}</span></div>`;

  if (stdout) {
    body += `<div class="console-label">输出</div><pre class="console-stdout">${escapeHtml(stdout)}</pre>`;
  }
  if (stderr) {
    body += `<div class="console-label">标准错误</div><pre class="console-stderr">${escapeHtml(stderr)}</pre>`;
  }
  if (error) {
    body += `<div class="console-label">错误</div><pre class="console-error">${escapeHtml(error)}</pre>`;
  }
  if (!stdout && !stderr && !error) {
    body += '<div class="console-empty">程序运行成功，但没有输出任何内容。检查一下是不是忘了 print()。</div>';
  }

  output.innerHTML = body;
  scrollConsoleIntoView();
}

function testInputBlockHtml(input) {
  return `
    <div class="io-block">
      <div class="io-block-label">输入</div>
      <pre>${escapeHtml(input)}</pre>
    </div>
  `;
}

function testErrorBlockHtml(error) {
  return `
    <div class="test-error">
      <div class="test-error-label">错误信息</div>
      ${escapeHtml(error)}
    </div>
  `;
}

function renderSubmitResult(level, result) {
  const output = $('#console-output');
  const results = $('#test-results');
  if (!output || !results) return;

  const passedAll = result.status === 'passed';
  output.hidden = true;
  results.hidden = false;
  setConsoleStatus(passedAll ? 'ok' : 'error', passedAll ? '全部通过' : '未通过');

  const tests = Array.isArray(result.tests) ? result.tests : [];
  const items = tests
    .map((test) => {
      const failed = !test.passed;
      let detail = '';
      if (failed) {
        if (test.input) detail += testInputBlockHtml(test.input);
        if (test.error) detail += testErrorBlockHtml(test.error);
        if (test.expected !== null && test.expected !== undefined) {
          detail += `
            <div class="io-grid">
              <div class="io-block ${test.expected ? '' : 'is-empty'}">
                <div class="io-block-label">期望输出</div>
                <pre>${escapeHtml(test.expected || '（无输出）')}</pre>
              </div>
              <div class="io-block is-actual ${test.actual ? '' : 'is-empty'}">
                <div class="io-block-label">实际输出</div>
                <pre>${escapeHtml(test.actual || '（无输出）')}</pre>
              </div>
            </div>
          `;
        }
      }
      return `
        <li class="test-item ${failed ? 'is-fail' : 'is-pass'}">
          <div class="test-head">
            <span class="test-mark" aria-hidden="true">${failed ? '✕' : '✓'}</span>
            <span class="test-name">${escapeHtml(test.name || '测试')}</span>
            <span class="test-chip">${failed ? '未通过' : '通过'}</span>
          </div>
          ${detail ? `<div class="test-detail">${detail}</div>` : ''}
        </li>
      `;
    })
    .join('');

  results.innerHTML = `
    <div class="results-summary ${passedAll ? '' : 'is-failed'}">
      <span class="results-icon" aria-hidden="true">${passedAll ? '✓' : '✕'}</span>
      <div class="results-copy">
        <strong>${passedAll ? '全部通过！' : '还差一点'}</strong>
        <span>通过 ${result.passed} / ${result.total} 个测试 · 用时 ${escapeHtml(formatMs(result.durationMs))}</span>
      </div>
    </div>
    <ul class="test-list">${items}</ul>
  `;
}

function handleExecutionError(error, mode, level) {
  state.busy = null;
  const output = $('#console-output');
  const results = $('#test-results');
  if (results) results.hidden = true;
  if (output) output.hidden = false;

  const isTimeout = error?.code === 'timeout';
  const isEngineDown = error?.code === 'worker';
  const title = isTimeout ? (mode === 'submit' ? '判题超时' : '运行超时') : isEngineDown ? '引擎异常' : '执行失败';
  const message =
    error?.message ||
    '代码没有成功执行。请检查后重试。';

  if (isTimeout && mode === 'submit') {
    state.store.recordFailedSubmit(level.id);
  }

  if (output) {
    output.innerHTML = `
      <div class="console-run-head"><b>${escapeHtml(title)}</b></div>
      <pre class="console-error">${escapeHtml(message)}</pre>
    `;
  }
  setConsoleStatus('error', title);
  updateActionButtons();
  scrollConsoleIntoView();
}

async function runCode() {
  const level = currentLevel();
  if (!level || state.busy) return;
  if (state.engine?.status !== 'ready') {
    showToast(engineProblemMessage(), 'error');
    return;
  }

  const code = state.editor?.getValue() ?? '';
  state.store.setCode(level.id, code);
  const sampleInputEl = $('#sample-input');
  const sampleInput = level.needsInput && sampleInputEl ? sampleInputEl.value : '';
  const seq = ++state.runSeq;

  state.busy = 'run';
  updateActionButtons();
  showRunningView('运行中', '正在运行你的代码…');

  try {
    const result = await state.engine.run(code, sampleInput);
    if (seq !== state.runSeq) return;
    state.busy = null;
    updateActionButtons();
    renderRunResult(result);
  } catch (error) {
    if (seq !== state.runSeq) return;
    handleExecutionError(error, 'run', level);
  }
}

async function submitCode() {
  const level = currentLevel();
  if (!level || state.busy) return;
  if (state.engine?.status !== 'ready') {
    showToast(engineProblemMessage(), 'error');
    return;
  }

  const code = state.editor?.getValue() ?? '';
  state.store.setCode(level.id, code);
  const seq = ++state.runSeq;

  state.busy = 'submit';
  updateActionButtons();
  showRunningView('判题中', `正在运行 ${level.tests.length} 个隐藏测试…`);

  try {
    const result = await state.engine.submit(code, level.tests);
    if (seq !== state.runSeq) return;

    if (result.status === 'passed') {
      state.busy = null;
      updateActionButtons();
      renderSubmitResult(level, result);
      handleLevelPassed(level);
    } else {
      state.busy = null;
      updateActionButtons();
      state.store.recordFailedSubmit(level.id);
      renderSubmitResult(level, result);
      scrollConsoleIntoView();
    }
  } catch (error) {
    if (seq !== state.runSeq) return;
    handleExecutionError(error, 'submit', level);
  }
}

// ---------------------------------------------------------------------------
// Success, hints and level actions
// ---------------------------------------------------------------------------

function handleLevelPassed(level) {
  const outcome = state.store.completeLevel(level.id);
  state.unlocked = state.store.getUnlockedIds(state.levels);
  updateTopbar();
  refreshSidebar(level);
  refreshMetaRow(level);
  updateActionButtons();
  openSuccessDialog(level, outcome);
}

function buildSuccessDialogHtml(level, outcome) {
  const chapter = state.chaptersById.get(level.chapterId);
  const chapterLevels = state.chapterLevels.get(level.chapterId) || [];
  const chapterComplete =
    chapterLevels.length === chapter.totalLevels &&
    chapterLevels.every((item) => state.store.getLevel(item.id).completed);
  const nextLevel = state.levels.find((item) => item.id > level.id) || null;
  const nextUnlocked = Boolean(nextLevel && state.unlocked.has(nextLevel.id));
  const nextChapter = nextLevel ? state.chaptersById.get(nextLevel.chapterId) : null;
  const chapterTransition = Boolean(
    nextLevel && chapterComplete && nextChapter && nextChapter.id !== chapter.id
  );
  const allComplete = state.levels.every((item) => state.store.getLevel(item.id).completed);
  const finalClear = allComplete && !nextLevel;

  const stars = [1, 2, 3]
    .map((n) => `<span class="success-star ${n <= outcome.bestStars ? '' : 'is-off'}">★</span>`)
    .join('');

  let title = outcome.firstCompletion ? '过关！' : '再次过关！';
  let eyebrow = 'LEVEL CLEAR';
  if (finalClear) {
    title = '百关通关！';
    eyebrow = 'ALL LEVELS CLEAR';
  } else if (chapterComplete) {
    title = `第${chapterNumber(chapter.id)}章通关！`;
    eyebrow = 'CHAPTER CLEAR';
  }

  const notes = [];
  if (finalClear) {
    notes.push(`10 章 ${state.levels.length} 个关卡全部完成，整条 Python 入门路线已经走完。`);
  } else if (chapterComplete) {
    if (nextLevel && nextUnlocked && nextChapter) {
      notes.push(`本章 ${chapterLevels.length} 个关卡全部完成，下一章「${nextChapter.title}」已经解锁。`);
    } else if (nextLevel && !nextUnlocked) {
      notes.push(`本章 ${chapterLevels.length} 个关卡全部完成。下一章还需要按顺序完成前面的章节后才能解锁。`);
    } else {
      notes.push(`本章 ${chapterLevels.length} 个关卡全部完成。`);
    }
  } else if (nextUnlocked) {
    if (outcome.firstCompletion) notes.push(`下一关「${nextLevel.title}」已经解锁。`);
  } else if (nextLevel) {
    notes.push('下一关还需要按顺序完成前面的关卡后才会解锁。');
  }
  if (outcome.attemptStars < outcome.bestStars) {
    notes.push(`本次拿到 ${outcome.attemptStars}★，历史最佳 ${outcome.bestStars}★ 保持不变。`);
  } else if (!outcome.firstCompletion) {
    notes.push('这次也通过了，历史最佳成绩保持不变。');
  }

  let primary;
  if (nextUnlocked) {
    const primaryLabel = chapterTransition
      ? `下一章：${nextChapter.title}`
      : `下一关：${nextLevel.title}`;
    primary = `<button class="btn btn-primary btn-lg" type="button" data-action="next-level" data-level-id="${nextLevel.id}" autofocus>${escapeHtml(primaryLabel)} <span class="btn-glyph" aria-hidden="true">→</span></button>`;
  } else {
    primary = '<button class="btn btn-primary btn-lg" type="button" data-action="success-home" autofocus>回到首页</button>';
  }

  const stamp = finalClear
    ? `<div class="chapter-stamp">★ 10 章 · ${state.levels.length} 关全部通关</div>`
    : chapterComplete
      ? `<div class="chapter-stamp">★ 第 ${chapter.id} 章 · ${escapeHtml(chapter.title)} 已通关</div>`
      : '';

  return `
    <div class="modal-card success-card" style="--chapter-color:${escapeHtml(chapter.color || '#0F766E')}">
      <div class="confetti-layer" id="confetti-layer" aria-hidden="true"></div>
      <div class="success-content">
        <div class="eyebrow">${eyebrow}</div>
        <h2 class="success-title" id="success-title">${escapeHtml(title)}</h2>
        <p class="success-level">第 ${level.id} 关 · ${escapeHtml(level.title)}</p>
        <div class="success-stars" aria-label="历史最佳 ${outcome.bestStars} 颗星">${stars}</div>
        <div class="success-xp">${outcome.xpGained > 0 ? `+${outcome.xpGained} XP` : '最佳成绩保持不变'}</div>
        <p class="success-note">${escapeHtml(notes.join(' '))}</p>
        ${stamp}
        <div class="success-actions">
          ${primary}
          <button class="btn btn-ghost" type="button" data-action="close-success">留在本关</button>
        </div>
      </div>
    </div>
  `;
}

function launchConfetti(layer) {
  if (!layer || reducedMotion()) return;
  const colors = ['#ffd43b', '#4ed8bc', '#ff9f7a', '#82b6ff', '#7ce38b', '#c8a2ff'];
  for (let index = 0; index < 26; index += 1) {
    const piece = document.createElement('span');
    piece.className = 'confetti';
    piece.style.left = `${5 + Math.random() * 90}%`;
    piece.style.background = colors[index % colors.length];
    piece.style.animationDelay = `${Math.random() * 0.45}s`;
    piece.style.setProperty('--drift', `${Math.round(Math.random() * 90 - 45)}px`);
    piece.style.setProperty('--spin', `${Math.round(Math.random() * 900 - 450)}deg`);
    piece.style.opacity = `${0.55 + Math.random() * 0.4}`;
    layer.append(piece);
  }
  window.setTimeout(() => layer.remove(), 3200);
}

function openSuccessDialog(level, outcome) {
  const dialog = $('#success-dialog');
  if (!dialog) return;
  dialog.innerHTML = buildSuccessDialogHtml(level, outcome);
  dialog.showModal();
  const layer = $('#confetti-layer');
  if (layer) launchConfetti(layer);
}

async function revealHint(index) {
  const level = currentLevel();
  if (!level) return;
  const hints = Array.isArray(level.hints) ? level.hints : [];
  const nextIndex = Number(index);
  if (!Number.isInteger(nextIndex) || nextIndex < 0 || nextIndex >= hints.length) return;

  const before = state.store.getLevel(level.id).hintsRevealed;
  if (nextIndex > before) return;
  state.store.revealHint(level.id, nextIndex);
  refreshHints(level);
}

async function showSolution() {
  const level = currentLevel();
  if (!level) return;
  if (state.store.getLevel(level.id).solutionSeen) return;

  const confirmed = await askConfirm({
    title: '查看参考答案？',
    message: '查看参考答案后，本次通关最高只能获得 1★（历史最佳星级不受影响）。\n先试着自己再想一想的同学，进步会更快。',
    confirmLabel: '查看答案',
    cancelLabel: '再想想',
  });
  if (!confirmed) return;
  if (currentLevel()?.id !== level.id) return;

  state.store.markSolutionSeen(level.id);
  refreshHints(level);
  showToast('参考答案已展开，本关本次通关最高 1★。');
}

async function copySolution() {
  const level = currentLevel();
  if (!level) return;
  const ok = await copyText(level.solution);
  if (ok) showToast('参考答案已复制到剪贴板。');
  else showToast('复制失败，请手动选中代码复制。', 'error');
}

async function resetCode() {
  const level = currentLevel();
  if (!level || !state.editor) return;
  const current = state.editor.getValue();
  if (current === level.starterCode) {
    showToast('编辑器里已经是起始代码了。');
    return;
  }
  const confirmed = await askConfirm({
    title: '重置本关代码？',
    message: '当前编辑器里的代码会恢复成起始代码，这个操作无法撤销。',
    confirmLabel: '恢复起始代码',
    cancelLabel: '取消',
    tone: 'danger',
  });
  if (!confirmed) return;
  if (currentLevel()?.id !== level.id || !state.editor) return;

  state.editor.setValue(level.starterCode);
  state.editor.resetScroll();
  state.store.setCode(level.id, null);
  showToast('已恢复为起始代码。');
  state.editor.focus();
}

async function resetProgress() {
  const helpDialog = $('#help-dialog');
  if (helpDialog?.open) helpDialog.close();

  const confirmed = await askConfirm({
    title: '重置全部进度？',
    message: '所有关卡的通关记录、星星、XP、代码草稿和提示记录都会被清空，无法恢复。',
    confirmLabel: '清空全部进度',
    cancelLabel: '取消',
    tone: 'danger',
  });
  if (!confirmed) return;

  state.store.reset();
  state.unlocked = state.store.getUnlockedIds(state.levels);
  updateTopbar();
  showToast('进度已重置，可以重新出发了。');

  if (location.hash && location.hash !== '#/home') {
    location.hash = '#/home';
  } else {
    renderHome();
  }
}

function handleFreeModeToggle(checked) {
  state.store.setFreeMode(Boolean(checked));
  state.unlocked = state.store.getUnlockedIds(state.levels);
  const level = currentLevel();
  if (!level) return;

  if (!checked && !state.unlocked.has(level.id)) {
    showToast('已关闭自由模式。这一关还没有正式解锁，先回到当前可以挑战的关卡。');
    const recommended = getRecommendedLevelId();
    if (recommended !== null && state.unlocked.has(recommended)) {
      navigateToLevel(recommended);
    } else {
      navigateHome();
    }
    return;
  }

  refreshSidebar(level);
  showToast(checked ? '自由模式已开启：全部关卡已解锁。' : '自由模式已关闭。');
}

function handleChapterSwitch(chapterId) {
  const id = Number(chapterId);
  const levels = state.chapterLevels.get(id) || [];
  const level = currentLevel();
  if (level && level.chapterId === id) return;

  const accessible = levels.filter((item) => state.unlocked.has(item.id));
  if (!accessible.length) {
    showToast('这一章还没解锁，先完成前面的章节吧。');
    if (level) refreshSidebar(level);
    return;
  }

  const target =
    accessible.find((item) => !state.store.getLevel(item.id).completed) || accessible[0];
  navigateToLevel(target.id);
}

// ---------------------------------------------------------------------------
// Dialogs, global events and actions
// ---------------------------------------------------------------------------

function openHelp() {
  const dialog = $('#help-dialog');
  if (dialog && !dialog.open) dialog.showModal();
}

function closeDialogById(id) {
  const dialog = document.getElementById(id);
  if (dialog?.open) dialog.close();
}

function resolveConfirm(value) {
  const resolver = confirmResolver;
  confirmResolver = null;
  const dialog = $('#confirm-dialog');
  if (dialog?.open) dialog.close();
  if (resolver) resolver(value);
}

function askConfirm({ title, message, confirmLabel = '确定', cancelLabel = '取消', tone = 'primary' }) {
  const dialog = $('#confirm-dialog');
  if (!dialog) return Promise.resolve(false);

  if (confirmResolver) {
    const oldResolver = confirmResolver;
    confirmResolver = null;
    if (dialog.open) dialog.close();
    oldResolver(false);
  }

  const titleEl = $('#confirm-title');
  const messageEl = $('#confirm-message');
  const okBtn = $('#confirm-ok');
  const cancelBtn = $('#confirm-cancel');
  if (titleEl) titleEl.textContent = title;
  if (messageEl) messageEl.textContent = message;
  if (okBtn) {
    okBtn.textContent = confirmLabel;
    okBtn.classList.toggle('btn-primary', tone !== 'danger');
    okBtn.classList.toggle('btn-danger', tone === 'danger');
  }
  if (cancelBtn) cancelBtn.textContent = cancelLabel;

  return new Promise((resolve) => {
    confirmResolver = resolve;
    dialog.showModal();
  });
}

function installDialogListeners() {
  const confirmDialog = $('#confirm-dialog');
  if (confirmDialog) {
    confirmDialog.addEventListener('close', () => {
      if (confirmResolver) {
        const resolver = confirmResolver;
        confirmResolver = null;
        resolver(false);
      }
    });
    confirmDialog.addEventListener('click', (event) => {
      if (event.target === confirmDialog && confirmResolver) resolveConfirm(false);
    });
  }

  const okBtn = $('#confirm-ok');
  const cancelBtn = $('#confirm-cancel');
  if (okBtn) okBtn.addEventListener('click', () => resolveConfirm(true));
  if (cancelBtn) cancelBtn.addEventListener('click', () => resolveConfirm(false));

  for (const id of ['help-dialog', 'success-dialog']) {
    const dialog = document.getElementById(id);
    if (!dialog) continue;
    dialog.addEventListener('click', (event) => {
      if (event.target === dialog) dialog.close();
    });
  }

  const helpDialog = $('#help-dialog');
  helpDialog?.addEventListener('close', () => {
    document.body.classList.remove('modal-open');
  });
}

function installEventListeners() {
  document.addEventListener('click', (event) => {
    const actionEl = event.target.closest('[data-action]');
    if (actionEl) {
      const prevented = handleAction(actionEl.dataset.action, actionEl, event);
      if (prevented) event.preventDefault();
      return;
    }

    const levelEl = event.target.closest('[data-level-id]');
    if (levelEl) {
      event.preventDefault();
      navigateToLevel(levelEl.dataset.levelId);
    }
  });

  document.addEventListener('change', (event) => {
    if (event.target && event.target.id === 'free-mode') {
      handleFreeModeToggle(event.target.checked);
    } else if (event.target && event.target.id === 'chapter-switch') {
      handleChapterSwitch(event.target.value);
    }
  });

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && document.body.classList.contains('sidebar-open')) {
      setSidebarOpen(false);
    }
  });
}

function handleAction(action, element) {
  switch (action) {
    case 'start':
    case 'continue':
    case 'chapter-start': {
      const id = element.dataset.levelId || getRecommendedLevelId();
      if (id) navigateToLevel(id);
      else navigateRecommended();
      return false;
    }
    case 'scroll-map': {
      $('#journey')?.scrollIntoView({ behavior: reducedMotion() ? 'auto' : 'smooth', block: 'start' });
      return false;
    }
    case 'open-help':
      openHelp();
      return false;
    case 'close-help':
      closeDialogById('help-dialog');
      return false;
    case 'reset-progress':
      resetProgress();
      return false;
    case 'retry-engine':
      retryEngine();
      return false;
    case 'reload-page':
      location.reload();
      return false;
    case 'reveal-hint':
      revealHint(element.dataset.hintIndex);
      return false;
    case 'show-solution':
      showSolution();
      return false;
    case 'copy-solution':
      copySolution();
      return false;
    case 'reset-code':
      resetCode();
      return false;
    case 'run':
      runCode();
      return false;
    case 'submit':
      submitCode();
      return false;
    case 'open-sidebar':
      setSidebarOpen(true);
      return false;
    case 'close-sidebar':
      setSidebarOpen(false);
      return false;
    case 'next-level': {
      const id = element.dataset.levelId;
      closeDialogById('success-dialog');
      if (id) navigateToLevel(id);
      return false;
    }
    case 'close-success':
      closeDialogById('success-dialog');
      return false;
    case 'success-home':
      closeDialogById('success-dialog');
      navigateHome();
      return false;
    default:
      return false;
  }
}

boot();
