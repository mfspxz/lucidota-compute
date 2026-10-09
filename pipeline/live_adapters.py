"""Live provider adapters for ``python3 -m pipeline.driver --live``.

Each class implements ``execute(envelope) -> dict`` with
``{"artifact_text", "response", "elapsed_seconds"}``.

GeminiDirectAdapter
-------------------
One ``generateContent`` call per envelope through
``compute/adapters/gemini.py`` (gemini-3.8-flash, 10 RPM measured ceiling).
The adapter module's own token bucket (adapters/gemini_rpm.py) paces calls;
a bucket-empty or provider 429 surfaces as a raised error so the driver's
fixed retry loop records a failed attempt (``adapter_exception``) instead
of silently producing an empty artifact.

Per-call accounting is appended to ``live-usage.jsonl`` (next to this file):
one JSON line per call with model, status, token counts, latency, and the
envelope id. No secret material ever appears in prompts or logs — the key
is read from ~/workspace/keys/GEMINI_KEY at call time inside gemini.py.

0 provider calls in this module's own test path: tests inject a fake
``_generate`` callable.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ADAPTERS_DIR = Path(__file__).resolve().parent.parent / "adapters"
USAGE_LOG = Path(__file__).resolve().parent / "live-usage.jsonl"

MAX_OUTPUT_TOKENS = 2048  # per-goal output budget cap (work-order dev rule)
PROVIDER_ID = "gemini-direct"
MODEL = "gemini-3.8-flash"


class AdapterError(Exception):
    """Raised when the provider call fails; the driver records it."""


class GeminiDirectAdapter:
    """Live adapter: gemini-direct, one call per envelope."""

    def __init__(self, _generate=None, usage_log: Path | None = None):
        # _generate is the seam for tests: (prompt, max_tokens) -> Execution-like
        self._generate = _generate
        self._usage_log = Path(usage_log) if usage_log else USAGE_LOG
        self.calls = 0

    # -- public contract -------------------------------------------------
    def execute(self, envelope: dict) -> dict:
        t0 = time.time()
        prompt = _build_prompt(envelope)
        try:
            ex = self._call_provider(prompt)
        except Exception as exc:
            # Deliberately Exception, not BaseException: an operator
            # interrupt (KeyboardInterrupt) or SystemExit from the
            # provider must reach worker.run_unit, which owns the
            # BaseException contract (C4A-002). Provider failures are
            # logged (status "error") and raised as AdapterError --
            # the docstring promises one JSON line per call.
            self._log_usage(envelope, "error", {}, time.time() - t0,
                            error=f"{type(exc).__name__}: {exc}"[:200])
            raise AdapterError(
                f"gemini provider call raised {type(exc).__name__}: {exc}"
            ) from exc
        elapsed = time.time() - t0
        if not isinstance(ex, dict):
            self._log_usage(envelope, "error", {}, elapsed,
                            error=f"non-dict payload: {type(ex).__name__}")
            raise AdapterError(
                "gemini provider returned non-dict payload: "
                f"{type(ex).__name__}")
        status = ex.get("status", "unknown")
        if status != "success":
            self._log_usage(envelope, status, ex, elapsed)
            raise AdapterError(
                f"gemini {status}: {(ex.get('error') or {}).get('message', '')[:200]}"
            )
        text = _read_text(ex)
        if not text:
            self._log_usage(envelope, "empty", ex, elapsed)
            raise AdapterError("gemini success with empty artifact text")
        self._log_usage(envelope, status, ex, elapsed)
        self.calls += 1
        usage = {
            "prompt_tokens": (ex.get("cost") or {}).get("prompt_tokens"),
            "output_tokens": ex.get("output_tokens"),
            "total_tokens": (ex.get("cost") or {}).get("total_tokens"),
        }
        return {
            "artifact_text": text,
            "response": {
                "summary": f"gemini-direct {MODEL} live generation",
                "model": MODEL,
                "provider": PROVIDER_ID,
                "usage": usage,
                "execution_id": ex.get("execution_id"),
            },
            "elapsed_seconds": round(elapsed, 3),
        }

    # -- internals --------------------------------------------------------
    def _call_provider(self, prompt: str) -> dict:
        if self._generate is not None:
            return self._generate(prompt, MAX_OUTPUT_TOKENS)
        if str(ADAPTERS_DIR) not in sys.path:
            sys.path.insert(0, str(ADAPTERS_DIR))
        import gemini  # noqa: E402  (adapters/gemini.py)

        ex = gemini.execute(
            model=MODEL,
            prompt=prompt,
            max_tokens=MAX_OUTPUT_TOKENS,
            purpose="dogfood2-live",
            task_class="codegen",
        )
        return ex.to_dict()

    def _log_usage(self, envelope: dict, status: str, ex: dict,
                   elapsed: float, error: str | None = None) -> None:
        line = {
            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "envelope_id": envelope.get("envelope_id"),
            "tier": envelope.get("tier"),
            "provider": PROVIDER_ID,
            "model": MODEL,
            "status": status,
            "prompt_tokens": (ex.get("cost") or {}).get("prompt_tokens"),
            "output_tokens": ex.get("output_tokens"),
            "latency_ms": ex.get("latency_ms"),
            "elapsed_s": round(elapsed, 3),
            "execution_id": ex.get("execution_id"),
        }
        if error is not None:
            line["error"] = error
        with open(self._usage_log, "a") as fh:
            fh.write(json.dumps(line) + "\n")


def _read_text(ex: dict) -> str:
    ref = ex.get("raw_output_ref") or ""
    try:
        return Path(ref).read_text() if ref else ""
    except OSError:
        return ""


def _build_prompt(envelope: dict) -> str:
    """Deterministic prompt assembly: pinned prompt text + unit context.

    No semantic rewriting — concatenation only. The envelope's prompt_text
    (distributed from the pinned prompt registry, never authored here) is
    the instruction; the unit context grounds it to this assignment.
    """
    prompt_text = envelope.get("prompt_text") or ""
    scope = envelope.get("context_scope") or {}
    tier = envelope.get("tier")
    unit_ctx = {
        "tier": tier,
        "unit_ref": (envelope.get("unit_ref") or envelope.get("bundle_ref")
                     or envelope.get("kit_ref")),
        "item": scope.get("item"),
        "members": scope.get("members"),
        "objective": scope.get("objective"),
    }
    # Drop None values for a compact, deterministic context block.
    unit_ctx = {k: v for k, v in unit_ctx.items() if v is not None}
    return (
        f"{prompt_text}\n\n"
        f"## Assigned unit (machine context, do not reinterpret)\n"
        f"{json.dumps(unit_ctx, indent=1, sort_keys=True)}\n\n"
        f"## Output requirement\n"
        f"Return ONLY the artifact content for this unit: no preamble, no "
        f"explanation, no markdown fences unless the artifact itself is "
        f"markdown. Stay within the assignment above."
    )
