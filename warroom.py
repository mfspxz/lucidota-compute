"""
War-room prompt packer for Ultra calls (scarce-compute protocol, section 7).

An Ultra call must contain a COMPLETE evidence package, not "look at this
problem". pack() assembles the sections in protocol order. Content sections
that are missing from the bundle are omitted, never padded. SELF-AUDIT and
NEXT_ACTIONS are packer-provided boilerplate and always emitted — a war-room
call without them is malformed.

Deterministic and dependency-free: no timestamps, no randomness, no I/O.
"""
from __future__ import annotations

# (bundle key, section title) in protocol order.
SECTIONS = [
    ("mission", "MISSION"),
    ("required decision", "REQUIRED DECISION"),
    ("required artifact", "REQUIRED ARTIFACT"),
    ("hard constraints", "HARD CONSTRAINTS"),
    ("current state", "CURRENT STATE"),
    ("known facts", "KNOWN FACTS (PROVEN)"),
    ("unknown facts", "UNKNOWN FACTS"),
    ("relevant source/code", "RELEVANT SOURCE/CODE"),
    ("test results", "TEST RESULTS"),
    ("failures", "FAILURES"),
    ("previous attempts", "PREVIOUS ATTEMPTS"),
    ("contradictions", "CONTRADICTIONS"),
    ("competing hypotheses", "COMPETING HYPOTHESES"),
    # evidence -> EVIDENCE INDEX (handled specially)
    ("verification criteria", "VERIFICATION CRITERIA"),
    # SELF-AUDIT + NEXT_ACTIONS appended as boilerplate
]

SELF_AUDIT_TEXT = """\
1. What evidence did you actually use? Cite evidence IDs.
2. Which conclusion depends on an assumption? Name the assumption.
3. What evidence would falsify your conclusion?
4. What important evidence was missing?
5. Which part of your answer has the highest uncertainty?
6. What should be verified locally with deterministic tooling?
7. What work should NOT be delegated to another model call?"""

NEXT_ACTIONS_TEXT = """\
P0:
- (highest priority next step)

P1:
- (secondary steps)

P2:
- (if-time-permits steps)

DO_NOT_DO:
- (explicitly out of scope)"""

RULE = "=" * 78


def _render_value(value) -> str | None:
    """Render a bundle value to text. None if the section should be omitted."""
    if value is None:
        return None
    if isinstance(value, str):
        text = value.strip()
        return text if text else None
    if isinstance(value, dict):
        lines = []
        for k, v in value.items():
            rendered = _render_value(v)
            if rendered is not None:
                lines.append(f"{k}: {rendered}")
        text = "\n".join(lines).strip()
        return text if text else None
    if isinstance(value, (list, tuple)):
        parts = []
        for item in value:
            if item is None:
                continue
            s = str(item).strip()
            if s:
                parts.append(s)
        text = "\n".join(parts).strip()
        return text if text else None
    text = str(value).strip()
    return text if text else None


def _render_evidence(evidence) -> str | None:
    """evidence: list of (id, label, text) or (id, text)."""
    if not evidence:
        return None
    blocks = []
    for item in evidence:
        if isinstance(item, (list, tuple)):
            if len(item) == 3:
                eid, label, text = item
                body = "" if text is None else str(text).strip()
                if body:
                    blocks.append(f"[{eid}] {label}\n{body}")
            elif len(item) == 2:
                eid, text = item
                body = "" if text is None else str(text).strip()
                if body:
                    blocks.append(f"[{eid}]\n{body}")
            else:
                blocks.append(str(item).strip())
        else:
            s = str(item).strip()
            if s:
                blocks.append(s)
    text = "\n\n".join(b for b in blocks if b).strip()
    return text if text else None


def pack(task_bundle: dict) -> str:
    """
    Assemble the war-room prompt. task_bundle keys are the lowercased
    section names; 'evidence' is a list of (id, label, text).
    """
    if not isinstance(task_bundle, dict):
        raise TypeError("task_bundle must be a dict")
    out: list[str] = []
    for key, title in SECTIONS:
        if key == "verification criteria":
            # evidence index slots in before verification criteria
            ev = _render_evidence(task_bundle.get("evidence"))
            if ev:
                out.append(f"{RULE}\nEVIDENCE INDEX\n{RULE}\n{ev}")
        text = _render_value(task_bundle.get(key))
        if text:
            out.append(f"{RULE}\n{title}\n{RULE}\n{text}")
    # Packer-provided boilerplate: always present.
    out.append(f"{RULE}\nSELF-AUDIT\n{RULE}\n{SELF_AUDIT_TEXT}")
    out.append(f"{RULE}\nNEXT_ACTIONS\n{RULE}\n{NEXT_ACTIONS_TEXT}")
    return "\n\n".join(out) + "\n"
