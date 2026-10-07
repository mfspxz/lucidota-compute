"""
Universal compute-source contracts.

Provider-neutral. No `if provider == ...` outside adapters.
Every measured value carries provenance — a bare number is not evidence.
"""
from __future__ import annotations

import hashlib
import time
import uuid
from dataclasses import asdict, dataclass, field

# Ternary + operational state (spec 22).
EPISTEMIC = ("PROVEN", "DISPROVEN", "UNKNOWN", "NOT_TESTED")


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _uid(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:12]}"


def _hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass
class Provenance:
    """Where a measured value came from. A value without this is a rumor."""
    source: str  # declared | empirical_probe | benchmark | production | derived
    confidence: float = 1.0
    tested_at: str = field(default_factory=_now)
    environment: dict = field(default_factory=dict)
    evidence_ref: str = ""  # pointer: file, ledger seq, run id
    # RT-C2: verification of the evidence itself. Empty verified_by means
    # the evidence_ref was never resolved — treat measured as untrusted.
    verified_by: str = ""
    verified_at: str = ""


@dataclass
class Capability:
    """One capability dimension. Declared and measured live side by side,
    never overwritten by each other (spec: preserve original declarations)."""
    name: str
    declared: object = None            # what the source claims
    measured: object = None            # what probes demonstrated
    provenance: Provenance | None = None
    status: str = "NOT_TESTED"         # PROVEN | DISPROVEN | UNKNOWN | NOT_TESTED

    def __post_init__(self):
        assert self.status in EPISTEMIC, self.status


@dataclass
class SourceIdentity:
    source_id: str
    provider_id: str
    adapter_id: str
    version: str = "unknown"
    endpoint: str = ""
    hardware: str = ""
    runtime: str = ""
    model: str = ""
    configuration: dict = field(default_factory=dict)
    region: str = ""
    availability_class: str = "unknown"


@dataclass
class Authority:
    """Capability ≠ authority. Fail closed: default deny."""
    can_compute: bool = True
    can_read: bool = False
    can_write: bool = False
    can_execute: bool = False
    can_network: bool = False
    can_modify: bool = False
    can_delete: bool = False
    can_publish: bool = False
    can_access_secret: bool = False


@dataclass
class ComputeSource:
    """The fundamental object the system reasons about."""
    identity: SourceIdentity
    capabilities: dict[str, Capability] = field(default_factory=dict)
    cost_dims: dict = field(default_factory=dict)
    # money, tokens, quota, latency_ms, energy, concurrency_slots, ...
    authority: Authority = field(default_factory=Authority)
    reliability: dict = field(default_factory=dict)
    # successful_execution_rate, failure_modes, ...
    registered_at: str = field(default_factory=_now)

    def measured(self, name: str):
        cap = self.capabilities.get(name)
        return cap.measured if cap else None

    def key(self) -> str:
        i = self.identity
        return f"{i.provider_id}/{i.source_id}@{i.version}"


@dataclass
class TaskFeatures:
    """Task vector for routing (spec 19). Arbitrary dimensions allowed —
    tokens are not the universal abstraction (spec 7)."""
    task_class: str
    input_size: int = 0
    output_size: int = 0
    reasoning_depth: int = 0
    precision_requirement: float = 0.0
    retrieval_requirement: float = 0.0
    code_requirement: float = 0.0
    tool_requirement: float = 0.0
    statefulness: bool = False
    deadline_ms: int | None = None
    budget: dict = field(default_factory=dict)
    security_class: str = "low"       # low | high | critical
    verification_required: bool = True
    verification_strength_min: int = 0
    failure_cost: str = "low"         # low | medium | high | extreme
    extra: dict = field(default_factory=dict)


@dataclass
class RoutingDecision:
    decision_id: str = field(default_factory=lambda: _uid("route"))
    task_features: TaskFeatures | None = None
    feasible_sources: list[str] = field(default_factory=list)
    infeasible: dict = field(default_factory=dict)  # source -> reason
    chosen_source: str | None = None   # None = NO_FEASIBLE_SOURCE
    predicted_success: float | None = None
    expected_utility: float | None = None
    strategy: str = "single"  # single | cascade | parallel | war_room
    reason: str = ""
    created_at: str = field(default_factory=_now)


@dataclass
class Execution:
    """Universal execution record. Raw output immutable (spec 13)."""
    execution_id: str = field(default_factory=lambda: _uid("exec"))
    source_id: str = ""
    task_features: TaskFeatures | None = None
    request_hash: str = ""
    input_ref: str = ""        # pointer to input (or inline if small)
    configuration: dict = field(default_factory=dict)
    status: str = "unknown"    # success | error | timeout | rate_limited | truncated | invalid
    raw_output_ref: str = ""   # pointer; raw bytes preserved, never transformed in place
    output_tokens: int | None = None
    latency_ms: int | None = None
    cost: dict = field(default_factory=dict)
    error: dict | None = None
    created_at: str = field(default_factory=_now)

    def to_dict(self) -> dict:
        d = asdict(self)
        d["task_features"] = asdict(self.task_features) if self.task_features else None
        return d


@dataclass
class Verification:
    """Independent check on an execution (spec 11). Strength 0-5."""
    verification_id: str = field(default_factory=lambda: _uid("ver"))
    execution_id: str = ""
    method: str = "none"       # compiler | unit_test | exact | schema | ...
    strength: int = 0
    verified: bool = False
    details: dict = field(default_factory=dict)
    created_at: str = field(default_factory=_now)


@dataclass
class Receipt:
    """Auditable evidence receipt (spec 35)."""
    receipt_id: str = field(default_factory=lambda: _uid("rcpt"))
    execution_id: str = ""
    source_id: str = ""
    what: str = ""
    when: str = field(default_factory=_now)
    configuration: dict = field(default_factory=dict)
    input_hash: str = ""
    output_hash: str = ""
    resources: dict = field(default_factory=dict)
    verification: Verification | None = None
    result: str = "UNKNOWN"    # PROVEN | DISPROVEN | UNKNOWN
    evidence_refs: list[str] = field(default_factory=list)


@dataclass
class RoutingObservation:
    """Production feedback (spec 20). Benchmark results never overwritten
    by these; the two answer different questions."""
    observation_id: str = field(default_factory=lambda: _uid("obs"))
    task_features: TaskFeatures | None = None
    candidate_sources: list[str] = field(default_factory=list)
    chosen_source: str = ""
    predicted_success: float | None = None
    actual_success: float | None = None
    verified_value: float | None = None
    cost: dict = field(default_factory=dict)
    latency_ms: int | None = None
    failure_mode: str | None = None
    outcome: str = "unknown"   # success | partial | failure | unknown
    created_at: str = field(default_factory=_now)
