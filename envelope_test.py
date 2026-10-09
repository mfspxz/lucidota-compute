"""
Cross-language envelope equivalence: compute/envelope.py (Python) vs
proof-ledger/rs/src/envelope.rs (Rust, the reference implementation).

Both directions must pass or the port has diverged:
  1. Python wrap -> Rust `pl envelope op=verify` accepts the chain.
  2. Rust `pl envelope op=wrap` -> Python envelope.verify accepts.
  3. Tamper in either language is rejected by the other.
  4. compute.ledger.record() emits a verifiable envelope per execution.

Run: python3 compute/envelope_test.py
"""
import json
import os
import subprocess
import sys
import tempfile

COMPUTE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, COMPUTE)
import envelope as E
from contracts import Execution
import ledger as ledger_mod

PL = "/home/hatch/workspace/proof-ledger/pl"


def sh(*args, input_text=None):
    return subprocess.run(args, input=input_text, capture_output=True, text=True)


def test_python_wrap_rust_verify():
    envs = []
    prev = E.GENESIS
    for i, status in enumerate(["claimed", "established", "authorized"]):
        e = E.wrap("luci", f"c{i}", status, {"kind": "assertion", "n": i},
                   prev_hash=prev, ts="2026-10-08T19:00:00Z")
        envs.append(e)
        prev = e["seal"]
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
        for e in envs:
            f.write(E.canonical(e) + "\n")
        path = f.name
    r = sh(PL, "envelope", "op=verify", f"file={path}")
    os.unlink(path)
    assert r.returncode == 0, f"rust rejected python chain: {r.stderr}"
    print("1. python wrap -> rust verify: OK")


def test_rust_wrap_python_verify():
    r = sh(PL, "envelope", "op=wrap", "actor=luci", "claim_id=c9",
           "status=established", "payload={\"kind\":\"assertion\"}")
    assert r.returncode == 0, f"pl wrap failed: {r.stderr}"
    env = json.loads(r.stdout)
    E.verify(env)  # raises on divergence
    print("2. rust wrap -> python verify: OK")


def test_cross_tamper_rejected():
    e = E.wrap("luci", "c1", "claimed", {"kind": "x"}, ts="2026-10-08T19:00:00Z")
    e["payload"]["kind"] = "y"
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
        f.write(E.canonical(e) + "\n")
        path = f.name
    r = sh(PL, "envelope", "op=verify", f"file={path}")
    os.unlink(path)
    assert r.returncode != 0, "rust accepted tampered python envelope"
    try:
        E.verify(e)
        raise AssertionError("python accepted tampered envelope")
    except E.EnvelopeError:
        pass
    print("3. cross-language tamper rejected: OK")


def test_ledger_record_emits_envelope():
    tmp = tempfile.mkdtemp()
    ledger_mod.LEDGER_PATH = os.path.join(tmp, "executions.jsonl")
    ledger_mod.ENVELOPES_PATH = os.path.join(tmp, "envelopes.jsonl")
    ex = Execution(execution_id="exec-test-1", source_id="test-source",
                   status="success",
                   request_hash=ledger_mod.request_hash_for("test-source", "exec-test-1"))
    rec = ledger_mod.record(ex)
    assert rec["execution_id"] == "exec-test-1"
    ok, detail = ledger_mod.verify_envelopes()
    assert ok, f"envelope chain broken: {detail}"
    envs = E.read_envelopes(ledger_mod.ENVELOPES_PATH)
    assert len(envs) == 1
    assert envs[0]["claim_id"] == "exec-test-1"
    assert envs[0]["status"] == "established"
    assert envs[0]["payload"]["execution_id"] == "exec-test-1"
    assert envs[0]["sig"].startswith("HS256:"), "envelope must carry authority sig"
    # error execution -> still established (observed fact); invalid -> claimed
    ex2 = Execution(execution_id="exec-test-2", source_id="test-source",
                    status="invalid",
                    request_hash=ledger_mod.request_hash_for("test-source", "exec-test-2"))
    ledger_mod.record(ex2)
    envs = E.read_envelopes(ledger_mod.ENVELOPES_PATH)
    assert envs[1]["status"] == "claimed", envs[1]["status"]
    ok, _ = ledger_mod.verify_envelopes()
    assert ok
    cov = ledger_mod.envelope_coverage()
    assert cov["executions"] == 2 and cov["envelopes"] == 2, cov
    print("4. ledger.record() envelope adoption: OK")


