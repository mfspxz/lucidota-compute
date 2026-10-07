import sys
import os
import math

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'workspace', 'compute')))

from router import TaskFeatures, _task_value, _production_priority, _rank_key, POLICY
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

def _expected_priority(task):
    p = (task.extra or {}).get("priority")
    if p in ("P0", "P1") and (task.extra or {}).get("priority_minted_by") != "governor":
        return "P2"
    return p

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

# _production_priority tests
def test_boundary_production_priority_0():
    task = _make_task(value=0.2, priority='P0')
    assert _production_priority(task, POLICY) == _expected_priority(task)
