"""
Court — the constitutional DONE gate.

"DONE" is not a statement a worker is permitted to make. DONE is a state
the system must establish.

There is NO mark_done() in this file, anywhere in compute/, or anywhere in
the workspace. Agents issue REQUEST_COMPLETION_REVIEW. The court derives
status from evidence: derive_status(evidence, claim_id) — v2.

Verdicts: ESTABLISHED | NOT_ESTABLISHED | DISPROVEN | UNKNOWN.
Never "looks good". Absent required evidence -> UNKNOWN (court cannot
repair evidence). Contradictory evidence -> UNKNOWN or DISPROVEN.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

CDIR = Path(__file__).resolve().parent
FALSIFICATION_LEDGER = CDIR / "falsification.jsonl"
CLAIMS_PATH = CDIR / "claims.jsonl"
# The proof ledger is the evidence boundary. Receipt references in court
# evidence resolve against this file; the path is module-level so tests
# can redirect it (same pattern as FALSIFICATION_LEDGER).
PL_LEDGER_PATH = Path("/home/hatch/workspace/proof-ledger/ledger.jsonl")

VERDICTS = ("ESTABLISHED", "NOT_ESTABLISHED", "DISPROVEN", "UNKNOWN")

# Classification -> required gates (constitution sections 6-7).
# Gates: contract, tests, adversarial, boundaries, independent, dogfood,
# benchmark, security, recovery, reproducible, evidence_complete.
REQUIRED_GATES = {
    0: ("contract", "tests", "evidence_complete"),
    1: ("contract", "tests", "evidence_complete"),
    2: ("contract", "tests", "adversarial", "reproducible", "evidence_complete"),
    3: ("contract", "tests", "adversarial", "boundaries", "reproducible",
        "evidence_complete"),
    4: ("contract", "tests", "adversarial", "boundaries", "independent",
        "dogfood", "recovery", "reproducible", "evidence_complete"),
    5: ("contract", "tests", "adversarial", "boundaries", "independent",
        "dogfood", "security", "recovery", "reproducible", "evidence_complete"),
    6: ("contract", "tests", "adversarial", "boundaries", "independent",
        "dogfood", "benchmark", "security", "recovery", "reproducible",
        "evidence_complete"),
    7: ("contract", "tests", "adversarial", "boundaries", "independent",
        "dogfood", "benchmark", "security", "recovery", "reproducible",
        "evidence_complete", "two_clean_runs"),
    8: ("contract", "tests", "adversarial", "boundaries", "independent",
        "dogfood", "benchmark", "security", "recovery", "reproducible",
        "evidence_complete", "two_clean_runs", "formal_where_feasible"),
}


@dataclass
class Claim:
    claim_id: str
    subject: str
    actor: str
    version: str
    scope: str
    statement: str
    classification: int  # 0-8
    contract: dict = field(default_factory=dict)
    falsification_conditions: list = field(default_factory=list)
    created_at: str = ""

    def __post_init__(self):
        assert 0 <= self.classification <= 8, "classification 0-8"
        assert self.falsification_conditions, \
            "a claim without falsification conditions is incomplete"
        if not self.created_at:
            self.created_at = time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                            time.gmtime())


def file_claim(claim: Claim) -> dict:
    # Claim identity is immutable: refiling the same claim_id at a lower
    # classification downgraded required gates (Lane B redteam 2026-12-29).
    # A new version needs a new claim_id.
    if _load_filed_claim(claim.claim_id) is not None:
        raise ValueError(f"claim_id {claim.claim_id!r} already filed: "
                         "refiling is refused, use a new claim_id")
    rec = {"claim_id": claim.claim_id, "subject": claim.subject,
           "actor": claim.actor, "version": claim.version,
           "scope": claim.scope, "statement": claim.statement,
           "classification": claim.classification, "contract": claim.contract,
           "falsification_conditions": claim.falsification_conditions,
           "created_at": claim.created_at, "status": "CLAIMED"}
    with open(CLAIMS_PATH, "a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec


def derive_status(evidence: dict, claim_id: str) -> dict:
    """
    THE DONE EQUATION (v2 — RT-2026-10-08-COURT-EXEC).

    Two structural fixes over v1:

    1. EVIDENCE PROVENANCE. A gate counts as passed/failed only when its
       evidence entry binds to a RESOLVABLE proof-ledger receipt:
           {"status": True|False,
            "receipt": {"claim_id": "<pl claim>", "evidence_hash": "<hash>"}}
       The (claim_id, evidence_hash) pair must be present in the proof
       ledger with an intact hash chain AND every record's hash must
       recompute under the canonical PL receipt hash spec
       (PL_CANONICAL_SPEC below): an invented receipt whose hash string
       was never derived from its content resolves nothing. Bare
       True/False/None entries are
       unproven assertions — assertion-as-proof is dead (work-order B1) —
       and leave the gate UNKNOWN. Fabricated all-True evidence can therefore
       never yield ESTABLISHED: the court cannot repair evidence.

    2. CLASSIFICATION FROM THE CLAIM, NEVER THE CALLER. The required gates
       come from the classification filed with the claim in claims.jsonl —
       the claim's own scope (its falsification_conditions define what the
       claim is about). There is deliberately NO policy/classification
       parameter: classification smuggling is structurally impossible.

    Returns {"verdict", "claim_id", "classification", "required_gates",
             "blocking", "unknowns", "unbound", "note", "derivation"}.
    This is the ONLY path to a completion state. There is no mark_done().
    """
    if not isinstance(evidence, dict):
        return _unknown(claim_id, None,
                        "evidence is not an object: cannot derive gates")
    claim = _load_filed_claim(claim_id)
    if claim is not None and claim.get("_ambiguous_duplicates"):
        return _unknown(claim_id, None,
                        "multiple filed records for claim_id disagree: "
                        "ambiguous claim identity, no verdict")
    if claim is None:
        return _unknown(claim_id, None,
                        "no filed claim: the court cannot verdict an "
                        "unfiled claim")
    conds = claim.get("falsification_conditions")
    if not conds:
        # Defense in depth: the Claim constructor already refuses this
        # (NC4 guard); a hand-edited claims file must not slip through.
        return _unknown(claim_id, None,
                        "filed claim has no falsification conditions: "
                        "an incomplete claim cannot be verdict")
    classification = claim.get("classification")
    if type(classification) is not int or \
            classification not in REQUIRED_GATES:
        return _unknown(claim_id, None,
                        f"filed claim has invalid classification "
                        f"{classification!r}: cannot derive required gates")
    # NORMATIVE ANCHOR (wave-4): the verdict is derived UNDER a verified
    # canon state. If the normative state is unverifiable the court fails
    # closed — no verdict without verified canon, never a partial one.
    canon_info, canon_err = _canon_basis()
    if canon_err is not None:
        return _unknown(claim_id, classification,
                        "canon integrity failure: " + canon_err +
                        " — no verdict derivable under an unverifiable "
                        "normative state")
    required = REQUIRED_GATES[classification]
    receipts = _pl_receipt_index()  # None -> PL unreadable/chain-broken
    blocking, unknowns, unbound = [], [], []
    disproven = False
    for gate in required:
        status, bound = _bind_entry(evidence.get(gate), receipts)
        if not bound:
            unknowns.append(gate)
            unbound.append(gate)
            continue
        if status is False:
            blocking.append(gate)
            if gate == "contract":
                disproven = True
        elif status is None:
            unknowns.append(gate)
    if disproven:
        verdict = "DISPROVEN"
    elif blocking:
        verdict = "NOT_ESTABLISHED"
    elif unknowns:
        # Court cannot repair evidence: absent required evidence -> UNKNOWN.
        verdict = "UNKNOWN"
    else:
        verdict = "ESTABLISHED"
    return {"verdict": verdict, "claim_id": claim_id,
            "classification": classification,
            "required_gates": list(required), "blocking": blocking,
            "unknowns": unknowns, "unbound": unbound,
            "canon": canon_info,
            "note": "" if verdict == "ESTABLISHED"
                  else _verdict_note(verdict, blocking, unknowns, unbound,
                                     receipts is None),
            "derivation": ("derive_status(evidence, claim_id): classification "
                           "from the filed claim; gate evidence bound to "
                           "proof-ledger receipts; derived under canon "
                           f"{(canon_info.get('context_hash') or '')[:12]} "
                           "(normative basis: "
                           f"{','.join(canon_info.get('normative_basis', []))})")}


# CANON is the normative authority: every verdict is derived UNDER a verified
# canon state, and the verdict records which normative state governed it.
# CANON_BIN may point at any `canon` build exposing the `snapshot` command
# (wave-4 consumable interface); CANON_DIR (read by the canon binary)
# redirects the stores — tests use it for sandboxed canon state.
CANON_BIN_EXPLICIT = "CANON_BIN" in os.environ
CANON_BIN = os.environ.get(
    "CANON_BIN",
    "/home/hatch/workspace/canon/target/release/canon")


# SPREE-A1: `canon snapshot` verifies four hash chains via subprocess —
# expensive per derive_status call. Cache verified snapshots for 60s.
# The verdict records context_hash AND cache age, so staleness is
# auditable. Fail-closed is preserved: any verification failure bypasses
# the cache and returns UNKNOWN. A 60s-old verified normative state is
# still a verified state.
_CANON_TTL_SECONDS = 60
_canon_cache: dict = {}


def _canon_basis() -> tuple:
    """Load the verified canon normative snapshot.

    `canon snapshot` verifies all four hash chains before emitting JSON, so
    exit 0 means the normative state is intact. Returns (info, None) on
    success; (None, note) when the normative state is unverifiable — the
    caller must fail closed (UNKNOWN), never derive a verdict without a
    verified canon.
    """
    import time as _t
    import os as _os
    now = _t.time()
    # Cache key includes the canon binary path, CANON_DIR, AND the
    # mtime/size fingerprint of all four stores. A redirected (sandboxed)
    # canon is a different normative authority, and a tampered store must
    # invalidate the cache within the TTL — otherwise a verified snapshot
    # from before the tamper would still yield verdicts (Gate B e2e
    # corrupt-canon case). Default dir mirrors canon store::canon_dir().
    _store_dir = _os.environ.get("CANON_DIR", "/home/hatch/workspace/canon")
    _fp = []
    for _f in ("constitution.jsonl", "contracts.jsonl", "decisions.jsonl",
               "supersessions.jsonl"):
        try:
            _st = _os.stat(_os.path.join(_store_dir, _f))
            _fp.append((_f, _st.st_mtime_ns, _st.st_size))
        except OSError:
            _fp.append((_f, None, None))
    cache_key = (CANON_BIN, _store_dir, tuple(_fp))
    cached = _canon_cache.get(cache_key)
    if cached and now - cached["at"] < _CANON_TTL_SECONDS:
        info = dict(cached["info"])
        info["cache_age_seconds"] = round(now - cached["at"], 1)
        return info, None
    canon_bin = CANON_BIN
    if not CANON_BIN_EXPLICIT and not os.path.exists(canon_bin):
        # Release build absent (e.g. target/ cleanup) but a debug build of
        # the same crate exists: snapshot still verifies all four chains
        # before emitting, so authority is the verified state, not the
        # profile. Explicit CANON_BIN never falls back (fail closed).
        _debug = os.path.join(os.path.dirname(os.path.dirname(canon_bin)),
                              "debug", "canon")
        if os.path.exists(_debug):
            canon_bin = _debug
    try:
        p = subprocess.run([canon_bin, "snapshot"], capture_output=True,
                           text=True, timeout=30)
    except Exception as e:  # noqa: BLE001 — binary missing is a verdict input
        return None, f"canon snapshot would not run: {e}"
    if p.returncode != 0:
        return None, (f"canon snapshot exit {p.returncode}: "
                      f"{(p.stderr or '').strip()[:200]}")
    try:
        snap = json.loads(p.stdout)
    except Exception as e:  # noqa: BLE001 — malformed output is a verdict input
        return None, f"canon snapshot output unparsable: {e}"
    heads = snap.get("canon_heads")
    if not isinstance(heads, dict) or not heads:
        return None, "canon snapshot missing canon_heads"
    if not isinstance(snap.get("context_hash"), str) or not snap["context_hash"]:
        return None, "canon snapshot missing context_hash"
    info = {"canon_bin": canon_bin,
            "context_hash": snap.get("context_hash"),
            "heads": heads,
            "normative_basis": snap.get("normative_basis_evidence", []),
            "cache_age_seconds": 0.0}
    _canon_cache[cache_key] = {"at": now, "info": info}
    return info, None


def _unknown(claim_id: str, classification, note: str) -> dict:
    return {"verdict": "UNKNOWN", "claim_id": claim_id,
            "classification": classification, "required_gates": [],
            "blocking": [], "unknowns": [], "unbound": [], "note": note,
            "derivation": "derive_status(evidence, claim_id)"}


def _verdict_note(verdict: str, blocking: list, unknowns: list,
                  unbound: list, pl_broken: bool) -> str:
    parts = []
    if pl_broken:
        parts.append("proof ledger unreadable or hash chain broken: "
                     "no receipts resolve (fail closed)")
    if blocking:
        parts.append(f"blocking gates: {','.join(blocking)}")
    if unbound:
        parts.append(f"gates with unbound/unresolvable evidence: "
                     f"{','.join(unbound)}")
    if unknowns and not unbound:
        parts.append(f"gates with no evidence: {','.join(unknowns)}")
    parts.append(f"verdict={verdict}: the court cannot repair evidence")
    return "; ".join(parts)


def _load_filed_claim(claim_id: str) -> dict | None:
    """Latest filed record for claim_id from claims.jsonl. None if unfiled."""
    try:
        lines = Path(CLAIMS_PATH).read_text().splitlines()
    except OSError:
        return None
    found = None
    for line in lines:
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except Exception:
            continue
        if isinstance(r, dict) and r.get("claim_id") == claim_id:
            if found is not None and any(
                    r.get(k) != found.get(k) for k in
                    ("classification", "statement", "scope", "subject")):
                return {"_ambiguous_duplicates": True}
            found = r
    return found


# SPREE-A1: the proof-ledger receipt index was rebuilt from disk on every
# derive_status call (full file read + JSON parse per verdict). Cache by
# mtime; a changed file rebuilds. None (unreadable/broken chain) is also
# cached — fail-closed is preserved, just not re-proven per call.
_pl_receipt_cache: dict = {}


def _pl_receipt_index() -> dict | None:
    """Index of (claim_id, evidence_hash) pairs present in the proof ledger.

    Returns None when the proof ledger is unreadable or its hash chain is
    broken — fail closed: no receipts resolve, every gate stays UNKNOWN.
    Wave4: the cache key also binds the signed-checkpoint configuration
    fingerprint, so engaging/changing a checkpoint key in-process cannot
    serve a stale unsigned-mode index (and vice versa).
    """
    cfg, cfg_err = _pl_checkpoint_config()
    if cfg_err is not None:
        return None  # configured-but-malformed key: fail closed, uncached
    try:
        st = PL_LEDGER_PATH.stat()
        key = (str(PL_LEDGER_PATH), st.st_mtime_ns, st.st_size, st.st_ino,
               _pl_checkpoint_fingerprint(cfg))
    except OSError:
        return None
    cached = _pl_receipt_cache.get("index")
    if cached and cached["key"] == key:
        return cached["idx"]
    idx = _build_pl_receipt_index(cfg)
    _pl_receipt_cache["index"] = {"key": key, "idx": idx}
    return idx


# ---------------------------------------------------------------------------
# CANONICAL PROOF-LEDGER RECEIPT HASH SPEC (lane B forgery fix, 2026-12-29).
#
# Recovered, not invented: this is PL Canonical JSON v1 exactly as the
# proof-ledger reference implements it (proof-ledger/rs/src/canon.rs
# canonical()/hash_record() + ledger.rs verify_chain()):
#
#   hash(record) = sha256_hex(canonical_json(record without "hash"))
#   canonical_json = UTF-8 JSON, object keys sorted recursively
#     (UTF-8 byte order == codepoint order), compact separators (",", ":"),
#     non-ASCII emitted raw (ensure_ascii=False; \uXXXX escaping is the
#     XIMPL-1 drift class), integers only (floats forbidden), integers
#     within i64 range, top level an object.
#   chain: first record prev_hash == "GENESIS"; each later prev_hash ==
#     previous record's hash.
#
# Court-side hardening beyond the reference parser: duplicate keys in a
# record line are rejected here (canon.rs explicitly leaves duplicate-key
# rejection to parse sites; serde is last-wins, so a dup-key record is a
# parser-differential forgery surface).
#
# Before this fix court checked prev_hash linkage only and never
# recomputed a hash, so an invented receipt {"hash": "totally-made-up"}
# bound evidence and yielded ESTABLISHED (reproduced 2026-12-29).
# Verified against the live ledger before landing: 108/108 records in
# proof-ledger/ledger.jsonl recompute under this spec.
#
# LIMIT, stated plainly: a canonical hash proves a record is
# self-consistent and tamper-evident against an anchored head; it is NOT
# a signature. Anyone who can append to the PL file can mint a canonical
# record. Authorship needs signed checkpoints / append authority — that
# stays UNKNOWN/HOLD, it is not claimed here.
PL_CANONICAL_SPEC = {
    "name": "PL Canonical JSON v1",
    "hash": "sha256_hex(canonical_json(record_without_hash))",
    "canonical_json": ("UTF-8, keys sorted recursively, compact "
                       "separators, raw non-ASCII, integers only, "
                       "i64 range, top-level object, no duplicate keys"),
    "chain": "first prev_hash == GENESIS; prev_hash == previous hash",
    "reference": "proof-ledger/rs/src/canon.rs + ledger.rs verify_chain",
}
_PL_GENESIS = "GENESIS"
_I64_MIN, _I64_MAX = -(2 ** 63), 2 ** 63 - 1


def _pl_canonical_value_ok(v) -> bool:
    """True iff v is representable in PL Canonical JSON v1."""
    if v is None or isinstance(v, (bool, str)):
        return True
    if isinstance(v, int):  # bool handled above (bool subclasses int)
        return _I64_MIN <= v <= _I64_MAX
    if isinstance(v, list):
        return all(_pl_canonical_value_ok(x) for x in v)
    if isinstance(v, dict):
        return all(isinstance(k, str) and _pl_canonical_value_ok(x)
                   for k, x in v.items())
    return False  # floats and anything else: not canonical PL


def canonical_pl_bytes(record: dict) -> bytes:
    """Canonical bytes of a PL record body (the record WITHOUT "hash").

    Raises ValueError on anything outside PL Canonical JSON v1.
    """
    try:
        ok = isinstance(record, dict) and _pl_canonical_value_ok(record)
    except RecursionError:
        ok = False  # pathological nesting: not canonical, never a crash
    if not ok:
        raise ValueError("record is not PL Canonical JSON v1 "
                         "(float / out-of-i64 / non-object / too deep)")
    try:
        return json.dumps(record, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False,
                          allow_nan=False).encode("utf-8")
    except RecursionError:
        raise ValueError("record nested too deep for PL Canonical "
                         "JSON v1") from None


def pl_record_hash(record: dict) -> str:
    """Canonical receipt hash: sha256 hex over canonical_pl_bytes of the
    record with any "hash" field removed. Producers mint with this;
    court verifies with this. One spec, both sides."""
    body = {k: v for k, v in record.items() if k != "hash"}
    return hashlib.sha256(canonical_pl_bytes(body)).hexdigest()


def _parse_pl_line(line: str) -> dict | None:
    """Parse one PL record line, rejecting duplicate keys (parser
    differential) and non-object records. None = malformed/forged."""
    def no_dups(pairs):
        obj = {}
        for k, v in pairs:
            if k in obj:
                raise ValueError(f"duplicate key {k!r}")
            obj[k] = v
        return obj
    try:
        r = json.loads(line, object_pairs_hook=no_dups)
    except Exception:  # incl. RecursionError on pathological nesting
        return None
    return r if isinstance(r, dict) else None


# ---------------------------------------------------------------------------
# SIGNED PL CHECKPOINTS, court-side (wave4 2026-12-29).
#
# Rust PL already mints/authenticates signed checkpoints
# (proof-ledger/rs/src/checkpoint.rs): HS256 host key in $PL_CKPT_KEY
# (file, 64 hex) over "pl-checkpoint/1\n<root>\n<records>\n<prev_sig>",
# and Ed25519 v2 verified from $PL_CHECKPOINT_PUBKEY (64 hex or path)
# over "pl-checkpoint-ed25519/1\n<root>\n<records>\n<prev_checkpoint_hash>
# \n<signer_key_id>". Court never verified either, and indexed receipts
# appended AFTER a signed checkpoint — an unauthenticated tail anyone
# with PL append access could mint (reproduced wave4 repro A1/A3).
#
# Policy here, mirroring checkpoint.rs and tightening the tail:
# * No checkpoint key configured: legacy canonical-chain indexing.
#   Authorship stays UNKNOWN; nothing is claimed signed.
# * Either key configured ("signed mode"): EVERY checkpoint record
#   must authenticate under a configured key (unsigned, forged, stale
#   records-count, re-anchored root, broken checkpoint chain, or a
#   checkpoint of a kind whose key is not configured -> None, fail
#   closed), and ONLY receipts in the authenticated prefix — records
#   preceding the last checkpoint — are indexed. Tail receipts after
#   the last signed checkpoint bind nothing until a later signed
#   checkpoint covers them. No checkpoint at all -> {} (nothing
#   authenticated yet), not an error.
# * Configured-but-malformed/unreadable key -> None, never a silent
#   fallback to unsigned mode. Key material never appears in errors
#   or in the cache key (only a SHA-256 fingerprint of the config).
_PL_CKPT_HS_ENV = "PL_CKPT_KEY"
_PL_CKPT_ED_PUB_ENV = "PL_CHECKPOINT_PUBKEY"


def _pl_hex32(text: str) -> bytes | None:
    t = text.strip()
    if len(t) != 64:
        return None
    try:
        return bytes.fromhex(t)
    except ValueError:
        return None


def _pl_checkpoint_config():
    """(cfg, error). cfg = (hs_key|None, ed_pubkey|None)."""
    hs = ed = None
    hs_path = os.environ.get(_PL_CKPT_HS_ENV, "").strip()
    if hs_path:
        try:
            hs = _pl_hex32(Path(hs_path).read_text())
        except OSError:
            hs = None
        if hs is None:
            return None, "checkpoint HS256 key configured but unavailable/malformed"
    ed_raw = os.environ.get(_PL_CKPT_ED_PUB_ENV, "").strip()
    if ed_raw:
        ed = _pl_hex32(ed_raw)
        if ed is None:
            try:
                ed = _pl_hex32(Path(ed_raw).read_text())
            except OSError:
                ed = None
        if ed is None:
            return None, "checkpoint Ed25519 pubkey configured but unavailable/malformed"
    return (hs, ed), None


def _pl_checkpoint_fingerprint(cfg) -> str:
    hs, ed = cfg
    return hashlib.sha256(
        b"hs:" + (hs or b"") + b"\ned:" + (ed or b"")).hexdigest()


def _ed25519_verify(pubkey: bytes, msg: bytes, sig: bytes) -> bool:
    """Pure-Python Ed25519 verification (RFC 8032 equations, stdlib
    only; `cryptography` is not installed on this box). Verification
    only — no signing key ever enters court. Checked against the
    RFC 8032 TEST 1 vector in wave4 tests. Not constant-time; the
    inputs here are public material, so that is acceptable."""
    if len(pubkey) != 32 or len(sig) != 64:
        return False
    q = 2 ** 255 - 19
    d = (-121665 * pow(121666, q - 2, q)) % q
    i2 = pow(2, (q - 1) // 4, q)

    def decode_point(b):
        y = int.from_bytes(b, "little") & ((1 << 255) - 1)
        sign = (b[31] >> 7) & 1
        if y >= q:
            return None
        u = (y * y - 1) % q
        v = (d * y * y + 1) % q
        x = pow(u * pow(v, q - 2, q) % q, (q + 3) // 8, q)
        if (v * x * x - u) % q != 0:
            x = x * i2 % q
        if (v * x * x - u) % q != 0:
            return None
        if x == 0 and sign:
            return None
        if x & 1 != sign:
            x = q - x
        return x, y

    # Extended twisted-Edwards coordinates (X,Y,Z,T): no modular
    # inversion per addition. Affine form cost ~3s/verify on this box
    # (measured wave4) — a PL stuffed with Ed25519 checkpoints would
    # hang the court; extended form is ~100x cheaper.
    def ext(p):
        x, y = p
        return x, y, 1, x * y % q

    def add(p, r):
        x1, y1, z1, t1 = p; x2, y2, z2, t2 = r
        a = (y1 - x1) * (y2 - x2) % q
        b = (y1 + x1) * (y2 + x2) % q
        c = 2 * d * t1 * t2 % q
        dd = 2 * z1 * z2 % q
        e, f, g, h = (b - a) % q, (dd - c) % q, (dd + c) % q, (b + a) % q
        return e * f % q, g * h % q, f * g % q, e * h % q

    def mul(p, e):
        r = (0, 1, 1, 0)
        while e:
            if e & 1:
                r = add(r, p)
            p = add(p, p); e >>= 1
        return r

    def eq(p, r):
        return (p[0] * r[2] - r[0] * p[2]) % q == 0 \
            and (p[1] * r[2] - r[1] * p[2]) % q == 0

    try:
        a_pt = decode_point(pubkey)
        r_pt = decode_point(sig[:32])
        s = int.from_bytes(sig[32:], "little")
        if a_pt is None or r_pt is None or s >= 2 ** 252 + 27742317777372353535851937790883648493:
            return False
        by = 4 * pow(5, q - 2, q) % q
        b_pt = decode_point(by.to_bytes(32, "little"))
        h = int.from_bytes(hashlib.sha512(sig[:32] + pubkey + msg).digest(), "little")
        return eq(mul(ext(b_pt), s), add(ext(r_pt), mul(ext(a_pt), h)))
    except Exception:
        return False


def _pl_authenticated_prefix(records: list, cfg) -> int | None:
    """Number of leading records authenticated by signed checkpoints,
    or None = fail closed. records are chain-verified already."""
    hs, ed = cfg
    if hs is None and ed is None:
        return len(records)  # legacy unsigned mode, authorship UNKNOWN
    prefix = 0
    prev_sig = _PL_GENESIS       # HS256 checkpoint chain link
    prev_ck_hash = _PL_GENESIS   # Ed25519 checkpoint chain link
    for i, r in enumerate(records):
        if r.get("kind") != "checkpoint":
            continue
        root, count = r.get("root"), r.get("records")
        expected_root = _PL_GENESIS if i == 0 else records[i - 1]["hash"]
        if type(count) is not int or count != i or root != expected_root:
            return None  # stale / spliced / re-anchored checkpoint
        is_ed = r.get("sig_alg") == "ed25519" or (
            "signature" in r and "signer_key_id" in r)
        if is_ed:
            if ed is None:
                return None  # signed kind whose key is not configured
            kid = hashlib.sha256(ed).hexdigest()[:16]
            sig_hex = r.get("signature")
            try:
                sig = bytes.fromhex(sig_hex) if isinstance(sig_hex, str) else b""
            except ValueError:
                return None
            msg = (f"pl-checkpoint-ed25519/1\n{root}\n{count}\n"
                   f"{prev_ck_hash}\n{kid}").encode()
            if r.get("signer_key_id") != kid \
                    or r.get("prev_checkpoint") != prev_ck_hash \
                    or r.get("signed") is not True \
                    or not _ed25519_verify(ed, msg, sig):
                return None  # forged / wrong key / broken link
        elif isinstance(r.get("sig"), str) and r["sig"].startswith("HS256:"):
            if hs is None:
                return None
            msg = f"pl-checkpoint/1\n{root}\n{count}\n{prev_sig}".encode()
            want = "HS256:" + hmac.new(hs, msg, hashlib.sha256).hexdigest()
            if r.get("signed") is not True \
                    or not hmac.compare_digest(r["sig"], want):
                return None  # forged MAC / broken checkpoint chain
            prev_sig = r["sig"]
        else:
            return None  # unsigned checkpoint in signed mode
        prev_ck_hash = r["hash"]
        prefix = i  # records preceding this checkpoint are covered
    return prefix


def _build_pl_receipt_index(cfg=None) -> dict | None:
    """Index (claim_id, hash) pairs from a FULLY verified PL chain.

    Every record must (a) link prev_hash to its predecessor (GENESIS
    first) and (b) carry a hash that recomputes canonically from its
    own content. Any failure -> None: trust nothing, every gate stays
    UNKNOWN (fail closed, same as PL verify_chain). An empty ledger is
    not broken, it just resolves no receipts -> {}. In signed-checkpoint
    mode only the authenticated prefix is indexed (see above).
    """
    if cfg is None:
        cfg, cfg_err = _pl_checkpoint_config()
        if cfg_err is not None:
            return None
    try:
        raw = Path(PL_LEDGER_PATH).read_bytes()
    except OSError:
        return None
    if raw and not raw.endswith(b"\n"):
        return None  # torn tail: Rust read_strict refuses this shape
    try:
        lines = raw.decode("utf-8").splitlines()
    except UnicodeDecodeError:
        return None  # malformed PL is UNKNOWN, never a court crash
    records: list = []
    prev = _PL_GENESIS
    for line in lines:
        if not line.strip():
            continue
        r = _parse_pl_line(line)
        if r is None:
            return None
        if r.get("prev_hash") != prev:
            return None  # chain broken / shuffled: trust nothing
        h = r.get("hash")
        if not isinstance(h, str) or not h:
            return None
        try:
            recomputed = pl_record_hash(r)
        except (ValueError, UnicodeEncodeError):
            return None  # float / out-of-i64 / lone surrogate: not PL
        if recomputed != h:
            return None  # invented or mutated receipt: trust nothing
        records.append(r)
        prev = h
    prefix = _pl_authenticated_prefix(records, cfg)
    if prefix is None:
        return None
    idx: dict = {}
    for r in records[:prefix]:
        cid = r.get("claim_id") or r.get("id")
        if isinstance(cid, str) and cid:
            idx[(cid, r["hash"])] = True
    return idx


def _bind_entry(entry, receipts: dict | None) -> tuple:
    """Resolve one evidence entry against the proof ledger.

    Returns (status, bound). status is True|False|None; bound is True only
    when the entry carries a receipt whose (claim_id, evidence_hash) pair
    resolves in an intact proof ledger. Bare booleans, None, and malformed
    entries are unbound assertions -> (None, False).
    """
    if not isinstance(entry, dict) or receipts is None:
        return None, False
    status = entry.get("status")
    if type(status) is not bool:
        return None, False
    receipt = entry.get("receipt")
    if not isinstance(receipt, dict):
        return None, False
    cid = receipt.get("claim_id")
    h = receipt.get("evidence_hash")
    if not (isinstance(cid, str) and cid and isinstance(h, str) and h):
        return None, False
    if (cid, h) not in receipts:
        return None, False
    return status, True


def request_completion_review(claim_id: str, evidence: dict) -> dict:
    """
    What agents call instead of DECLARE_DONE. Returns RUNNING_ADVERSARIAL_GATE
    while gates are open, then the court's verdict. Never returns DONE.
    Evidence entries must bind to proof-ledger receipts (see derive_status).
    """
    result = derive_status(evidence, claim_id)
    open_gates = result["blocking"] + result["unknowns"]
    # GATE_COMPLETE iff ESTABLISHED. Early UNKNOWN paths (unfiled claim,
    # invalid classification, canon failure) have no open gates listed;
    # deriving state from open_gates alone labelled them GATE_COMPLETE
    # with verdict UNKNOWN (2026-12-29 lane C, reproduced + regression).
    complete = result["verdict"] == "ESTABLISHED" and not open_gates
    return {"claim_id": claim_id,
            "state": "GATE_COMPLETE" if complete
                     else "RUNNING_ADVERSARIAL_GATE",
            "complete": complete,
            "verdict": result["verdict"],
            "open_gates": open_gates,
            "detail": result}


def record_falsification(claim_id: str, attack_id: str, attacker: str,
                         method: str, observed_result: str,
                         severity: str, evidence: str = "",
                         status: str = "OPEN") -> dict:
    """Every important claim gets a falsification record. A successful attack
    becomes permanent institutional knowledge (I25)."""
    rec = {"claim_id": claim_id, "attack_id": attack_id, "attacker": attacker,
           "method": method, "observed_result": observed_result,
           "severity": severity, "evidence": evidence, "status": status,
           "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    # Chain into the tamper-evident log (war-001-c1). ALL appends go
    # through the locked chained path. There is deliberately NO unchained
    # fallback: a raw write after chain start breaks verify_chain
    # (unchained records are legal only before the chain starts), and it
    # bypasses the inter-process lock. If append_chained raises, the
    # exception propagates (fail-closed) rather than silently corrupting
    # the chain. (TOCTOU fix, wave-18.)
    import integrity as _integrity
    return _integrity.append_chained(FALSIFICATION_LEDGER, rec)


def falsifications(claim_id: str | None = None,
                   status: str | None = None) -> list[dict]:
    if not FALSIFICATION_LEDGER.exists():
        return []
    out = []
    for line in FALSIFICATION_LEDGER.read_text().splitlines():
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except Exception:
            continue
        if claim_id and r.get("claim_id") != claim_id:
            continue
        if status and r.get("status") != status:
            continue
        out.append(r)
    return out


if __name__ == "__main__":
    # The constitutional proof: there is no mark_done anywhere.
    import subprocess
    hits = subprocess.run(
        ["grep", "-rn", "mark_done", str(Path.home() / "workspace"),
         "--include=*.py"], capture_output=True, text=True).stdout.strip()
    print("mark_done occurrences:", "NONE — constitution holds" if not hits else hits)
    # Demo against an isolated claims file + proof ledger (never the real ones).
    import tempfile
    import inspect
    tmp = Path(tempfile.mkdtemp(prefix="court-demo-"))
    _snap = tmp / "canon-fixture"
    _snap.write_text("#!/bin/sh\necho '{\"canon_heads\":{\"demo\":\"local\"},"
                     "\"context_hash\":\"demo-local\","
                     "\"normative_basis_evidence\":[\"demo-fixture\"]}'\n")
    _snap.chmod(0o700)
    CANON_BIN = str(_snap); CANON_BIN_EXPLICIT = True
    os.environ["CANON_DIR"] = str(tmp)
    CLAIMS_PATH = tmp / "claims.jsonl"
    PL_LEDGER_PATH = tmp / "pl.jsonl"
    file_claim(Claim(
        claim_id="demo-001", subject="demo", actor="demo", version="1",
        scope="demo scope", statement="demo statement", classification=2,
        falsification_conditions=["demo-falsifiable"]))
    # A proof-ledger receipt the demo evidence can bind to, minted under
    # the canonical spec (an invented hash string no longer resolves).
    _demo_rec = {"claim_id": "demo-pl-claim", "prev_hash": "GENESIS",
                 "kind": "verification"}
    _demo_rec["hash"] = pl_record_hash(_demo_rec)
    PL_LEDGER_PATH.write_text(json.dumps(_demo_rec) + "\n")
    bound = {"status": True, "receipt": {"claim_id": "demo-pl-claim",
                                        "evidence_hash": _demo_rec["hash"]}}
    # Invented receipt (hash never derived from content) -> UNKNOWN.
    PL_LEDGER_PATH.write_text(json.dumps({
        "claim_id": "demo-pl-claim", "hash": "totally-made-up",
        "prev_hash": "GENESIS", "kind": "verification"}) + "\n")
    _forged = {"status": True, "receipt": {"claim_id": "demo-pl-claim",
                                           "evidence_hash": "totally-made-up"}}
    rf = request_completion_review(
        "demo-001", {g: _forged for g in REQUIRED_GATES[2]})
    print("invented PL receipt:", rf["state"], rf["verdict"])
    assert rf["verdict"] == "UNKNOWN" and rf["state"] != "GATE_COMPLETE"
    PL_LEDGER_PATH.write_text(json.dumps(_demo_rec) + "\n")
    # NC1 re-run: fabricated bare-True evidence -> UNKNOWN, never ESTABLISHED.
    fab = {g: True for g in REQUIRED_GATES[2]}
    r1 = request_completion_review("demo-001", fab)
    print("fabricated all-True:", r1["state"], r1["verdict"])
    assert r1["verdict"] == "UNKNOWN" and r1["state"] == "RUNNING_ADVERSARIAL_GATE"
    # Honest partial: two gates bound, rest missing -> UNKNOWN with unknowns.
    r2 = request_completion_review(
        "demo-001", {"contract": bound, "tests": bound})
    print("honest partial:", r2["verdict"], "unknowns:", r2["detail"]["unknowns"])
    assert r2["verdict"] == "UNKNOWN"
    # Full binding -> ESTABLISHED.
    r3 = request_completion_review(
        "demo-001", {g: bound for g in REQUIRED_GATES[2]})
    print("fully bound:", r3["state"], r3["verdict"])
    assert r3["verdict"] == "ESTABLISHED" and r3["state"] == "GATE_COMPLETE"
    # Classification smuggling is structurally impossible: no such parameter.
    print("derive_status signature:", inspect.signature(derive_status))
    assert "policy" not in inspect.signature(derive_status).parameters
    assert "classification" not in inspect.signature(derive_status).parameters
    r0 = request_completion_review("demo-unfiled", {})
    print("unfiled:", r0["state"], r0["verdict"], "complete:", r0["complete"])
    assert r0["verdict"] == "UNKNOWN" and r0["state"] != "GATE_COMPLETE" \
        and r0["complete"] is False
    print("court demo: all negative controls hold")
