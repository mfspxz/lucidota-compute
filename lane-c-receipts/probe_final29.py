#!/usr/bin/env python3
"""Final29 integration probe (2026-12-25, no firing).
Batch: final usable15 = 9 new ledger slots (queued8 C2-R165/166/167/168/277,
C7-R037, C3-R201, C7-R201 + TRACE LUC-NIM-1000-0048 -> C5-R286, mapping
rechecked via job-mapping/calls/manifest/ledger) + 6 keep (round2
410/416/428/544/546/548 -> C1-R155/158/181/167/168/169, already integrated).
Plus BUILD LUC-NIM-1000-0339 -> C6-R042 error blocker-receipt, plus 19
remaining adjudicated-not-integrated custody/ontology/Louisiana/factory
slots -> integrated-blocker-receipt with exact prerequisites preserved
verbatim. Blocker-receipt is NOT capability/angle closure: every
prerequisite below remains open. Usable prose audits verdict UNKNOWN, no
candidate_patch/executed harness; TRACE PROPOSAL claims PROVEN3 citations
verified but test_vectors unexecuted. BUILD 600s deadline repeat.
Usage: probe_final29.py [--self-test]
"""
import csv, hashlib, json, re, subprocess, sys
from collections import Counter
from pathlib import Path
W = Path.home() / "workspace"
BASE = W / "nim-2000-2026-12-24"
THIRD = W / "nim-third-1000-2026-12-24"
T = {
 "C1-R098": {
  "adjudication": "UNKNOWN",
  "anchor": "",
  "anchor_file": "litebox-organelle-host/receipts/ledger.jsonl",
  "angle": "reverify+fix",
  "blocker": "custody: owner UNKNOWN in registry; litebox-organelle-host/receipts/ledger.jsonl has no 2026-10-27 live-run receipt (grep 0) and that repo is lane2; prerequisite: identify owner + recover/hash-pin 2026-10-27 receipt",
  "content_sha256": "",
  "cycle": 1,
  "kind": "custody",
  "model_requested": "qwen/qwen4-35b-a3b",
  "owner": "UNKNOWN (not recorded in prior registry)",
  "pre_status": "adjudicated-not-integrated",
  "row": 98,
  "source_job": "round2:308"
 },
 "C1-R171": {
  "adjudication": "PROVEN",
  "anchor": "Client (C-25)",
  "anchor_file": "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/ontology.rs",
  "angle": "reverify+fix",
  "blocker": "custody: source only in aggravated-98-wave2/louisiana-recovered (not git; staging-only, no merge decision); tests verified 2026-12-24 workflow2 31/31 + counterexamples 15/15; prerequisite: canonical tree + git custody decision",
  "content_sha256": "",
  "cycle": 1,
  "kind": "custody",
  "model_requested": "qwen/qwen4-35b-a3b",
  "owner": "luci2ota-layer2",
  "pre_status": "adjudicated-not-integrated",
  "row": 171,
  "source_job": "round2:252"
 },
 "C1-R172": {
  "adjudication": "UNKNOWN",
  "anchor": "Client (C-25)",
  "anchor_file": "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/ontology.rs",
  "angle": "reverify+fix",
  "blocker": "custody/fixtures: migration tests 1/3, 2 NotFound - receipts/before-typed-dag/workflows + workflows/ originals absent (empty dirs in OPERATION-LOUISIANA); prerequisite: recover 7 preserved v1 originals + migrated v2 files, do not fabricate",
  "content_sha256": "",
  "cycle": 1,
  "kind": "custody",
  "model_requested": "qwen/qwen4-35b-a3b",
  "owner": "luci2ota-layer2",
  "pre_status": "adjudicated-not-integrated",
  "row": 172,
  "source_job": "round2:254"
 },
 "C1-R173": {
  "adjudication": "UNKNOWN",
  "anchor": "Client (C-25)",
  "anchor_file": "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/ontology.rs",
  "angle": "reverify+fix",
  "blocker": "operator gate (ontology): ontology.rs labels client ring C-25 vs ratified C-25=Cypher/CO-25=client; Zack decision required, lane must not rename; also non-git recovered tree custody",
  "content_sha256": "",
  "cycle": 1,
  "kind": "custody",
  "model_requested": "qwen/qwen4-35b-a3b",
  "owner": "luci2ota-layer2",
  "pre_status": "adjudicated-not-integrated",
  "row": 173,
  "source_job": "round2:256"
 },
 "C1-R193": {
  "adjudication": "UNKNOWN",
  "anchor": "Client (C-25)",
  "anchor_file": "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/ontology.rs",
  "angle": "reverify+fix",
  "blocker": "custody: source only in aggravated-98-wave2/louisiana-recovered (not git); layer3 lib tests verified 6/6 2026-12-24; prerequisite: canonical tree + git custody decision",
  "content_sha256": "",
  "cycle": 1,
  "kind": "custody",
  "model_requested": "qwen/qwen4-35b-a3b",
  "owner": "luci2ota-layer3",
  "pre_status": "adjudicated-not-integrated",
  "row": 193,
  "source_job": "round2:268"
 },
 "C1-R261": {
  "adjudication": "DISPROVEN",
  "anchor": "",
  "anchor_file": "factory-takeover-2026-11-24/evidence-w23-24/stage164/INTEGRATION-RECEIPT-nim296.md",
  "angle": "reverify+fix",
  "blocker": "rollback-only snapshot DISPROVEN as current source; receipt factory-takeover-2026-11-24/evidence-w23-24/stage164/INTEGRATION-RECEIPT-nim296.md hash-pinned; factory-takeover not git - prerequisite: custody/git decision or retire rows",
  "content_sha256": "",
  "cycle": 1,
  "kind": "custody",
  "model_requested": "qwen/qwen4-35b-a3b",
  "owner": "factory-takeover/evidence-w23-24/stage164",
  "pre_status": "adjudicated-not-integrated",
  "row": 261,
  "source_job": "round2:146"
 },
 "C1-R262": {
  "adjudication": "DISPROVEN",
  "anchor": "",
  "anchor_file": "factory-takeover-2026-11-24/evidence-w23-24/stage164/INTEGRATION-RECEIPT-nim296.md",
  "angle": "reverify+fix",
  "blocker": "rollback-only snapshot DISPROVEN as current source; receipt factory-takeover-2026-11-24/evidence-w23-24/stage164/INTEGRATION-RECEIPT-nim296.md hash-pinned; factory-takeover not git - prerequisite: custody/git decision or retire rows",
  "content_sha256": "",
  "cycle": 1,
  "kind": "custody",
  "model_requested": "qwen/qwen4-35b-a3b",
  "owner": "factory-takeover/evidence-w23-24/stage164",
  "pre_status": "adjudicated-not-integrated",
  "row": 262,
  "source_job": "round2:148"
 },
 "C1-R263": {
  "adjudication": "DISPROVEN",
  "anchor": "",
  "anchor_file": "factory-takeover-2026-11-24/evidence-w23-24/stage164/INTEGRATION-RECEIPT-nim296.md",
  "angle": "reverify+fix",
  "blocker": "rollback-only snapshot DISPROVEN as current source; receipt factory-takeover-2026-11-24/evidence-w23-24/stage164/INTEGRATION-RECEIPT-nim296.md hash-pinned; factory-takeover not git - prerequisite: custody/git decision or retire rows",
  "content_sha256": "",
  "cycle": 1,
  "kind": "custody",
  "model_requested": "qwen/qwen4-35b-a3b",
  "owner": "factory-takeover/evidence-w23-24/stage164",
  "pre_status": "adjudicated-not-integrated",
  "row": 263,
  "source_job": "round2:150"
 },
 "C1-R264": {
  "adjudication": "DISPROVEN",
  "anchor": "",
  "anchor_file": "factory-takeover-2026-11-24/evidence-w23-24/stage164/INTEGRATION-RECEIPT-nim296.md",
  "angle": "reverify+fix",
  "blocker": "rollback-only snapshot DISPROVEN as current source; receipt factory-takeover-2026-11-24/evidence-w23-24/stage164/INTEGRATION-RECEIPT-nim296.md hash-pinned; factory-takeover not git - prerequisite: custody/git decision or retire rows",
  "content_sha256": "",
  "cycle": 1,
  "kind": "custody",
  "model_requested": "qwen/qwen4-35b-a3b",
  "owner": "factory-takeover/evidence-w23-24/stage164",
  "pre_status": "adjudicated-not-integrated",
  "row": 264,
  "source_job": "round2:152"
 },
 "C1-R265": {
  "adjudication": "DISPROVEN",
  "anchor": "",
  "anchor_file": "factory-takeover-2026-11-24/evidence-w23-24/stage164/INTEGRATION-RECEIPT-nim296.md",
  "angle": "reverify+fix",
  "blocker": "rollback-only snapshot DISPROVEN as current source; receipt factory-takeover-2026-11-24/evidence-w23-24/stage164/INTEGRATION-RECEIPT-nim296.md hash-pinned; factory-takeover not git - prerequisite: custody/git decision or retire rows",
  "content_sha256": "",
  "cycle": 1,
  "kind": "custody",
  "model_requested": "qwen/qwen4-35b-a3b",
  "owner": "factory-takeover/evidence-w23-24/stage164",
  "pre_status": "adjudicated-not-integrated",
  "row": 265,
  "source_job": "round2:154"
 },
 "C2-R165": {
  "adjudication": "UNKNOWN",
  "anchor": "seccompiler",
  "anchor_file": "filtertest/src/main.rs",
  "angle": "adversarial/break",
  "blocker": "adversarial/break UNKNOWN: model prose audit verdict UNKNOWN, no candidate_patch/executed harness; exact prerequisite: land/run seccomp denial+restart probe in filtertest proving disallowed syscall death (SeccompAction::KillProcess), write/exit_group success under filter, and identical re-execution after SIGKILL/restart",
  "content_sha256": "fd6352ec4c0d01809c43a374730cc783e0aef583d10496bc8dc48850f1053cf1",
  "cycle": 2,
  "kind": "usable-round2",
  "model_requested": "nvidia/nemotron-3.5-super-vl-120b-a12b",
  "owner": "filtertest",
  "pre_status": "queued-existing",
  "row": 165,
  "source_job": "round2:541"
 },
 "C2-R166": {
  "adjudication": "UNKNOWN",
  "anchor": "proptest",
  "anchor_file": "pouw-mesh/rs/src/property.rs",
  "angle": "adversarial/break",
  "blocker": "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN); adversarial/break UNKNOWN: model prose audit, no executed harness; exact prerequisite: proptest confirmed dev-dependencies-only, adversarial/malformed strategies executed, and reachable production consumer of Ledger/MerkleTree proven",
  "content_sha256": "abb6d8c254720a1a7b6e87fd2161645eb3134d139501253a55e4a287486073cb",
  "cycle": 2,
  "kind": "usable-round2",
  "model_requested": "nvidia/nemotron-3.5-super-vl-120b-a12b",
  "owner": "pouw-mesh/rs",
  "pre_status": "queued-existing",
  "row": 166,
  "source_job": "round2:543"
 },
 "C2-R167": {
  "adjudication": "UNKNOWN",
  "anchor": "fn main",
  "anchor_file": "rust-audit/rs/src/bin/enrich-graphs-rs.rs",
  "angle": "adversarial/break",
  "blocker": "adversarial/break UNKNOWN: model prose audit verdict UNKNOWN, no candidate_patch/executed harness; exact prerequisite: executed enrich-graphs-rs binary run under overridden HOME fixture asserting outputs, idempotent merge with existing node status preserved, failure atomicity, restart/SIGKILL evidence, and reachable production consumer",
  "content_sha256": "dc08d71db489636f9e5b943bf1e5a2199a2333325ba802d07248f2679c868da3",
  "cycle": 2,
  "kind": "usable-round2",
  "model_requested": "nvidia/nemotron-3.5-super-vl-120b-a12b",
  "owner": "rust-audit/rs",
  "pre_status": "queued-existing",
  "row": 167,
  "source_job": "round2:545"
 },
 "C2-R168": {
  "adjudication": "UNKNOWN",
  "anchor": "ContextScanner",
  "anchor_file": "panopticon/round3-scratch/subcanopy-guard/src/subcanopy_guard/scanner.py",
  "angle": "adversarial/break",
  "blocker": "Zack licence/adoption decision for foreign vendored AGPL-3.0 subcanopy-guard; do not vendor-merge; adversarial/break UNKNOWN: model prose audit, nothing executed at HEAD; exact prerequisite: licence decision first, then executed ContextScanner.scan + cli.py consumer tests proving blocking at severity >= block_severity with positive/negative/malformed/restart cases",
  "content_sha256": "ad16b62324e54e7d2242009d378cac2dc197eeae1211c3617ca8116b6a12acd6",
  "cycle": 2,
  "kind": "usable-round2",
  "model_requested": "nvidia/nemotron-3.5-super-vl-120b-a12b",
  "owner": "panopticon/round3-scratch/subcanopy-guard (foreign vendored clone, \u00a9 Victor, AGPL-3.0-or-later)",
  "pre_status": "queued-existing",
  "row": 168,
  "source_job": "round2:547"
 },
 "C2-R171": {
  "adjudication": "PROVEN",
  "anchor": "Client (C-25)",
  "anchor_file": "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/ontology.rs",
  "angle": "adversarial/break",
  "blocker": "custody: source only in aggravated-98-wave2/louisiana-recovered (not git; staging-only, no merge decision); tests verified 2026-12-24 workflow2 31/31 + counterexamples 15/15; prerequisite: canonical tree + git custody decision",
  "content_sha256": "",
  "cycle": 2,
  "kind": "custody",
  "model_requested": "qwen/qwen4-35b-a3b",
  "owner": "luci2ota-layer2",
  "pre_status": "adjudicated-not-integrated",
  "row": 171,
  "source_job": "round2:253"
 },
 "C2-R172": {
  "adjudication": "UNKNOWN",
  "anchor": "Client (C-25)",
  "anchor_file": "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/ontology.rs",
  "angle": "adversarial/break",
  "blocker": "custody/fixtures: migration tests 1/3, 2 NotFound - receipts/before-typed-dag/workflows + workflows/ originals absent (empty dirs in OPERATION-LOUISIANA); prerequisite: recover 7 preserved v1 originals + migrated v2 files, do not fabricate",
  "content_sha256": "",
  "cycle": 2,
  "kind": "custody",
  "model_requested": "qwen/qwen4-35b-a3b",
  "owner": "luci2ota-layer2",
  "pre_status": "adjudicated-not-integrated",
  "row": 172,
  "source_job": "round2:255"
 },
 "C2-R173": {
  "adjudication": "UNKNOWN",
  "anchor": "Client (C-25)",
  "anchor_file": "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/ontology.rs",
  "angle": "adversarial/break",
  "blocker": "operator gate (ontology): ontology.rs labels client ring C-25 vs ratified C-25=Cypher/CO-25=client; Zack decision required, lane must not rename; also non-git recovered tree custody",
  "content_sha256": "",
  "cycle": 2,
  "kind": "custody",
  "model_requested": "qwen/qwen4-35b-a3b",
  "owner": "luci2ota-layer2",
  "pre_status": "adjudicated-not-integrated",
  "row": 173,
  "source_job": "round2:257"
 },
 "C2-R193": {
  "adjudication": "UNKNOWN",
  "anchor": "Client (C-25)",
  "anchor_file": "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/ontology.rs",
  "angle": "adversarial/break",
  "blocker": "custody: source only in aggravated-98-wave2/louisiana-recovered (not git); layer3 lib tests verified 6/6 2026-12-24; prerequisite: canonical tree + git custody decision",
  "content_sha256": "",
  "cycle": 2,
  "kind": "custody",
  "model_requested": "qwen/qwen4-35b-a3b",
  "owner": "luci2ota-layer3",
  "pre_status": "adjudicated-not-integrated",
  "row": 193,
  "source_job": "round2:269"
 },
 "C2-R261": {
  "adjudication": "DISPROVEN",
  "anchor": "",
  "anchor_file": "factory-takeover-2026-11-24/evidence-w23-24/stage164/INTEGRATION-RECEIPT-nim296.md",
  "angle": "adversarial/break",
  "blocker": "rollback-only snapshot DISPROVEN as current source; receipt factory-takeover-2026-11-24/evidence-w23-24/stage164/INTEGRATION-RECEIPT-nim296.md hash-pinned; factory-takeover not git - prerequisite: custody/git decision or retire rows",
  "content_sha256": "",
  "cycle": 2,
  "kind": "custody",
  "model_requested": "qwen/qwen4-35b-a3b",
  "owner": "factory-takeover/evidence-w23-24/stage164",
  "pre_status": "adjudicated-not-integrated",
  "row": 261,
  "source_job": "round2:147"
 },
 "C2-R262": {
  "adjudication": "DISPROVEN",
  "anchor": "",
  "anchor_file": "factory-takeover-2026-11-24/evidence-w23-24/stage164/INTEGRATION-RECEIPT-nim296.md",
  "angle": "adversarial/break",
  "blocker": "rollback-only snapshot DISPROVEN as current source; receipt factory-takeover-2026-11-24/evidence-w23-24/stage164/INTEGRATION-RECEIPT-nim296.md hash-pinned; factory-takeover not git - prerequisite: custody/git decision or retire rows",
  "content_sha256": "",
  "cycle": 2,
  "kind": "custody",
  "model_requested": "qwen/qwen4-35b-a3b",
  "owner": "factory-takeover/evidence-w23-24/stage164",
  "pre_status": "adjudicated-not-integrated",
  "row": 262,
  "source_job": "round2:149"
 },
 "C2-R263": {
  "adjudication": "DISPROVEN",
  "anchor": "",
  "anchor_file": "factory-takeover-2026-11-24/evidence-w23-24/stage164/INTEGRATION-RECEIPT-nim296.md",
  "angle": "adversarial/break",
  "blocker": "rollback-only snapshot DISPROVEN as current source; receipt factory-takeover-2026-11-24/evidence-w23-24/stage164/INTEGRATION-RECEIPT-nim296.md hash-pinned; factory-takeover not git - prerequisite: custody/git decision or retire rows",
  "content_sha256": "",
  "cycle": 2,
  "kind": "custody",
  "model_requested": "qwen/qwen4-35b-a3b",
  "owner": "factory-takeover/evidence-w23-24/stage164",
  "pre_status": "adjudicated-not-integrated",
  "row": 263,
  "source_job": "round2:151"
 },
 "C2-R264": {
  "adjudication": "DISPROVEN",
  "anchor": "",
  "anchor_file": "factory-takeover-2026-11-24/evidence-w23-24/stage164/INTEGRATION-RECEIPT-nim296.md",
  "angle": "adversarial/break",
  "blocker": "rollback-only snapshot DISPROVEN as current source; receipt factory-takeover-2026-11-24/evidence-w23-24/stage164/INTEGRATION-RECEIPT-nim296.md hash-pinned; factory-takeover not git - prerequisite: custody/git decision or retire rows",
  "content_sha256": "",
  "cycle": 2,
  "kind": "custody",
  "model_requested": "qwen/qwen4-35b-a3b",
  "owner": "factory-takeover/evidence-w23-24/stage164",
  "pre_status": "adjudicated-not-integrated",
  "row": 264,
  "source_job": "round2:153"
 },
 "C2-R265": {
  "adjudication": "DISPROVEN",
  "anchor": "",
  "anchor_file": "factory-takeover-2026-11-24/evidence-w23-24/stage164/INTEGRATION-RECEIPT-nim296.md",
  "angle": "adversarial/break",
  "blocker": "rollback-only snapshot DISPROVEN as current source; receipt factory-takeover-2026-11-24/evidence-w23-24/stage164/INTEGRATION-RECEIPT-nim296.md hash-pinned; factory-takeover not git - prerequisite: custody/git decision or retire rows",
  "content_sha256": "",
  "cycle": 2,
  "kind": "custody",
  "model_requested": "qwen/qwen4-35b-a3b",
  "owner": "factory-takeover/evidence-w23-24/stage164",
  "pre_status": "adjudicated-not-integrated",
  "row": 265,
  "source_job": "round2:155"
 },
 "C2-R277": {
  "adjudication": "UNKNOWN",
  "anchor": "sha256_file",
  "anchor_file": "factory-takeover-2026-11-24/scratch-verify-wave4-s1718/verify_all.py",
  "angle": "adversarial/break",
  "blocker": "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified; adversarial/break UNKNOWN: model prose audit, no executed harness; exact prerequisite: executed verify_all.py fixtures proving typed Lease per-field mismatch errors, occurrence-key replay suppression returning original operation id, and progress.txt tmp+rename crash-resume with sha-verified staged outputs, via reachable production consumer",
  "content_sha256": "234298c7bb3c79ad27c4f3ee36613e5c73b1e92500224f326cd82f3042d7d48a",
  "cycle": 2,
  "kind": "usable-round2",
  "model_requested": "nvidia/nemotron-3.5-super-vl-120b-a12b",
  "owner": "factory-takeover/scratch-verify-wave4-s1718",
  "pre_status": "queued-existing",
  "row": 277,
  "source_job": "round2:619"
 },
 "C3-R201": {
  "adjudication": "UNKNOWN",
  "anchor": "",
  "anchor_file": "full-send/projects/krampus-chimney/chimney-etl/ingest-bin",
  "angle": "wire-consumer",
  "blocker": "recover + hash-pin canonical owner source tree (top-level absent bounded; copies elsewhere identity unadjudicated); wire-consumer UNKNOWN: model prose audit (null-sanitized prompt, 2059 U+0000 removed), no production consumer/receipt evidence at HEAD; exact prerequisite: reachable production consumer outside chimney/tests invoking chimney CLI/ingest-bin/ingest-etl with per-invocation receipt incl denials",
  "content_sha256": "e25afc7b0f5a819ac43ce8686bee1567ad2ca77aaf76318129da65e24e1d6260",
  "cycle": 3,
  "kind": "usable-generated",
  "model_requested": "nvidia/nemotron-3.5-super-vl-120b-a12b",
  "owner": "chimney-etl",
  "pre_status": "queued-generated",
  "row": 201,
  "source_job": "GEN-C3-R201"
 },
 "C5-R286": {
  "adjudication": "UNKNOWN",
  "anchor": "enforce_permissions",
  "anchor_file": "organelles/crates/guardwire-graph/src/bin/dispatcher.rs",
  "angle": "trace/transport-equivalence",
  "blocker": "per-row acceptance suite + wired consumer beyond source presence; trace/transport-equivalence UNKNOWN: model PROPOSAL claims PROVEN3, candidate_patch absent, test_vectors unexecuted (independent_oracle null) \u2014 citations verified, angle not executed; exact prerequisite: executed dispatcher production-posture trace proving enforce_permissions=false denied, execution_boundary missing/zero denied, valid posture succeeds (prior finish=length error superseded by usable refire LUC-NIM-1000-0048)",
  "content_sha256": "6d4a80a805c9e03bb57d77c843aa6a2d59092f2fb45e693626b37d2b6624bccc",
  "cycle": 5,
  "kind": "usable-trace",
  "model_requested": "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning",
  "owner": "guardwire-graph",
  "pre_status": "adjudicated-not-integrated",
  "row": 286,
  "source_job": "LUC-NIM-1000-0048"
 },
 "C6-R042": {
  "adjudication": "UNKNOWN",
  "anchor": "",
  "anchor_file": "proof-ledger/rs/src/ledger.rs",
  "angle": "build/negative-control-mutation",
  "blocker": "exact prerequisite: shorter prompt and/or different model before any refire \u2014 BUILD LUC-NIM-1000-0339 total deadline 600s exceeded repeat (602.781s, nvidia/nemotron-3.5-super-vl-120b-a12b, content_chars=0, no usable content); build/negative-control-mutation UNKNOWN, not established; WIRE dependent proceeds source-bound",
  "content_sha256": "",
  "cycle": 6,
  "kind": "build-error",
  "model_requested": "nvidia/nemotron-3.5-super-vl-120b-a12b",
  "owner": "proof-ledger",
  "pre_status": "adjudicated-not-integrated",
  "row": 42,
  "source_job": "LUC-NIM-1000-0339"
 },
 "C7-R037": {
  "adjudication": "UNKNOWN",
  "anchor": "organelle",
  "anchor_file": "organelles/crates/ref-truth-store/src/lib.rs",
  "angle": "production-E2E",
  "blocker": "per-row acceptance suite + wired consumer beyond source presence; production-E2E UNKNOWN: model prose audit verdict UNKNOWN, no executed test receipt or production consumer in prompt; exact prerequisite: land/run production E2E harness proving ref-truth-store organelle() 2-char codon ops-via-handle through a reachable production consumer with receipt incl denials",
  "content_sha256": "e4f45e389cb447afada0e3ab0b95c5ba388019704e455b5c981e5d3e65fab947",
  "cycle": 7,
  "kind": "usable-round2",
  "model_requested": "nvidia/nemotron-3.5-super-vl-120b-a12b",
  "owner": "organelles (ref-*)",
  "pre_status": "queued-existing",
  "row": 37,
  "source_job": "round2:705"
 },
 "C7-R201": {
  "adjudication": "UNKNOWN",
  "anchor": "",
  "anchor_file": "full-send/projects/krampus-chimney/chimney-etl/ingest-bin",
  "angle": "production-E2E",
  "blocker": "recover + hash-pin canonical owner source tree (top-level absent bounded; copies elsewhere identity unadjudicated); production-E2E UNKNOWN: model prose audit (null-sanitized prompt, 2059 U+0000 removed), real-vs-theatre UNKNOWN at HEAD; exact prerequisite: executed production E2E with real-shaped corpus-inputs, durable ETL store write, read-back through production consumer, restart/SIGKILL+replay evidence",
  "content_sha256": "a99fa4eab9d24e6a344923f7ef32d0a8cc00477fe15e4a2de7d85ac27421be5d",
  "cycle": 7,
  "kind": "usable-generated",
  "model_requested": "nvidia/nemotron-3.5-super-vl-120b-a12b",
  "owner": "chimney-etl",
  "pre_status": "queued-generated",
  "row": 201,
  "source_job": "GEN-C7-R201"
 }
}
KEEP6 = {"C1-R155": "round2:410", "C1-R158": "round2:416", "C1-R167": "round2:544", "C1-R168": "round2:546", "C1-R169": "round2:548", "C1-R181": "round2:428"}
def load():
    led = {r["call_id"]: r for r in csv.DictReader(open(BASE/"integration-ledger.csv"))}
    jm = {r["job"]: r for r in csv.DictReader(open(BASE/"job-mapping.csv"))}
    r2 = {json.loads(l)["id"]: json.loads(l) for l in open(W/"round2-prompt-pack/quarantine/results.jsonl")}
    gen = {json.loads(l)["id"]: json.loads(l) for l in open(BASE/"generated-quarantine/results.jsonl")}
    third = {json.loads(l)["id"]: json.loads(l) for l in open(THIRD/"quarantine/results.jsonl")}
    return led, jm, r2, gen, third
