"""Canon memoization regression tests (brutal-audit #169, HIGH).

_canon_value/_canon_function cycle detection is per-path (_seen
frozenset copied per branch). Without memoization, diamond-shared
substructures are re-walked once per path -- exponential blowup that
hung driver_laneA_test.py, driver_test.py, ph_cycle20_test.py,
ph_cycle38_test.py and ph_cycle44_test.py on pristine HEAD.

The fix memoizes by id(value) within a single _module_state_digest
walk, storing only results whose text contains no "<cycle>" marker
(those are provably path-independent). These tests pin:
  1. byte-identical canon output pre/post fix on a fixture with
     shared substructures AND genuine cycles (expected values were
     captured from pristine HEAD);
  2. shared substructures are actually canon'd once (memo engages);
  3. cyclic results are never memoized -- per-path <cycle> semantics
     are preserved across repeated calls.
"""
import enum
import functools
import types

import pytest

from code_snapshot import _canon_value, _module_state_digest
import code_snapshot as cs


class Color(enum.Enum):
    RED = 1
    BLUE = 2


def _helper(a, b=10):
    return a + b


def _make_fixture_module():
    shared_list = [1, 2, {"deep": (3, 4)}]
    shared_dict = {"k": shared_list, "n": 42}
    shared_set = frozenset([7, 8])
    cyc = []
    cyc.append(cyc)
    cyc.append(shared_list)
    d = {}
    d["self"] = d

    def closure_fn(x, _s=shared_dict, _h=_helper):
        return _h(x) + _s["n"]

    class Widget:
        kind = "w"
        tags = shared_list
        color = Color.RED

        def run(self):
            return self.kind

    ns = {
        "a": shared_dict,
        "b": [shared_list, shared_list],
        "c": cyc,
        "d": d,
        "e": {"x": shared_dict, "y": shared_dict},
        "f": closure_fn,
        "g": Widget,
        "h": Color.BLUE,
        "i": functools.partial(_helper, 5),
        "j": (shared_set, shared_dict),
        "k": "plain",
    }
    mod = types.ModuleType("memo_fixture")
    mod.__dict__.update(ns)
    return mod


def _expected_digest(mod):
    """Expected canon texts captured from pristine HEAD (pre-fix)."""
    f_code = (
        "fn(L0:code:a020e86aa8811ef777e4c3de935c8365ff3d5357ce264966506f93"
        "23301f5049|L0:state:({'k':[1,2,{'deep':(3,4)}],'n':42},"
        "fn(L0:code:d0224e61fcc39db3c2aadf1698824337744037b92e1509906e7739"
        "9997d06a7d|L0:state:(10)|L0:globals:()))|L0:globals:())"
    )
    helper_code = (
        "fn(L0:code:d0224e61fcc39db3c2aadf1698824337744037b92e1509906e7739"
        "9997d06a7d|L0:state:(10)|L0:globals:())"
    )
    run_code = (
        "fn(L0:code:08a81b2b40e63ff1b3b17b2f0e237432380527501d460bf355374b"
        "ebc86de164|L0:state:()|L0:globals:())"
    )
    shared = "{'k':[1,2,{'deep':(3,4)}],'n':42}"
    return {
        "a": shared,
        "b": "[[1,2,{'deep':(3,4)}],[1,2,{'deep':(3,4)}]]",
        "e": "{'x':%s,'y':%s}" % (shared, shared),
        "f": f_code,
        "g": (
            "class:{color=enum(1),kind='w',run=%s,"
            "tags=[1,2,{'deep':(3,4)}],"
            "metaclass={__call__=<opaque:builtins.wrapper_descriptor>,"
            "__init__=<opaque:builtins.wrapper_descriptor>,"
            "__new__=<opaque:builtins.builtin_function_or_method>,"
            "mro=<opaque:builtins.method_descriptor>}}" % run_code
        ),
        "h": "enum(2)",
        "i": "partial(%s,(5),{})" % helper_code,
        "j": "(set(7,8),%s)" % shared,
        "k": "'plain'",
    }


def test_canon_byte_identical_pre_post_fix():
    mod = _make_fixture_module()
    digest, opaque, otypes, ids = _module_state_digest(mod)
    expected = _expected_digest(mod)
    assert digest == expected
    # the two cyclic structures stay opaque via <cycle>, exactly as before
    assert sorted(opaque) == ["c", "d"]
    assert otypes["c"] == "builtins.list"
    assert otypes["d"] == "builtins.dict"
    assert sorted(ids) == sorted(expected)


def test_memo_dedupes_shared_substructure(monkeypatch):
    calls = []
    orig = cs._canon_value_uncached

    def counting(value, _seen, _memo):
        calls.append(id(value))
        return orig(value, _seen, _memo)

    monkeypatch.setattr(cs, "_canon_value_uncached", counting)
    shared = {"k": [1, 2, {"deep": (3, 4)}]}
    mod = types.ModuleType("m")
    mod.__dict__.update({"n%d" % i: shared for i in range(50)})
    digest, opaque, otypes, ids = _module_state_digest(mod)
    assert not opaque
    assert len(set(digest.values())) == 1
    # the shared dict body is canon'd once despite 50 referencing names
    assert calls.count(id(shared)) == 1


def test_cyclic_results_not_memoized_path_semantics_preserved():
    # a cycle's text always carries <cycle>; it must never be served
    # from the memo, so per-path cycle detection is unchanged
    cyc = []
    cyc.append(cyc)
    memo = {}
    t1, o1 = _canon_value(cyc, _memo=memo)
    t2, o2 = _canon_value(cyc, _memo=memo)
    assert "<cycle>" in t1
    assert (t1, o1) == (t2, o2)
    assert o1 and o2
    # and the cyclic object left no memo entry behind
    assert id(cyc) not in memo
    # while a shared acyclic value did get memoized
    shared = [1, [2]]
    t3, _ = _canon_value(shared, _memo=memo)
    assert id(shared) in memo
    assert memo[id(shared)][1] == t3


def test_fresh_memo_per_top_level_call():
    # direct callers without an explicit memo get an isolated one:
    # a first call cannot poison a second call's cycle detection
    a = []
    b = [a]
    a.append(b)  # a -> b -> a cycle
    t1, _ = _canon_value(a)
    t2, _ = _canon_value(a)
    assert t1 == t2
    assert t1.count("<cycle>") == 1
