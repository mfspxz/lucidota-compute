#!/usr/bin/env node
// Night lane U consumer for row 81 (deterministic_claim_checker).
// Reads {"draft":..,"sources":[{"name":..,"text":..}]} on stdin and
// runs the real evidence-desk engine `review` (pure TS, node type
// stripping; the owner's cli.ts is a thin file-reading wrapper over
// this same review()). Prints the stable projection as one JSON line.
import { review } from "../evidence-desk-v03/evidence-desk-engine/src/engine.ts";

let raw = "";
process.stdin.setEncoding("utf8");
for await (const chunk of process.stdin) raw += chunk;
const req = JSON.parse(raw);
const results = review(req.draft, req.sources).map((r) => ({
  claim: r.claim,
  verdict: r.verdict,
  via: r.via,
  agree: r.agree,
  coverage: r.coverage,
  reasons: r.reasons,
  evidence: r.evidence
    ? { source: r.evidence.source, n: r.evidence.n }
    : null,
}));
console.log(JSON.stringify({ row: 81, results }));
