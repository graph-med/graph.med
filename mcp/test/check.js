// The server's check (cards #272, #279, Verification): a scripted MCP client
// that drives the server over Streamable HTTP and walks every graph the index
// lists and every grouping it lists for each, comparing each result with the
// Layer 0 files it was read from. It names no graph and no grouping: they
// come from the index.
//
// The server is the Worker's own handler (src/worker.js, `createMcpHandler`
// of the Agents SDK): in-process in Node behind a local listener, or, with
// --worker, the Worker itself in Workers' local runtime (`wrangler dev`,
// workerd; local mode, no Cloudflare account).
//
//   node test/check.js --fixture                  the synthetic Layer 0 (test/fixture.js)
//   node test/check.js --site ../site             a local build, served here; build it with
//                                                 --origin http://localhost:<port> first
//   node test/check.js --base https://graph.med/preview/pr<N>/   a published site
//   node test/check.js --worker …                 the same, through `wrangler dev`
//   node test/check.js --light …                  a short walk of each site given,
//                                                 the fixture still walked in full
//
// Several targets may be given; it exits non-zero on any failure. Besides the
// walk it checks the transport (405 for GET and DELETE on /mcp, 404 elsewhere,
// ping, the initialize handshake of the 1.x SDK's client) and the reader's
// retries (a 503 or a network error once, the call still answered); with
// --worker it also counts each request's subrequests from the runtime's
// trace, against Workers' 50, and its CPU time from a profile of the isolate,
// against the 10 ms of Workers Free.
//
// The short walk (--light, before each deploy: .github/workflows/mcp.yml) is
// the same checks on less of each site: per graph its groupings, the first
// LIGHT_NODES nodes of each grouping's walk from the root, LIGHT_ENTITIES
// recommendations and as many concepts spread over the search file, with the
// claims behind those recommendations, search and its filters. It reads a
// small part of the site's files; the full walk reads every entity once.

import http from 'node:http';
import fs from 'node:fs/promises';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { Client, StreamableHTTPClientTransport } from '@modelcontextprotocol/client';
import { Client as Client1 } from '@modelcontextprotocol/sdk/client/index.js';
import { StreamableHTTPClientTransport as Transport1 } from '@modelcontextprotocol/sdk/client/streamableHttp.js';
import { createHash } from 'node:crypto';
import { createServerFactory, callTool, UI_EXTENSION, UI_MIME, appUri } from '../src/server.js';
import { createHandler } from '../src/worker.js';
import { Layer0, RETRY_DELAYS_MS, RETRY_WITHIN, SUBREQUESTS } from '../src/layer0.js';
import * as words from '../src/descriptions.js';
import { QUOTE_CAP, MAX_DEPTH, MAX_CHARS, COMPACT_MAX_CHARS, MAX_CHAIN } from '../src/tools.js';
import * as fixture from './fixture.js';

const LIMIT_CHARS = 50000;
const CPU_MS = 10; // Workers Free, per request
// The short walk (--light): nodes per grouping, and entities of each kind per graph.
const LIGHT_NODES = 4;
const LIGHT_ENTITIES = 4;
const TOOLS = ['list_graphs', 'list_groupings', 'get_tree_node', 'get_entity', 'search', 'get_provenance'];
// The tools the inline view is linked to (card #278), as the card names them: not read from the server.
const VIEW_TOOLS = new Set(['get_tree_node', 'get_entity']);

// --- targets -------------------------------------------------------------------

let WORKER = false;
let LIGHT = false;
function parseArgs(argv) {
  const targets = [];
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === '--worker') WORKER = true;
    else if (argv[i] === '--light') LIGHT = true;
    else if (argv[i] === '--fixture') targets.push({ kind: 'fixture' });
    else if (argv[i] === '--site') targets.push({ kind: 'site', dir: argv[++i] });
    else if (argv[i] === '--base') targets.push({ kind: 'base', base: argv[++i] });
    else throw new Error(`unknown argument ${argv[i]}`);
  }
  if (!targets.length) targets.push({ kind: 'fixture' });
  return targets;
}

// No host: Node binds `::` where the machine has IPv6, and 0.0.0.0 where it has none.
function listen(server, port = 0) {
  return new Promise((resolve) => server.listen(port, () => resolve(server.address().port)));
}

// Every URL the static server is asked for, for the request log of a Worker
// run (in-process, the reader's onFetch records the same).
const served = [];
// Paths under the base the static server answers once with a 503 (the
// retry through the transport, checkRetryServed).
const failOnce = new Set();

// The inline view (card #278; MCP Apps 2026-01-26). Where index.json lists the
// page: the extension in the capabilities, one ui:// resource named after the
// page's hash with the MCP App type, the page as built (its hash the index's,
// self-contained), and its URI on get_tree_node and get_entity only, nested
// (`_meta.ui.resourceUri`, never the flat key), without a domain. Then the
// same server over the same files without the page: no extension, no resource,
// no `_meta`, and every sample call's text the same — a host without the
// extension sees no difference either way.
async function checkApp(C, { client, index, base, sample, tools }) {
  const app = index.mcp_app;
  if (!app) {
    C.ok(!client.getServerCapabilities()?.extensions?.[UI_EXTENSION], 'the extension without a page in index.json');
    C.ok(tools.every((t) => !t._meta?.ui), 'a `_meta.ui` without a page in index.json');
    return;
  }
  const uri = appUri(app);
  C.ok(eq(client.getServerCapabilities()?.extensions?.[UI_EXTENSION], { mimeTypes: [UI_MIME] }), `initialize: the extension ${UI_EXTENSION} is not advertised with ${UI_MIME}`);
  for (const t of tools) {
    if (VIEW_TOOLS.has(t.name)) C.ok(eq(t._meta, { ui: { resourceUri: uri } }), `${t.name}: _meta ${JSON.stringify(t._meta)}, not {ui: {resourceUri: ${uri}}}`);
    else C.ok(!t._meta, `${t.name}: carries _meta ${JSON.stringify(t._meta)}`);
  }
  const { resources } = await client.listResources();
  C.ok(resources.length === 1 && resources[0].uri === uri && resources[0].mimeType === UI_MIME, `resources/list: ${JSON.stringify(resources.map((r) => [r.uri, r.mimeType]))}`);
  const { contents } = await client.readResource({ uri });
  const page = await (await fetch(app.url)).text();
  C.ok(contents.length === 1 && contents[0].uri === uri && contents[0].mimeType === UI_MIME, `resources/read: ${JSON.stringify(contents.map((c) => [c.uri, c.mimeType]))}`);
  C.ok(contents[0]?.text === page, 'resources/read: not the page index.json lists');
  C.ok(createHash('sha256').update(page).digest('hex') === app.sha256, 'the page\'s hash is not the one index.json lists');
  C.ok(!JSON.stringify(contents[0]?._meta ?? {}).includes('domain'), 'the resource carries _meta.ui.domain');
  // An earlier page's name (a host that kept an older tool list) reads the current page, under the name asked.
  const older = uri.replace(/[0-9a-f]{12}$/, '000000000000');
  const r0 = await client.readResource({ uri: older }).catch((e) => ({ error: e.message }));
  C.ok(r0.contents?.[0]?.uri === older && r0.contents?.[0]?.text === page && r0.contents?.[0]?.mimeType === UI_MIME, `resources/read of an earlier name: ${r0.error ?? JSON.stringify(r0.contents?.map((c) => c.uri))}`);
  C.ok(/^<!DOCTYPE html>/i.test(page), 'the page is not an HTML document');
  C.ok(!/<script[^>]+\bsrc=|<link[^>]+\bhref=|@import/i.test(page), 'the page loads a script or a stylesheet: it must be self-contained');
  C.count('inline view: tools linked', tools.filter((t) => t._meta?.ui).length);

  // Without the page: the same files, index.json without `mcp_app`.
  const bare = createServerFactory({
    base,
    fetch: async (u, o) => {
      const r = await fetch(u, o);
      if (u !== base + 'index.json') return r;
      const { mcp_app, ...rest } = await r.json();
      return new Response(JSON.stringify(rest), { status: r.status, headers: r.headers });
    },
  });
  const srv = await serveMcp(bare);
  const c2 = new Client({ name: 'graph-med-check-bare', version: '0' });
  await c2.connect(new StreamableHTTPClientTransport(new URL(srv.url)));
  C.ok(!c2.getServerCapabilities()?.extensions && !c2.getServerCapabilities()?.resources, 'without the page: an extension or resources advertised');
  C.ok((await c2.listTools()).tools.every((t) => !t._meta), 'without the page: a tool carries _meta');
  for (const [name, args] of Object.entries(sample)) {
    const a = await c2.callTool({ name, arguments: args });
    const b = await client.callTool({ name, arguments: args });
    C.ok(a.content[0].text === b.content[0].text, `${name}: the result differs without the page`);
    C.count('calls compared, with and without the page');
  }
  await c2.close();
  srv.close?.();
}

