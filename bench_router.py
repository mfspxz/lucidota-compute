"""
Differential benchmark: deterministic lexicographic router vs baselines.

Workload: 200 synthetic tasks, seed 7, spanning task_class x value x
input_size x security_class.
Baselines (all real policies, no strawmen):
  random_feasible  - seeded random choice among feasible sources
  cheapest_first   - free sources first, source_id tiebreak
  always_nvidia    - nvidia when feasible, else cheapest
  governor         - router.route (lexicographic policy gov-1.1)
Zero NVIDIA calls: everything simulated from registry + capability data.
"""
from __future__ import annotations

import json
import random
import sys
import time
from pathlib import Path

CDIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CDIR))
from contracts import TaskFeatures

import registry as reg
import router

SEED = 7
N_TASKS = 200
FIXED_TIME = "2026-10-07T20:00:00Z"
# Fixed resource snapshot: deterministic, no live reads. Mirrors observed state.
SNAPSHOT = {"utilization": 0.0232, "remaining_estimate": 4884, "used": 116}

TASK_CLASSES = ["inference", "reasoning", "retrieval", "debugging",
                "instruction", "code_execution"]
SECURITY_CLASSES = ["normal", "normal", "normal", "high", "critical"]


def make_workload(n: int = N_TASKS, seed: int = SEED) -> list[TaskFeatures]:
    rng = random.Random(seed)
    tasks = []
    # Boundary values deliberately included (adversary D).
    boundary_values = [0.0, 0.29, 0.30, 0.31, 0.5, 0.8, 1.0]
    boundary_sizes = [0, 1, 100, 10000, 393215, 393216, 393217,
                      524287, 524288, 600000]
    for i in range(n):
        if i < len(boundary_values) * 2:
            value = boundary_values[i % len(boundary_values)]
            size = boundary_sizes[i % len(boundary_sizes)]
        else:
            value = round(rng.uniform(0.0, 1.0), 3)
            size = rng.choice([rng.randint(10, 5000),
                               rng.randint(50000, 600000)])
        tasks.append(TaskFeatures(
            task_class=rng.choice(TASK_CLASSES),
            input_size=size,
            security_class=rng.choice(SECURITY_CLASSES),
            failure_cost=rng.choice(["low", "low", "medium", "high"]),
            extra={"value": value, "purpose": f"bench-{i:03d}",
                   "task_id": f"bench-{i:03d}"}))
    return tasks


def feasible_set(task: TaskFeatures) -> list[str]:
    """Shared feasibility pipeline (hard constraints only — the policy
    layer is what differs between governor and baselines)."""
    import budget as _b
    sources = reg.load()
    feasible, infeasible = reg.feasible(task, sources)
    feasible = router._apply_compat(task, feasible, infeasible)
    feasible = [k for k in feasible
                if _b.check(k, task, used=SNAPSHOT["used"])[0]]
    return sorted(feasible)


def effective_quality(source_key: str, task: TaskFeatures) -> float:
    """Measured quality x reliability where known, else 0.5 (unknown)."""
    sources = reg.load()
    if source_key in sources:
        has_ev, eff, _ = router._measured_quality_score(
            source_key, task, sources[source_key])
        if has_ev:
            return eff
    return 0.5


def is_scarce(source_key: str | None) -> bool:
    return bool(source_key) and source_key.startswith(
        router.POLICY["scarce_prefixes"])


# ---------------------------------------------------------------- policies

def policy_random(task: TaskFeatures, feasible: list[str], idx: int):
    if not feasible:
        return None
    return random.Random(SEED * 1000 + idx).choice(feasible)


def policy_cheapest(task: TaskFeatures, feasible: list[str], idx: int):
    if not feasible:
        return None
    return sorted(feasible,
                  key=lambda k: (1 if is_scarce(k) else 0, k))[0]


def policy_always_nvidia(task: TaskFeatures, feasible: list[str], idx: int):
    if not feasible:
        return None
    nv = [k for k in feasible if k.startswith("nvidia/")]
    return nv[0] if nv else policy_cheapest(task, feasible, idx)


def policy_governor(task: TaskFeatures, feasible: list[str], idx: int):
    d = router.route(task, evaluation_time=FIXED_TIME,
                     resource_snapshot=SNAPSHOT)
    return d.chosen_source


POLICIES = {
    "random_feasible": policy_random,
    "cheapest_first": policy_cheapest,
    "always_nvidia": policy_always_nvidia,
    "governor": policy_governor,
}


# ---------------------------------------------------------------- run

def run_policy(name: str, tasks: list[TaskFeatures]) -> dict:
    fn = POLICIES[name]
    choices, latencies = [], []
    for i, t in enumerate(tasks):
        feasible = feasible_set(t)
        t0 = time.perf_counter()
        choice = fn(t, feasible, i)
        latencies.append((time.perf_counter() - t0) * 1000)
        choices.append(choice)
    return {"choices": choices, "latencies": latencies}


