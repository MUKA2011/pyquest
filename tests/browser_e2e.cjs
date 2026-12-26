const { chromium } = require('playwright-core');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');

const BASE = process.env.PYQUEST_URL || 'http://127.0.0.1:8765/';
const PROJECT = path.resolve(__dirname, '..');
const SHOTS = path.join(PROJECT, 'tests', 'screenshots');
fs.mkdirSync(SHOTS, { recursive: true });

const data = JSON.parse(fs.readFileSync(path.join(PROJECT, 'data', 'levels.json'), 'utf8'));
const byId = new Map(data.levels.map((level) => [level.id, level]));
const CN_NUMS = ['\u96f6', '\u4e00', '\u4e8c', '\u4e09', '\u56db', '\u4e94', '\u516d', '\u4e03', '\u516b', '\u4e5d', '\u5341'];
const ALL_CLEAR_TITLE = '\u767e\u5173\u901a\u5173\uff01';
const TIMEOUT_TEXT = /\u8d85\u65f6/;

function chapterClearTitle(chapterId) {
  return '\u7b2c' + CN_NUMS[chapterId] + '\u7ae0\u901a\u5173\uff01';
}

function log(...args) {
  console.log('-', ...args);
}

async function newPage(browser, viewport, extra = {}) {
  const context = await browser.newContext({ viewport, ...extra });
  const page = await context.newPage();
  const errors = [];
  const requests = [];
  page.on('console', (msg) => {
    if (msg.type() === 'error') errors.push('[console] ' + msg.text());
  });
  page.on('pageerror', (error) => errors.push('[pageerror] ' + error.message));
  page.on('request', (request) => requests.push(request.url()));
  return { context, page, errors, requests };
}

async function waitForEngine(page) {
  await page.waitForFunction(
    () => document.querySelector('#engine-chip')?.classList.contains('is-ready'),
    null,
    { timeout: 30000 }
  );
}

async function waitForLevel(page, id) {
  const level = byId.get(id);
  await page.waitForFunction(
    (title) => document.querySelector('.level-head h1')?.textContent.trim() === title,
    level.title,
    { timeout: 12000 }
  );
  await page.waitForSelector('textarea.editor-input');
}

async function openLevelViaHash(page, id) {
  await page.evaluate((hash) => {
    window.location.hash = hash;
  }, `#/level/${id}`);
  await waitForLevel(page, id);
}

async function fillCode(page, code) {
  await page.fill('textarea.editor-input', code);
}

async function submitAndWait(page) {
  await page.click('#btn-submit');
  await page.waitForSelector('#test-results:not([hidden]) .results-summary', { timeout: 20000 });
}

async function waitSuccessOpen(page) {
  await page.waitForSelector('#success-dialog[open]', { timeout: 20000 });
}

async function closeSuccess(page) {
  await page.locator('#success-dialog [data-action="close-success"]').click();
  await page.waitForSelector('#success-dialog:not([open])', { state: 'attached' });
}

async function waitToast(page) {
  await page.waitForSelector('#toast.is-visible', { timeout: 5000 });
  return (await page.locator('#toast').innerText()).trim();
}

async function toggleFreeMode(page) {
  const before = await page.locator('#free-mode').isChecked();
  await page.locator('.sidebar-foot .switch').click();
  await page.waitForFunction(
    (wanted) => document.querySelector('#free-mode')?.checked === wanted,
    !before,
    { timeout: 8000 }
  );
}

