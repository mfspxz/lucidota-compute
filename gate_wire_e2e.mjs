#!/usr/bin/env node
// nim296 row 114 wire/production-E2E (night lane O): GATE gateway
// agent v2 (little-people/v2/gate/worker.js, Cloudflare Worker).
// Local wire only: the real worker fetch handler driven over two
// transports — direct handler invocation and a real HTTP server
// wrapping the same handler — with a throwaway AGENT_KEY, a fake
// file/Map KV, and a deterministic fake Workers AI (no NIM, no live
// deploy probe, /swarm avoided because it fetches the live edge).
// Equal stable outputs across transports, heartbeat/chat mutation,
// 401/503/400/404 denials, SIGKILL restart with KV counters and
// heartbeat preserved. Residual kept: live gate.cutecity.cc deploy
// not probed.
import { createServer } from "node:http";
import { readFileSync, writeFileSync, existsSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { spawn } from "node:child_process";
import worker from "../little-people/v2/gate/worker.js";

const KEY = "throwaway-lane-o-key";
const fakeAI = {
  async run(model, { messages }) {
    return { response: "echo:" + messages[messages.length - 1].content.slice(0, 24) };
  },
};

function mapKV() {
  const m = new Map();
  return {
    async get(k, type) {
      const v = m.get(k);
      if (v === undefined) return null;
      return type === "json" ? JSON.parse(v) : v;
    },
    async put(k, v) { m.set(k, v); },
  };
}

function fileKV(path) {
  const load = () => (existsSync(path) ? JSON.parse(readFileSync(path, "utf8")) : {});
  const save = (o) => writeFileSync(path, JSON.stringify(o));
  return {
    async get(k, type) {
      const v = load()[k];
      if (v === undefined) return null;
      return type === "json" ? JSON.parse(v) : v;
    },
    async put(k, v) { const o = load(); o[k] = v; save(o); },
  };
}

// --serve <port> <kvfile>: HTTP transport process (SIGKILL target).
if (process.argv[2] === "--serve") {
  const port = Number(process.argv[3]);
  const env = { AGENT_KEY: KEY, AGENT_KV: fileKV(process.argv[4]), AI: fakeAI };
  createServer(async (req, res) => {
    const chunks = [];
    for await (const c of req) chunks.push(c);
    const body = Buffer.concat(chunks);
    const request = new Request(`http://127.0.0.1:${port}${req.url}`, {
      method: req.method,
      headers: req.headers,
      body: ["GET", "HEAD"].includes(req.method) ? undefined : body,
    });
    const response = await worker.fetch(request, env);
    res.writeHead(response.status, { "Content-Type": "application/json" });
    res.end(await response.text());
  }).listen(port, "127.0.0.1", () => console.log("ready"));
}

let checks = 0;
const failures = [];
function check(name, cond, detail = "") {
  checks += 1;
  console.log(cond ? "PASS" : "FAIL", name, detail);
  if (!cond) failures.push(name);
}

function stripTs(v) {
  if (Array.isArray(v)) return v.map(stripTs);
  if (v && typeof v === "object") {
    return Object.fromEntries(
      Object.entries(v).filter(([k]) => k !== "ts" && k !== "last_call_ts")
        .map(([k, x]) => [k, stripTs(x)]));
  }
  return v;
}

const SEQUENCE = [
  ["GET", "/", null, false],
  ["GET", "/health", null, false],
  ["POST", "/ingest/heartbeat", { agent: "keeper", ts: "2026-12-27T09:00:00Z", note: "alive" }, true],
  ["GET", "/agent/keeper", null, false],
  ["GET", "/status", null, true],
  ["POST", "/v1/chat", { messages: [{ role: "user", content: "ping" }] }, true],
  ["GET", "/status", null, true],
];

async function directSequence() {
  const env = { AGENT_KEY: KEY, AGENT_KV: mapKV(), AI: fakeAI };
  const out = [];
  for (const [method, path, body, keyed] of SEQUENCE) {
    const req = new Request(`http://gate.test${path}`, {
      method,
      headers: {
        ...(keyed ? { "x-agent-key": KEY } : {}),
        ...(body ? { "Content-Type": "application/json" } : {}),
      },
      body: body ? JSON.stringify(body) : undefined,
    });
    const res = await worker.fetch(req, env);
    out.push([res.status, stripTs(await res.json())]);
  }
  return { out, env };
}

async function httpCall(port, method, path, body, key) {
  const res = await fetch(`http://127.0.0.1:${port}${path}`, {
    method,
    headers: {
      ...(key ? { "x-agent-key": key } : {}),
      ...(body != null ? { "Content-Type": "application/json" } : {}),
    },
    body: body == null ? undefined : (typeof body === "string" ? body : JSON.stringify(body)),
  });
  return [res.status, stripTs(await res.json().catch(() => ({})))];
}

async function startServer(port, kvfile) {
  const self = fileURLToPath(import.meta.url);
  const child = spawn(process.execPath, [self, "--serve", String(port), kvfile],
    { stdio: ["ignore", "pipe", "pipe"] });
  await new Promise((resolve, reject) => {
    child.stdout.on("data", (d) => { if (String(d).includes("ready")) resolve(); });
    child.on("exit", (c) => reject(new Error(`server exited ${c}`)));
    setTimeout(() => reject(new Error("server start timeout")), 10000);
  });
  return child;
}

async function main() {
  const dir = mkdtempSync(join(tmpdir(), "gate-wire-"));
  const kvfile = join(dir, "kv.json");
  const port = 18741 + (process.pid % 500);

  const direct = await directSequence();
  check("direct sequence all 200", direct.out.every(([s]) => s === 200),
    JSON.stringify(direct.out.map(([s]) => s)));

  let server = await startServer(port, kvfile);
  const httpOut = [];
  for (const [method, path, body, keyed] of SEQUENCE) {
    httpOut.push(await httpCall(port, method, path, body, keyed ? KEY : null));
  }
  check("http sequence == direct sequence (stable)",
    JSON.stringify(httpOut) === JSON.stringify(direct.out));

  // Mutation: heartbeat note and chat size move outputs.
  await httpCall(port, "POST", "/ingest/heartbeat",
    { agent: "keeper", ts: "2026-12-27T09:01:00Z", note: "mutated" }, KEY);
  const [, agentAfter] = await httpCall(port, "GET", "/agent/keeper");
  check("heartbeat mutation moves /agent", agentAfter.heartbeat.note === "mutated");
  const [, chatSmall] = await httpCall(port, "POST", "/v1/chat",
    { messages: [{ role: "user", content: "ping" }] }, KEY);
  const [, chatBig] = await httpCall(port, "POST", "/v1/chat",
    { messages: [{ role: "user", content: "x".repeat(20000) }] }, KEY);
  check("chat size mutation moves model routing",
    chatSmall.model !== chatBig.model, `${chatSmall.model} -> ${chatBig.model}`);

  // Denials.
  const [s401] = await httpCall(port, "GET", "/status", undefined, "wrong-key");
  check("bad key 401", s401 === 401);
  const [s400] = await httpCall(port, "POST", "/ingest/heartbeat", "not json", KEY);
  check("bad json 400", s400 === 400);
  const [s404] = await httpCall(port, "GET", "/no-such-route");
  check("unknown route 404", s404 === 404);
  const unconfigured = await worker.fetch(
    new Request("http://gate.test/status"), { AGENT_KV: mapKV(), AI: fakeAI });
  check("unconfigured key 503", unconfigured.status === 503);

  const [, statusBefore] = await httpCall(port, "GET", "/status", undefined, KEY);
  check("counters before kill", statusBefore.durable.ingests === 2 && statusBefore.durable.calls === 3,
    JSON.stringify(statusBefore.durable));

  // SIGKILL restart: KV state preserved.
  server.kill("SIGKILL");
  await new Promise((r) => server.on("exit", r));
  server = await startServer(port, kvfile);
  const [, statusAfter] = await httpCall(port, "GET", "/status", undefined, KEY);
  check("counters preserved across SIGKILL restart",
    JSON.stringify(statusAfter.durable) === JSON.stringify(statusBefore.durable),
    JSON.stringify(statusAfter.durable));
  const [, agentRestart] = await httpCall(port, "GET", "/agent/keeper");
  check("heartbeat preserved across SIGKILL restart",
    agentRestart.heartbeat.note === "mutated");
  server.kill("SIGKILL");
  await new Promise((r) => server.on("exit", r));

  console.log(failures.length ? `RESULT FAIL ${failures.join(",")}` : `RESULT all ${checks} checks passed`);
  process.exit(failures.length ? 1 : 0);
}

if (process.argv[2] !== "--serve") main();