def metrics(name: str, result: dict, tasks: list[TaskFeatures]) -> dict:
    choices = result["choices"]
    n = len(tasks)
    decided = [(t, c) for t, c in zip(tasks, choices) if c]
    trivia = [(t, c) for t, c in decided
              if router._task_value(t) < router.POLICY["value_bar"]]
    qualities = [effective_quality(c, t) for t, c in decided]
    lat = result["latencies"]
    return {
        "policy": name,
        "n_tasks": n,
        "infeasible_rate": round((n - len(decided)) / n, 4),
        "scarce_selection_rate": round(
            sum(1 for _, c in decided if is_scarce(c)) / max(len(decided), 1), 4),
        "trivia_burn_rate": round(
            sum(1 for _, c in trivia if is_scarce(c)) / max(len(trivia), 1), 4),
        "trivia_tasks": len(trivia),
        "mean_effective_quality": round(
            sum(qualities) / max(len(qualities), 1), 4),
        "mean_cost_rank": round(
            sum(1 if is_scarce(c) else 0 for _, c in decided)
            / max(len(decided), 1), 4),
        "decision_latency_ms_p50": round(sorted(lat)[len(lat) // 2], 3),
        "decision_latency_ms_p99": round(sorted(lat)[int(len(lat) * 0.99)], 3),
    }


def check_determinism() -> dict:
    """Run every policy twice; choices must be identical."""
    tasks = make_workload()
    out = {}
    for name in POLICIES:
        r1 = run_policy(name, tasks)
        r2 = run_policy(name, tasks)
        out[name] = r1["choices"] == r2["choices"]
    return out


def main() -> dict:
    tasks = make_workload()
    results = {}
    for name in POLICIES:
        results[name] = metrics(name, run_policy(name, tasks), tasks)
    det = check_determinism()
    for name in results:
        results[name]["deterministic"] = det[name]

    gov = results["governor"]
    verdicts = {}
    for name in ("random_feasible", "cheapest_first", "always_nvidia"):
        m = results[name]
        v = {}
        # Lower trivia burn wins. Governor should dominate here.
        v["trivia_burn"] = ("GOVERNOR_BEATS" if gov["trivia_burn_rate"] < m["trivia_burn_rate"]
                            else "GOVERNOR_LOSES" if gov["trivia_burn_rate"] > m["trivia_burn_rate"]
                            else "TIE")
        # Higher mean effective quality wins.
        v["effective_quality"] = ("GOVERNOR_BEATS" if gov["mean_effective_quality"] > m["mean_effective_quality"]
                                  else "GOVERNOR_LOSES" if gov["mean_effective_quality"] < m["mean_effective_quality"]
                                  else "TIE")
        # Lower cost wins (cheapest_first is expected to beat governor here).
        v["cost"] = ("GOVERNOR_BEATS" if gov["mean_cost_rank"] < m["mean_cost_rank"]
                     else "GOVERNOR_LOSES" if gov["mean_cost_rank"] > m["mean_cost_rank"]
                     else "TIE")
        verdicts[name] = v

    report = {
        "benchmark_id": "router-differential-001",
        "policy_version": router.POLICY["version"],
        "seed": SEED, "n_tasks": N_TASKS,
        "evaluation_time": FIXED_TIME,
        "resource_snapshot": SNAPSHOT,
        "nvidia_calls": 0,
        "metrics": results,
        "verdicts_vs_governor": verdicts,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    with open(CDIR / "bench_results.json", "w") as f:
        json.dump(report, f, indent=1)
    return report


def test_governor_beats_cheapest_on_trivia():
    """Regression: the governor must burn less trivia quota than
    cheapest-first. (cheapest-first never picks scarce, so the real
    assertion is governor trivia_burn_rate == 0.)"""
    tasks = make_workload()
    gov = metrics("governor", run_policy("governor", tasks), tasks)
    cheap = metrics("cheapest_first", run_policy("cheapest_first", tasks), tasks)
    assert gov["trivia_burn_rate"] <= cheap["trivia_burn_rate"], (
        f"governor trivia burn {gov['trivia_burn_rate']} > "
        f"cheapest {cheap['trivia_burn_rate']}")
    assert gov["trivia_burn_rate"] == 0.0, (
        f"governor burned trivia quota: {gov['trivia_burn_rate']}")


if __name__ == "__main__":
    report = main()
    print(f"{'policy':<16}{'trivia_burn':<13}{'eff_qual':<10}{'cost':<8}"
          f"{'infeas':<8}{'p50_ms':<8}{'determ'}")
    for name, m in report["metrics"].items():
        print(f"{name:<16}{m['trivia_burn_rate']:<13}{m['mean_effective_quality']:<10}"
              f"{m['mean_cost_rank']:<8}{m['infeasible_rate']:<8}"
              f"{m['decision_latency_ms_p50']:<8}{m['deterministic']}")
    print("\nverdicts vs governor:", json.dumps(report["verdicts_vs_governor"], indent=1))
    test_governor_beats_cheapest_on_trivia()
    print("regression test_governor_beats_cheapest_on_trivia: PASS")
