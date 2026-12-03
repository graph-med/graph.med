// The server factory: an MCP server with the six tools over one base URL.
// It imports no transport and no Node module (ADR-0007): an entry point wraps
// it — on Workers, `createMcpHandler(factory)` (#279).
//
//   import { createServerFactory } from './src/server.js';
//   const factory = createServerFactory({ base: 'https://graph.med/' });
//
// The factory returns a fresh server per call (per request under
// `createMcpHandler`); all of them share one reader, so parsed Layer 0 files
// stay in memory between requests (layer0.js, TTL_MS).

import { McpServer, ResourceTemplate } from '@modelcontextprotocol/server';
import { z } from 'zod';
import { Layer0, InputError } from './layer0.js';
import { handlers, MAX_DEPTH, FORMS } from './tools.js';
import * as words from './descriptions.js';

export const VERSION = '0.1.0';

const d = (tool, arg) => words.tools[tool].args[arg];

// Each input schema converted to JSON Schema once per isolate, not once per
// request: the factory builds a server per request, and registering a tool
// converts its schema (a Worker request has 10 ms of CPU, #279). The wrapper
// is a Standard Schema with zod's own validation and conversion; the
// conversion's result is kept per set of options.
function convertedOnce(schema) {
  const std = schema['~standard'];
  const memo = new Map();
  const once = (io) => (options) => {
    const key = `${io}|${JSON.stringify(options ?? null)}`;
    if (!memo.has(key)) memo.set(key, std.jsonSchema[io](options));
    return memo.get(key);
  };
  return { '~standard': { ...std, jsonSchema: { input: once('input'), output: once('output') } } };
}

const zodSchemas = {
  list_graphs: z.object({ offset: z.number().int().min(0).optional().describe(d('list_graphs', 'offset')) }),
  list_groupings: z.object({ graph: z.string().describe(d('list_groupings', 'graph')) }),
  get_tree_node: z.object({
    graph: z.string().describe(d('get_tree_node', 'graph')),
    grouping: z.string().optional().describe(d('get_tree_node', 'grouping')),
    node: z.string().optional().describe(d('get_tree_node', 'node')),
    depth: z.number().int().min(0).max(MAX_DEPTH).optional().describe(d('get_tree_node', 'depth')),
    offset: z.number().int().min(0).optional().describe(d('get_tree_node', 'offset')),
    detail: z.enum(FORMS).optional().describe(d('get_tree_node', 'detail')),
  }),
  get_entity: z.object({
    entity: z.string().describe(d('get_entity', 'entity')),
    graph: z.string().optional().describe(d('get_entity', 'graph')),
    offset: z.number().int().min(0).optional().describe(d('get_entity', 'offset')),
    detail: z.enum(FORMS).optional().describe(d('get_entity', 'detail')),
  }),
  search: z.object({
    query: z.string().optional().describe(d('search', 'query')),
    graph: z.string().optional().describe(d('search', 'graph')),
    kind: z.enum(['statement', 'concept']).optional().describe(d('search', 'kind')),
    direction: z.string().optional().describe(d('search', 'direction')),
    grade: z.string().optional().describe(d('search', 'grade')),
    verb: z.string().optional().describe(d('search', 'verb')),
    under: z.string().optional().describe(d('search', 'under')),
    grouping: z.string().optional().describe(d('search', 'grouping')),
    detail: z.enum(FORMS).optional().describe(d('search', 'detail')),
    limit: z.number().int().min(1).max(50).optional().describe(d('search', 'limit')),
    offset: z.number().int().min(0).optional().describe(d('search', 'offset')),
  }),
  get_provenance: z.object({
    entity: z.string().describe(d('get_provenance', 'entity')),
    graph: z.string().optional().describe(d('get_provenance', 'graph')),
  }),
};

const schemas = Object.fromEntries(Object.entries(zodSchemas).map(([k, v]) => [k, convertedOnce(v)]));

