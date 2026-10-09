#!/usr/bin/env python3
"""Generate the shared envelope cross-implementation test-vector corpus.

Source of truth for generation: ~/workspace/compute/envelope.py (the Python
port). The Rust reference implementation must reproduce every vector
byte-identical — see rs/tests/envelope_vectors.rs.

The vectors are sealed with a PUBLIC, fixed test key (0x5a * 32), supplied
via the PL_SIG_KEY env var pointing at a temp file. This is NOT the
authority key and must never be used in production. The real authority key
(in ~/workspace/keys/PL_SIG_KEY) is never read by this script.

Output: ~/workspace/proof-ledger/fixtures/envelope-vectors.json
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

COMPUTE = Path("/home/hatch/workspace/compute")
sys.path.insert(0, str(COMPUTE))
FIXTURES = Path("/home/hatch/workspace/proof-ledger/fixtures")
OUT = FIXTURES / "envelope-vectors.json"

TEST_KEY_HEX = "5a" * 32  # PUBLIC test key — NOT the authority key.

import envelope as E  # noqa: E402


def main() -> None:
    # Force the test key via env (envelope._sig_key reads PL_SIG_KEY first).
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".key") as f:
        f.write(TEST_KEY_HEX + "\n")
        key_path = f.name
    os.environ["PL_SIG_KEY"] = key_path
    try:
        _run()
    finally:
        os.unlink(key_path)


def _run() -> None:
    FIXTURES.mkdir(parents=True, exist_ok=True)
    vectors: list[dict] = []
    negative: list[dict] = []

    def add(vid: str, desc: str, actor: str, claim_id: str, status: str,
            payload: dict, prev_hash: str, ts: str) -> dict:
        env = E.wrap(actor=actor, claim_id=claim_id, status=status,
                     payload=payload, prev_hash=prev_hash, ts=ts)
        # Cross-check: the produced envelope must verify under this impl.
        E.verify(env)
        vectors.append({
            "id": vid,
            "description": desc,
            "inputs": {"actor": actor, "claim_id": claim_id, "status": status,
                       "payload": payload, "prev_hash": prev_hash, "ts": ts},
            "envelope": env,
            "canonical_json": E.canonical(env),
            "payload_canonical_json": E.canonical(payload),
        })
        return env

    # --- baseline: one of each status -------------------------------------
    e1 = add("basic-claimed", "minimal payload, claimed",
             "luci", "c1", "claimed",
             {"kind": "assertion"}, E.GENESIS, "2026-10-08T19:00:00Z")
    add("basic-established", "minimal payload, established",
        "luci", "c1", "established",
        {"kind": "assertion"}, E.GENESIS, "2026-10-08T19:00:01Z")
    add("basic-authorized", "minimal payload, authorized",
        "exchange-worker", "cap-9", "authorized",
        {"kind": "grant", "scope": "read"}, E.GENESIS, "2026-10-08T19:00:02Z")

    # --- chain ordering: 3 linked envelopes --------------------------------
    c1 = add("chain-1", "chain head (GENESIS)",
             "luci", "chain-c", "claimed",
             {"step": 1}, E.GENESIS, "2026-10-08T19:01:00Z")
    c2 = add("chain-2", "chain middle (prev = chain-1 seal)",
             "luci", "chain-c", "established",
             {"step": 2}, c1["seal"], "2026-10-08T19:02:00Z")
    add("chain-3", "chain tail (prev = chain-2 seal)",
        "luci", "chain-c", "authorized",
        {"step": 3}, c2["seal"], "2026-10-08T19:03:00Z")

    # --- edge: empty payload ----------------------------------------------
    add("empty-payload", "empty object payload",
        "luci", "c-empty", "claimed", {}, E.GENESIS, "2026-10-08T19:04:00Z")

    # --- edge: unicode ------------------------------------------------------
    add("unicode", "non-ASCII payload: emoji, CJK, accents, RTL",
        "luci", "c-uni", "claimed",
        {"note": "héllo wörld 🌶️ 日本語 مرحبا",
         "emoji-keys": "🎯",
         "nested": {"cjk": "漢字テスト"}},
        E.GENESIS, "2026-10-08T19:05:00Z")

    # --- edge: deep nesting + mixed types -----------------------------------
    add("nested", "deep nesting, arrays, bools, null, ints",
        "svc", "c-nest", "established",
        {"a": {"b": {"c": {"d": [1, 2, {"e": None, "f": True}]}}},
         "z": 0, "neg": -42},
        E.GENESIS, "2026-10-08T19:06:00Z")

    # --- edge: large payload ("max sizes") ----------------------------------
    add("large", "64 KiB string payload",
        "luci", "c-big", "claimed",
        {"blob": "x" * 65536, "len": 65536},
        E.GENESIS, "2026-10-08T19:07:00Z")

    # --- edge: special characters in identifiers ----------------------------
    add("special-ids", "actor/claim_id with punctuation and spaces",
        "svc/router:1", "claim with spaces/slashes: #42", "claimed",
        {"kind": "assertion"}, E.GENESIS, "2026-10-08T19:08:00Z")

    # --- edge: non-Z timestamp (opaque-string behavior) ----------------------
    add("ts-offset", "RFC3339 with +00:00 offset (opaque string)",
        "luci", "c-ts", "claimed",
        {"kind": "assertion"}, E.GENESIS, "2026-10-08T19:09:00+00:00")

    # --- edge: big integer beyond u64 ("max sizes", numeric) ------------------
    add("bigint", "integer 2**70 — beyond u64 range",
        "luci", "c-bigint", "claimed",
        {"n": 2 ** 70}, E.GENESIS, "2026-10-08T19:10:00Z")

    # --- edge: unsorted keys must canonicalize sorted -------------------------
    add("key-order", "payload keys deliberately unsorted",
        "luci", "c-order", "claimed",
        {"z": 1, "m": 2, "a": 3, "nested": {"z": 1, "a": 2}},
        E.GENESIS, "2026-10-08T19:11:00Z")

    # --- negative vectors: both impls must reject ----------------------------
    def neg(vid: str, desc: str, expect: str, **kw) -> None:
        try:
            E.wrap(prev_hash=E.GENESIS, ts="2026-10-08T19:12:00Z", **kw)
        except E.EnvelopeError as ex:
            negative.append({"id": vid, "description": desc,
                             "inputs": kw, "expect_error_contains": expect,
                             "observed": str(ex)})
            return
        raise AssertionError(f"negative vector {vid} did NOT raise")

    neg("neg-bad-status", "status outside the ternary vocabulary",
        "status must be one of",
        actor="luci", claim_id="c1", status="verified", payload={})
    neg("neg-empty-actor", "empty actor rejected",
        "actor is required",
        actor="", claim_id="c1", status="claimed", payload={})
    neg("neg-empty-claim", "empty claim_id rejected",
        "claim_id is required",
        actor="luci", claim_id="", status="claimed", payload={})
    neg("neg-float-payload", "floats rejected anywhere in payload",
        "floats are not permitted",
        actor="luci", claim_id="c1", status="claimed",
        payload={"x": 1.5})
    neg("neg-non-object-payload", "non-object payload rejected",
        "payload must be an object",
        actor="luci", claim_id="c1", status="claimed", payload=[1, 2])

    # Chain-level sanity: the linked vectors must verify as a chain.
    chain_envs = [v["envelope"] for v in vectors
                  if v["id"] in ("chain-1", "chain-2", "chain-3")]
    E.verify_chain(chain_envs)

    corpus = {
        "format": "lucidota-envelope-vectors/1",
        "generated_by": "compute/gen_envelope_vectors.py from compute/envelope.py",
        "test_key_note": ("PUBLIC fixed test key 0x5a*32 (hex "
                          + TEST_KEY_HEX[:8] + "...) — NOT the authority key; "
                          "hermetic vectors only, never production"),
        "vectors": vectors,
        "negative": negative,
    }
    OUT.write_text(json.dumps(corpus, indent=1, sort_keys=False) + "\n")
    print(f"wrote {OUT} ({len(vectors)} vectors, {len(negative)} negative)")


if __name__ == "__main__":
    main()
