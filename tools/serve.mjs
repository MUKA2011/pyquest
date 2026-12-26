#!/usr/bin/env node
/**
 * Serve the PyQuest static site with Node.js (no dependencies).
 *
 * Usage:
 *   node tools/serve.mjs [--port 8765] [--no-open]
 */
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawn } from 'node:child_process';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT = path.resolve(__dirname, '..');

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.wasm': 'application/wasm',
  '.zip': 'application/zip',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.ico': 'image/x-icon',
  '.md': 'text/markdown; charset=utf-8',
  '.py': 'text/plain; charset=utf-8',
  '.txt': 'text/plain; charset=utf-8',
};

function parseArgs(argv) {
  const args = { port: 8765, open: true, verbose: false };
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === '--port' && argv[i + 1]) {
      args.port = Number(argv[i + 1]);
      i += 1;
    } else if (arg === '--no-open') {
      args.open = false;
    } else if (arg === '--verbose') {
      args.verbose = true;
    }
  }
  if (!Number.isInteger(args.port) || args.port < 1 || args.port > 65535) {
    args.port = 8765;
  }
  return args;
}

function openBrowser(url) {
  let command;
  let options = { stdio: 'ignore' };
  if (process.platform === 'win32') {
    command = 'cmd';
    options = { stdio: 'ignore', windowsHide: true };
  } else if (process.platform === 'darwin') {
    command = 'open';
  } else {
    command = 'xdg-open';
  }
  try {
    const child =
      process.platform === 'win32'
        ? spawn(command, ['/c', 'start', '', url], { ...options, detached: true })
        : spawn(command, [url], { ...options, detached: true });
    child.on('error', () => {});
    child.unref();
  } catch {
    // Opening the browser is a convenience; the printed URL still works.
  }
}

function createHandler(verbose) {
  return (req, res) => {
    try {
      const requestUrl = new URL(req.url || '/', 'http://127.0.0.1');
      let pathname = decodeURIComponent(requestUrl.pathname);
      if (pathname.endsWith('/')) pathname += 'index.html';
      if (pathname === '') pathname = '/index.html';

      const relative = pathname.replace(/^\/+/, '');
      const filePath = path.resolve(ROOT, relative);
      if (filePath !== ROOT && !filePath.startsWith(ROOT + path.sep)) {
        res.writeHead(403, { 'Content-Type': 'text/plain; charset=utf-8' });
        res.end('Forbidden');
        return;
      }

      let stats;
      try {
        stats = fs.statSync(filePath);
      } catch {
        res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
        res.end('404 Not Found');
        return;
      }
      if (stats.isDirectory()) {
        const indexPath = path.join(filePath, 'index.html');
        if (fs.existsSync(indexPath)) {
          serveFile(indexPath, req, res, verbose);
          return;
        }
        res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
        res.end('404 Not Found');
        return;
      }
      serveFile(filePath, req, res, verbose);
    } catch (error) {
      res.writeHead(500, { 'Content-Type': 'text/plain; charset=utf-8' });
      res.end('500 Internal Server Error');
      if (verbose) console.error(error);
    }
  };
}

function serveFile(filePath, req, res, verbose) {
  const ext = path.extname(filePath).toLowerCase();
  const type = MIME[ext] || 'application/octet-stream';
  const headers = {
    'Content-Type': type,
    'Cache-Control': 'no-store, max-age=0',
  };
  if (req.method === 'HEAD') {
    const stats = fs.statSync(filePath);
    res.writeHead(200, { ...headers, 'Content-Length': stats.size });
    res.end();
    return;
  }
  if (req.method !== 'GET') {
    res.writeHead(405, { Allow: 'GET, HEAD', 'Content-Type': 'text/plain; charset=utf-8' });
    res.end('Method Not Allowed');
    return;
  }
  res.writeHead(200, headers);
  const stream = fs.createReadStream(filePath);
  stream.on('error', () => {
    res.destroy();
  });
  stream.pipe(res);
  if (verbose) console.log(`${req.method} ${req.url} → ${type}`);
}

function listen(server, port, host) {
  return new Promise((resolve, reject) => {
    const onError = (error) => {
      server.off('listening', onListening);
      reject(error);
    };
    const onListening = () => {
      server.off('error', onError);
      resolve();
    };
    server.once('error', onError);
    server.once('listening', onListening);
    server.listen(port, host);
  });
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  const host = '127.0.0.1';
  const server = http.createServer(createHandler(args.verbose));
  let port = args.port;
  while (port < args.port + 50) {
    try {
      await listen(server, port, host);
      break;
    } catch (error) {
      if (error.code === 'EADDRINUSE' || error.code === 'EACCES') {
        port += 1;
        continue;
      }
      throw error;
    }
  }
  if (!server.listening) {
    console.error('没有找到可用的本地端口，请关闭占用端口的程序后重试。');
    process.exitCode = 1;
    return;
  }

  const url = `http://${host}:${port}/`;
  console.log('');
  console.log('  PyQuest · Python 百关闯关');
  console.log('  ────────────────────────────────────────────');
  console.log(`  本地地址：${url}`);
  console.log('  离线运行：Python 引擎和关卡数据都来自本文件夹。');
  console.log('  结束服务：在此窗口按 Ctrl + C。');
  console.log('');
  if (args.open && !process.env.PYQUEST_NO_OPEN) setTimeout(() => openBrowser(url), 350);

  const stop = () => {
    server.close(() => process.exit(0));
    setTimeout(() => process.exit(0), 900).unref();
  };
  process.on('SIGINT', stop);
  process.on('SIGTERM', stop);
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