// Drops every `quote` and `sentence` key from a result: verbatim source text —
// an anchor quote, capped, or a claim's sentence, whole — leaves the server
// only through the provenance tool, whatever a Layer 0 file carries.
const VERBATIM_KEYS = new Set(['quote', 'sentence']);
function scrub(o) {
  if (Array.isArray(o)) return o.map(scrub);
  if (o && typeof o === 'object') {
    const out = {};
    for (const [k, v] of Object.entries(o)) if (!VERBATIM_KEYS.has(k)) out[k] = scrub(v);
    return out;
  }
  return o;
}

// Runs one tool and renders its result as the text a model reads. The tool
// reads through a reader of its own call, which bounds its retries
// (layer0.js, RETRY_WITHIN).
export async function callTool(reader, name, args) {
  try {
    let result = await handlers[name](reader.forCall(), args || {});
    if (name !== 'get_provenance') result = scrub(result);
    return { content: [{ type: 'text', text: JSON.stringify(result) }] };
  } catch (err) {
    const known = err instanceof InputError;
    return {
      isError: true,
      content: [{ type: 'text', text: JSON.stringify({ error: known ? err.message : `graph.med could not be read: ${err.message}` }) }],
    };
  }
}

// The MCP Apps extension (2026-01-26; card #278): one ui:// resource, the page
// the site builds (index.json `mcp_app`), named after its hash so that a host's
// cached copy never outlives a change; the tools below point to it. A host
// without the extension ignores both and reads the text content as before.
export const UI_EXTENSION = 'io.modelcontextprotocol/ui';
export const UI_MIME = 'text/html;profile=mcp-app';
export const UI_TOOLS = new Set(['get_tree_node', 'get_entity']);
const APP_STEM = 'ui://graph.med/tree-';
export const appUri = (app) => `${APP_STEM}${app.sha256.slice(0, 12)}`;

// app: the page as index.json lists it, or null (no extension, no resource).
export function createServer(reader, app = null) {
  const uri = app && appUri(app);
  const server = new McpServer(
    { name: words.server.name, title: words.server.title, version: VERSION },
    { instructions: words.instructions, ...(app && { capabilities: { extensions: { [UI_EXTENSION]: { mimeTypes: [UI_MIME] } } } }) },
  );
  for (const [name, spec] of Object.entries(words.tools)) {
    server.registerTool(
      name,
      {
        title: spec.title,
        description: spec.description,
        inputSchema: schemas[name],
        annotations: { title: spec.title, readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false },
        ...(uri && UI_TOOLS.has(name) && { _meta: { ui: { resourceUri: uri } } }),
      },
      async (args) => callTool(reader, name, args),
    );
  }
  if (uri) {
    const read = async (asked) => ({
      contents: [{ uri: asked, mimeType: UI_MIME, text: await reader.get(app.url, { text: true }), _meta: { ui: { prefersBorder: true } } }],
    });
    server.registerResource(words.view.name, uri, { title: words.view.title, description: words.view.description, mimeType: UI_MIME }, async () => read(uri));
    // An older page's name, from a host that keeps a tool list of an earlier build, reads the current page: the view
    // draws the results of today's tools, so the page that matches them is today's. Listed under the current name only.
    server.registerResource(
      `${words.view.name}-earlier`,
      new ResourceTemplate(`${APP_STEM}{hash}`, { list: undefined }),
      { title: words.view.title, description: words.view.description, mimeType: UI_MIME },
      async (asked) => read(asked.href),
    );
  }
  return server;
}

// base: the site's root — https://graph.med/, a preview
// https://graph.med/preview/pr<N>/, or a local build served over HTTP.
export function createServerFactory({ base, fetch, onFetch, onRetry } = {}) {
  const reader = new Layer0({ base, fetch, onFetch, onRetry });
  const factory = () => createServer(reader, factory.app);
  factory.reader = reader;
  factory.app = null;
  // Called before each request: the page's name has to be known before the
  // tools are listed. index.json is cached (layer0.js), so this is mostly no
  // fetch; a site that cannot be read leaves the tools without the view.
  factory.prepare = async () => {
    factory.app = await reader.app().catch(() => null);
  };
  return factory;
}
