import test from 'node:test';
import assert from 'node:assert/strict';
import { Engine, EngineError } from '../js/engine.mjs';

class FakeWorker {
  constructor() {
    this.onmessage = null;
    this.onerror = null;
    this.sent = [];
    this.terminated = false;
    this.autoReply = null;
  }
  postMessage(message) {
    this.sent.push(message);
    if (this.autoReply) {
      const reply = this.autoReply(message);
      if (reply) queueMicrotask(() => this.emit(reply));
    }
  }
  terminate() {
    this.terminated = true;
  }
  emit(data) {
    this.onmessage?.({ data });
  }
  fail(message) {
    this.onerror?.({ message, preventDefault() {} });
  }
}

function setup(options = {}) {
  const workers = [];
  const states = [];
  const engine = new Engine({
    workerUrl: 'fake://worker',
    createWorker: () => {
      const worker = new FakeWorker();
      workers.push(worker);
      return worker;
    },
    onStateChange: (state) => states.push(state),
    ...options,
  });
  return { engine, workers, states };
}

async function boot(engine, workers) {
  const pending = engine.start();
  workers[workers.length - 1].emit({ type: 'ready', version: '3.13.2' });
  await pending;
}

test('start waits for the worker ready message', async () => {
  const { engine, workers, states } = setup();
  const pending = engine.start();
  assert.equal(engine.status, 'loading');
  assert.equal(workers.length, 1);
  workers[0].emit({ type: 'ready', version: '3.13.2' });
  await pending;
  assert.equal(engine.status, 'ready');
  assert.deepEqual(states, ['loading', 'ready']);
});

test('run sends the request and resolves the result', async () => {
  const { engine, workers } = setup();
  await boot(engine, workers);
  workers[0].autoReply = (message) => ({
    id: message.id,
    ok: true,
    result: { status: 'ok', stdout: 'hello\n', stderr: '', error: null, durationMs: 0.5 },
  });
  const result = await engine.run('print("hello")', '');
  assert.equal(result.stdout, 'hello\n');
  assert.equal(workers[0].sent[0].type, 'run');
  assert.equal(workers[0].sent[0].code, 'print("hello")');
  assert.equal(workers[0].sent[0].input, '');
  assert.equal(typeof workers[0].sent[0].id, 'number');
});

test('submit forwards tests and resolves the report', async () => {
  const { engine, workers } = setup();
  await boot(engine, workers);
  const tests = [{ name: 'case', input: '', expected: '1' }];
  workers[0].autoReply = (message) => ({
    id: message.id,
    ok: true,
    result: { status: 'passed', passed: 1, total: 1, tests, durationMs: 1 },
  });
  const result = await engine.submit('print(1)', tests);
  assert.equal(result.status, 'passed');
  assert.deepEqual(workers[0].sent[0].tests, tests);
  assert.equal(workers[0].sent[0].type, 'submit');
});

test('requests increment ids', async () => {
  const { engine, workers } = setup();
  await boot(engine, workers);
  let nextId = 1;
  workers[0].autoReply = (message) => ({
    id: message.id,
    ok: true,
    result: { status: 'ok', stdout: String(nextId++), stderr: '', error: null, durationMs: 0 },
  });
  await engine.run('1', '');
  await engine.run('2', '');
  assert.equal(workers[0].sent[0].id + 1, workers[0].sent[1].id);
});

test('worker-level failure rejects the request with the provided message', async () => {
  const { engine, workers } = setup();
  await boot(engine, workers);
  workers[0].autoReply = (message) => ({ id: message.id, ok: false, error: 'boom' });
  await assert.rejects(engine.run('x', ''), /boom/);
});

test('requests before start reject with not-ready', async () => {
  const { engine } = setup();
  await assert.rejects(engine.run('print(1)', ''), (error) => {
    assert.ok(error instanceof EngineError);
    assert.equal(error.code, 'not-ready');
    return true;
  });
});

test('a boot-error message rejects start and tears the worker down', async () => {
  const { engine, workers } = setup();
  const pending = engine.start();
  workers[0].emit({ type: 'boot-error', error: 'wasm fetch failed' });
  await assert.rejects(pending, (error) => {
    assert.equal(error.code, 'worker');
    assert.match(error.message, /wasm fetch failed/);
    return true;
  });
  assert.equal(engine.status, 'error');
  assert.equal(workers[0].terminated, true);
});

test('boot failure rejects start and sets error state', async () => {
  const { engine, workers, states } = setup();
  const pending = engine.start();
  workers[0].fail('cannot load wasm');
  await assert.rejects(pending, (error) => {
    assert.equal(error.code, 'worker');
    return true;
  });
  assert.equal(engine.status, 'error');
  assert.deepEqual(states, ['loading', 'error']);
});

test('start can be retried after boot failure', async () => {
  const { engine, workers } = setup();
  const pending = engine.start();
  workers[0].fail('first failure');
  await assert.rejects(pending);
  const retry = engine.start();
  assert.equal(workers.length, 2);
  workers[1].emit({ type: 'ready', version: '3.13.2' });
  await retry;
  assert.equal(engine.status, 'ready');
});

test('run timeout rejects, terminates the worker and restarts it', async () => {
  const { engine, workers, states } = setup({ timeoutRun: 25, timeoutSubmit: 25 });
  await boot(engine, workers);
  const first = engine.run('while True: pass', '');
  await assert.rejects(first, (error) => {
    assert.ok(error instanceof EngineError);
    assert.equal(error.code, 'timeout');
    return true;
  });
  assert.equal(workers[0].terminated, true);
  assert.equal(workers.length, 2);
  assert.ok(states.includes('restarting'));
  assert.ok(['loading', 'ready'].includes(engine.status));

  workers[1].emit({ type: 'ready', version: '3.13.2' });
  await engine.start();
  workers[1].autoReply = (message) => ({
    id: message.id,
    ok: true,
    result: { status: 'ok', stdout: 'recovered\n', stderr: '', error: null, durationMs: 0 },
  });
  const result = await engine.run('print("recovered")', '');
  assert.equal(result.stdout, 'recovered\n');
  assert.equal(engine.status, 'ready');
});

test('submit timeout uses the submit timeout and reports a helpful message', async () => {
  const { engine, workers } = setup({ timeoutRun: 10_000, timeoutSubmit: 25 });
  await boot(engine, workers);
  const pending = engine.submit('print(1)', [{ name: 'x', expected: '1' }]);
  await assert.rejects(pending, (error) => {
    assert.equal(error.code, 'timeout');
    assert.match(error.message, /判题超时/);
    return true;
  });
  assert.equal(workers[0].terminated, true);
});

test('a worker crash rejects pending requests and allows retry', async () => {
  const { engine, workers } = setup();
  await boot(engine, workers);
  const pending = engine.run('print(1)', '');
  workers[0].fail('worker died');
  await assert.rejects(pending, (error) => error.code === 'worker');
  assert.equal(engine.status, 'error');
  const retry = engine.start();
  workers[1].emit({ type: 'ready', version: '3.13.2' });
  await retry;
  assert.equal(engine.status, 'ready');
});

test('dispose rejects pending work and terminates the worker', async () => {
  const { engine, workers } = setup();
  await boot(engine, workers);
  const pending = engine.run('print(1)', '');
  engine.dispose();
  await assert.rejects(pending, (error) => error.code === 'disposed');
  assert.equal(workers[0].terminated, true);
  assert.equal(engine.status, 'idle');
});

test('start resolves immediately when already ready', async () => {
  const { engine, workers } = setup();
  await boot(engine, workers);
  await engine.start();
  assert.equal(workers.length, 1);
});
