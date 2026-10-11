# DEPRECATED (2026-10-10, rust-audit converter B): ported to Rust at
# ~/workspace/rust-audit/rs-compute/src/bin/goaltypes-rs.rs — 6 Rust unit tests
# green, 20 differential cases byte-identical vs this module.
# ARCHIVED, not deleted: this file still runs unchanged. Do not modify;
# fix the Rust port instead. See ~/workspace/rust-audit/RUST-AUDIT.md.
"""PIPE-003 — goal-type registry (lucidota-sched/1).

The registry maps goal type ids to their traits (currently: subdivision
permission). It is developer-populated; the scheduler reads it, never infers
types from goal text.

Spec: ~/workspace/batch-compile/SPEC/12-implementation-backlog.md
  §13 (BATCH-1 TASK 2, PIPE-003).
Schemas: ~/workspace/batch-compile/SPEC/03-schemas.md §18
  (manifest.goal_type_registry entries {goal_type, subdivision_permitted}).

Structural rules enforced here:
- Seeded type ``generic`` (subdivisible=false): the default unit is atomic.
- Duplicate registration of the same type_id is rejected.
- Unknown type lookup is a plain error ("register it first"), never a guess.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class GoalType:
    """A registered goal type. Immutable once created."""

    type_id: str
    subdivisible: bool
    description: str


class GoalTypeRegistry:
    """Developer-populated registry of goal types.

    The scheduler reads this registry; it never infers a type from goal text.
    """

    def __init__(self) -> None:
        self._types: dict[str, GoalType] = {}
        self.register_type(
            "generic",
            subdivisible=False,
            description="default goal type; atomic unit, never subdivided",
        )

    def register_type(
        self, type_id: str, subdivisible: bool, description: str
    ) -> GoalType:
        """Register a new goal type. Duplicate type_id is rejected."""
        if not isinstance(type_id, str) or not type_id:
            raise ValueError("type_id must be a non-empty string")
        if not isinstance(subdivisible, bool):
            raise ValueError("subdivisible must be a bool")
        if not isinstance(description, str):
            raise ValueError("description must be a string")
        if type_id in self._types:
            raise ValueError(f"goal type '{type_id}' already registered")
        goal_type = GoalType(
            type_id=type_id, subdivisible=subdivisible, description=description
        )
        self._types[type_id] = goal_type
        return goal_type

    def get(self, type_id: str) -> GoalType:
        """Look up a registered type. Unknown type -> plain error, never a guess."""
        try:
            return self._types[type_id]
        except KeyError:
            raise KeyError(
                f"unknown goal type '{type_id}': register it first"
            ) from None

    def types(self) -> list[GoalType]:
        """All registered types, sorted by type_id (deterministic order)."""
        return [self._types[key] for key in sorted(self._types)]


_DEFAULT_REGISTRY = GoalTypeRegistry()


def register_type(type_id: str, subdivisible: bool, description: str) -> GoalType:
    """Register a type on the process-default registry."""
    return _DEFAULT_REGISTRY.register_type(type_id, subdivisible, description)


def get(type_id: str) -> GoalType:
    """Look up a type on the process-default registry."""
    return _DEFAULT_REGISTRY.get(type_id)


def types() -> list[GoalType]:
    """All types on the process-default registry, sorted by type_id."""
    return _DEFAULT_REGISTRY.types()
