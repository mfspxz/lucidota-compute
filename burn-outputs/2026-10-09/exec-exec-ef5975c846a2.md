# Burn execution exec-ef5975c846a2

- ts: 2026-10-09T03:56:44Z
- lane: verify
- task_id: task-6887d0e26391
- kind: verify_cmd (round 0)
- objective: run governor-tests (local verification)
- task_class: code_execution value: 0.6
- governor_chosen: local/local-subprocess@3.12.3
- strategy: single
- decision_hash: dfef35b4f5db1563
- decision_reason: chose local/local-subprocess@3.12.3: priority=P2, effective_quality=0.453 (subprocess quality 0.647 x reliability UNKNOWN (0.7) = 0.453 [subprocess-quality-live-2026-10-08.json]), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: none
- executed_on: local-subprocess
- status: error latency_ms: 6529
- verification: {"method": "unit_test", "passed": false, "status": "error", "execution_id": "exec-ef5975c846a2"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ef5975c846a2.txt

## Output excerpt

--- stdout ---
[PASS] A trivial->not-NVIDIA — local/lucidota-agent@muse-spark-2026-10-07
[PASS] B large-context->NVIDIA candidate — nvidia/nvidia-nim-hosted@hosted-2026-10-07
[PASS] C unknown-cap->NVIDIA exploration — nvidia/nvidia-nim-hosted@hosted-2026-10-07
[PASS] D high-value+low-util->NVIDIA strategic — nvidia/nvidia-nim-hosted@hosted-2026-10-07
[PASS] E write-authority->agent — local/lucidota-agent@muse-spark-2026-10-07
[PASS] F NVIDIA-beats-cheaper — nvidia/nvidia-nim-hosted@hosted-2026-10-07
[PASS] G second-opinion->cross_check — cross_check
[PASS] H impossible->NO_FEASIBLE_SOURCE — NO_FEASIBLE_SOURCE: local/litebox-linux-userland@litebox main@9e8155f (missing m
[PASS] I failure->observation — obs-9f0f9ff34f1d
[PASS] J preference-overridden — overridden
[PASS] K replay-identical — 0e0f777177dde7d1
[PASS] K time-independence — nvidia-nim-hosted@hosted-2026-
[PASS] L no-value->no-NVIDIA — local/lucidota-agent@muse-spark-2026-10-07
[PASS] M bare-characterizes-flag-ignored — chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P1, effective_quality
[PASS] N fake-campaign-ignored — local/lucidota-agent@muse-spark-2026-10-07
[PASS] O capability-change-changes-hash — aa752323 vs 2b5509ca
[PASS] P govern-emits-receipt — 078bff27
[PASS] Q proposer-P0-capped — chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P
[PASS] R eliminator-flagged — ['required_capabilities']

19/19 governor tests pass
INTERNALERROR> Traceback (most recent call last):
INTERNALERROR>   File "/home/hatch/.local/lib/python3.12/site-packages/_pytest/main.py", line 330, in wrap_session
INTERNALERROR>     session.exitstatus = doit(config, session) or 0
INTERNALERROR>                          ^^^^^^^^^^^^^^^^^^^^^
INTERNALERROR>   File "/home/hatch/.local/lib/python3.12/site-packages/_pytest/main.py", line 383, in _main
INTERNALERROR>     config.hook.pytest_collection(session=session)
INTERNALERROR>   File "/home/hatch/.local/lib/python3.12/site-packages/pluggy/_hooks.py", line 512, in __call__
INTERNALERROR>     return self._hookexec(self.name, self._hookimpls.copy(), kwargs, firstresult)
INTERNALERROR>            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
INTERNALERROR>   File "/home/hatch/.local/lib/python3.12/site-packages/pluggy/_manager.py", line 120, in _hookexec
INTERNALERROR>     return self._inner_hookexec(hook_name, methods, kwargs, firstresult)
INTERNALERROR>            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
INTERNALERROR>   File "/home/hatch/.local/lib/python3.12/site-packages/pluggy/_callers.py", line 167, in _multicall
INTERNALERROR>     raise exception
INTERNALERROR>   File "/home/hatch/.local/lib/python3.12/site-packages/pluggy/_callers.py", line 139, in _multicall
INTERNALERROR>     teardown.throw(exception)
INTERNALERROR>   File "/home/hatch/.local/lib/python3.12/site-packages/_pytest/logging.py", line 803, in pytest_collection
INTERNALERROR>     return (yield)
INTERNALERROR>             ^^^^^
INTE
