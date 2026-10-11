"""PIPE-003 acceptance: goal-type registry.

Run: cd ~/workspace/compute/pipeline && python3 -m pytest goaltypes_test.py -q
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pytest

import goaltypes
from goaltypes import GoalTypeRegistry


def test_seeded_generic_is_atomic():
    """CHANGE-DETECTION: pins seeded registry"""
    g = goaltypes.get("generic")
    assert g.type_id == "generic"
    assert g.subdivisible is False


def test_module_functions_delegate():
    """CHANGE-DETECTION: pins module surface"""
    assert any(t.type_id == "generic" for t in goaltypes.types())


def test_register_get_roundtrip():
    """CHANGE-DETECTION: pins registry behavior"""
    r = GoalTypeRegistry()
    gt = r.register_type("t-roundtrip", True, "long-form prose work")
    assert r.get("t-roundtrip") is gt
    assert gt.subdivisible is True
    assert gt.description == "long-form prose work"


def test_duplicate_registration_rejected():
    """PROPERTY: duplicate registration rejected"""
    r = GoalTypeRegistry()
    r.register_type("t-dup", False, "first")
    with pytest.raises(ValueError, match="already registered"):
        r.register_type("t-dup", True, "second")


def test_unknown_lookup_is_plain_error():
    """PROPERTY: unknown lookup is a plain error"""
    r = GoalTypeRegistry()
    with pytest.raises(KeyError, match="register it first"):
        r.get("no-such-type")


def test_types_sorted_deterministic():
    """CHANGE-DETECTION: pins sorted order"""
    r = GoalTypeRegistry()
    r.register_type("zzz-type", False, "d")
    r.register_type("aaa-type", True, "d")
    ids = [t.type_id for t in r.types()]
    assert ids == sorted(ids)
    assert "generic" in ids


def test_invalid_registration_args_rejected():
    """PROPERTY: invalid args rejected"""
    r = GoalTypeRegistry()
    with pytest.raises(ValueError):
        r.register_type("", False, "empty id")
    with pytest.raises(ValueError):
        r.register_type("t-badflag", "yes", "non-bool subdivisible")
    with pytest.raises(ValueError):
        r.register_type("t-baddesc", False, 123)


def test_goal_type_is_immutable():
    """PROPERTY: goal type immutable"""
    g = goaltypes.get("generic")
    with pytest.raises(Exception):
        g.subdivisible = True  # frozen dataclass