async function runDesktopScenario(browser) {
  log('desktop: fresh context');
  const { context, page, errors, requests } = await newPage(browser, { width: 1440, height: 900 });
  await page.goto(BASE, { waitUntil: 'load' });
  await waitForEngine(page);
  log('desktop: engine ready');

  assert.equal(await page.locator('.chapter-feature').count(), 1);
  assert.equal(await page.locator('.map-node').count(), 10);
  assert.equal(await page.locator('.chapter-card').count(), 9);
  assert.equal(await page.locator('.chapter-card.is-locked').count(), 9);
  assert.equal(await page.locator('.map-node.is-locked').count(), 9);
  assert.equal(await page.locator('.map-node.is-current').count(), 1);
  assert.equal((await page.locator('#stat-progress').innerText()).trim(), '0/100');
  assert.equal((await page.locator('#stat-stars').innerText()).trim(), '0/300');
  await page.screenshot({ path: path.join(SHOTS, 'desktop-home.png'), fullPage: true });

  await page.click('[data-action="start"]');
  await page.waitForURL(/#\/level\/1$/);
  await page.waitForSelector('textarea.editor-input');
  await waitForLevel(page, 1);
  assert.equal(await page.locator('.level-item.is-locked').count(), 9);
  assert.equal(await page.locator('.level-item.is-current').count(), 1);
  assert.equal(await page.locator('#btn-run').isDisabled(), false);
  assert.equal(await page.locator('#chapter-switch option').count(), 10);
  assert.equal(await page.locator('#chapter-switch').inputValue(), '1');
  assert.equal(await page.locator('#chapter-switch option[value="2"]').isDisabled(), true);
  await page.screenshot({ path: path.join(SHOTS, 'desktop-level1.png'), fullPage: true });
  log('desktop: level 1 loaded');

  assert.equal(await page.locator('textarea.editor-input').inputValue(), '');
  assert.equal(await page.locator('textarea.editor-input').getAttribute('placeholder'), '\u4ece\u96f6\u5f00\u59cb\uff0c\u5199\u4e0b\u4f60\u7684 Python \u4ee3\u7801\u2026');
  await fillCode(page, 'print("Hello, world!")');
  await page.click('#btn-run');
  await page.waitForSelector('.console-run-head', { timeout: 15000 });
  assert.match(await page.locator('#console-output').innerText(), /Hello, world!/);
  log('desktop: level 1 starts blank and run shows output');

  await submitAndWait(page);
  assert.match(await page.locator('.results-summary').innerText(), /0 \/ 1/);
  assert.equal(await page.locator('.test-item').count(), 1);
  assert.match(await page.locator('.test-error, .io-grid').first().innerText(), /Hello, Python!/);
  log('desktop: wrong submit reports expected and actual');

  await page.locator('[data-action="reveal-hint"]').click();
  await page.waitForSelector('.hint-card');
  assert.equal(await page.locator('.hint-card').count(), 1);
  await page.locator('[data-action="reveal-hint"]').click();
  assert.equal(await page.locator('.hint-card').count(), 2);
  await page.locator('[data-action="reveal-hint"]').click();
  assert.equal(await page.locator('.hint-card').count(), 3);
  assert.equal(await page.locator('[data-action="reveal-hint"]').count(), 0);
  log('desktop: hints reveal one by one');

  const storedAfterHints = await page.evaluate(() => JSON.parse(localStorage.getItem('pyquest.v2')));
  assert.equal(storedAfterHints.levels['1'].hintsRevealed, 3);
  assert.equal(storedAfterHints.levels['1'].failedSubmits, 1);

  await fillCode(page, byId.get(1).solution);
  await submitAndWait(page);
  await waitSuccessOpen(page);
  assert.equal(await page.locator('.success-star:not(.is-off)').count(), 2);
  assert.equal(await page.locator('.success-star.is-off').count(), 1);
  assert.match(await page.locator('.success-xp').innerText(), /\+20 XP/);
  await page.waitForTimeout(900);
  const desktopSuccessBox = await page.locator('.success-card').boundingBox();
  assert.ok(Math.abs(desktopSuccessBox.x + desktopSuccessBox.width / 2 - 720) <= 2, 'success modal is horizontally centered');
  await page.screenshot({ path: path.join(SHOTS, 'desktop-success.png'), fullPage: false });
  log('desktop: level 1 success modal shows 2 stars and +20 XP');

  await page.locator('#success-dialog [data-action="next-level"]').click();
  await page.waitForURL(/#\/level\/2$/);
  await waitForLevel(page, 2);
  await page.waitForSelector('#success-dialog:not([open])', { state: 'attached' });
  assert.equal(await page.locator('.level-item.is-complete').count(), 1);
  assert.equal(await page.locator('.level-item.is-current').count(), 1);
  assert.equal(await page.locator('.level-item.is-locked').count(), 8);
  assert.equal((await page.locator('#stat-progress').innerText()).trim(), '1/100');
  assert.equal((await page.locator('#stat-xp').innerText()).trim(), '20');
  log('desktop: level 2 unlocked and topbar updated');

  await page.locator('[data-action="show-solution"]').click();
  await page.waitForSelector('#confirm-dialog[open]');
  await page.click('#confirm-cancel');
  await page.waitForSelector('#confirm-dialog:not([open])', { state: 'attached' });
  assert.equal(await page.locator('.solution-pre').count(), 0);
  await page.locator('[data-action="show-solution"]').click();
  await page.waitForSelector('#confirm-dialog[open]');
  await page.click('#confirm-ok');
  await page.waitForSelector('.solution-pre');
  assert.match(await page.locator('.solution-pre').innerText(), /PyQuest/);
  log('desktop: reference answer requires confirmation');

  await fillCode(page, byId.get(2).solution);
  await submitAndWait(page);
  await waitSuccessOpen(page);
  const firstPassTitle = await page.locator('.success-title').innerText();
  assert.equal(await page.locator('.success-star:not(.is-off)').count(), 1);
  assert.match(await page.locator('.success-xp').innerText(), /\+15 XP/);
  await closeSuccess(page);

  await submitAndWait(page);
  await waitSuccessOpen(page);
  const replayTitle = await page.locator('.success-title').innerText();
  assert.notEqual(replayTitle, firstPassTitle);
  assert.match(await page.locator('.success-xp').innerText(), /\u4fdd\u6301\u4e0d\u53d8/);
  await closeSuccess(page);
  log('desktop: viewing the solution limits first pass to 1 star; replay gives 0 XP');

  await fillCode(page, 'print("draft to reset")');
  await page.locator('[data-action="reset-code"]').click();
  await page.waitForSelector('#confirm-dialog[open]');
  await page.click('#confirm-ok');
  await page.waitForFunction(
    (starter) => document.querySelector('#editor-root textarea')?.value === starter,
    byId.get(2).starterCode
  );
  log('desktop: reset code works');

  await page.click('.level-item[data-level-id="3"]');
  await waitForLevel(page, 3);
  const beforeLocked = page.url();
  await page.locator('.level-item[data-level-id="5"]').click({ force: true });
  const lockedToast = await waitToast(page);
  assert.ok(lockedToast.length > 0);
  assert.equal(page.url(), beforeLocked);
  log('desktop: locked level click stays on current level');

  await toggleFreeMode(page);
  await page.waitForFunction(() => document.querySelectorAll('.level-item.is-locked').length === 0);
  log('desktop: free mode unlocks all nodes');

  await page.click('.level-item[data-level-id="5"]');
  await waitForLevel(page, 5);
  assert.equal(await page.locator('#sample-input').inputValue(), '\u5c0f\u6ee1\n');
  await page.screenshot({ path: path.join(SHOTS, 'desktop-level5.png'), fullPage: true });
  await fillCode(page, byId.get(5).solution);
  await page.click('#btn-run');
  await page.waitForSelector('.console-run-head', { timeout: 15000 });
  assert.ok((await page.locator('#console-output').innerText()).includes(byId.get(5).tests[0].expected));
  await submitAndWait(page);
  await waitSuccessOpen(page);
  assert.equal(await page.locator('.success-star:not(.is-off)').count(), 3);
  await closeSuccess(page);
  log('desktop: input level runs with sample input and passes');

  await toggleFreeMode(page);
  await page.waitForFunction(() => document.querySelectorAll('.level-item.is-locked').length === 6);
  assert.equal(page.url(), BASE + '#/level/5');
  assert.equal(await page.locator('.level-item[data-level-id="4"]').getAttribute('aria-disabled'), 'true');
  log('desktop: turning free mode off re-locks unfinished levels');

  await page.click('.level-item[data-level-id="3"]');
  await waitForLevel(page, 3);
  await fillCode(page, 'while True:\n    pass\n');
  await page.click('#btn-run');
  await page.waitForFunction(
    () => /\u8d85\u65f6/.test(document.querySelector('#console-status')?.textContent || ''),
    null,
    { timeout: 18000 }
  );
  assert.match(await page.locator('#console-output').innerText(), TIMEOUT_TEXT);
  await waitForEngine(page);
  await page.waitForFunction(() => document.querySelector('#btn-run')?.disabled === false, null, { timeout: 15000 });
  await fillCode(page, 'print("recovered")');
  await page.click('#btn-run');
  await page.waitForFunction(
    () => /recovered/.test(document.querySelector('#console-output')?.textContent || ''),
    null,
    { timeout: 15000 }
  );
  log('desktop: infinite loop times out, worker restarts, next run works');

  await page.reload({ waitUntil: 'load' });
  await page.waitForSelector('textarea.editor-input');
  await waitForEngine(page);
  await waitForLevel(page, 3);
  assert.equal((await page.locator('#stat-progress').innerText()).trim(), '3/100');
  assert.equal(await page.locator('textarea.editor-input').inputValue(), 'print("recovered")');
  assert.equal(await page.locator('.level-item.is-locked').count(), 6);
  log('desktop: progress, unlocked map and code survive reload');

  await page.locator('.help-btn').click();
  await page.waitForSelector('#help-dialog[open]');
  assert.equal(await page.locator('#help-dialog .help-steps li').count(), 4);
  const helpStepBox = await page.locator('#help-dialog .help-steps li span').first().boundingBox();
  assert.ok(helpStepBox.width > 400, 'help step copy uses the available width');
  await page.locator('#help-dialog [data-action="close-help"]').first().click();
  await page.waitForSelector('#help-dialog:not([open])', { state: 'attached' });
  log('desktop: help dialog opens and closes');

  await toggleFreeMode(page);
  await page.waitForFunction(() => document.querySelector('#chapter-switch option[value="2"]')?.disabled === false);
  await page.locator('#chapter-switch').selectOption('2');
  await waitForLevel(page, 11);
  assert.equal(await page.locator('#chapter-switch').inputValue(), '2');
  await page.locator('#chapter-switch').selectOption('1');
  await waitForLevel(page, 3);
  assert.equal(await page.locator('#chapter-switch').inputValue(), '1');
  await page.click('.level-item[data-level-id="4"]');
  await waitForLevel(page, 4);
  await toggleFreeMode(page);
  await waitForLevel(page, 3);
  const relockToast = await waitToast(page);
  assert.ok(relockToast.length > 0);
  log('desktop: closing free mode on an unfinished locked level redirects safely');

  await page.locator('.help-btn').click();
  await page.waitForSelector('#help-dialog[open]');
  await page.locator('#help-dialog [data-action="reset-progress"]').click();
  await page.waitForSelector('#confirm-dialog[open]');
  await page.click('#confirm-ok');
  await page.waitForSelector('.home-view', { timeout: 8000 });
  assert.equal((await page.locator('#stat-progress').innerText()).trim(), '0/100');
  assert.equal((await page.locator('#stat-stars').innerText()).trim(), '0/300');
  assert.equal((await page.locator('#stat-xp').innerText()).trim(), '0');
  log('desktop: reset progress clears state and returns home');

  const external = requests.filter(
    (url) => !url.startsWith(BASE) && !url.startsWith('data:') && !url.startsWith('blob:')
  );
  assert.deepEqual(external, [], 'site should not make external requests');
  assert.deepEqual(errors, [], 'desktop context should have no console errors');
  log('desktop: no external requests and no console errors');
  await context.close();
}

async function runMobileScenario(browser) {
  log('mobile: fresh context 390x844');
  const { context, page, errors } = await newPage(
    browser,
    { width: 390, height: 844 },
    { isMobile: true, hasTouch: true, deviceScaleFactor: 2 }
  );
  await page.goto(BASE, { waitUntil: 'load' });
  await waitForEngine(page);
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  assert.ok(overflow <= 1, `home horizontal overflow: ${overflow}`);
  await page.screenshot({ path: path.join(SHOTS, 'mobile-home.png'), fullPage: true });
  log('mobile: home fits viewport width');

  await page.click('[data-action="start"]');
  await page.waitForURL(/#\/level\/1$/);
  await page.waitForSelector('textarea.editor-input');
  await waitForLevel(page, 1);
  const overflowLevel = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  assert.ok(overflowLevel <= 1, `level horizontal overflow: ${overflowLevel}`);
  await page.screenshot({ path: path.join(SHOTS, 'mobile-level1.png'), fullPage: true });

  await page.click('.mobile-map-btn');
  await page.waitForSelector('body.sidebar-open');
  await page.waitForSelector('#level-sidebar', { state: 'visible', timeout: 4000 });
  await page.waitForTimeout(350);
  await page.screenshot({ path: path.join(SHOTS, 'mobile-drawer.png'), fullPage: false });
  await page.locator('.sidebar-close').click();
  await page.waitForSelector('body:not(.sidebar-open)');
  log('mobile: sidebar drawer opens and closes');

  await fillCode(page, byId.get(1).solution);
  await submitAndWait(page);
  await waitSuccessOpen(page);
  assert.equal(await page.locator('.success-star:not(.is-off)').count(), 3);
  assert.match(await page.locator('.success-xp').innerText(), /\+25 XP/);
  await page.waitForTimeout(900);
  await page.screenshot({ path: path.join(SHOTS, 'mobile-success.png'), fullPage: false });
  const modalBox = await page.locator('.success-card').boundingBox();
  assert.ok(modalBox.x >= -1 && modalBox.x + modalBox.width <= 391, 'success modal fits viewport');
  assert.ok(Math.abs(modalBox.x + modalBox.width / 2 - 195) <= 2, 'success modal is horizontally centered');
  log('mobile: first-try pass earns 3 stars and modal fits');

  await closeSuccess(page);
  await page.locator('.help-btn').click();
  await page.waitForSelector('#help-dialog[open]');
  const helpBox = await page.locator('.help-card').boundingBox();
  assert.ok(helpBox.width <= 390, 'help modal fits viewport');
  const mobileHelpStepBox = await page.locator('#help-dialog .help-steps li span').first().boundingBox();
  assert.ok(mobileHelpStepBox.width > 200, 'mobile help step copy uses the available width');
  await page.locator('#help-dialog [data-action="close-help"]').first().click();
  assert.deepEqual(errors, [], 'mobile context should have no console errors');
  log('mobile: help modal fits; no console errors');
  await context.close();
}

async function runAllLevelsScenario(browser) {
  log('all-levels: fresh context, solving all 100 levels in order through the UI');
  const { context, page, errors } = await newPage(browser, { width: 1366, height: 900 });
  await page.goto(BASE, { waitUntil: 'load' });
  await waitForEngine(page);
  await page.click('[data-action="start"]');
  await page.waitForURL(/#\/level\/1$/);
  await page.waitForSelector('textarea.editor-input');
  assert.equal(await page.locator('#free-mode').isChecked(), false);

  const ordered = data.levels.slice().sort((a, b) => a.id - b.id);
  const lastId = ordered[ordered.length - 1].id;
  let clearedChapters = 0;

  for (const level of ordered) {
    await waitForLevel(page, level.id);
    if (level.orderInChapter === 1) {
      assert.equal(await page.locator('#chapter-switch').inputValue(), String(level.chapterId));
    }
    await fillCode(page, level.solution);
    await submitAndWait(page);
    assert.match(
      await page.locator('.results-summary').innerText(),
      /\u5168\u90e8\u901a\u8fc7/,
      `level ${level.id} passes`
    );
    await waitSuccessOpen(page);
    assert.equal(await page.locator('.success-star:not(.is-off)').count(), 3, `level ${level.id} earns 3 stars`);

    if (level.orderInChapter === 10) {
      clearedChapters += 1;
      assert.equal(await page.locator('.chapter-stamp').count(), 1, `level ${level.id} shows chapter stamp`);
      assert.ok(
        (await page.locator('.success-level').innerText()).includes('\u7b2c ' + level.id + ' \u5173'),
        `level ${level.id} shows its global number`
      );
      if (level.id === lastId) {
        assert.equal((await page.locator('.success-title').innerText()).trim(), ALL_CLEAR_TITLE);
        assert.equal(await page.locator('#success-dialog [data-action="next-level"]').count(), 0);
        await page.waitForTimeout(900);
        await page.screenshot({ path: path.join(SHOTS, 'desktop-all-clear.png'), fullPage: false });
        log('all-levels: final 100-level clear modal');
      } else {
        assert.equal(
          (await page.locator('.success-title').innerText()).trim(),
          chapterClearTitle(level.chapterId),
          `level ${level.id} shows chapter-clear title`
        );
        const next = byId.get(level.id + 1);
        const nextChapter = data.chapters.find((chapter) => chapter.id === next.chapterId);
        assert.equal(
          await page.locator('#success-dialog [data-action="next-level"]').getAttribute('data-level-id'),
          String(next.id)
        );
        assert.ok(
          (await page.locator('.success-note').innerText()).includes(nextChapter.title),
          `level ${level.id} announces next chapter`
        );
        log(`all-levels: chapter ${level.chapterId} clear, next chapter unlocked`);
      }
    } else {
      assert.equal(await page.locator('.chapter-stamp').count(), 0);
      assert.equal(
        await page.locator('#success-dialog [data-action="next-level"]').getAttribute('data-level-id'),
        String(level.id + 1)
      );
    }

    if (level.id < lastId) {
      await page.locator('#success-dialog [data-action="next-level"]').click();
      await page.waitForSelector('#success-dialog:not([open])', { state: 'attached' });
      await waitForLevel(page, level.id + 1);
    } else {
      await page.locator('#success-dialog [data-action="success-home"]').click();
    }
  }

  assert.equal(clearedChapters, 10);
  await page.waitForSelector('.home-view');
  assert.equal((await page.locator('#stat-progress').innerText()).trim(), '100/100');
  assert.equal((await page.locator('#stat-stars').innerText()).trim(), '300/300');
  assert.equal((await page.locator('#stat-xp').innerText()).trim(), '2500');
  assert.equal(await page.locator('.chapter-feature').count(), 1);
  assert.equal(await page.locator('.chapter-card').count(), 9);
  assert.equal(await page.locator('.chapter-card.is-locked').count(), 0);
  assert.equal(await page.locator('.chapter-card .status-badge.is-done').count(), 9);
  assert.equal(await page.locator('.chapter-feature .status-badge.is-done').count(), 1);
  assert.equal(await page.locator('.map-node.is-complete').count(), 10);
  await page.screenshot({ path: path.join(SHOTS, 'desktop-home-complete.png'), fullPage: true });
  assert.deepEqual(errors, [], 'all-levels context should have no console errors');
  log('all-levels: all 100 levels pass in browser Pyodide; XP = 2500');
  await context.close();
}

async function runFileProtocolScenario(browser) {
  log('file-protocol: double-click fallback');
  const { context, page } = await newPage(browser, { width: 1200, height: 800 });
  const fileUrl = pathToFileURL(path.join(PROJECT, 'index.html')).href;
  await page.goto(fileUrl, { waitUntil: 'load' }).catch(() => {});
  await page.waitForTimeout(500);
  assert.equal(await page.locator('#file-warning').isVisible(), true);
  assert.equal(await page.locator('.app-shell').isVisible(), false);
  await page.screenshot({ path: path.join(SHOTS, 'file-protocol.png'), fullPage: false });
  await context.close();
  log('file-protocol: setup warning shown and app hidden');
}

(async () => {
  const launchOptions = {
    headless: true,
    args: ['--no-sandbox', '--disable-gpu'],
  };
  if (process.env.CHROME_PATH) {
    launchOptions.executablePath = process.env.CHROME_PATH;
  } else {
    launchOptions.channel = process.env.PLAYWRIGHT_CHANNEL || 'chrome';
  }
  const browser = await chromium.launch(launchOptions);
  try {
    await runDesktopScenario(browser);
    await runMobileScenario(browser);
    await runAllLevelsScenario(browser);
    await runFileProtocolScenario(browser);
    log('ALL E2E CHECKS PASSED');
  } finally {
    await browser.close();
  }
})().catch((error) => {
  console.error('E2E FAILED');
  console.error(error);
  process.exit(1);
});