def test_missing_sig_rejected_both_directions():
    # RT-2026-10-08-ENV-1 negative control, cross-language: an envelope
    # with a valid seal+chain but no/invalid sig must be REJECTED by both
    # verifiers.
    e = E.wrap("mallory", "c1", "established", {"kind": "x"},
               ts="2026-10-08T19:57:03Z")
    unsigned = {k: v for k, v in e.items() if k != "sig"}
    # re-seal without sig (seal is unkeyed sha256 — attacker can do this)
    no_seal = {k: v for k, v in unsigned.items() if k != "seal"}
    unsigned["seal"] = E._sha(E.canonical(no_seal))
    try:
        E.verify(unsigned)
        raise AssertionError("python accepted unsigned envelope")
    except E.EnvelopeError as ex:
        assert "sig" in str(ex), ex
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
        f.write(E.canonical(unsigned) + "\n")
        path = f.name
    r = sh(PL, "envelope", "op=verify", f"file={path}")
    os.unlink(path)
    assert r.returncode != 0, "rust accepted unsigned envelope"
    assert "sig" in r.stderr, r.stderr
    # forged sig (wrong key) rejected by python too
    forged = dict(e)
    forged["sig"] = "HS256:" + "00" * 32
    try:
        E.verify(forged)
        raise AssertionError("python accepted forged sig")
    except E.EnvelopeError as ex:
        assert "sig mismatch" in str(ex), ex
    print("5. missing/forged sig rejected both directions: OK")


def _mint_unsigned(actor, claim_id, status, payload, prev_hash, ts):
    """Mint a legacy-shaped (pre-sig) envelope: valid seal+chain, no sig."""
    e = E.wrap(actor, claim_id, status, payload, prev_hash=prev_hash, ts=ts)
    unsigned = {k: v for k, v in e.items() if k != "sig"}
    no_seal = {k: v for k, v in unsigned.items() if k != "seal"}
    unsigned["seal"] = E._sha(E.canonical(no_seal))
    return unsigned


def _write_chain(path, envs):
    with open(path, "w") as f:
        for e in envs:
            f.write(E.canonical(e) + "\n")


def test_two_tier_mixed_chain():
    # RT-2026-10-08-TWOTIER-1: the production chain is MIXED — unsigned
    # envelopes interleave with signed ones (not a clean pre-sig prefix +
    # signed suffix). verify_envelopes() must verify the mixed chain with
    # per-envelope tiered strictness, and tampering in either tier must
    # be detected and reported honestly per tier.
    tmp = tempfile.mkdtemp()
    ledger_mod.LEDGER_PATH = os.path.join(tmp, "executions.jsonl")
    path = os.path.join(tmp, "envelopes.jsonl")
    ledger_mod.ENVELOPES_PATH = path
    envs, prev = [], E.GENESIS
    # 2 legacy + 2 signed + 1 legacy (interleaved, like production)
    for i in range(2):
        e = _mint_unsigned("luci", f"legacy-{i}", "established",
                           {"kind": "legacy", "n": i}, prev,
                           f"2026-10-08T18:0{i}:00Z")
        envs.append(e); prev = e["seal"]
    for i in range(2):
        e = E.wrap("luci", f"signed-{i}", "established",
                   {"kind": "signed", "n": i}, prev_hash=prev,
                   ts=f"2026-10-08T19:0{i}:00Z")
        envs.append(e); prev = e["seal"]
    e = _mint_unsigned("luci", "legacy-2", "established",
                       {"kind": "legacy", "n": 2}, prev,
                       "2026-10-08T19:30:00Z")
    envs.append(e)
    _write_chain(path, envs)
    ok, detail = ledger_mod.verify_envelopes()
    assert ok, f"mixed chain must verify: {detail}"
    assert "2 signed/authentic" in detail and "3 unsigned integrity-only" in detail, detail
    print("6. mixed two-tier chain verifies with honest tier counts: OK")
    # tamper a SIGNED envelope -> detected (authenticity tier)
    tampered = [dict(e) for e in envs]
    tampered[2]["payload"] = {"kind": "signed", "n": 999}
    _write_chain(path, tampered)
    ok, detail = ledger_mod.verify_envelopes()
    assert not ok, "tampered signed envelope must be detected"
    print("7. tamper in signed tier detected: OK")
    # tamper an UNSIGNED envelope -> detected, reported per its tier
    tampered = [dict(e) for e in envs]
    tampered[0]["payload"] = {"kind": "legacy", "n": 999}
    _write_chain(path, tampered)
    ok, detail = ledger_mod.verify_envelopes()
    assert not ok, "tampered unsigned envelope must be detected"
    assert "integrity tier" in detail, f"must report per tier, got: {detail}"
    print("8. tamper in unsigned tier detected, reported honestly per tier: OK")
    # break linkage with a VALID sig (re-signed by the authority key) ->
    # the linkage check itself must catch it, not the sig check
    tampered = [dict(e) for e in envs]
    t = tampered[3]
    t["prev_hash"] = "0" * 64
    nosig = {k: v for k, v in t.items() if k not in ("seal", "sig")}
    t["sig"] = E._sign(E.canonical(nosig), E._sig_key())
    no_seal = {k: v for k, v in t.items() if k != "seal"}
    t["seal"] = E._sha(E.canonical(no_seal))
    _write_chain(path, tampered)
    ok, detail = ledger_mod.verify_envelopes()
    assert not ok and "chain break" in detail, f"linkage break must be detected: {detail}"
    print("9. chain-linkage break detected (sig valid, linkage check catches it): OK")


