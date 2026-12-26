/* Pyodide Web Worker for PyQuest (classic worker, no bundler).
 * Loads the vendored runtime, then answers judge requests over postMessage.
 */
'use strict';

let pyodide = null;
let judgeRequest = null;
let booted = false;

function localUrl(relativePath) {
  return new URL(relativePath, self.location.href).href;
}

async function boot() {
  importScripts(localUrl('../vendor/pyodide/pyodide.js'));

  const indexURL = localUrl('../vendor/pyodide/');
  pyodide = await loadPyodide({ indexURL });

  const response = await fetch(localUrl('./judge_harness.py'), { cache: 'no-store' });
  if (!response.ok) {
    throw new Error('无法读取判题脚本 judge_harness.py（HTTP ' + response.status + '）');
  }
  const harnessSource = await response.text();
  await pyodide.runPythonAsync(harnessSource);

  judgeRequest = pyodide.globals.get('judge_request');
  if (typeof judgeRequest !== 'function') {
    throw new Error('判题脚本没有导出 judge_request');
  }

  booted = true;
  const version = pyodide.runPython('import sys; sys.version.split()[0]');
  self.postMessage({ type: 'ready', version });
}

self.onmessage = function onMessage(event) {
  const message = event.data;
  if (!message || typeof message !== 'object' || message.id === undefined) return;

  if (!booted || !judgeRequest) {
    self.postMessage({ id: message.id, ok: false, error: 'Python 引擎还没有准备好。' });
    return;
  }

  try {
    const payload = JSON.stringify({
      type: message.type,
      code: message.code ?? '',
      input: message.input ?? '',
      tests: message.tests ?? [],
    });
    const raw = judgeRequest(payload);
    const parsed = JSON.parse(raw);
    if (!parsed.ok) {
      self.postMessage({ id: message.id, ok: false, error: parsed.error || '判题失败' });
      return;
    }
    self.postMessage({ id: message.id, ok: true, result: parsed.result });
  } catch (error) {
    self.postMessage({
      id: message.id,
      ok: false,
      error: error && error.message ? error.message : String(error),
    });
  }
};

boot().catch(function onBootError(error) {
  booted = false;
  self.postMessage({
    type: 'boot-error',
    error: error && error.message ? error.message : String(error),
  });
});