def check(row_override=None, blocker_override=None):
    errs, checks = [], 0
    led, jm, r2, gen, third = load()
    checks += 4
    if len(T) != 29: errs.append(f"table={len(T)} != 29")
    if Counter(v["kind"] for v in T.values()) != Counter({"usable-round2":6,"usable-generated":2,"usable-trace":1,"build-error":1,"custody":19}):
        errs.append(f"kind split {Counter(v['kind'] for v in T.values())}")
    if Counter(v["adjudication"] for v in T.values()) != Counter({"UNKNOWN":17,"PROVEN":2,"DISPROVEN":10}):
        errs.append(f"adjudication split {Counter(v['adjudication'] for v in T.values())}")
    noninteg = {c for c,r in led.items() if not r["status"].startswith("integrated")}
    checks += 1
    if noninteg and noninteg != set(T): errs.append(f"non-integrated {sorted(noninteg)} != final29 table")
    # usable15 accounting: 6 keep already integrated + usable checkpoints
    for cid, job in KEEP6.items():
        q = r2[int(job.split(":")[1])]; checks += 3
        if led[cid]["source_job"] != job or not led[cid]["status"].startswith("integrated"):
            errs.append(f"{cid} keep6 binding/status")
        if not (q["usable"] and q["status"]=="ok" and q["finish_reason"]=="stop"):
            errs.append(f"{cid} {job} not usable")
        if jm[job]["row"] != str(led[cid]["row"]) or jm[job]["cycle"] != str(led[cid]["cycle"]):
            errs.append(f"{cid} {job} job-mapping mismatch")
    for cid, v in sorted(T.items()):
        r = led.get(cid); checks += 1
        if not r: errs.append(f"{cid} missing ledger"); continue
        row = row_override if (row_override and cid==sorted(T)[0]) else v["row"]
        blocker = blocker_override if (blocker_override and cid==sorted(T)[0]) else v["blocker"]
        for nm, ok in [("row", int(r["row"])==row), ("cycle", int(r["cycle"])==v["cycle"]),
                       ("angle", r["angle"]==v["angle"]), ("owner", r["owner"]==v["owner"]),
                       ("source_job", r["source_job"]==v["source_job"]),
                       ("blocker nonempty", bool(blocker.strip()))]:
            checks += 1
            if not ok: errs.append(f"{cid} binding {nm}")
        # pre-state or final state, never anything else; final needs artifact+test+commit+exact blocker
        checks += 2
        if r["status"] == "integrated-blocker-receipt":
            if not (r["integration_artifact"].strip() and r["test_result"].strip() and r["commit"].strip()):
                errs.append(f"{cid} blocker-receipt missing artifact/test/commit")
            if r["blocker"] != blocker: errs.append(f"{cid} final blocker != exact prerequisite pinned")
            if r["adjudication"] != v["adjudication"]: errs.append(f"{cid} final adjudication mismatch")
        elif r["status"] != v["pre_status"]:
            errs.append(f"{cid} unexpected status {r['status']} (pre {v['pre_status']})")
        if v["kind"] == "custody" and r["blocker"] != blocker:
            errs.append(f"{cid} custody prerequisite not preserved verbatim")
        # anchor presence (file exists; string present when pinned)
        p = W / v["anchor_file"]; checks += 1
        if not p.exists(): errs.append(f"{cid} anchor file missing {v['anchor_file']}")
        elif v["anchor"] and v["anchor"] not in p.read_text(errors="ignore"):
            errs.append(f"{cid} anchor {v['anchor']!r} missing in {v['anchor_file']}")
        job = v["source_job"]
        if v["kind"] == "usable-round2":
            q = r2[int(job.split(":")[1])]; checks += 5
            if not (q["usable"] and q["status"]=="ok" and q["finish_reason"]=="stop"): errs.append(f"{cid} not usable")
            if hashlib.sha256(q["content"].encode()).hexdigest() != v["content_sha256"]: errs.append(f"{cid} content sha pin")
            if not re.search(r"VERDICT\W{0,30}UNKNOWN", q["content"], re.I): errs.append(f"{cid} verdict not UNKNOWN")
            if q["model_requested"] != v["model_requested"]: errs.append(f"{cid} model pin")
            if jm[job]["row"] != str(row) or jm[job]["cycle"] != str(v["cycle"]): errs.append(f"{cid} job-mapping row/cycle")
            for dest in q["destination"].split(";"):
                if dest.startswith("Row "): continue
                checks += 1
                if not (W/dest).exists(): errs.append(f"{cid} destination missing {dest}")
        elif v["kind"] == "usable-generated":
            q = gen[job]; checks += 6
            gp = {json.loads(l)["id"]: json.loads(l) for l in open(BASE/"generated-prompts.jsonl")}[job]
            gi = {x["id"]: x for x in csv.DictReader(open(BASE/"generated-index.csv"))}[job]
            san = {json.loads(l)["id"]: json.loads(l) for l in open(BASE/"gen-null-sanitization-final-1798218317.jsonl")}[job]
            if not (q["usable"] and q["status"]=="ok" and q["finish_reason"]=="stop"): errs.append(f"{cid} not usable")
            if hashlib.sha256(q["content"].encode()).hexdigest() != v["content_sha256"]: errs.append(f"{cid} content sha pin")
            if not (int(gp["row"])==row and int(gp["cycle"])==v["cycle"] and gp["angle"]==v["angle"]): errs.append(f"{cid} generated prompt binding")
            if gi["sha256"] != gp["sha256"] or hashlib.sha256(gp["prompt"].encode()).hexdigest() != gp["sha256"]: errs.append(f"{cid} generated prompt sha")
            if not (san["null_count"]==2059 and san["prompt_sha256_original"]==gp["sha256"] and q["prompt_sha256"]==san["prompt_sha256_sanitized"]): errs.append(f"{cid} null-sanitization binding")
            if not (W/gp["source_path"]).exists(): errs.append(f"{cid} source_path missing")
        elif v["kind"] in ("usable-trace","build-error"):
            q = third[job]; checks += 6
            calls = {x["id"]: x for x in csv.DictReader(open(THIRD/"calls.csv"))}[job]
            man = {j["id"]: j for j in json.load(open(THIRD/"binding-manifest.json"))["jobs"]}[job]
            raw = (THIRD/"staged"/f"{job}.json").read_bytes()
            prompt = "\n\n".join(m["content"] for m in json.loads(raw)["messages"])
            if hashlib.sha256(raw).hexdigest() != man["bound_request_sha256"]: errs.append(f"{cid} staged sha")
            if not (int(calls["registry_row"])==row and int(man["registry_row"])==row): errs.append(f"{cid} registry row binding")
            if calls["owner"] != v["owner"]: errs.append(f"{cid} calls owner")
            if f"Job ID: {job}" not in prompt: errs.append(f"{cid} prompt job id")
            if jm[job]["row"] != str(row) or jm[job]["cycle"] != str(v["cycle"]): errs.append(f"{cid} job-mapping row/cycle")
            if v["kind"] == "usable-trace":
                c = json.loads(q["content"]); checks += 5
                if not (q["usable"] and q["finish_reason"]=="stop"): errs.append(f"{cid} TRACE not usable")
                if hashlib.sha256(q["content"].encode()).hexdigest() != v["content_sha256"]: errs.append(f"{cid} content sha pin")
                if c["job_id"] != job or c["registry_id"] != calls["full_registry_id"]: errs.append(f"{cid} content binding")
                if c["status"] != "PROPOSAL" or c["candidate_patch"] is not None: errs.append(f"{cid} PROPOSAL/patch pin")
                if [x["verdict"] for x in c["claims"]] != ["PROVEN"]*3: errs.append(f"{cid} claims pin")
                for cl in c["claims"]:
                    p = W/cl["cited_file"]; checks += 1
                    n = sum(1 for _ in open(p, errors="ignore")) if p.exists() else 0
                    if not (p.exists() and 1 <= cl["start_line"] <= cl["end_line"] <= n): errs.append(f"{cid} citation {cl['cited_file']}:{cl['start_line']}-{cl['end_line']} vs lines={n}")
            else:
                checks += 3
                if q["status"] != "error" or q["usable"] or q["content_chars"] != 0: errs.append(f"{cid} BUILD error pin")
                if "total deadline 600s exceeded" not in (q["err"] or ""): errs.append(f"{cid} BUILD deadline err pin")
                if q["model_requested"] != "nvidia/nemotron-3.5-super-vl-120b-a12b": errs.append(f"{cid} BUILD model pin")
    # custody recheck evidence (fresh)
    checks += 7
    if (W/"aggravated-98-wave2/louisiana-recovered/.git").exists(): errs.append("louisiana-recovered now git: re-adjudicate custody")
    if (W/"factory-takeover-2026-11-24/.git").exists(): errs.append("factory-takeover now git: re-adjudicate custody")
    ont = (W/"aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/ontology.rs").read_text(errors="ignore")
    if "Client (C-25" not in ont: errs.append("ontology C-25 label gone: re-adjudicate R173")
    for d in ("OPERATION-LOUISIANA/workflows","OPERATION-LOUISIANA/receipts/before-typed-dag/workflows"):
        if list((W/d).iterdir()): errs.append(f"{d} no longer empty: re-adjudicate R172")
    if "2026-10-27" in (W/"litebox-organelle-host/receipts/ledger.jsonl").read_text(errors="ignore"):
        errs.append("litebox 2026-10-27 receipt now present: re-adjudicate R098")
    if not (W/"factory-takeover-2026-11-24/evidence-w23-24/stage164/INTEGRATION-RECEIPT-nim296.md").exists():
        errs.append("stage164 receipt missing")
    r = subprocess.run([sys.executable, str(BASE/"validate_ledger.py")], capture_output=True, text=True)
    checks += 1
    if r.returncode != 0 or "VALID" not in r.stdout: errs.append(f"validate_ledger not VALID: {r.stdout} {r.stderr}")
    return checks, errs
if __name__ == "__main__":
    if "--self-test" in sys.argv:
        _, e1 = check(row_override=999)
        _, e2 = check(blocker_override="BOGUS_PREREQUISITE_XYZ")
        assert any("binding row" in e or "job-mapping" in e or "registry row" in e or "generated prompt" in e for e in e1), e1
        assert any("blocker" in e or "prerequisite" in e for e in e2), e2
        print("self-test PASS: permuted row binding and bogus prerequisite both detected")
    checks, errs = check()
    print(f"slots=29 kinds={dict(Counter(v['kind'] for v in T.values()))} adjudication={dict(Counter(v['adjudication'] for v in T.values()))} keep6={len(KEEP6)}")
    print(f"checks={checks} errors={len(errs)}")
    for e in errs: print("ERR", e)
    sys.exit(1 if errs else 0)
