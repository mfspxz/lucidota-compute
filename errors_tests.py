"""
Input-policy tests — RT-C14 regression suite.

The policy: CORRUPT -> raise CorruptInput (fail LOUD, never silent);
MISSING -> degrade gracefully + recorded warning; PARTIAL (bad JSONL
lines) -> skip, count, warn. Every canonical loader returns
(data, warnings).
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

CDIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CDIR))

import errors
from errors import (CorruptInput, InputError, InputWarning, dropped_count,
                    load_json, load_jsonl)
import registry
import queue as Q

PASS, FAIL = "PASS", "FAIL"
results = []


def check(name, cond, detail=""):
    results.append((PASS if cond else FAIL, name, str(detail)[:80]))
    print(f"[{results[-1][0]}] {name}"
          + (f" — {results[-1][2]}" if results[-1][2] else ""))


def tmpfile(content: bytes | str, suffix=".json") -> Path:
    if isinstance(content, str):
        content = content.encode()
    f = tempfile.NamedTemporaryFile("wb", suffix=suffix, delete=False)
    f.write(content)
    f.close()
    return Path(f.name)


# ---- errors.load_json ----

d, w = load_json("/tmp/does-not-exist-xyz.json")
check("json missing -> (None, [missing])",
      d is None and len(w) == 1 and w[0].kind == "missing", w[0].message)

p = tmpfile('{"a": 1}')
d, w = load_json(p)
check("json valid -> (data, [])", d == {"a": 1} and w == [])

p = tmpfile('{"a": 1,\n"broken": }')
try:
    load_json(p)
    check("json corrupt -> raises", False)
except CorruptInput as e:
    check("json corrupt -> CorruptInput w/ file+line",
          str(p) in str(e) and e.line == 2, str(e)[:70])
except Exception as e:
    check("json corrupt -> CorruptInput (not other)", False, type(e).__name__)

p = tmpfile(b"\xff\xfe not utf-8 \x00\x01")
try:
    load_json(p)
    check("json undecodable -> raises", False)
except CorruptInput as e:
    check("json undecodable -> CorruptInput", True, str(e)[:60])

check("CorruptInput is an InputError", issubclass(CorruptInput, InputError))

# ---- errors.load_jsonl ----

recs, w = load_jsonl("/tmp/does-not-exist-xyz.jsonl")
check("jsonl missing -> ([], [missing])",
      recs == [] and len(w) == 1 and w[0].kind == "missing")

p = tmpfile('{"a": 1}\nNOT JSON\n{"b": 2}\n[bad\n{"c": 3}\n')
recs, w = load_jsonl(p)
lines = sorted(x.line for x in w if x.kind == "corrupt_line")
check("jsonl bad lines skipped+counted",
      [r["a"] if "a" in r else r.get("b", r.get("c")) for r in recs] == [1, 2, 3]
      and lines == [2, 4] and dropped_count(w) == 2,
      f"lines={lines} dropped={dropped_count(w)}")

p = tmpfile(b"\xff\xfe\x00 bad bytes")
try:
    load_jsonl(p)
    check("jsonl undecodable -> raises", False)
except CorruptInput:
    check("jsonl undecodable -> CorruptInput (file-level)", True)

# many bad lines -> summary warning carries the total
p = tmpfile("\n".join(["bad"] * 25 + ['{"ok": 1}']))
recs, w = load_jsonl(p)
check("jsonl 25 bad lines -> summary count",
      len(recs) == 1 and dropped_count(w) == 25, f"dropped={dropped_count(w)}")

# ---- registry.load_detailed ----
# Hermetic w.r.t. live source count: the burn lane registers/deregisters
# ai-router as Cloudflare flaps, so the count is environmental. Assert the
# load contract (dict of ComputeSource, no warnings), not the census.
sources, w = registry.load_detailed()
check("registry real file loads",
      isinstance(sources, dict) and w == []
      and all(hasattr(v, "key") for v in sources.values()),
      f"{len(sources)} sources")

old_reg = registry.REGISTRY_PATH
p = tmpfile('{"k": {"nope": }')
registry.REGISTRY_PATH = p
try:
    registry.load()
    check("registry corrupt -> raises", False)
except CorruptInput as e:
    check("registry corrupt -> CorruptInput, no silent empty",
          str(p) in str(e), str(e)[:70])
finally:
    registry.REGISTRY_PATH = old_reg

registry.REGISTRY_PATH = Path("/tmp/does-not-exist-xyz.json")
try:
    sources = registry.load()
    check("registry missing -> {} + recorded warning",
          sources == {} and any(x.kind == "missing"
                                for x in registry.last_warnings))
finally:
    registry.REGISTRY_PATH = old_reg

p = tmpfile('["not", "an", "object"]')
registry.REGISTRY_PATH = p
try:
    registry.load()
    check("registry non-object JSON -> raises", False)
except CorruptInput as e:
    check("registry non-object JSON -> CorruptInput", True, str(e)[:60])
finally:
    registry.REGISTRY_PATH = old_reg

p = tmpfile('{"k": {"identity": null}}')
registry.REGISTRY_PATH = p
try:
    registry.load()
    check("registry structurally invalid record -> raises", False)
except CorruptInput as e:
    check("registry structurally invalid -> CorruptInput", True, str(e)[:60])
finally:
    registry.REGISTRY_PATH = old_reg

# ---- queue._load ----

old_q = Q.QUEUE_PATH
p = tmpfile('{"task_id": "t1"}\nGARBAGE\n{"task_id": "t2"}\n', suffix=".jsonl")
Q.QUEUE_PATH = p
try:
    recs = Q._load()
    check("queue bad lines skipped, count exposed",
          [r["task_id"] for r in recs] == ["t1", "t2"]
          and Q.dropped_line_count() == 1,
          f"dropped={Q.dropped_line_count()}")
    recs2, w2 = Q._load_detailed()
    cl = [x for x in w2 if x.kind == "corrupt_line"]
    check("queue _load_detailed returns (data, warnings)",
          len(recs2) == 2 and len(cl) == 1 and cl[0].line == 2,
          f"warnings={len(w2)} line={cl[0].line if cl else None}")
finally:
    Q.QUEUE_PATH = old_q

Q.QUEUE_PATH = Path("/tmp/does-not-exist-xyz.jsonl")
try:
    check("queue missing -> [] + recorded warning",
          Q._load() == [] and any(x.kind == "missing"
                                  for x in Q.last_warnings))
finally:
    Q.QUEUE_PATH = old_q

p = tmpfile(b"\xff\xfe\x00 bad", suffix=".jsonl")
Q.QUEUE_PATH = p
try:
    Q._load()
    check("queue undecodable -> raises", False)
except CorruptInput:
    check("queue undecodable -> CorruptInput (file-level)", True)
finally:
    Q.QUEUE_PATH = old_q

print()
n_pass = sum(1 for r, _, _ in results if r == PASS)
print(f"{n_pass}/{len(results)} input-policy tests pass")
sys.exit(0 if n_pass == len(results) else 1)