def test_production_mixed_chain_tamper():
    # TWOTIER-1 on the REAL chain: copy production envelopes.jsonl to
    # /tmp (production itself is never mutated), tamper one envelope per
    # tier, verify detection.
    import shutil
    prod = "/home/hatch/workspace/compute/envelopes.jsonl"
    tmp = tempfile.mkdtemp()
    work = os.path.join(tmp, "envelopes.jsonl")
    ledger_mod.ENVELOPES_PATH = work
    shutil.copy(prod, work)
    ok, detail = ledger_mod.verify_envelopes()
    assert ok, f"production copy must verify before tampering: {detail}"
    envs = E.read_envelopes(work)
    si = next(i for i, e in enumerate(envs) if isinstance(e.get("sig"), str))
    ui = next(i for i, e in enumerate(envs) if not isinstance(e.get("sig"), str))
    # tamper a signed envelope
    shutil.copy(prod, work)
    envs = E.read_envelopes(work)
    envs[si]["payload"] = {"tampered": True}
    _write_chain(work, envs)
    ok, detail = ledger_mod.verify_envelopes()
    assert not ok, "tampered signed envelope on production chain must be detected"
    print("10. production chain: signed-tier tamper detected: OK")
    # tamper an unsigned envelope -> detected, honest tier reporting
    shutil.copy(prod, work)
    envs = E.read_envelopes(work)
    envs[ui]["payload"] = {"tampered": True}
    _write_chain(work, envs)
    ok, detail = ledger_mod.verify_envelopes()
    assert not ok, "tampered unsigned envelope on production chain must be detected"
    assert "integrity tier" in detail, f"must report per tier, got: {detail}"
    print("11. production chain: unsigned-tier tamper detected, honest tier report: OK")


def test_verify_chain_start_prev_anchoring():
    # The TWOTIER-1 primitive: verify_chain on a slice must anchor at the
    # given start_prev, not unconditionally at GENESIS.
    prev = E.GENESIS
    e0 = E.wrap("luci", "c0", "established", {"n": 0}, prev_hash=prev,
                ts="2026-10-08T18:00:00Z")
    e1 = E.wrap("luci", "c1", "established", {"n": 1}, prev_hash=e0["seal"],
                ts="2026-10-08T19:00:00Z")
    sl = [e1]
    try:
        E.verify_chain(sl)  # GENESIS default: must FAIL (the old bug shape)
        raise AssertionError("unanchored slice verified — anchoring broken")
    except E.EnvelopeError:
        pass
    E.verify_chain(sl, start_prev=e0["seal"])  # anchored: must PASS
    E.verify_chain([e0, e1])  # default GENESIS still works for full chains
    print("12. verify_chain start_prev anchoring: OK")


def test_ximpl2_i64_interop_pin():
    # XIMPL-2: integers outside [-2^63, 2^63-1] are rejected fail-closed
    # (the Rust reference cannot represent them; PL-REQ-019).
    for bad in (2**63, 2**64 - 1, 2**64, 10**100, -(2**63) - 1):
        try:
            E.canonical({"n": bad})
        except E.EnvelopeError:
            pass
        else:
            raise AssertionError(f"out-of-i64-range int accepted: {bad}")
        # nested positions too
        try:
            E.canonical({"a": [{"b": bad}]})
        except E.EnvelopeError:
            pass
        else:
            raise AssertionError(f"nested out-of-i64-range int accepted: {bad}")
    # boundaries accepted; bools are not ints
    for good in (2**63 - 1, -(2**63), 0, True, False):
        E.canonical({"n": good})
    print("13. XIMPL-2 i64 interop pin (incl. nested, bool exclusion): OK")


def test_ximpl1_utf8_raw_parity():
    # XIMPL-1: non-ASCII canonicalizes to raw UTF-8, byte-identical to Rust.
    c = E.canonical({"name": "café", "text": "日本語🎃"})
    assert "café".encode("utf-8").decode("utf-8") in c
    assert "\\u" not in c, f"escaped non-ASCII leaked: {c!r}"
    print("14. XIMPL-1 UTF-8 raw parity (no \\\\uXXXX escapes): OK")


if __name__ == "__main__":
    test_python_wrap_rust_verify()
    test_rust_wrap_python_verify()
    test_cross_tamper_rejected()
    test_ledger_record_emits_envelope()
    test_missing_sig_rejected_both_directions()
    test_two_tier_mixed_chain()
    test_production_mixed_chain_tamper()
    test_verify_chain_start_prev_anchoring()
    test_ximpl2_i64_interop_pin()
    test_ximpl1_utf8_raw_parity()
    print("envelope interop: ALL OK")
