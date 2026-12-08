// AutoMind — one application, one address.
// The existing POP workspace (src/workspace-server.mjs) stays the front door and keeps every
// route it already had. Resonance Network r1.6, Computer Bridge r1.1, the Synthia organism,
// Autoassembler and the r65 primitives are served as rooms of the same app under /rooms/<name>/.
// Each room keeps its own original code and data store; nothing in them is rewritten.
//
// Absolute requests a room makes from inside its own pages (for example Resonance's
// fetch('/api/residents') or <script src="/src/main.js">) are routed back to that room by
// the page they came from (the Referer), so the originals work unchanged under one origin.
import {createServer, request as httpRequest} from 'node:http';
import {spawn} from 'node:child_process';
import {readFile, realpath, mkdir} from 'node:fs/promises';
import {existsSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {resolve, dirname, extname, sep} from 'node:path';
import {connect} from 'node:net';
import {createWorkspaceServer} from './workspace-server.mjs';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const env = process.env;
const dataRoot = resolve(env.AUTOMIND_DATA_ROOT || resolve(root, 'local-data/automind'));
const python = env.AUTOMIND_PYTHON || 'python3';
const computerPython = env.COMPUTER_PYTHON || python;
const ports = {
  front: Number(env.PORT || 8787),
  resonance: Number(env.RESONANCE_PORT || 8000),
  computer: Number(env.COMPUTER_PORT || 8790),
  mcp: Number(env.COMPUTER_MCP_PORT || 8788),
  synthia: Number(env.SYNTHIA_PORT || 8765),
};
const host = env.AUTOMIND_HOST || '127.0.0.1';
const publicUrl = (env.AUTOMIND_PUBLIC_URL || `http://127.0.0.1:${ports.front}`).replace(/\/$/, '');

// Rooms served by a running part of the system.
const proxied = {
  resonance: {port: ports.resonance},
  computer: {port: ports.computer},
  synthia: {port: ports.synthia},
};
// Rooms that are built, static parts of the system.
const statics = {
  autoassembler: {dir: resolve(root, 'vendor/autoassembler/dist'), stripPrefix: false},
  r65: {dir: resolve(root, 'vendor/synthia-r65-primitive'), stripPrefix: true},
};
const types = new Map(Object.entries({
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png',
  '.jpg': 'image/jpeg', '.webp': 'image/webp', '.ico': 'image/x-icon', '.wasm': 'application/wasm', '.txt': 'text/plain; charset=utf-8',
  '.md': 'text/plain; charset=utf-8', '.webmanifest': 'application/manifest+json', '.woff2': 'font/woff2',
}));

const children = [];
function launch(name, command, args, options) {
  const child = spawn(command, args, {stdio: ['ignore', 'pipe', 'pipe'], ...options});
  const tag = `[${name}] `;
  child.stdout.on('data', d => process.stdout.write(tag + d.toString().replace(/\n(?=.)/g, '\n' + tag)));
  child.stderr.on('data', d => process.stderr.write(tag + d.toString().replace(/\n(?=.)/g, '\n' + tag)));
  child.on('exit', code => console.log(`${tag}stopped (${code})`));
  children.push(child);
  return child;
}
const portOpen = port => new Promise(ok => { const s = connect(port, '127.0.0.1'); s.once('connect', () => { s.end(); ok(true); }); s.once('error', () => ok(false)); });

async function startParts() {
  for (const d of ['resonance', 'computer', 'synthia', 'pop']) await mkdir(resolve(dataRoot, d), {recursive: true});
  const off = new Set((env.AUTOMIND_PARTS_OFF || '').split(',').filter(Boolean));
  const resonanceDir = resolve(root, 'vendor/resonance');
  if (!off.has('resonance')) launch('resonance', python, ['-m', 'uvicorn', 'automind.resonance.api:app', '--host', '127.0.0.1', '--port', String(ports.resonance)], {
    cwd: resonanceDir,
    env: {...env, RESONANCE_DATA_ROOT: resolve(dataRoot, 'resonance'), RESONANCE_DB: resolve(dataRoot, 'resonance/resonance.db'),
      RESONANCE_MODEL_ROOT: resolve(dataRoot, 'resonance/models'), RESONANCE_SEARCH_ROOT: resolve(dataRoot, 'resonance/searches'),
      RESONANCE_STELLAR_ROOT: resolve(dataRoot, 'resonance/stellar-lab'), HF_HOME: resolve(dataRoot, 'resonance/huggingface'),
      RESONANCE_MODEL_AUTO_DOWNLOAD: env.RESONANCE_MODEL_AUTO_DOWNLOAD ?? '1'},
  });
  const computerDir = resolve(root, 'vendor/computer-bridge');
  const computerEnv = {...env, COMPUTER_DATA_DIR: resolve(dataRoot, 'computer'), COMPUTER_PUBLIC_URL: `${publicUrl}/rooms/computer`,
    MCP_PUBLIC_URL: `${publicUrl}/mcp`, MCP_INTERNAL_URL: `http://127.0.0.1:${ports.mcp}/mcp`, MCP_PORT: String(ports.mcp),
    DASHBOARD_URL: `${publicUrl}/rooms/computer`};
  if (!off.has('computer')) {
    launch('computer', computerPython, ['-m', 'uvicorn', 'computer.api:app', '--host', '127.0.0.1', '--port', String(ports.computer)], {cwd: computerDir, env: computerEnv});
    launch('computer-mcp', computerPython, ['-m', 'computer.mcp_server'], {cwd: computerDir, env: computerEnv});
  }
  const organism = resolve(root, 'vendor/organism');
  if (!off.has('synthia')) launch('synthia', process.execPath, ['computer/host/server.mjs'], {
    cwd: organism,
    env: {...env, SYNTHIA_PORT: String(ports.synthia), SYNTHIA_HOST: '127.0.0.1', SYNTHIA_DATA_DIR: resolve(dataRoot, 'synthia'),
      SYNTHIA_AUTOMIND_PORT: String(ports.resonance)},
  });
}

function roomOf(req) {
  const path = new URL(req.url, 'http://x').pathname;
  const own = /^\/rooms\/([^/]+)/.exec(path);
  if (own) return {room: own[1], direct: true};
  const ref = req.headers.referer;
  if (ref) { try { const r = /^\/rooms\/([^/]+)/.exec(new URL(ref).pathname); if (r) return {room: r[1], direct: false}; } catch {} }
  return null;
}

function upstreamHeaders(req, port) {
  // Requests that came from AutoMind's own origin are the room's own requests: present them to the
  // room with its own loopback origin so its same-origin protections keep working. Foreign origins
  // are passed through unchanged and the room still refuses them.
  const headers = {...req.headers, host: `127.0.0.1:${port}`};
  const own = new Set([`http://${req.headers.host}`, publicUrl]);
  if (headers.origin && own.has(headers.origin)) headers.origin = `http://127.0.0.1:${port}`;
  if (headers.referer) { try { const r = new URL(headers.referer); if (own.has(r.origin)) headers.referer = `http://127.0.0.1:${port}` + r.pathname.replace(/^\/rooms\/[^/]+/, '') + r.search; } catch {} }
  return headers;
}

function forward(req, res, port, path) {
  const upstream = httpRequest({host: '127.0.0.1', port, method: req.method, path, headers: upstreamHeaders(req, port)}, up => {
    const headers = {...up.headers};
    if (headers.location && headers.location.startsWith('/')) headers.location = headers.location; // absolute paths return through Referer routing
    res.writeHead(up.statusCode, headers);
    up.pipe(res);
  });
  upstream.on('error', e => { if (!res.headersSent) { res.writeHead(502, {'content-type': 'application/json'}); res.end(JSON.stringify({ok: false, error: `This part of AutoMind is not running yet: ${e.code}`})); } });
  req.pipe(upstream);
}

async function serveStatic(res, dir, rel) {
  if (!rel || rel.endsWith('/')) rel += 'index.html';
  const parts = decodeURIComponent(rel).split('/').filter(Boolean);
  if (parts.some(p => p.startsWith('.') || p.includes('\\'))) { res.writeHead(404); res.end(); return; }
  const file = await realpath(resolve(dir, ...parts)).catch(() => null);
  if (!file || !(file === dir || file.startsWith(dir + sep))) { res.writeHead(404); res.end('Not found'); return; }
  res.writeHead(200, {'content-type': types.get(extname(file)) || 'application/octet-stream', 'cache-control': 'no-store'});
  res.end(await readFile(file));
}

const pop = createWorkspaceServer({statePath: env.AUTOMIND_STATE_PATH || resolve(dataRoot, 'pop/state.json')});
const popHandler = pop.listeners('request')[0];

const server = createServer(async (req, res) => {
  try {
    const path = new URL(req.url, 'http://x').pathname;
    const query = req.url.slice(req.url.indexOf('?') >= 0 ? req.url.indexOf('?') : req.url.length);
    // Front-door ready check. The phone app (build-automind-apk.sh) waits for 200 here before it opens
    // AutoMind. Requests made from inside a room (its Referer is /rooms/<name>/) still reach that room's own /api/status.
    if (req.method === 'GET' && path === '/api/status' && !roomOf(req)) {
      const status = {};
      for (const [name, {port}] of Object.entries(proxied)) status[name] = await portOpen(port);
      for (const [name, {dir}] of Object.entries(statics)) status[name] = existsSync(dir);
      res.writeHead(200, {'content-type': 'application/json'}); res.end(JSON.stringify({ok: true, app: 'AutoMind', parts: status})); return;
    }
    if (path === '/api/automind/parts') {
      const status = {};
      for (const [name, {port}] of Object.entries(proxied)) status[name] = await portOpen(port);
      for (const [name, {dir}] of Object.entries(statics)) status[name] = existsSync(dir);
      res.writeHead(200, {'content-type': 'application/json'}); res.end(JSON.stringify({ok: true, parts: status})); return;
    }
    // The phone OS is AutoMind's home screen; the POP workspace stays at /web/index.html.
    if (req.method === 'GET' && (path === '/' || path === '/index.html')) return serveStatic(res, resolve(root, 'web/os'), 'index.html');
    if (req.method === 'GET' && path.startsWith('/os/')) return serveStatic(res, resolve(root, 'web/os'), path.slice(4));
    if (path === '/mcp' || path.startsWith('/mcp/')) return forward(req, res, ports.mcp, req.url);
    const at = roomOf(req);
    if (at && proxied[at.room]) {
      const target = at.direct ? (req.url.replace(/^\/rooms\/[^/]+/, '') || '/') : req.url;
      if (at.direct && path === `/rooms/${at.room}`) { res.writeHead(302, {location: `/rooms/${at.room}/${query}`}); res.end(); return; }
      return forward(req, res, proxied[at.room].port, target.startsWith('/') ? target : '/' + target);
    }
    if (at && statics[at.room]) {
      const {dir, stripPrefix} = statics[at.room];
      if (at.direct && path === `/rooms/${at.room}`) { res.writeHead(302, {location: `/rooms/${at.room}/`}); res.end(); return; }
      const rel = at.direct ? path.replace(/^\/rooms\/[^/]+\/?/, '') : path.slice(1);
      return serveStatic(res, dir, stripPrefix || at.direct ? rel : rel);
    }
    return popHandler(req, res);
  } catch (e) { res.writeHead(500, {'content-type': 'application/json'}); res.end(JSON.stringify({ok: false, error: e.message})); }
});

server.on('upgrade', (req, socket, head) => {
  const at = roomOf(req);
  if (!at || !proxied[at.room]) { socket.destroy(); return; }
  const port = proxied[at.room].port;
  const path = at.direct ? (req.url.replace(/^\/rooms\/[^/]+/, '') || '/') : req.url;
  const up = connect(port, '127.0.0.1', () => {
    const lines = [`${req.method} ${path} HTTP/1.1`, ...Object.entries(upstreamHeaders(req, port)).map(([k, v]) => `${k}: ${v}`)];
    up.write(lines.join('\r\n') + '\r\n\r\n'); up.write(head); up.pipe(socket); socket.pipe(up);
  });
  up.on('error', () => socket.destroy());
});

const stop = () => { for (const c of children) c.kill('SIGTERM'); server.close(); setTimeout(() => process.exit(0), 1500).unref(); };
process.on('SIGINT', stop); process.on('SIGTERM', stop);

await startParts();
server.listen(ports.front, host, () => console.log(`AutoMind: http://${host}:${ports.front}`));
