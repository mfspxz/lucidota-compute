#!/usr/bin/env python3
"""Generality proof: the compute protocol is provider-neutral.

Routes task vectors through registry.feasible() across all registered
sources (nvidia, local-subprocess, ai-router) and shows the feasible
sets differ sensibly: measured-capability gating, authority fail-closed,
and declared-vs-measured honesty.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import registry
from contracts import TaskFeatures

sources = registry.load()
print(f"registered sources: {len(sources)}")
for key, s in sources.items():
    n_meas = sum(1 for c in s.capabilities.values() if c.measured is not None)
    n_decl = sum(1 for c in s.capabilities.values() if c.measured is None)
    auth = [k for k in ("can_compute", "can_read", "can_write", "can_execute",
                        "can_network", "can_modify", "can_delete",
                        "can_publish", "can_access_secret")
            if getattr(s.authority, k)]
    print(f"  {key}")
    print(f"    capabilities: {n_meas} measured / {n_decl} declared-only")
    print(f"    authority: {auth}")
print()

SHORT = lambda k: k.split("/")[0] + "/" + k.split("/")[1].split("@")[0]


def show(label, task):
    ok, no = registry.feasible(task)
    print(f"TASK: {label}")
    print(f"  feasible ({len(ok)}):")
    for k in ok:
        print(f"    + {SHORT(k)}")
    print(f"  infeasible ({len(no)}):")
    for k, reason in no.items():
        print(f"    - {SHORT(k)}: {reason}")
    print()


# 1. Plain small inference — no capability requirements, no write need.
show("inference, input_size=5000 (no requirements)",
     TaskFeatures(task_class="inference", input_size=5000))

# 2. Plain code execution, no write need.
show("code_execution, needs_write=False",
     TaskFeatures(task_class="code_execution",
                  extra={"needs_write": False}))

# 3. Inference requiring a MEASURED nvidia capability.
#    ai-router declares lanes but measures nothing -> correctly excluded.
show("inference requiring measured nvidia 550b input capacity",
     TaskFeatures(task_class="inference", input_size=5000,
                  extra={"required_capabilities":
                         ["input_capacity_tokens:nvidia/nemotron-3-ultra-550b-a55b"]}))

# 4. Code execution requiring write authority -> nobody has it -> fail closed.
show("code_execution, needs_write=True (fail-closed test)",
     TaskFeatures(task_class="code_execution",
                  extra={"needs_write": True}))