async function serveStatic(target) {
  if (target.kind === 'fixture') {
    const srv = http.createServer();
    const port = await listen(srv);
    const base = `http://localhost:${port}/`;
    const files = fixture.files(base);
    srv.on('request', (req, res) => {
      served.push(base + req.url.replace(/^\//, ''));
      const p = decodeURIComponent(req.url.split('?')[0]).replace(/^\//, '');
      if (failOnce.delete(p)) return res.writeHead(503).end();
      if (!(p in files)) return res.writeHead(404).end();
      if (typeof files[p] === 'string') return res.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }).end(files[p]);
      res.writeHead(200, { 'content-type': 'application/json' }).end(JSON.stringify(files[p]));
    });
    return { base, close: () => srv.close() };
  }
  const index = JSON.parse(await fs.readFile(path.join(target.dir, 'index.json'), 'utf8'));
  const base = index.llms_txt.replace(/llms\.txt$/, '');
  const u = new URL(base);
  if (u.hostname !== 'localhost') throw new Error(`${target.dir} was built for ${base}; build it with --origin http://localhost:<port>`);
  const root = path.resolve(target.dir);
  const srv = http.createServer(async (req, res) => {
    served.push(u.origin + req.url);
    const rel = decodeURIComponent(req.url.split('?')[0]).slice(u.pathname.length);
    if (failOnce.delete(rel)) return res.writeHead(503).end();
    const p = path.resolve(root, rel);
    if (!p.startsWith(root)) return res.writeHead(403).end();
    // Read before answering: a missing file is a 404, its head not yet sent.
    const body = await fs.readFile(p).catch(() => null);
    if (body === null) return res.writeHead(404).end();
    res.writeHead(200, { 'content-type': 'application/json' }).end(body);
  });
  await listen(srv, Number(u.port));
  return { base, close: () => srv.close() };
}

// The Streamable HTTP harness: the Worker's handler, behind node:http.
async function serveMcp(factory) {
  const handler = createHandler(factory);
  const srv = http.createServer(async (req, res) => {
    const chunks = [];
    for await (const c of req) chunks.push(c);
    const r = await handler.fetch(
      new Request(`http://localhost${req.url}`, {
        method: req.method,
        headers: req.headers,
        body: ['GET', 'HEAD'].includes(req.method) ? undefined : Buffer.concat(chunks),
      }),
    );
    res.writeHead(r.status, Object.fromEntries(r.headers));
    res.end(Buffer.from(await r.arrayBuffer()));
  });
  const port = await listen(srv);
  return { url: `http://localhost:${port}/mcp`, close: () => srv.close() };
}

// The Worker in Workers' local runtime: `wrangler dev` (workerd), reading the
// base given, on a free port; ready once GET /mcp answers.
async function freePort() {
  const probe = http.createServer();
  const port = await listen(probe);
  await new Promise((r) => probe.close(r));
  return port;
}

async function serveWorker(base) {
  const port = await freePort();
  const inspector = await freePort();
  const bin = new URL('../node_modules/.bin/wrangler', import.meta.url).pathname;
  const args = ['dev', '--port', String(port), '--ip', '127.0.0.1', '--inspector-port', String(inspector), '--var', `LAYER0_BASE:${base}`, '--show-interactive-dev-session=false'];
  const child = spawn(bin, args, {
    cwd: new URL('..', import.meta.url).pathname,
    env: { ...process.env, WRANGLER_SEND_METRICS: 'false' },
    stdio: ['ignore', 'pipe', 'pipe'],
  });
  let out = '';
  child.stdout.on('data', (d) => (out += d));
  child.stderr.on('data', (d) => (out += d));
  const origin = `http://127.0.0.1:${port}`;
  for (let i = 0; i < 120; i++) {
    if (child.exitCode !== null) throw new Error(`wrangler dev exited:\n${out}`);
    try {
      if ((await fetch(origin + '/mcp')).status === 405) break;
    } catch {}
    await new Promise((r) => setTimeout(r, 500));
    if (i === 119) throw new Error(`wrangler dev did not start:\n${out}`);
  }
  // Workers' local trace store: one top-level span per request, a child span
  // per fetch it made — the subrequests, counted by the runtime itself.
  const spans = async (sql) => {
    // A pooled connection the runtime has already closed fails once; retry.
    let r;
    for (let attempt = 1; !r; attempt++) {
      try {
        r = await fetch(origin + '/cdn-cgi/local/explorer/api/local/observability/query', {
          method: 'POST',
          headers: { 'content-type': 'application/json' },
          body: JSON.stringify({ sql }),
        });
      } catch (e) {
        if (attempt === 3) throw new Error(`trace query failed: ${e.cause?.message || e.message}`);
      }
    }
    const j = await r.json();
    if (!j.success) throw new Error(`trace query: ${JSON.stringify(j.errors)}`);
    return j.result.rows;
  };
  // The store outlives a run (mcp/.wrangler/): start this one empty.
  await fetch(origin + '/cdn-cgi/local/explorer/api/local/observability/clear', { method: 'POST' });
  return {
    url: origin + '/mcp',
    inspector: `ws://127.0.0.1:${inspector}/ws`,
    spans,
    close: () =>
      new Promise((r) => {
        child.once('exit', r);
        child.kill('SIGTERM');
      }),
  };
}

// The transport itself: methods, paths, ping, and the initialize handshake
// of the 1.x SDK's client, whose results equal the 2.x client's.
async function checkTransport(C, url, client, sample) {
  const origin = new URL(url).origin;
  for (const method of ['GET', 'DELETE']) {
    const r = await fetch(url, { method, headers: { accept: 'text/event-stream' } });
    C.ok(r.status === 405, `${method} /mcp: ${r.status}, not 405`);
  }
  for (const p of ['/', '/mcp/', '/other']) {
    const r = await fetch(origin + p, { method: 'POST', headers: { 'content-type': 'application/json' }, body: '{}' });
    C.ok(r.status === 404, `POST ${p}: ${r.status}, not 404`);
  }
  C.ok(eq(await client.ping(), {}), 'ping (2.x client)');
  const c1 = new Client1({ name: 'graph-med-check-1x', version: '0' });
  const t1 = new Transport1(new URL(url));
  await c1.connect(t1);
  const init = c1.getServerCapabilities();
  C.ok(!!init?.tools, 'initialize (1.x client): no tools capability');
  C.ok(eq(await c1.ping(), {}), 'ping (1.x client)');
  const l1 = await c1.listTools();
  const l2 = await client.listTools();
  C.ok(eq(l1.tools.map((t) => [t.name, t.title, t.annotations]), l2.tools.map((t) => [t.name, t.title, t.annotations])), 'tools/list: the 1.x client sees other tools');
  C.ok(eq(l1.tools.map((t) => t._meta ?? null), l2.tools.map((t) => t._meta ?? null)), 'tools/list: the 1.x client sees other `_meta`');
  const everything = JSON.stringify([init, c1.getServerVersion(), l1, l2]);
  C.ok(!/"domain"/.test(everything), 'a domain in initialize or tools/list');
  for (const [name, args] of Object.entries(sample)) {
    const a = await c1.callTool({ name, arguments: args });
    const b = await client.callTool({ name, arguments: args });
    C.ok(a.content[0].text === b.content[0].text, `${name}: the 1.x client's result ≠ the 2.x client's`);
    C.count('calls compared, 1.x and 2.x client');
  }
  const r = await c1.listResources().catch((e) => ({ error: e.message }));
  C.ok(!(r.resources || []).some((x) => x._meta?.ui?.domain), 'a resource carries _meta.ui.domain');
  await c1.close();
}

// CPU time per request against Workers' 10 ms, in workerd (--worker): V8's
// sampling profiler on the Worker's isolate, through the inspector
// `wrangler dev` opens, on a fresh isolate: the first call of each tool — the
// very first a cold isolate's, the others the first of their code and files —
// then every call of the walk again. A request's CPU is the samples inside
// its wall-clock window that are not idle, times the sampling interval. The
// profiler's own work is counted with it, so these are upper bounds. (Node is
// no stand-in: its Request, Response and streams are JavaScript compiled on
// first use, where workerd's are native, and zod compiles parsers with
// `new Function`, which Workers forbid.)
let rpcId = 0;
function rpcRequest(url, name, args) {
  return new Request(url, {
    method: 'POST',
    headers: { host: new URL(url).host, 'content-type': 'application/json', accept: 'application/json, text/event-stream', 'mcp-protocol-version': '2025-06-18' },
    body: JSON.stringify({ jsonrpc: '2.0', id: ++rpcId, method: 'tools/call', params: { name, arguments: args } }),
  });
}

// A tools/call answered: its JSON-RPC result, or a thrown error.
async function answered(res) {
  const text = await res.text();
  const data = text.startsWith('{') ? text : (text.match(/^data: (.*)$/m) || [])[1];
  const j = data && JSON.parse(data);
  if (res.status !== 200 || !j?.result?.content) throw new Error(`tools/call: HTTP ${res.status}: ${text.slice(0, 200)}`);
  return j.result;
}

function cpuStats(byTool) {
  return Object.fromEntries(
    Object.entries(byTool).map(([k, xs]) => {
      xs.sort((a, b) => a - b);
      const over = xs.filter((x) => x > CPU_MS).length;
      return [k, { n: xs.length, median: xs[xs.length >> 1], p99: xs[Math.floor(xs.length * 0.99)], max: xs[xs.length - 1], over }];
    }),
  );
}

async function workerCpu(base, calls) {
  const w = await serveWorker(base);
  const ws = new WebSocket(w.inspector, { headers: { origin: 'https://devtools.devprod.cloudflare.dev' } });
  await new Promise((resolve, reject) => {
    ws.onopen = resolve;
    ws.onerror = () => reject(new Error(`inspector ${w.inspector} did not open`));
  });
  const pending = new Map();
  let n = 0;
  ws.onmessage = (e) => {
    const m = JSON.parse(e.data);
    if (pending.has(m.id)) pending.get(m.id)(m), pending.delete(m.id);
  };
  const send = (method, params = {}) =>
    new Promise((resolve) => {
      pending.set(++n, resolve);
      ws.send(JSON.stringify({ id: n, method, params }));
    });
  await send('Profiler.enable');
  await send('Profiler.setSamplingInterval', { interval: 100 });
  await send('Profiler.start');
  const windows = [];
  const call = async (name, args, first) => {
    const t0 = process.hrtime.bigint() / 1000n;
    await answered(await fetch(rpcRequest(w.url, name, args)));
    windows.push({ name, args, first, t0: Number(t0), t1: Number(process.hrtime.bigint() / 1000n) });
  };
  const seen = new Set();
  for (const [name, args] of calls) if (!seen.has(name)) seen.add(name), await call(name, args, true);
  for (const [name, args] of calls) await call(name, args, false);
  const { result } = await send('Profiler.stop');
  ws.close();
  await w.close();
  // Sample times (µs, the monotonic clock this process reads too), idle or not.
  const p = result.profile;
  const idle = new Set(p.nodes.filter((x) => x.callFrame.functionName === '(idle)').map((x) => x.id));
  const busy = [];
  let t = p.startTime;
  p.samples.forEach((id, i) => {
    t += p.timeDeltas[i];
    if (!idle.has(id)) busy.push(t);
  });
  const deltas = p.timeDeltas.slice(1).sort((a, b) => a - b);
  const interval = deltas[deltas.length >> 1] / 1000; // ms
  let j = 0;
  const first = {};
  const warm = {};
  for (const x of windows) {
    while (j < busy.length && busy[j] < x.t0) j++;
    let k = j;
    while (k < busy.length && busy[k] <= x.t1) k++;
    const ms = (k - j) * interval;
    if (x.first) first[x.name] = ms;
    else (warm[x.name] ||= []).push(ms);
    x.ms = ms;
  }
  const heaviest = windows.filter((x) => !x.first).sort((a, b) => b.ms - a.ms);
  return { interval, first, warm: cpuStats(warm), over: heaviest.filter((x) => x.ms > CPU_MS), heaviest: heaviest.slice(0, 5) };
}

// --- helpers -------------------------------------------------------------------

// The requests this run makes to the site: the check's own reads (raw), and
// the server's — every in-process reader's, and through the Worker the
// fetches of the runtime's trace — with the retries among them.
const site = { check: 0, server: 0, retries: [] };
const onRetry = (url, failure) => site.retries.push(`${url}: ${failure}`);

// The check's own reads of the site's files, with the reader's tolerance: a
// 5xx or a network error is tried again after each wait of RETRY_DELAYS_MS.
const rawCache = new Map();
async function rawFetch(url) {
  for (let retry = 0; ; retry++) {
    site.check++;
    let failure;
    const r = await fetch(url).catch((e) => void (failure = `network error: ${e.message}`));
    if (r && r.status < 500) {
      if (!r.ok) throw new Error(`GET ${url}: ${r.status}`);
      return r.json();
    }
    if (r) failure = `HTTP ${r.status}`;
    if (retry === RETRY_DELAYS_MS.length) throw new Error(`GET ${url}: ${failure} (${retry + 1} attempts)`);
    onRetry(url, failure);
    await new Promise((r) => setTimeout(r, RETRY_DELAYS_MS[retry]));
  }
}
async function raw(url) {
  if (!rawCache.has(url)) rawCache.set(url, rawFetch(url));
  return rawCache.get(url);
}

function strings(o, out = [], key = null) {
  if (typeof o === 'string') out.push({ key, s: o });
  else if (Array.isArray(o)) o.forEach((x) => strings(x, out, key));
  else if (o && typeof o === 'object') for (const [k, v] of Object.entries(o)) strings(v, out, k);
  return out;
}

const eq = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const sortStr = (xs) => [...xs].map((x) => (typeof x === 'string' ? x : JSON.stringify(x))).sort();
const sameSet = (a, b) => eq(sortStr(a), sortStr(b));

class Check {
  constructor(name) {
    this.name = name;
    this.failures = [];
    this.counts = {};
    this.maxChars = {};
    this.gets = {};
  }
  fail(msg) {
    if (this.failures.length < 200) this.failures.push(msg);
    else this.failures.length === 200 && this.failures.push('… more failures');
  }
  ok(cond, msg) {
    if (!cond) this.fail(msg);
    return cond;
  }
  count(k, n = 1) {
    this.counts[k] = (this.counts[k] || 0) + n;
  }
}

// --- the run -------------------------------------------------------------------

async function runTarget(target) {
  const stat = target.kind === 'base' ? { base: target.base, close() {} } : await serveStatic(target);
  const base = stat.base;
  // The short walk: of a site, never of the fixture, which is walked in full.
  const light = LIGHT && target.kind !== 'fixture';
  const C = new Check(target.kind === 'site' ? `local build (${base})` : target.kind === 'fixture' ? `synthetic fixture (${base})` : base);
  // The request log: the reader's own in-process; through the Worker, what
  // the static server was asked for (none for a published base).
  const readerLog = [];
  const factory = createServerFactory({ base, onFetch: (u) => (readerLog.push(u), site.server++), onRetry });
  const mcp = WORKER ? await serveWorker(base) : await serveMcp(factory);
  const log = WORKER ? served : readerLog;
  const observable = !WORKER || target.kind !== 'base';
  if (WORKER) C.name += ' through wrangler dev';
  if (light) C.name += ', short walk';
  const client = new Client({ name: 'graph-med-check', version: '0' });
  // The retries: through the transport on a site served here (the first
  // request of the server's reader: index.json, read for the inline view's
  // name before the first POST, initialize, is handled), and the reader's own
  // on every target.
  const servedFrom = served.length;
  if (target.kind !== 'base') failOnce.add('index.json');
  await client.connect(new StreamableHTTPClientTransport(new URL(mcp.url)));
  if (target.kind !== 'base') await checkRetryServed(C, client, base, servedFrom);
  site.retries = [];
  await checkRetry(C, base);

  const index = await raw(base + 'index.json');
  // The disclaimer (card #291): the server's copy is the site's, as index.json
  // publishes it (a built site; the synthetic fixture has no banner), and the
  // server gives it as the first paragraph of its instructions, what a graph's
  // page offers an assistant (card #410) as the second.
  if (target.kind !== 'fixture') C.ok(index.disclaimer === words.disclaimer, 'disclaimer: the server\'s copy differs from index.json');
  C.ok(client.getInstructions() === `${words.disclaimer}\n\n${words.pages}`, 'instructions: not the disclaimer, then the page\'s session tools');
  const forbiddenUrls = new Set(index.views.map((v) => v.json));
  const views = index.views;

  // One call through the transport; its text, parsed, and the GETs it made.
  async function call(name, args) {
    log.length = 0;
    const r = await client.callTool({ name, arguments: args });
    const text = r.content[0].text;
    const gets = [...log];
    if (observable) C.maxGets = Math.max(C.maxGets || 0, gets.length);
    for (const u of gets) {
      C.ok(u.startsWith(base), `${name} fetched outside the base: ${u}`);
      C.ok(!forbiddenUrls.has(u), `${name} fetched a view JSON: ${u}`);
    }
    C.ok(text.length < LIMIT_CHARS, `${name} ${JSON.stringify(args)}: ${text.length} characters`);
    C.maxChars[name] = Math.max(C.maxChars[name] || 0, text.length);
    C.count('calls');
    resultTexts.push([`${name} ${JSON.stringify(args)}`, text]);
    if (r.isError) return { error: JSON.parse(text).error, text, gets };
    return { ...JSON.parse(text), _text: text, _gets: gets };
  }
  const strip = ({ _text, _gets, ...r }) => r;

  // 1. tools/list
  const { tools } = await client.listTools();
  C.ok(sameSet(tools.map((t) => t.name), TOOLS), `tools/list: ${tools.map((t) => t.name).join(', ')}`);
  for (const t of tools) {
    C.ok(t.name.length <= 64, `${t.name}: name longer than 64`);
    C.ok(!!t.title && t.annotations?.readOnlyHint === true, `${t.name}: title or readOnlyHint missing`);
  }
  // No name, argument or description names a particular grouping, axis or
  // anchor slot of the data, or a patient group.
  const banned = new Set(['patient']);
  for (const v of views) {
    for (const g of v.groupings) {
      if (g.axis && g.axis !== 'section') banned.add(g.axis.toLowerCase()).add(g.axis.split('/').pop().toLowerCase());
      [g.label, g.short_label].filter(Boolean).forEach((x) => banned.add(x.toLowerCase()));
    }
    const lean = await raw(v.lean);
    if (lean.scope?.anchor_slot) banned.add(lean.scope.anchor_slot.toLowerCase());
  }
  const toolText = JSON.stringify(tools.map((t) => [t.name, t.title, t.description, t.inputSchema])).toLowerCase();
  for (const b of banned) C.ok(!toolText.includes(b), `tools/list names ${JSON.stringify(b)}`);
  C.ok(tools.find((t) => t.name === 'get_entity')?.description.includes(`up to ${MAX_CHAIN} `), `get_entity: its description does not state the chain's cap, ${MAX_CHAIN}`);

  // The words of a step's keys (card #299): one for each key the site's
  // llms.txt lists from the schema (a site that lists none is counted).
  if (target.kind !== 'fixture') {
    const llms = await (await fetch(index.llms_txt)).text();
    const m = /`transition` is one of ((?:`[a-z_]+`(?:, )?)+); `trigger` one of ((?:`[a-z_]+`(?:, )?)+)/.exec(llms);
    const keys = (x) => [...x.matchAll(/`([a-z_]+)`/g)].map((y) => y[1]);
    if (m) {
      C.ok(sameSet(keys(m[1]), Object.keys(words.sequence.transition)), `words: the transitions llms.txt lists, ${keys(m[1]).join(', ')}, ≠ the server's`);
      C.ok(sameSet(keys(m[2]), Object.keys(words.sequence.trigger)), `words: the triggers llms.txt lists, ${keys(m[2]).join(', ')}, ≠ the server's`);
      C.counts['step keys with words (llms.txt)'] = `${keys(m[1]).length} transitions, ${keys(m[2]).length} triggers`;
    } else C.counts['step keys with words (llms.txt)'] = 'llms.txt lists none';
  }

  // Get tree node's description names the caps a lowered depth gives as its reason (#317).
  const tn = tools.find((t) => t.name === 'get_tree_node')?.description || '';
  C.ok([COMPACT_MAX_CHARS, MAX_CHARS].every((n) => tn.includes(n.toLocaleString('en-US'))) && tn.includes('size_cap'), 'get_tree_node: its description names not both caps, or not the reason for a lowered depth');

  // 8. Requests: cold, one call per tool on a fresh reader; warm, a repeat.
  //    Transport-agnostic: the direct call returns the transport's text.
  const v0 = views[0];
  const g0 = v0.groupings[v0.groupings.length - 1];
  const s0 = (await raw(v0.search)).entries;
  const sample = {
    list_graphs: {},
    list_groupings: { graph: v0.id },
    get_tree_node: { graph: v0.id, grouping: g0.axis, depth: MAX_DEPTH },
    get_entity: { entity: s0.find((e) => e.kind === 'statement').id, graph: v0.id },
    search: { query: (s0[0].short_label || s0[0].label).split(/\s+/)[0] },
    get_provenance: { entity: s0.find((e) => e.kind === 'statement').id },
  };
  for (const name of TOOLS) {
    const gets = [];
    const reader = new Layer0({ base, onFetch: (u) => (gets.push(u), site.server++), onRetry });
    const direct = await callTool(reader, name, sample[name]);
    const cold = gets.length;
    gets.length = 0;
    await callTool(reader, name, sample[name]);
    C.gets[name] = { cold, warm: gets.length };
    C.ok(gets.length === 0, `${name}: a repeated call fetched ${gets.length}`);
    C.ok(cold <= RETRY_WITHIN, `${name}: ${cold} GETs cold, more than the ${RETRY_WITHIN} within which a call retries`);
    const viaHttp = await client.callTool({ name, arguments: sample[name] });
    C.ok(viaHttp.content[0].text === direct.content[0].text, `${name}: the transport's result ≠ the direct call's: ${direct.content[0].text.slice(0, 200)}`);
  }
  await checkTransport(C, mcp.url, client, sample);
  await checkApp(C, { client, index, base, sample, tools });


  // 2. list_graphs, list_groupings
  const lg = [];
  for (let offset = 0; offset !== undefined; ) {
    const r = await call('list_graphs', offset ? { offset } : {});
    lg.push(...r.graphs);
    checkAbout(C, 'list_graphs', r.about);
    offset = r.next_offset;
  }
  C.ok(eq(lg.map((g) => g.id), views.map((v) => v.id)), 'list_graphs: not every view of the index');
  // each source's kind, version and date as the index records them, and what the kind is where the words say so
  for (const [i, v] of views.entries())
    v.sources.forEach((s, k) => {
      const got = lg[i]?.sources[k] ?? {};
      C.ok(['kind', 'version', 'date'].every((f) => (got[f] ?? null) === (s[f] ?? null)) && (got.kind_note ?? null) === (words.kinds[s.kind] ?? null), `list_graphs: ${s.id}: its kind, version or date ≠ the index`);
    });

  const quotes = new Set(); // the pool's quoted strings, collected below
  const claimsRead = new Set(); // `<view> <claim>`, each claim read once per graph
  const leanStrings = new Set(strings(index).map((x) => x.s));

  for (const v of views) {
    const lean = await raw(v.lean);
    const search = await raw(v.search);
    strings(lean).forEach((x) => leanStrings.add(x.s));
    strings(search).forEach((x) => leanStrings.add(x.s));
    const S = new Map(search.entries.map((e) => [e.id, e]));
    const members = new Set([v.id, ...search.entries.map((e) => e.id), ...v.sources.map((s) => s.id), ...v.groupings.map((g) => g.axis)]);
    // The scope's general entries name concepts outside the view's filter
    // (a condition carried by an in_scope_of edge): Layer 0 names them there.
    strings(lean.scope || {}).forEach((x) => /^concepts\//.test(x.s) && members.add(x.s));
    const sourceSlugs = v.sources.map((s) => s.id.replace(/^sources\//, ''));
    const isMember = (id) => members.has(id) || sourceSlugs.some((s) => id.startsWith(`claims/${s}/`));

    const gr = await call('list_groupings', { graph: v.id });
    checkAbout(C, 'list_groupings', gr.about);
    C.ok(gr.groupings.length === v.groupings.length, `${v.id}: list_groupings count`);
    gr.groupings.forEach((g, k) => {
      const w = v.groupings[k];
      C.ok(g.axis === w.axis && g.label === w.label && g.short_label === w.short_label && g.kind === w.kind && eq(g.question, w.question) && g.default === (k === 0), `${v.id}: grouping ${k} differs from the index`);
      checkLink(C, v, w.axis, g.link, isMember);
    });
    checkIds(C, `list_groupings ${v.id}`, gr, isMember);

    // 3. Every grouping: the walk down from the root, node by node.
    for (const [k, g] of v.groupings.entries()) {
      const tree = await raw(g.tree);
      strings(tree).forEach((x) => leanStrings.add(x.s));
      tree.nodes.forEach((n) => {
        members.add(n.id);
        if (n.ref) members.add(n.ref);
      });
      tree.edges.forEach((e) => (e.refs || []).forEach((r) => members.add(r)));
      const T = indexTree(tree);
      const G = `${v.id} ${JSON.stringify(g.axis)}`;

      const root = await call('get_tree_node', { graph: v.id, grouping: g.axis });
      if (k === 0) C.ok(eq(strip(await call('get_tree_node', { graph: v.id })), strip(root)), `${G}: no grouping ≠ the first`);
      C.ok(root.node?.id === T.root.id, `${G}: no node ≠ the root`);

      const seen = new Set();
      const queue = [T.root.id];
      const recsReached = new Set();
      while (queue.length && !(light && seen.size >= LIGHT_NODES)) {
        const id = queue.shift();
        if (seen.has(id)) continue;
        seen.add(id);
        const r = await fullNode(call, { graph: v.id, grouping: g.axis, node: id, detail: 'full' });
        if (r.error) {
          C.fail(`${G} ${id}: ${r.error}`);
          continue;
        }
        checkAbout(C, 'get_tree_node', r.about);
        checkIds(C, `get_tree_node ${G} ${id}`, r, isMember);
        checkLinksIn(C, v, g.axis, r.node, isMember);
        compareNode(C, G, r.node, T, lean, S);
        // The compact form, the default: what the full form says, less what it repeats.
        const c = await fullNode(call, { graph: v.id, grouping: g.axis, node: id });
        compareCompactNode(C, `${G} ${id}`, c, r);
        for (const a of r.node.asks) {
          queue.push(a.question.id);
          for (const x of a.answers) queue.push(x.to.id);
        }
        for (const x of r.node.recommendations) {
          queue.push(x.id);
          recsReached.add(x.id);
          x.aims.forEach((a) => queue.push(a.id));
        }
        (r.node.aims || []).forEach((a) => queue.push(a.id));
        if (r.node.type === 'statement') recsReached.add(r.node.id);

        // Addressed by the entity it names: that node, or a list holding it.
        const n = T.nodes.get(id);
        const ent = n.type !== 'root' && n.ref ? n.ref : null;
        if (ent && ent !== id) {
          const e = await call('get_tree_node', { graph: v.id, grouping: g.axis, node: ent });
          if (e.places) {
            C.count('entities at several nodes');
            C.ok(e.places.some((p) => p.node.id === id), `${G}: ${ent}'s places lack ${id}`);
          } else C.ok(e.node?.id === id, `${G}: ${ent} selects ${e.node?.id}, not ${id}`);
        }
        // A depth returns what the calls one level down return, in either form.
        if (n.type !== 'statement' && n.type !== 'aim') {
          for (const detail of ['compact', 'full']) {
            const d1 = await call('get_tree_node', { graph: v.id, grouping: g.axis, node: id, depth: 1, detail });
            if (checkReduced(C, `${G} ${id} depth 1 (${detail})`, d1, 1, detail)) continue;
            for (const b of d1.node.below || []) {
              const one = await call('get_tree_node', { graph: v.id, grouping: g.axis, node: b.id, detail });
              C.ok(eq(b, one.node), `${G} ${id}: depth 1 ≠ the call for ${b.id} (${detail})`);
            }
          }
          const deep = await call('get_tree_node', { graph: v.id, grouping: g.axis, node: id, depth: MAX_DEPTH });
          checkReduced(C, `${G} ${id} depth ${MAX_DEPTH}`, deep, MAX_DEPTH, 'compact');
        }
      }
      const expected = [...T.nodes.keys()];
      const statementsInTree = tree.nodes.filter((n) => n.type === 'statement').map((n) => n.id);
      if (light) {
        C.counts[`${G}: nodes walked (short walk) / in tree file`] = `${seen.size} / ${expected.length}`;
        continue;
      }
      C.ok(expected.every((x) => seen.has(x)), `${G}: nodes not reached: ${expected.filter((x) => !seen.has(x)).slice(0, 5).join(', ')}`);
      C.counts[`${G}: nodes reached / in tree file`] = `${expected.filter((x) => seen.has(x)).length} / ${expected.length}`;
      C.counts[`${G}: recommendations reached / in tree file`] = `${statementsInTree.filter((x) => recsReached.has(x)).length} / ${statementsInTree.length}`;
    }

    // 4. get_entity: every concept and every recommendation of the search file
    //    (the short walk: a sample of each), and every claim a recommendation
    //    rests on.
    const entities = light ? sampleOf(search.entries) : search.entries;
    if (light) C.counts[`${v.id}: entities read (short walk) / in search file`] = `${entities.length} / ${search.entries.length}`;
    for (const e of entities) {
      const r = await fullEntity(call, { entity: e.id, graph: v.id, detail: 'full' });
      if (r.error) {
        C.fail(`get_entity ${e.id}: ${r.error}`);
        continue;
      }
      const rc = await fullEntity(call, { entity: e.id, graph: v.id });
      compareCompactEntity(C, `get_entity ${e.id}`, rc, r);
      checkAbout(C, 'get_entity', r.about);
      // An evidence row names its outcome, a concept the claim's JSON names,
      // which may stand in no graph's filter (#330).
      const claimJsons = e.kind === 'statement' ? await Promise.all((r.entity.claims || []).map((c) => raw(base + c.id + '.json'))) : [];
      const rowOutcomes = new Set(claimJsons.flatMap(outcomesOf));
      const j = await raw(base + e.id + '.json');
      // the values dimension axes give a recommendation, as its card has them (an axis asserted for the graph need not be one of its groupings)
      const placed = Object.values((e.kind === 'statement' && j.card?.applies) || {}).filter((x) => x?.axis).map((x) => [x.axis.id, x.id]);
      checkIds(C, `get_entity ${e.id}`, r, (id) => isMember(id) || rowOutcomes.has(id) || placed.flat().includes(id));
      if (e.kind === 'statement') {
        C.ok(eq((r.entity.placements ?? []).map((x) => [x.axis, x.value.id]), placed), `get_entity ${e.id}: placements ≠ the card's`);
        C.ok(eq(r.entity.delegation?.verbs ?? [], j.card?.judgement?.delegated ?? []), `get_entity ${e.id}: delegation ≠ the card's`);
        C.ok((r.entity.time_rules?.claims ?? 0) === (j.card?.timing?.length ?? 0), `get_entity ${e.id}: time rules ≠ the card's`);
      }
      collectQuotes(j, quotes);
      if (j.type === 'concept') [j.label, j.short_label].filter(Boolean).forEach((x) => leanStrings.add(x));
      C.ok(r.graphs.length === 1 && r.graphs[0].graph.id === v.id, `get_entity ${e.id}: not kept to ${v.id}`);
      const pv = r.graphs[0];
      for (const x of strings(pv).filter((x) => x.key === 'link')) checkLink(C, v, null, x.s, isMember, true);
      if (e.kind === 'concept') {
        C.count('concepts read');
        const want = j.statements?.[v.id]?.held_by || [];
        C.ok(sameSet(pv.held_by.map((h) => ({ id: h.id, slot: h.slot })), want.map((h) => ({ id: h.id, slot: h.slot }))), `get_entity ${e.id}: held_by`);
        const where = j.appears_in?.[v.id] || {};
        const got = Object.fromEntries(pv.appears_in.map((a) => [a.grouping.axis, a.nodes.map((n) => n.node)]));
        C.ok(eq(got, Object.fromEntries(v.groupings.filter((g) => where[g.axis]).map((g) => [g.axis, where[g.axis]]))), `get_entity ${e.id}: appears_in`);
        for (const a of pv.appears_in) {
          const t = indexTree(await raw(v.groupings.find((g) => g.axis === a.grouping.axis).tree));
          for (const n of a.nodes) C.ok(t.nodes.has(n.node), `get_entity ${e.id}: ${n.node} is no node of ${a.grouping.axis}`);
          for (const n of a.nodes) checkLink(C, v, a.grouping.axis, n.link, isMember);
        }
      } else if (e.kind === 'statement') {
        C.count('recommendations read');
        const rel = [
          ...(j.edges.out || []).filter((x) => ['specializes', 'complements'].includes(x.kind)).map((x) => `${x.kind}>${x.to}`),
          ...(j.edges.in || []).filter((x) => ['specializes', 'complements'].includes(x.kind)).map((x) => `${x.kind}<${x.from}`),
        ].filter((x) => S.has(x.split(/[<>]/)[1]));
        C.ok(sameSet(pv.related.map((x) => `${x.relation}${x.direction === 'out' ? '>' : '<'}${x.other.id}`), rel), `get_entity ${e.id}: related`);
        // Its steps (card #299): what its statement JSON's `sequence` gives, read from that file alone.
        compareSequence(C, `get_entity ${e.id}`, j, pv, rc.graphs?.[0], v, S, isMember);
        if (j.sequence?.before?.length || j.sequence?.after?.length)
          C.ok(r._gets.every((u) => !/\/statements\//.test(u) || u === base + e.id + '.json'), `get_entity ${e.id}: fetched another recommendation: ${r._gets.join(' ')}`);
        C.ok(!/"rationale"/.test(r._text), `get_entity ${e.id}: carries a rationale`);
        // Evidence stays per claim: no certainty at the recommendation's top
        // level (docs/publication.md §3, "Grades are shown, never composed").
        C.ok(!('evidence' in r.entity) && !('evidence' in rc.entity), `get_entity ${e.id}: evidence at the recommendation's top level`);
        for (const [i, c] of r.entity.claims.entries()) {
          const cj = claimJsons[i];
          collectQuotes(cj, quotes);
          C.ok(c.url === cj.meta.url, `get_entity ${e.id}: claim URL ${c.url} ≠ ${cj.meta.url}`);
          await checkEvidence(C, `get_entity ${e.id}: ${c.id}`, c.evidence, cj, 'full', S, base, leanStrings);
          await checkEvidence(C, `get_entity ${e.id}: ${c.id} (compact)`, rc.entity.claims[i]?.evidence, cj, 'compact', S, base, leanStrings);
          // The claim itself, in both forms, once per graph.
          if (claimsRead.has(`${v.id} ${c.id}`)) continue;
          claimsRead.add(`${v.id} ${c.id}`);
          const cf = await call('get_entity', { entity: c.id, graph: v.id, detail: 'full' });
          if (!C.ok(!cf.error, `get_entity ${c.id}: ${cf.error}`)) continue;
          const cc = await call('get_entity', { entity: c.id, graph: v.id });
          compareCompactEntity(C, `get_entity ${c.id}`, cc, cf);
          checkAbout(C, 'get_entity', cf.about);
          // a place that reads as printed in error: said, its date with it, its reason left to the claim's page
          const doubt = cj.suspected_error;
          C.ok(doubt ? cf.entity.suspected_error?.as_of === doubt.as_of && !!cf.entity.suspected_error.note && !JSON.stringify(cf).includes(doubt.rationale) : !('suspected_error' in cf.entity),
            `get_entity ${c.id}: its suspected error is not said as the claim records it`);
          if (doubt) C.count('claims that read as printed in error');
          const own = new Set(outcomesOf(cj));
          checkIds(C, `get_entity ${c.id}`, cf, (id) => isMember(id) || own.has(id));
          C.ok(cf.graphs.length === 1 && cf.graphs[0].graph.id === v.id, `get_entity ${c.id}: not kept to ${v.id}`);
          for (const x of strings(cf.graphs[0]).filter((x) => x.key === 'link')) checkLink(C, v, null, x.s, isMember, true);
          await checkEvidence(C, `get_entity ${c.id}`, cf.entity.evidence, cj, 'full', S, base, leanStrings);
          await checkEvidence(C, `get_entity ${c.id} (compact)`, cc.entity?.evidence, cj, 'compact', S, base, leanStrings);
          C.count(`claims read, ${(cj.evidence || []).length ? 'with' : 'without'} evidence rows`);
        }
        // Provenance: the only verbatim text — each quote capped, each claim's
        // sentence whole as the site shows it — each with its link or page.
        const p = await call('get_provenance', { entity: e.id, graph: v.id });
        checkAbout(C, 'get_provenance', p.about, true);
        C.ok(p.quotes.length > 0, `get_provenance ${e.id}: no quote`);
        for (const q of p.quotes) {
          C.ok(q.quote.length <= QUOTE_CAP, `get_provenance ${e.id}: quote over the cap`);
          C.ok(!!q.link || (!!q.document && !!q.page), `get_provenance ${e.id}: a quote without link or page`);
          C.count('quotes returned by provenance');
        }
        const wording = (j.card?.wording || []).map((w) => w.id);
        C.ok(wording.every((id) => p.sentences.some((x) => x.claim === id)), `get_provenance ${e.id}: a supporting claim's sentence missing`);
        await checkSentences(C, `get_provenance ${e.id}`, p, raw, base);
        for (const c of r.entity.claims) {
          const pc = await call('get_provenance', { entity: c.id, graph: v.id });
          C.ok(!pc.error && pc.quotes.every((q) => q.quote.length <= QUOTE_CAP), `get_provenance ${c.id}`);
          if (pc.error) continue;
          C.ok(pc.sentences.length >= 1 && pc.sentences[0].claim === c.id, `get_provenance ${c.id}: its own sentence missing`);
          // a claim anchored on a table's cell: the cell named by its heads and its mark, its quote the row's head
          const anchor = (await raw(base + c.id + '.json')).source;
          if (anchor.row) {
            const text = (h) => [].concat(h).join(' / ');
            const q = pc.quotes.find((x) => x.of === 'source');
            C.ok(q?.cell && q.cell.table === anchor.table && q.cell.mark === anchor.mark && q.quote === [].concat(anchor.row).at(-1) &&
              ['row', 'to_row', 'column', 'to_column'].every((k) => (anchor[k] ? q.cell[k] === text(anchor[k]) : !(k in q.cell))),
              `get_provenance ${c.id}: its table cell is not named as the claim records it`);
            C.ok(!!q?.link && q.link.includes('search=' + encodeURIComponent(q.quote)), `get_provenance ${c.id}: the cell's link does not search its row`);
            C.count('claims anchored on a table cell');
          }
          await checkSentences(C, `get_provenance ${c.id}`, pc, raw, base);
        }
      }
    }

    // 5. search, within the view and across views.
    const probe = search.entries.find((e) => e.kind === 'statement');
    if (probe) {
      const word = (probe.short_label || probe.label).split(/\s+/).find((w) => w.length > 3) || (probe.short_label || probe.label);
      const r = await call('search', { query: word, graph: v.id });
      checkAbout(C, 'search', r.about);
      C.ok(r.groups.length === 1 && r.groups[0].hits.some((h) => h.id === probe.id) || r.groups[0].total > 20, `search ${JSON.stringify(word)}: ${probe.id} not found`);
      checkIds(C, `search ${v.id}`, r.groups[0], isMember);
      // Paging reaches every hit.
      const all = new Set();
      for (let offset = 0; offset !== undefined; ) {
        const pg = await call('search', { query: 'e', graph: v.id, limit: 50, offset });
        pg.groups[0].hits.forEach((h) => all.add(h.id));
        offset = pg.groups[0].next_offset;
        if (offset === undefined) C.ok(all.size === pg.groups[0].total, `search paging: ${all.size} of ${pg.groups[0].total}`);
      }
      const x = await call('search', { query: word });
      C.ok(eq(x.groups.map((g) => g.graph.id), views.map((w) => w.id)), 'search without a graph: not grouped per graph');
      await checkFilters(C, call, v, search, light);
      for (const grp of x.groups) {
        const w = views.find((w) => w.id === grp.graph.id);
        const s2 = await raw(w.search);
        const ids = new Set(s2.entries.map((e) => e.id));
        C.ok(grp.hits.every((h) => ids.has(h.id)), `search: a hit under ${w.id} from elsewhere`);
      }
    }
  }

  // 6. A concept two graphs' claims reference, found from the data.
  const refsBySource = new Map();
  for (const [url, p] of rawCache) {
    if (!/\/claims\//.test(url)) continue;
    const j = await p.catch(() => null);
    if (!j) continue;
    const src = j.source?.at?.split('#')[0];
    for (const x of strings(j).filter((x) => /^concepts\//.test(x.s))) {
      if (!refsBySource.has(x.s)) refsBySource.set(x.s, new Set());
      refsBySource.get(x.s).add(src);
    }
  }
  const shared = [...refsBySource].find(([, s]) => s.size > 1);
  if (shared) {
    const cj = await raw(base + shared[0] + '.json');
    [cj.label, cj.short_label].filter(Boolean).forEach((x) => leanStrings.add(x));
    const r = await call('get_entity', { entity: shared[0] });
    C.counts['concept referenced by two graphs’ claims'] = `${shared[0]}: in ${r.graphs?.length ?? 0} graph(s)`;
    for (const grp of r.graphs || []) {
      const w = views.find((w) => w.id === grp.graph.id);
      const s2 = await raw(w.search);
      const ids = new Set([w.id, ...s2.entries.map((e) => e.id), ...w.sources.map((s) => s.id)]);
      for (const x of strings(grp).filter((x) => /^(statements|concepts)\//.test(x.s))) C.ok(ids.has(x.s), `get_entity ${shared[0]}: ${x.s} under ${w.id}`);
    }
  } else C.counts['concept referenced by two graphs’ claims'] = 'none in this target';

  // 7. The quote gate: no quoted string of the pool outside provenance.
  // A quote the quote-free files already carry inside a label (a concept
  // named in the source's words) is words of Layer 0, not a gate breach;
  // those are counted and named, not failed.
  const leanAll = [...leanStrings];
  const inLabels = [...quotes].filter((q) => leanAll.some((s) => s.includes(q)));
  const gated = [...quotes].filter((q) => q.length >= 2 && !inLabels.includes(q));
  C.counts['quotes that Layer 0 labels carry (not gated)'] = inLabels.length + (inLabels.length ? ': ' + inLabels.map((q) => JSON.stringify(q)).join(', ') : '');
  // Provenance is scanned too, without the places verbatim text may stand
  // there: `quotes` (capped, checked above) and `sentences` (claim sentences,
  // whole, checked above), each with the link that searches its quote, and a
  // claim's anchor link in its metadata. An evidence row's key, value or note
  // equal to its claim's entry (checkEvidence) is that entry's datum, as
  // printed and as the site shows it, carried as data like a grade (#330): its
  // quote stays gated everywhere else. Tree nodes and search hits carry no
  // evidence: a summary of a recommendation's would compose one.
  let scanned = 0;
  for (const [key, text] of resultTexts) {
    let result = JSON.parse(text);
    if (key.startsWith('get_provenance')) {
      const bare = (list) => (list || []).map(({ quote, cell, sentence, link, ...rest }) => rest);
      const { link, ...provenance } = result.about?.provenance || {};
      const { times, ...untimed } = result; // the printed time rules, compared with the entity's own (checkTimes)
      result = { ...untimed, quotes: bare(result.quotes), sentences: bare(result.sentences), about: { ...result.about, provenance } };
    } else {
      C.ok(!text.includes('"sentences"'), `quote gate: ${key} carries claim sentences`);
      // A claim's own result carries its anchor link in its metadata, as
      // provenance's does (the link its page shows, searching its quote): not
      // scanned here, as there. Unexamined before #330, which first reads a
      // claim through get_entity in this walk; reported, not changed (#330
      // changes no text the server withholds).
      if (/^get_entity \{"entity":"claims\//.test(key) && result.about?.provenance?.link) {
        const { link, ...provenance } = result.about.provenance;
        result = { ...result, about: { ...result.about, provenance } };
        C.count('claim results whose anchor link was not scanned');
      }
    }
    if (/^(get_tree_node|search) /.test(key)) C.ok(!text.includes('"evidence":'), `${key}: carries evidence`);
    scanned++;
    for (const { key: k, s } of strings(result)) {
      if (leanStrings.has(s)) continue;
      if (EVIDENCE_DATA.includes(k) && evidenceData.has(s)) continue;
      for (const q of gated)
        if (s.includes(q) || s.includes(encodeURIComponent(q))) C.fail(`quote gate: ${key} carries ${JSON.stringify(q.slice(0, 40))} in ${JSON.stringify(s.slice(0, 60))}`);
    }
  }
  C.counts['results scanned for quotes'] = scanned;
  C.counts['quoted strings of the pool checked'] = gated.length;

  await client.close();
  if (!observable) C.counts['request log'] = 'not observable for a published base through the Worker; the subrequests below count every fetch';
  else {
    C.counts['most Layer 0 GETs in one call'] = C.maxGets;
    C.ok(C.maxGets <= RETRY_WITHIN, `a call made ${C.maxGets} GETs, more than the ${RETRY_WITHIN} within which a call retries`);
  }
  if (WORKER) {
    const [[requests]] = await mcp.spans('SELECT count(*) FROM spans WHERE parent_id IS NULL');
    const [[most]] = await mcp.spans(
      "SELECT coalesce(max(n), 0) FROM (SELECT count(*) AS n FROM spans WHERE kind = 'fetch' GROUP BY parent_id)",
    );
    const [[fetches]] = await mcp.spans("SELECT count(*) FROM spans WHERE kind = 'fetch'");
    site.server += fetches;
    C.counts['requests the Worker served (runtime trace)'] = requests;
    C.counts['most subrequests in one request (runtime trace)'] = most;
    C.ok(most <= SUBREQUESTS, `a request made ${most} subrequests, over ${SUBREQUESTS}`);
  }
  C.counts['requests to the site'] = `${site.server + site.check}: the server's ${site.server}, the check's own ${site.check}`;
  C.counts['requests retried (the check\'s, and the server\'s in-process)'] = site.retries.length ? `${site.retries.length}: ${site.retries.join('; ')}` : 0;
  await mcp.close();
  const calls = resultTexts.map(([k]) => {
    const i = k.indexOf(' ');
    return [k.slice(0, i), JSON.parse(k.slice(i + 1))];
  });
  // Reported, not failed: a profile's figures are upper bounds.
  if (WORKER) C.cpu = await workerCpu(base, calls);
  stat.close();
  return C;
}

// Record every result's text for the quote gate.
const resultTexts = [];
async function fullNode(call, args) {
  const r = await call('get_tree_node', args);
  if (r.error || r.node?.next_offset === undefined) return r;
  // Page through the lists until every item is in.
  let offset = r.node.next_offset;
  while (offset !== undefined) {
    const p = await call('get_tree_node', { ...args, offset });
    p.node.asks.forEach((a, i) => r.node.asks[i].answers.push(...a.answers));
    r.node.recommendations.push(...p.node.recommendations);
    if (p.node.general) r.node.general.push(...p.node.general);
    offset = p.node.next_offset;
  }
  return r;
}

async function fullEntity(call, args) {
  const r = await call('get_entity', args);
  let offset = r.next_offset;
  while (offset !== undefined) {
    const p = await call('get_entity', { ...args, offset });
    p.graphs.forEach((g, i) => {
      for (const k of ['held_by', 'own', 'general']) if (g[k]) r.graphs[i][k].push(...g[k]);
    });
    offset = p.next_offset;
  }
  return r;
}

function indexTree(tree) {
  const nodes = new Map(tree.nodes.map((n) => [n.id, n]));
  const out = new Map();
  const into = new Map();
  for (const e of tree.edges) {
    (out.get(e.from) || out.set(e.from, []).get(e.from)).push(e);
    (into.get(e.to) || into.set(e.to, []).get(e.to)).push(e);
  }
  return { nodes, out, into, root: tree.nodes.find((n) => n.type === 'root') };
}

function compareNode(C, G, node, T, lean, S) {
  const id = node.id;
  const n = T.nodes.get(id);
  const outs = T.out.get(id) || [];
  // Depth and places (card #409): depth from the root, in answers; a place counted from 1 in the tree file's order
  // among the siblings of its kind.
  const D = (T.depths ||= depths(T));
  C.ok(node.depth === D.get(id), `${G} ${id}: depth ${node.depth} ≠ ${D.get(id)}`);
  const kindOf = (e) => (e.kind === 'flow' ? `flow:${T.nodes.get(e.to).type}` : e.kind);
  const placeOf = (e) => {
    const sib = (T.out.get(e.from) || []).filter((x) => x.kind !== 'relation' && kindOf(x) === kindOf(e));
    return { n: sib.indexOf(e) + 1, of: sib.length };
  };
  const into = (T.into.get(id) || []).filter((e) => e.kind !== 'relation');
  C.ok(eq(node.parents.map((p) => p.place), into.map(placeOf)), `${G} ${id}: parents' places`);
  C.ok(node.parents.every((p) => p.node.depth === D.get(p.node.id)), `${G} ${id}: a parent's depth`);
  C.ok(sameSet(node.parents.map((p) => `${p.node.id}|${p.edge}|${p.answer ?? ''}`), (T.into.get(id) || []).filter((e) => e.kind !== 'relation').map((e) => `${e.from}|${e.kind}|${e.kind === 'answer' ? e.label ?? '' : ''}`)), `${G} ${id}: parents`);
  const qs = n.type === 'question' ? [n] : outs.filter((e) => e.kind === 'flow').map((e) => T.nodes.get(e.to)).filter((m) => m.type === 'question');
  C.ok(eq(node.asks.map((a) => a.question.id), qs.map((q) => q.id)), `${G} ${id}: question`);
  node.asks.forEach((a, i) => {
    const want = (T.out.get(qs[i].id) || []).filter((e) => e.kind === 'answer');
    C.ok(a.question.label === qs[i].label, `${G} ${id}: question label`);
    C.ok(eq(a.answers.map((x) => [x.answer, x.refs.map((r) => r.id), x.to.id]), want.map((e) => [e.label, e.refs || [], e.to])), `${G} ${id}: answers`);
    C.ok(eq(a.answers.map((x) => x.place), want.map((e) => placeOf(e).n)) && a.answers.every((x) => x.to.depth === D.get(x.to.id)), `${G} ${id}: answers' places or depths`);
  });
  const recs = outs.filter((e) => e.kind === 'flow' && T.nodes.get(e.to).type === 'statement').map((e) => e.to);
  C.ok(eq(node.recommendations.map((r) => r.id), recs), `${G} ${id}: recommendations`);
  C.ok(eq(node.recommendations.map((r) => [r.place, r.depth]), recs.map((to, i) => [i + 1, D.get(to)])), `${G} ${id}: recommendations' places or depths`);
  for (const r of node.recommendations) {
    const tn = T.nodes.get(r.id);
    C.ok(r.direction === (tn.direction ?? null) && r.grade === (tn.grade ?? null) && r.verb === (tn.verb ?? null), `${G} ${r.id}: direction, grade or verb ≠ the tree's`);
    C.ok(sameSet(r.aims.map((a) => a.id), (T.out.get(r.id) || []).filter((e) => e.kind === 'aim').map((e) => e.to)), `${G} ${r.id}: aims`);
  }
  if (Array.isArray(n.general)) {
    C.count('junctions with general recommendations');
    const ids = new Set(n.general);
    const want = (lean.scope?.concepts?.[n.ref]?.general || []).filter((x) => ids.has(x.id));
    C.ok(sameSet((node.general || []).map((x) => ({ id: x.id, anchor: x.anchor?.id ?? null, via: x.via?.id ?? null, condition: x.condition.map((c) => c.id) })), want.map((x) => ({ id: x.id, anchor: x.anchor ?? null, via: x.via ?? null, condition: x.condition || [] }))), `${G} ${id}: general ≠ scope's`);
    const own = lean.scope?.concepts?.[n.ref]?.own;
    if (own) C.ok(recs.every((r) => own.includes(r)), `${G} ${id}: a recommendation under it is not the concept's own`);
  } else C.ok(node.general === undefined, `${G} ${id}: general where the tree has none`);
  if (n.type === 'statement') {
    C.ok(sameSet(node.relations.map((r) => `${r.relation}|${r.direction}|${r.other.id}`), [...outs.filter((e) => e.kind === 'relation').map((e) => `${e.label}|out|${e.to}`), ...(T.into.get(id) || []).filter((e) => e.kind === 'relation').map((e) => `${e.label}|in|${e.from}`)]), `${G} ${id}: relations`);
  }
}

// The compact form against the full one (tools.js, FORMS): the same items,
// ids, URLs, deep links, places and depths, the same metadata, kept under its
// limit and never larger; where the compact form leaves something out, it is
// what the full form repeats.
const ITEM = (x) => x && { id: x.id ?? null, url: x.url ?? null, link: x.link ?? null, place: x.place ?? null, depth: x.depth ?? null, direction: x.direction ?? null, grade: x.grade ?? null, verb: x.verb ?? null };
function compareCompactNode(C, where, c, f) {
  if (!C.ok(!c.error, `${where}: compact: ${c.error}`)) return;
  C.count('nodes compared, compact against full');
  C.ok(eq(c.about, f.about), `${where}: compact metadata ≠ full`);
  C.ok(c._text.length <= f._text.length, `${where}: compact ${c._text.length} > full ${f._text.length}`);
  C.ok(c._text.length <= COMPACT_MAX_CHARS || c.node.next_offset !== undefined, `${where}: compact ${c._text.length} characters, not paged`);
  const a = c.node, b = f.node;
  C.ok(eq(ITEM(a), ITEM(b)) && a.type === b.type && a.label === b.label, `${where}: compact node ≠ full`);
  C.ok(eq(a.parents.map((p) => [p.node.id, p.edge, p.answer ?? null, p.place]), b.parents.map((p) => [p.node.id, p.edge, p.answer ?? null, p.place])), `${where}: compact parents ≠ full`);
  C.ok(eq(a.asks.map((q) => [q.question.id, q.answers.map((x) => [x.place, x.answer, ITEM(x.to)])]), b.asks.map((q) => [q.question.id, q.answers.map((x) => [x.place, x.answer, ITEM(x.to)])])), `${where}: compact answers ≠ full`);
  for (const [i, q] of a.asks.entries())
    for (const [k, x] of q.answers.entries()) {
      const full = b.asks[i].answers[k].refs.map((r) => r.id);
      C.ok(x.refs ? eq(x.refs.map((r) => r.id), full) : eq(full, [x.to.entity]), `${where}: compact answer ${x.answer}: concepts left out that are not its node's`);
    }
  C.ok(eq(a.recommendations.map(ITEM), b.recommendations.map(ITEM)), `${where}: compact recommendations ≠ full`);
  C.ok(eq((a.general || []).map((x) => [ITEM(x), x.anchor?.id ?? null, x.via?.id ?? null, (x.condition || []).map((y) => y.id)]), (b.general || []).map((x) => [ITEM(x), x.anchor?.id ?? null, x.via?.id ?? null, (x.condition || []).map((y) => y.id)])), `${where}: compact general ≠ full`);
}

function compareCompactEntity(C, where, c, f) {
  if (!C.ok(!c.error, `${where}: compact: ${c.error}`)) return;
  C.count('entities compared, compact against full');
  C.ok(eq(c.about, f.about), `${where}: compact metadata ≠ full`);
  C.ok(c._text.length <= f._text.length, `${where}: compact ${c._text.length} > full ${f._text.length}`);
  const bare = ({ about, _text, _gets, ...r }) => r;
  const of = (r, keys) => strings(bare(r)).filter((x) => keys.includes(x.key)).map((x) => x.s);
  C.ok(sameSet(of(c, ['id', 'claim', 'link']), of(f, ['id', 'claim', 'link'])), `${where}: compact ids or links ≠ full`);
  const cu = of(c, ['url']);
  const fu = of(f, ['url']);
  C.ok(cu.every((u) => fu.includes(u)) && fu.filter((u) => !cu.includes(u)).every((u) => /\/concepts\//.test(u)), `${where}: compact leaves out a URL that is not a named concept's`);
}

// A recommendation's steps (card #299) against its statement JSON's `sequence`
// (docs/publication.md §4): before and after, entry by entry in the JSON's
// order, kept to the graph's members; each neighbour's label, direction, grade
// and verb as the search file gives them, its number and pages as the JSON
// gives them; each step's keys with their words; the chain — its nodes the
// MAX_CHAIN nearest by steps (ties in the JSON's order) with their distances,
// its edges those between them, the count it was cut from, its deep link — and
// that the JSON's chain holds the direct steps; the compact form the same, less
// the languages; no step where the JSON has none.
function compareSequence(C, where, j, f, c, v, S, isMember) {
  const seq = j.sequence;
  if (!seq) return C.ok(f.sequence === undefined && c?.sequence === undefined, `${where}: a sequence the JSON lacks`);
  const keep = (list) => (list || []).filter((x) => S.has(x.id));
  const before = keep(seq.before);
  const after = keep(seq.after);
  if (!before.length && !after.length) {
    C.ok(eq(f.sequence, { before: [], after: [] }), `${where}: full form: steps where the JSON has none`);
    C.ok(c?.sequence === undefined, `${where}: compact form: steps where the JSON has none`);
    return;
  }
  C.count('recommendations with steps compared');
  const s = f.sequence;
  if (!C.ok(!!s, `${where}: no sequence`)) return;
  const summary = (x) => {
    const e = S.get(x.id);
    return [e?.short_label ?? e?.label ?? null, e?.direction ?? null, e?.grade ?? null, e?.verb ?? null];
  };
  const worded = (x) => {
    C.ok(typeof x.transition_words === 'string' && x.transition_words === words.sequence.transition[x.transition], `${where}: transition ${x.transition}: no words, or not the server's`);
    C.ok(typeof x.trigger_words === 'string' && x.trigger_words === words.sequence.trigger[x.trigger], `${where}: trigger ${x.trigger}: no words, or not the server's`);
  };
  for (const [name, want] of [['before', before], ['after', after]]) {
    const got = s[name] || [];
    const key = (x) => [x.id, x.url, x.no ?? null, x.pages ?? [], x.transition, x.trigger, x.discriminator ?? null];
    C.ok(eq(got.map(key), want.map(key)), `${where}: ${name} ≠ the JSON's`);
    C.ok(eq(got.map((x) => [x.label, x.direction, x.grade, x.verb]), want.map(summary)), `${where}: ${name}: a label, direction, grade or verb ≠ the search file's`);
    for (const x of got) {
      worded(x);
      checkLink(C, v, v.groupings[0].axis, x.link, isMember);
    }
    C.count('steps compared', got.length);
  }
  if (!C.ok(!!seq.chain, `${where}: Layer 0: steps but no chain in the statement JSON`)) return;
  const nodes = keep(seq.chain.nodes);
  const ids = nodes.map((x) => x.id);
  // The JSON's chain holds this recommendation, its direct neighbours and their edges.
  C.ok([j.id, ...before.map((x) => x.id), ...after.map((x) => x.id)].every((id) => ids.includes(id)), `${where}: Layer 0: the chain lacks this recommendation or a direct neighbour`);
  const edgeKey = (x) => `${x.from}>${x.to}|${x.transition}|${x.trigger}|${x.discriminator ?? ''}`;
  const chainEdges = new Set((seq.chain.edges || []).map(edgeKey));
  C.ok([...before.map((x) => ({ from: j.id, to: x.id, ...x })), ...after.map((x) => ({ ...x, from: x.id, to: j.id }))].every((x) => chainEdges.has(edgeKey(x))), `${where}: Layer 0: a direct step missing from the chain's edges`);
  const next = new Map();
  for (const x of seq.chain.edges || [])
    for (const [a, b] of [[x.from, x.to], [x.to, x.from]]) (next.get(a) || next.set(a, []).get(a)).push(b);
  const dist = new Map([[j.id, 0]]);
  for (const q = [j.id]; q.length; ) {
    const id = q.shift();
    for (const b of next.get(id) || []) if (!dist.has(b)) dist.set(b, dist.get(id) + 1), q.push(b);
  }
  const nearest = new Set([...nodes.keys()].sort((a, b) => (dist.get(ids[a]) ?? Infinity) - (dist.get(ids[b]) ?? Infinity) || a - b).slice(0, MAX_CHAIN).map((i) => ids[i]));
  const want = nodes.filter((x) => nearest.has(x.id));
  const ch = s.chain;
  if (!C.ok(!!ch, `${where}: no chain`)) return;
  C.ok(eq(ch.nodes.map((x) => [x.id, x.no ?? null, x.pages ?? [], x.distance]), want.map((x) => [x.id, x.no ?? null, x.pages ?? [], dist.get(x.id) ?? null])), `${where}: chain nodes ≠ the JSON's nearest ${MAX_CHAIN}`);
  C.ok(ch.nodes.every((x) => typeof x.url === 'string' && x.url.endsWith('/' + x.id + '/')), `${where}: a chain node without its URL`);
  C.ok(eq(ch.nodes.map((x) => [x.label, x.direction, x.grade, x.verb]), want.map(summary)), `${where}: chain: a label, direction, grade or verb ≠ the search file's`);
  const kept = new Set(want.map((x) => x.id));
  const wantEdges = (seq.chain.edges || []).filter((x) => kept.has(x.from) && kept.has(x.to));
  C.ok(eq(ch.edges.map((x) => [x.from, x.to, x.transition, x.trigger, x.discriminator ?? null]), wantEdges.map((x) => [x.from, x.to, x.transition, x.trigger, x.discriminator ?? null])), `${where}: chain edges ≠ the JSON's between the nodes kept`);
  C.ok(eq(ch.terms, { transition: Object.fromEntries(wantEdges.map((x) => [x.transition, words.sequence.transition[x.transition]])), trigger: Object.fromEntries(wantEdges.map((x) => [x.trigger, words.sequence.trigger[x.trigger]])) }) && Object.values(ch.terms.transition).concat(Object.values(ch.terms.trigger)).every((w) => typeof w === 'string'), `${where}: chain terms: a key without words, or not the server's`);
  C.ok(ch.nodes_total === nodes.length && (ch.cut_to !== undefined) === (nodes.length > MAX_CHAIN), `${where}: chain: nodes_total or cut_to`);
  checkLink(C, v, v.groupings[0].axis, ch.link, isMember);
  C.ok(eq((ch.link.split('#')[1] || '').split(','), want.map((x) => x.id)), `${where}: chain link ≠ its nodes`);
  for (const x of ch.nodes) checkLink(C, v, v.groupings[0].axis, x.link, isMember);
  C.count('chain nodes compared', ch.nodes.length);
  C.counts['largest chain (recommendations)'] = Math.max(C.counts['largest chain (recommendations)'] || 0, nodes.length);
  // The compact form: the same, less the languages it shares with the graph.
  const noLang = (o) => JSON.parse(JSON.stringify(o, (k, x) => (k === 'lang' ? undefined : x)));
  C.ok(eq(noLang(c?.sequence), noLang(s)), `${where}: compact steps ≠ full`);
}

// The chain's cap (tools.js, MAX_CHAIN), on a synthetic graph longer than it
// (fixture.chainFiles), read through a reader over that file set: from inside
// the chain and from its end, the nearest MAX_CHAIN recommendations by steps,
// ties in the chain's order, the edges between them, the count it was cut
// from; one GET for the statement JSON and none for any other recommendation.
async function checkChainCap() {
  const base = 'http://chain.invalid/';
  const files = fixture.chainFiles(base);
  const fetchImpl = async (url) => {
    const p = url.slice(base.length);
    return p in files ? new Response(JSON.stringify(files[p]), { status: 200, headers: { 'content-type': 'application/json' } }) : new Response('', { status: 404 });
  };
  const gets = [];
  const reader = new Layer0({ base, fetch: fetchImpl, onFetch: (u) => gets.push(u) });
  const ids = files['fx-chain/search.json'].entries.map((e) => e.id);
  const bad = [];
  for (const at of [Math.floor(ids.length / 2), 0])
    for (const detail of ['compact', 'full']) {
      gets.length = 0;
      const r = JSON.parse((await callTool(reader, 'get_entity', { entity: ids[at], detail })).content[0].text);
      const ch = r.graphs?.[0]?.sequence?.chain;
      if (!ch) {
        bad.push(`${ids[at]} (${detail}): no chain`);
        continue;
      }
      const want = [...ids.keys()].sort((a, b) => Math.abs(a - at) - Math.abs(b - at) || a - b).slice(0, MAX_CHAIN).sort((a, b) => a - b);
      if (!eq(ch.nodes.map((n) => [n.id, n.distance]), want.map((i) => [ids[i], Math.abs(i - at)]))) bad.push(`${ids[at]} (${detail}): not the nearest ${MAX_CHAIN}`);
      if (!eq(ch.edges.map((x) => [x.from, x.to]), want.slice(1).filter((i) => want.includes(i - 1)).map((i) => [ids[i], ids[i - 1]]))) bad.push(`${ids[at]} (${detail}): edges ≠ those between the nodes kept`);
      if (ch.nodes_total !== ids.length || ch.cut_to !== MAX_CHAIN || !ch.cut_note) bad.push(`${ids[at]} (${detail}): the cut is not stated`);
      const others = gets.filter((u) => /\/statements\//.test(u) && u !== base + ids[at] + '.json');
      if (others.length) bad.push(`${ids[at]} (${detail}): fetched ${others.length} other recommendation(s)`);
    }
  return { bad, length: ids.length };
}

// Depth: how many answers lie between the root and a node, on its shortest path.
function depths(T) {
  const d = new Map([[T.root.id, 0]]);
  for (let changed = true; changed; ) {
    changed = false;
    for (const [from, es] of T.out)
      for (const e of es) {
        if (e.kind === 'relation' || !d.has(from)) continue;
        const x = d.get(from) + (e.kind === 'answer' ? 1 : 0);
        if (!d.has(e.to) || x < d.get(e.to)) d.set(e.to, x), (changed = true);
      }
  }
  return d;
}

// The search filters (card #409), each against the search file and the trees.
async function checkFilters(C, call, v, search, light = false) {
  const fold = (x) => (x || '').normalize('NFD').replace(/\p{M}/gu, '').toLowerCase().trim();
  const all = async (args) => {
    const hits = [];
    let total = null;
    for (let offset = 0; offset !== undefined; ) {
      const r = await call('search', { graph: v.id, limit: 50, ...args, ...(offset ? { offset } : {}) });
      if (r.error) return { error: r.error };
      hits.push(...r.groups[0].hits);
      total = r.groups[0].total;
      offset = r.groups[0].next_offset;
    }
    C.ok(hits.length === total, `search ${JSON.stringify(args)}: paged ${hits.length} of ${total}`);
    return { hits };
  };
  const want = (pred) => search.entries.filter(pred).map((e) => e.id).sort();
  for (const kind of ['statement', 'concept']) {
    const r = await all({ kind });
    C.ok(eq(r.hits.map((h) => h.id).sort(), want((e) => e.kind === kind)), `search kind ${kind}: ≠ the search file`);
  }
  for (const key of ['direction', 'grade', 'verb']) {
    const values = [...new Set(search.entries.map((e) => e[key]).filter(Boolean))];
    for (const value of values.slice(0, key === 'direction' ? values.length : 3)) {
      const r = await all({ [key]: value.toUpperCase() });
      C.ok(eq(r.hits.map((h) => h.id).sort(), want((e) => fold(e[key]) === fold(value))), `search ${key} ${value}: ≠ the search file`);
      C.count(`search filters checked: ${key}`);
    }
  }
  // A subtree: from each node of the first grouping one answer below the root (and the root), every entity at
  // and below it, in depth-first order, each with the depth of the node it stands at.
  const g = v.groupings[0];
  const T = indexTree(await raw(g.tree));
  const D = depths(T);
  const tops = [T.root, ...(T.out.get(T.root.id) || []).flatMap((e) => (T.out.get(e.to) || []).filter((x) => x.kind === 'answer').map((x) => T.nodes.get(x.to)))].slice(0, light ? 3 : undefined);
  for (const top of tops) {
    const expect = [];
    const seen = new Set();
    const at = new Map();
    const add = (id, node) => id && !at.has(id) && (at.set(id, D.get(node)), expect.push(id));
    (function visit(id) {
      if (seen.has(id)) return;
      seen.add(id);
      const n = T.nodes.get(id);
      if (n.type === 'statement' || n.type === 'aim') add(n.id, id);
      if (n.type !== 'root' && n.ref) add(n.ref, id);
      for (const e of T.out.get(id) || []) {
        if (e.kind === 'relation') continue;
        if (e.kind === 'answer') (e.refs || []).forEach((r) => add(r, e.to));
        visit(e.to);
      }
    })(top.id);
    const inFile = new Set(search.entries.map((e) => e.id));
    const r = await all({ under: top.id });
    const got = r.hits.map((h) => h.id);
    C.ok(eq(got, expect.filter((id) => inFile.has(id))), `search under ${top.id}: ≠ the subtree, depth first`);
    C.ok(r.hits.every((h) => h.depth === at.get(h.id)), `search under ${top.id}: a hit's depth ≠ its node's`);
    C.count('search subtrees checked');
  }
  // Errors: nothing to search for; a grouping without under; under without a graph.
  C.ok(!!(await call('search', {})).error, 'search without query or filter: no error');
  C.ok(!!(await call('search', { graph: v.id, query: 'a', grouping: g.axis })).error, 'search with a grouping but no under: no error');
  C.ok(!!(await call('search', { under: T.root.id })).error, 'search under without a graph: no error');
}

// A lowered depth says to what, why and under which cap (#317): `size_cap`,
// the form's limit in characters; a result that kept its depth says none of
// it. True where the depth was lowered.
function checkReduced(C, where, r, asked, detail) {
  if (r.error) return C.fail(`${where}: ${r.error}`), true;
  if (r.depth_reduced_to === undefined) {
    C.ok(!('depth_reduced_reason' in r) && !('size_cap' in r), `${where}: a reason or a cap where the depth was kept`);
    return false;
  }
  const cap = detail === 'full' ? MAX_CHARS : COMPACT_MAX_CHARS;
  C.ok(Number.isInteger(r.depth_reduced_to) && r.depth_reduced_to >= 0 && r.depth_reduced_to < asked && r.depth_reduced_reason === 'size_cap' && r.size_cap === cap,
    `${where}: depth lowered to ${r.depth_reduced_to}, reason ${r.depth_reduced_reason}, cap ${r.size_cap} (asked ${asked}; the cap is ${cap})`);
  C.count('depths lowered, each with its reason and cap');
  return true;
}

// The retry through the transport: the static server answers the server's
// first request, for index.json, with a 503 (set before the client connects,
// whose initialize makes the server read the inline view's name from
// index.json: factory.prepare); the server reads it again, and list graphs
// answers — in-process and through the Worker alike.
async function checkRetryServed(C, client, base, from) {
  const r = await client.callTool({ name: 'list_graphs', arguments: {} });
  const asked = served.slice(from).filter((u) => u === base + 'index.json').length;
  C.ok(!r.isError && asked === 2 && !failOnce.size, `retry through the transport: ${r.isError ? r.content[0].text.slice(0, 160) : 'answered'}, index.json asked ${asked} times`);
  C.counts['retry through the transport'] = `index.json answered 503 once and asked ${asked} times; list graphs ${r.isError ? 'failed' : 'answered'}`;
}

// The reader's retries (layer0.js), with a fetch that fails as told: a 503
// once, or a network error once, and the call answers from the second
// request; a 503 every time, and the call reports it after 1 +
// RETRY_DELAYS_MS.length requests; a 404, reported after one; and a call
// that has made RETRY_WITHIN requests retries none.
async function checkRetry(C, base) {
  const run = async ({ url, failures = 0, how = '503', name = 'list_graphs', args = {}, spent = null }) => {
    const retried = [];
    let left = failures;
    let times = 0;
    const fetchImpl = (u, init) => {
      if (u === url) times++;
      if (u === url && left > 0) {
        left--;
        return how === 'network' ? Promise.reject(new TypeError('fetch failed')) : Promise.resolve(new Response('busy', { status: 503 }));
      }
      return fetch(u, init);
    };
    const reader = new Layer0({ base, fetch: fetchImpl, onFetch: () => site.server++, onRetry: (u, f) => retried.push(f) });
    if (spent !== null) {
      // One request of a call that has already made `spent`.
      const call = reader.forCall();
      call.requests = spent;
      const error = await call.get(url).then(() => null, (e) => e.message);
      return { error, times, retried };
    }
    const r = await callTool(reader, name, args);
    return { error: r.isError ? JSON.parse(r.content[0].text).error : null, times, retried };
  };
  const index = base + 'index.json';
  const attempts = RETRY_DELAYS_MS.length + 1;
  const show = (x) => `${x.error ? 'error ' + JSON.stringify(x.error.slice(0, 120)) : 'answered'}, asked ${x.times} times, retried ${JSON.stringify(x.retried)}`;
  const once = await run({ url: index, failures: 1 });
  C.ok(!once.error && once.times === 2 && eq(once.retried, ['HTTP 503']), `retry: a 503 once: ${show(once)}`);
  const net = await run({ url: index, failures: 1, how: 'network' });
  C.ok(!net.error && net.times === 2 && net.retried.length === 1 && net.retried[0].startsWith('network error'), `retry: a network error once: ${show(net)}`);
  const always = await run({ url: index, failures: Infinity });
  C.ok(!!always.error && always.times === attempts && always.error.includes(`HTTP 503 (${attempts} attempts)`), `retry: a 503 every time: ${show(always)}`);
  const missing = base + 'concepts/no-such-concept-317.json';
  const gone = await run({ url: missing, name: 'get_entity', args: { entity: 'concepts/no-such-concept-317' } });
  C.ok(!!gone.error && gone.error.startsWith('not found') && gone.times === 1, `retry: a 404: ${show(gone)}`);
  const spent = await run({ url: index, failures: 1, spent: RETRY_WITHIN });
  C.ok(!!spent.error && spent.error.includes('HTTP 503 (1 attempt)') && spent.times === 1, `retry: a call past ${RETRY_WITHIN} requests: ${show(spent)}`);
  C.counts['retries of the reader'] =
    `a 503 once: ${once.error ? 'failed' : 'answered'}, after ${once.times} requests; a network error once: ${net.error ? 'failed' : 'answered'}, after ${net.times}; ` +
    `a 503 every time: reported after ${always.times}; a 404: reported after ${gone.times}; past ${RETRY_WITHIN} requests in a call: reported after ${spent.times}`;
}

// The short walk's entities: LIGHT_ENTITIES recommendations and as many
// concepts, each spread evenly over the search file's order, the first and
// the last included.
function sampleOf(entries) {
  const pick = (xs) => (xs.length <= LIGHT_ENTITIES ? xs : Array.from({ length: LIGHT_ENTITIES }, (_, i) => xs[Math.round((i * (xs.length - 1)) / (LIGHT_ENTITIES - 1))]));
  return ['statement', 'concept'].flatMap((k) => pick(entries.filter((e) => e.kind === k)));
}

function checkAbout(C, name, about, verbatim = false) {
  C.ok(about && 'commit' in about && about.commit && 'review' in about && about.review && Array.isArray(about.sources) && 'license_note' in about && 'provenance' in about && about.disclaimer === words.disclaimer && 'licenses' in about && about.licenses && about.licenses.repository, `${name}: metadata incomplete`);
  if (verbatim) C.ok(about.quote_cap === QUOTE_CAP, `${name}: no quote cap`);
}

// Every id in a result belongs to the graph asked for.
function checkIds(C, where, result, isMember) {
  for (const { key, s } of strings(result)) {
    if (key === 'about' || key === 'sources' || key === 'id' && /^sources\//.test(s)) continue;
    if (/^(statements|concepts|claims|axes|views)\//.test(s)) C.ok(isMember(s), `${where}: ${s} is not of this graph`);
  }
}

function checkLinksIn(C, v, axis, node, isMember) {
  for (const { key, s } of strings(node)) if (key === 'link') checkLink(C, v, axis, s, isMember);
}

// A deep link: the view's page, `?by=` exactly when the grouping is not the
// first, and entity ids of the view after `#`.
function checkLink(C, v, axis, link, isMember, anyGrouping = false) {
  C.count('deep links checked');
  if (!C.ok(typeof link === 'string' && link.startsWith(v.url), `link ${link} is not under ${v.url}`)) return;
  const rest = link.slice(v.url.length);
  const m = /^(?:\?by=([^#]*))?(?:#(.*))?$/.exec(rest);
  if (!C.ok(!!m, `link ${link}: malformed`)) return;
  if (!anyGrouping) {
    const first = v.groupings[0].axis;
    if (axis === first) C.ok(m[1] === undefined, `link ${link}: ?by= for the first grouping`);
    else C.ok(m[1] !== undefined && decodeURIComponent(m[1]) === axis, `link ${link}: ?by= ≠ ${axis}`);
  }
  if (m[2]) for (const id of m[2].split(',')) C.ok(isMember(id) && !/^[qj]:/.test(id), `link ${link}: ${id} is no entity of ${v.id}`);
}

// The time rules provenance returns are the entity's own, as printed: a claim's
// `timing`, or its card's for a recommendation — words and circumstance alone,
// no parsed number, none left out (card #462).
async function checkTimes(C, name, p, raw, base) {
  const e = await raw(base + p.entity.id + '.json');
  const own = e.type === 'claim' ? (e.timing?.length ? [{ claim: e.id, parts: e.timing }] : []) : (e.card?.timing ?? []);
  const want = own.map((t) => [t.claim, t.parts.map((x) => [x.printed, x.applies_if ?? null])]);
  const got = (p.times ?? []).map((t) => [t.claim, t.rules.map((x) => [x.printed, x.applies_if ?? null])]);
  C.ok(eq(got, want), `${name}: time rules ≠ the entity's`);
  C.ok((p.times ?? []).every((t) => t.rules.every((x) => Object.keys(x).every((k) => k === 'printed' || k === 'applies_if'))), `${name}: a time rule carries more than its words`);
  C.count('time rules compared', want.length);
}

// Each claim sentence provenance returns is its claim's `label`, whole, with
// a link into the source or a page, and each claim once.
async function checkSentences(C, name, p, raw, base) {
  await checkTimes(C, name, p, raw, base);
  C.ok(Array.isArray(p.sentences), `${name}: no sentences`);
  C.ok(new Set(p.sentences.map((x) => x.claim)).size === p.sentences.length, `${name}: a claim's sentence twice`);
  for (const x of p.sentences) {
    const cj = await raw(base + x.claim + '.json');
    C.ok(x.sentence === cj.label, `${name}: the sentence of ${x.claim} is not its claim's, whole`);
    C.ok(!!x.link || !!x.page, `${name}: the sentence of ${x.claim} without link or page`);
    C.count('claim sentences returned by provenance');
  }
}

// A claim's evidence rows (#330) against its entity JSON (memory
// claim-evidence-per-outcome): one row per entry, in its order, nothing
// composed; each the entry's key, value and note as it gives them, its system
// by slug and by the name the claim's source declares (`rating_systems`), and
// its outcome by id and label, read as a slot's — compact, the graph's search
// file's short label where it has one, else the concept's label; full, the
// concept's label and its URL. No other key, and so no quote. The outcome's
// label and the system's name are words of Layer 0 (leanStrings); the key,
// value and note the entry's data (evidenceData).
const EVIDENCE_DATA = ['key', 'value', 'note'];
const ROW_KEYS = ['outcome', ...EVIDENCE_DATA, 'system', 'system_name'];
const evidenceData = new Set();
const outcomesOf = (cj) => (Array.isArray(cj?.evidence) ? cj.evidence : []).map((x) => x.outcome).filter(Boolean);
async function checkEvidence(C, where, rows, cj, form, S, base, leanStrings) {
  const want = Array.isArray(cj.evidence) ? cj.evidence : [];
  if (!C.ok(Array.isArray(rows) && rows.length === want.length, `${where}: ${Array.isArray(rows) ? rows.length : rows} evidence rows, ${want.length} in the claim's JSON`)) return;
  const src = (cj.source?.at || '').split('#')[0];
  const declared = want.some((x) => x.system) ? (await raw(base + src + '.json')).rating_systems || [] : [];
  for (const [i, x] of want.entries()) {
    const row = rows[i];
    C.count(`evidence rows compared (${form})`);
    C.ok(Object.keys(row).every((k) => ROW_KEYS.includes(k)), `${where}: row ${i} carries ${Object.keys(row).join(', ')}`);
    C.ok((row.key ?? null) === (x.key ?? null) && row.value === (x.value ?? null) && (row.note ?? null) === (x.note ?? null), `${where}: row ${i}'s key, value or note ≠ the claim's entry`);
    EVIDENCE_DATA.forEach((k) => x[k] && evidenceData.add(x[k]));
    const name = x.system ? (declared.find((d) => d.system === x.system)?.name ?? null) : null;
    C.ok(row.system === (x.system ?? null) && row.system_name === name, `${where}: row ${i}'s system ${row.system} / ${row.system_name} ≠ ${x.system} / ${name}`);
    if (name) leanStrings.add(name);
    if (!x.outcome) {
      C.ok(row.outcome === undefined, `${where}: row ${i} has an outcome the entry lacks`);
      continue;
    }
    const cpt = await raw(base + x.outcome + '.json');
    leanStrings.add(cpt.label);
    const label = form === 'compact' ? (S.get(x.outcome)?.short_label ?? cpt.label) : cpt.label;
    C.ok(row.outcome?.id === x.outcome && row.outcome.label === label, `${where}: row ${i}'s outcome ${JSON.stringify(row.outcome)} ≠ ${x.outcome} ${JSON.stringify(label)}`);
    C.ok(form === 'full' ? row.outcome?.url === cpt.meta.url : row.outcome?.url === undefined, `${where}: row ${i}'s outcome URL`);
  }
}

// The pool's quoted strings: every `quote`, and every claim sentence (the
// gate counts `claim.label`: only provenance returns it, whole — card #272,
// option 2, the maintainer's answer of 2026-09-28) wherever an entity names a
// claim with its sentence: the claim itself, the claims behind a
// recommendation, the rules of a concept and their parts (#355, card #415). A
// per-property quote equal to the value it backs (a grade as printed) is that
// value, carried as data.
function collectQuotes(j, quotes) {
  const values = new Set(strings({ grade: j.grade, verb: j.verb, consensus: j.consensus, evidence: j.evidence }).map((x) => x.s.toLowerCase()));
  (function walk(o) {
    if (Array.isArray(o)) o.forEach(walk);
    else if (o && typeof o === 'object') {
      if (typeof o.id === 'string' && o.id.startsWith('claims/') && typeof o.label === 'string' && o.label) quotes.add(o.label);
      for (const [key, v] of Object.entries(o)) {
        if (key === 'meta') continue;
        if (key === 'quote' && typeof v === 'string' && !values.has(v.toLowerCase())) quotes.add(v);
        else walk(v);
      }
    }
  })(j);
}

// No tool module imports a transport or a Node module (ADR-0007): the tool
// code imports only its siblings, the server factory also the SDK's server
// and zod, the Worker's entry point also the Agents SDK's handler.
async function checkImports() {
  const dir = new URL('../src/', import.meta.url);
  const bad = [];
  for (const f of await fs.readdir(dir)) {
    const src = await fs.readFile(new URL(f, dir), 'utf8');
    for (const m of src.matchAll(/^\s*import\s[^'"]*['"]([^'"]+)['"]/gm)) {
      const spec = m[1];
      const allowed =
        spec.startsWith('./') ||
        (f === 'server.js' && (spec === '@modelcontextprotocol/server' || spec === 'zod')) ||
        (f === 'worker.js' && spec === 'agents/mcp/server');
      if (!allowed) bad.push(`${f} imports ${spec}`);
    }
    if (/\bprocess\.|\brequire\(|\bBuffer\b/.test(src)) bad.push(`${f} uses a Node global`);
  }
  return bad;
}

// --- main ----------------------------------------------------------------------

const targets = parseArgs(process.argv.slice(2));
let failed = 0;
const bad = await checkImports();
console.log(`imports of src/: ${bad.length ? 'FAILED: ' + bad.join('; ') : 'no Node module; the transport only in the Worker entry point'}`);
if (bad.length) failed++;
const cap = await checkChainCap();
console.log(`chain cap, on a synthetic chain of ${cap.length}: ${cap.bad.length ? 'FAILED: ' + cap.bad.join('; ') : `the nearest ${MAX_CHAIN}, the cut stated, no other recommendation fetched`}`);
if (cap.bad.length) failed++;
for (const t of targets) {
  resultTexts.length = 0;
  served.length = 0;
  rawCache.clear();
  Object.assign(site, { check: 0, server: 0, retries: [] });
  const C = await runTarget(t);
  console.log(`\n== ${C.name}`);
  for (const [k, v] of Object.entries(C.counts)) console.log(`  ${k}: ${v}`);
  console.log(`  largest result per tool (characters): ${JSON.stringify(C.maxChars)}`);
  console.log(`  GETs per call, cold / repeated: ${Object.entries(C.gets).map(([k, v]) => `${k} ${v.cold}/${v.warm}`).join(', ')}`);
  const ms = (x) => x.toFixed(2);
  const stats = (m) => Object.entries(m).map(([k, v]) => `${k} ${v.n}: ${ms(v.median)} / ${ms(v.p99)} / ${ms(v.max)} / ${v.over}`).join(', ');
  if (C.cpu) {
    const w = C.cpu;
    console.log(`  CPU ms per request in workerd, profiled every ${ms(w.interval)} ms, first call of each tool on a fresh isolate: ${Object.entries(w.first).map(([k, v]) => `${k} ${ms(v)}`).join(', ')}`);
    console.log(`  CPU ms per request in workerd, warm (n, median / p99 / max / over ${CPU_MS} ms): ${stats(w.warm)}`);
    console.log(`  the heaviest warm calls (ms): ${w.heaviest.map((x) => `${ms(x.ms)} ${x.name} ${JSON.stringify(x.args)}`).join('; ')}`);
    const deep = w.over.filter((x) => x.args.depth > 0).length;
    console.log(`  warm calls over ${CPU_MS} ms: ${w.over.length}, of them with a depth: ${deep}`);
  }
  if (C.failures.length) {
    failed++;
    console.log(`  FAILED (${C.failures.length}):`);
    C.failures.forEach((f) => console.log('   - ' + f));
  } else console.log('  passed');
}
process.exit(failed ? 1 : 0);
