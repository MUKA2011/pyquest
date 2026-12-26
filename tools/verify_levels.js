#!/usr/bin/env node
/**
 * Verify every level's reference solution against its tests using the exact
 * Pyodide runtime that ships with the site, and confirm a blank program fails.
 *
 * Usage: node tools/verify_levels.js [path/to/levels.json]
 */
'use strict';

const fs = require('fs');
const path = require('path');
const { loadPyodide } = require(path.join(__dirname, '..', 'vendor', 'pyodide', 'pyodide.js'));

const ROOT = path.join(__dirname, '..');
const DATA_FILE = path.resolve(process.argv[2] || path.join(ROOT, 'data', 'levels.json'));
const PYODIDE_DIR = path.join(ROOT, 'vendor', 'pyodide');
const HARNESS_FILE = path.join(ROOT, 'js', 'judge_harness.py');

function fail(message) {
  console.error('FAIL: ' + message);
  process.exitCode = 1;
}

function preview(value, max = 160) {
  if (typeof value !== 'string') return String(value);
  const shown = value.length > max ? value.slice(0, max) + '…' : value;
  return JSON.stringify(shown);
}

(async () => {
  if (!fs.existsSync(DATA_FILE)) {
    throw new Error('data file not found: ' + DATA_FILE + ' (run python tools/build_content.py first)');
  }
  const data = JSON.parse(fs.readFileSync(DATA_FILE, 'utf8'));
  const levels = Array.isArray(data.levels) ? data.levels : [];

  console.log('Loading bundled Pyodide (offline)…');
  const pyodide = await loadPyodide({ indexURL: PYODIDE_DIR });
  const pythonVersion = pyodide.runPython('import sys; sys.version.split()[0]');
  await pyodide.runPythonAsync(fs.readFileSync(HARNESS_FILE, 'utf8'));
  const judgeRequest = pyodide.globals.get('judge_request');

  if (levels.length === 0) {
    fail('no levels present');
  }

  let totalTests = 0;
  let passedLevels = 0;
  const started = Date.now();

  for (const level of levels) {
    const label = `level ${String(level.id).padStart(2, '0')} · ${level.title}`;
    const problems = [];

    if (!Array.isArray(level.hints) || level.hints.length !== 3) problems.push('hints.length !== 3');
    if (!Array.isArray(level.tests) || level.tests.length === 0) problems.push('tests is empty');
    if (typeof level.solution !== 'string' || !level.solution.trim()) problems.push('solution is empty');

    let passedTests = 0;
    let details = [];
    if (problems.length === 0) {
      const response = JSON.parse(
        judgeRequest(JSON.stringify({ type: 'submit', code: level.solution, tests: level.tests }))
      );
      if (!response.ok) {
        problems.push('judge crashed: ' + response.error);
      } else {
        const result = response.result;
        passedTests = result.passed;
        totalTests += result.total;
        for (const test of result.tests) {
          if (!test.passed) {
            const reason = test.error ? test.error : `expected ${preview(test.expected)} but got ${preview(test.actual)}`;
            details.push(`  - ${test.name}: ${reason}`);
          }
        }
        if (result.status !== 'passed') {
          problems.push(`reference solution passed ${result.passed}/${result.total} tests`);
        }
      }

      const negative = JSON.parse(
        judgeRequest(JSON.stringify({
          type: 'submit',
          code: 'print("__pyquest_negative_control__")',
          tests: level.tests,
        }))
      );
      if (!negative.ok) {
        problems.push('negative control crashed: ' + negative.error);
      } else if (negative.result.status === 'passed') {
        problems.push('negative control unexpectedly passed all tests');
      }
    }

    if (problems.length === 0) {
      passedLevels += 1;
      console.log(`PASS ${label} — ${passedTests}/${level.tests.length} tests`);
    } else {
      console.log(`FAIL ${label}`);
      for (const problem of problems) console.log('  ' + problem);
      for (const detail of details) console.log(detail);
      process.exitCode = 1;
    }
  }

  const seconds = ((Date.now() - started) / 1000).toFixed(1);
  console.log(
    `\nSummary: ${passedLevels}/${levels.length} levels, ${totalTests} tests in ${seconds}s ` +
      `(Pyodide, Python ${pythonVersion})`
  );
  if (levels.length !== data.meta?.availableLevels) {
    fail(`meta.availableLevels (${data.meta?.availableLevels}) does not match levels.length (${levels.length})`);
  }
  if (process.exitCode) {
    console.error('Verification FAILED');
  } else {
    console.log('Verification OK');
  }
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
