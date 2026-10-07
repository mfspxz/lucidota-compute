import sys
import os
import math

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'workspace', 'compute')))

from router import TaskFeatures, _task_value, _production_priority, _minted_priority, _rank_key, POLICY
from budget import _category, check

def _make_task(value=None, priority=None, priority_minted_by=None, reserve=None, purpose=None, characterizes=None, input_size=None, task_class="normal", security_class="normal", failure_cost="low"):
    extra = {}
    if value is not None:
        extra['value'] = value
    if priority is not None:
        extra['priority'] = priority
    if priority_minted_by is not None:
        extra['priority_minted_by'] = priority_minted_by
    if reserve is not None:
        extra['reserve'] = reserve
    if purpose is not None:
        extra['purpose'] = purpose
    if characterizes is not None:
        extra['characterizes'] = list(characterizes)
    if input_size is not None:
        extra['input_size'] = input_size
    return TaskFeatures(task_class=task_class, input_size=input_size or 0, security_class=security_class, failure_cost=failure_cost, extra=extra)

# _minted_priority: the canonical mint-guard rule lives in router.py and is
# imported here (factory-fix-002 F4) — no in-test duplicate. Expectations
# below are hand-computed literals, so the tests are real oracles, not
# tautologies.
def test_boundary_mint_guard_0():
    assert _minted_priority("P0", {}, POLICY) == "P2"          # unminted P0 demoted
def test_boundary_mint_guard_1():
    assert _minted_priority("P1", {}, POLICY) == "P2"          # unminted P1 demoted
def test_boundary_mint_guard_2():
    assert _minted_priority("P0", {"priority_minted_by": "governor"}, POLICY) == "P0"
def test_boundary_mint_guard_3():
    assert _minted_priority("P1", {"priority_minted_by": "governor"}, POLICY) == "P1"
def test_boundary_mint_guard_4():
    assert _minted_priority("P0", {"priority_minted_by": "forged"}, POLICY) == "P2"
def test_boundary_mint_guard_5():
    assert _minted_priority("P2", {}, POLICY) == "P2"          # P2 needs no mint
def test_boundary_mint_guard_6():
    assert _minted_priority(None, {}, POLICY) is None         # no explicit priority
def test_boundary_mint_guard_7():
    assert _minted_priority("P9", {}, POLICY) is None         # not in priority_order

# _production_priority composition: explicit priority flows through the real
# imported guard; otherwise value bands apply (POLICY bands:
# 0.8->P1, 0.5->P2, 0.3->P3, 0.0->P4).
def test_boundary_production_priority_0():
    task = _make_task(value=0.2, priority='P0')
    assert _production_priority(task, POLICY) == _minted_priority("P0", task.extra, POLICY) == "P2"
def test_boundary_production_priority_1():
    task = _make_task(value=0.2, priority='P0', priority_minted_by='governor')
    assert _production_priority(task, POLICY) == "P0"
def test_boundary_production_priority_2():
    task = _make_task(value=0.95)
    assert _production_priority(task, POLICY) == "P1"
def test_boundary_production_priority_3():
    task = _make_task(value=0.8)
    assert _production_priority(task, POLICY) == "P1"
def test_boundary_production_priority_4():
    task = _make_task(value=0.79)
    assert _production_priority(task, POLICY) == "P2"
def test_boundary_production_priority_5():
    task = _make_task(value=0.0)
    assert _production_priority(task, POLICY) == "P4"
def test_boundary_production_priority_6():
    task = _make_task(value=0.5, priority='P9')  # invalid priority -> bands
    assert _production_priority(task, POLICY) == "P2"

# _task_value tests
def test_boundary_task_value_0():
    assert _task_value(_make_task(value=-1.0)) == 0.0
def test_boundary_task_value_1():
    assert _task_value(_make_task(value=-0.0)) == 0.0
def test_boundary_task_value_2():
    assert _task_value(_make_task(value=0.0)) == 0.0
def test_boundary_task_value_3():
    assert _task_value(_make_task(value=0.29)) == 0.29
def test_boundary_task_value_4():
    assert _task_value(_make_task(value=0.30)) == 0.30
def test_boundary_task_value_5():
    assert _task_value(_make_task(value=0.31)) == 0.31
def test_boundary_task_value_6():
    assert _task_value(_make_task(value=0.49)) == 0.49
def test_boundary_task_value_7():
    assert _task_value(_make_task(value=0.50)) == 0.50
def test_boundary_task_value_8():
    assert _task_value(_make_task(value=0.51)) == 0.51
def test_boundary_task_value_9():
    assert _task_value(_make_task(value=0.79)) == 0.79
def test_boundary_task_value_10():
    assert _task_value(_make_task(value=0.80)) == 0.80
def test_boundary_task_value_11():
    assert _task_value(_make_task(value=0.81)) == 0.81
def test_boundary_task_value_12():
    assert _task_value(_make_task(value=1.0)) == 1.0
def test_boundary_task_value_13():
    assert _task_value(_make_task(value=1.5)) == 1.0
def test_boundary_task_value_14():
    assert _task_value(_make_task(value="abc")) == 0.0
def test_boundary_task_value_15():
    assert _task_value(_make_task(value=None)) == 0.0
def test_boundary_task_value_16():
    assert _task_value(_make_task(value=float('nan'))) == 0.0
def test_boundary_task_value_17():
    assert _task_value(_make_task(value=float('inf'))) == 1.0

if __name__ == "__main__":
    # F4 (factory-fix-002): runnable suite. Discovers every
    # test_boundary_* function, runs it, reports, exits nonzero on failure.
    fns = sorted(n for n, f in list(globals().items())
                 if n.startswith("test_boundary_") and callable(f))
    passed, failed = 0, []
    for name in fns:
        try:
            globals()[name]()
            passed += 1
        except AssertionError as e:
            failed.append(name)
            print(f"[FAIL] {name} — {e}")
        except Exception as e:
            failed.append(name)
            print(f"[ERROR] {name} — {type(e).__name__}: {e}")
    print(f"{passed}/{len(fns)} boundary tests pass")
    sys.exit(0 if not failed else 1)
