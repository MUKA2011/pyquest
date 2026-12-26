/**
 * Browser-side client for the Pyodide Web Worker.
 * Handles request ids, per-request timeouts, Worker restart and lifecycle.
 */

export class EngineError extends Error {
  constructor(code, message, cause) {
    super(message);
    this.name = 'EngineError';
    this.code = code;
    if (cause !== undefined) this.cause = cause;
  }
}

const DEFAULT_TIMEOUT_RUN = 6000;
const DEFAULT_TIMEOUT_SUBMIT = 12000;

export class Engine {
  constructor({
    workerUrl,
    timeoutRun = DEFAULT_TIMEOUT_RUN,
    timeoutSubmit = DEFAULT_TIMEOUT_SUBMIT,
    onStateChange = () => {},
    createWorker,
  } = {}) {
    this.workerUrl = workerUrl;
    this.timeoutRun = timeoutRun;
    this.timeoutSubmit = timeoutSubmit;
    this.onStateChange = onStateChange;
    this.createWorker =
      createWorker || (() => new Worker(workerUrl, { name: 'pyquest-engine' }));

    this.worker = null;
    this.status = 'idle';
    this.pending = new Map();
    this.nextId = 1;
    this._startPromise = null;
    this._boot = null;
  }

  _setStatus(status) {
    if (this.status === status) return;
    this.status = status;
    try {
      this.onStateChange(status);
    } catch {
      // A listener must never break the engine.
    }
  }

  _teardownWorker() {
    if (!this.worker) return;
    try {
      this.worker.onmessage = null;
      this.worker.onerror = null;
      this.worker.terminate();
    } catch {
      // Ignore a Worker that is already gone.
    }
    this.worker = null;
  }

  _abortPending(error) {
    for (const pending of this.pending.values()) {
      clearTimeout(pending.timer);
      pending.reject(error);
    }
    this.pending.clear();
  }

  _rejectBoot(error) {
    const boot = this._boot;
    this._boot = null;
    this._startPromise = null;
    if (boot) boot.reject(error);
  }

  async start() {
    if (this.status === 'ready' && this.worker) return this;
    if (this._startPromise) return this._startPromise;

    this._teardownWorker();
    this._setStatus('loading');

    let worker;
    try {
      worker = this.createWorker();
    } catch (error) {
      this._setStatus('error');
      throw new EngineError(
        'worker',
        '无法启动 Python 引擎：' + (error?.message || String(error)),
        error
      );
    }
    this.worker = worker;

    this._startPromise = new Promise((resolve, reject) => {
      this._boot = { resolve, reject };
    });

    worker.onmessage = (event) => this._onMessage(event);
    worker.onerror = (event) => this._onWorkerError(event);

    return this._startPromise;
  }

  _onMessage(event) {
    const message = event?.data;
    if (!message || typeof message !== 'object') return;

    if (message.type === 'ready') {
      const boot = this._boot;
      this._boot = null;
      this._startPromise = null;
      this.pythonVersion = message.version || null;
      this._setStatus('ready');
      if (boot) boot.resolve(this);
      return;
    }

    if (message.type === 'boot-error') {
      const error = new EngineError(
        'worker',
        'Python 引擎启动失败：' + (message.error || '未知错误')
      );
      this._rejectBoot(error);
      this._teardownWorker();
      this._setStatus('error');
      return;
    }

    if (message.id === undefined) return;
    const pending = this.pending.get(message.id);
    if (!pending) return;
    this.pending.delete(message.id);
    clearTimeout(pending.timer);

    if (message.ok) {
      pending.resolve(message.result);
    } else {
      pending.reject(new EngineError('judge', message.error || 'Python 执行失败。'));
    }
  }

  _onWorkerError(event) {
    try {
      event?.preventDefault?.();
    } catch {
      // Some Worker-like test doubles do not have preventDefault.
    }
    const detail = event?.message ? `：${event.message}` : '';
    const error = new EngineError('worker', `Python 引擎意外中断${detail}`);
    this._abortPending(error);
    this._rejectBoot(error);
    this._teardownWorker();
    if (this.status !== 'error') this._setStatus('error');
  }

  _onTimeout(type) {
    const message =
      type === 'submit'
        ? '判题超时：代码里可能有死循环，或输入数据过大。请检查循环条件后重试。'
        : '运行超时：代码里可能有死循环。请检查循环条件后重试。';
    const error = new EngineError('timeout', message);
    this._abortPending(error);
    this._setStatus('restarting');

    this._teardownWorker();
    this._startPromise = null;
    this._boot = null;
    this.start().catch((restartError) => {
      this._setStatus('error');
      this.lastRestartError = restartError;
    });
  }

  _request(type, payload, timeoutMs) {
    if (this.status !== 'ready' || !this.worker) {
      return Promise.reject(new EngineError('not-ready', 'Python 引擎还没准备好，请稍等片刻。'));
    }

    return new Promise((resolve, reject) => {
      const id = this.nextId++;
      const timer = setTimeout(() => {
        if (!this.pending.has(id)) return;
        this._onTimeout(type);
      }, timeoutMs);

      this.pending.set(id, { resolve, reject, timer, type });
      try {
        this.worker.postMessage({ id, type, ...payload });
      } catch (error) {
        clearTimeout(timer);
        this.pending.delete(id);
        reject(new EngineError('worker', '无法把代码发给 Python 引擎：' + (error?.message || error), error));
      }
    });
  }

  run(code, input = "", timeoutMs = this.timeoutRun) {
    return this._request('run', { code: code ?? '', input: input ?? '' }, timeoutMs);
  }

  submit(code, tests, timeoutMs = this.timeoutSubmit) {
    return this._request('submit', { code: code ?? '', tests: tests ?? [] }, timeoutMs);
  }

  dispose() {
    const error = new EngineError('disposed', 'Python 引擎已关闭。');
    this._abortPending(error);
    this._rejectBoot(error);
    this._teardownWorker();
    this._setStatus('idle');
  }
}
