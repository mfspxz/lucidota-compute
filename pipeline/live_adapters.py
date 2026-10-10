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

DeepSeekDirectAdapter
---------------------
One ``chat/completions`` call per envelope through api.deepseek.com
(deepseek-flash, RPM/TPM ceilings UNKNOWN — adapter paces at <=6 RPM).
Chain-of-thought eats the token budget, so max_tokens is generous (8192)
and reasoning vs visible tokens are accounted separately. PROSE ONLY:
DeepSeek is disqualified for codegen by the standing CoT-leak defect.
429/402 is a hard stop (no internal retry). Credential via the
``custom.deepseek`` surrogate, attached to the request only.

0 provider calls in this module's own test path: tests inject a fake
``_generate`` callable.
"""

from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

ADAPTERS_DIR = Path(__file__).resolve().parent.parent / "adapters"
USAGE_LOG = Path(__file__).resolve().parent / "live-usage.jsonl"

MAX_OUTPUT_TOKENS = 2048  # per-goal output budget cap (work-order dev rule)
# Input-side spend guard (red-team 8D): prompt_text comes from the pinned
# registry, but the adapter is the last code that touches provider spend --
# an unbounded prompt is refused rather than sent. 256K chars is far above
# any legitimate pinned prompt (single-digit KB).
MAX_PROMPT_CHARS = 262144
PROVIDER_ID = "gemini-direct"
MODEL = "gemini-3.8-flash"

# DeepSeek lane (dogfood benchmark 2b). Chain-of-thought leaks into the
# response and EATS the token budget (measured 2026-10-09: a 64-token budget
# fully consumed by reasoning, empty visible content) -- so the budget is
# generous (8192) and reasoning vs visible tokens are accounted separately.
# RPM/TPM ceilings are UNKNOWN (2 calls at ~2 RPM showed no throttling);
# the adapter paces at <=6 RPM. 429/402 is a hard stop: no internal retry,
# no waiting it out -- the driver's fixed retry vocabulary owns retries.
DEEPSEEK_PROVIDER_ID = "deepseek"
DEEPSEEK_MODEL = "deepseek-flash"
DEEPSEEK_MAX_OUTPUT_TOKENS = 8192
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
DEEPSEEK_ALLOWED_HOSTS = ["api.deepseek.com"]
DEEPSEEK_CRED = "custom.deepseek"
DEEPSEEK_MIN_INTERVAL_S = 10.0


class AdapterError(Exception):
    """Raised when the provider call fails; the driver records it."""


class GeminiDirectAdapter:
    """Live adapter: gemini-direct, one call per envelope."""

    # Quota-plane identity (red-team 8E): the driver passes this to the
    # quota guard so the pool matches the actual provider.
    provider_id = PROVIDER_ID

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
        try:
            text = _read_text(ex)
        except AdapterError as exc:
            # The provider call happened (tokens spent) but the raw ref
            # was refused: log it so the usage log keeps its one-line-
            # per-call promise — accounting must never silently
            # understate spend (sibling of the 2026-10-10 usage-log
            # defect, found in the same investigation).
            self._log_usage(envelope, "read_refused", ex, elapsed,
                            error=f"{type(exc).__name__}: {exc}"[:200])
            raise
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
            # HIGH 2026-10-10 (run isolation): the shared live-usage.jsonl
            # is written by every concurrent driver; tag each row with the
            # run so usage stays attributable per run.
            "run_id": envelope.get("run_id"),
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


def _raw_dir() -> Path:
    """The only directory raw provider output may be read from.

    ~/workspace/compute/raw/ — the same directory every standalone adapter
    (gemini, nvidia, ai_router, litebox, subprocess_adapter) writes via
    ``Path(__file__).resolve().parent[.parent] / "raw"``. The C17-002
    containment previously pinned adapters/raw/, which no standalone
    adapter ever wrote to, so every successful real-adapter call was
    refused by _read_text (HIGH 2026-10-10: Gemini path non-functional).
    Containment properties are unchanged — only the root moved to the
    writers' convention: resolve, parent-equality, no symlinks, regular
    file only.
    """
    return ADAPTERS_DIR.parent / "raw"


def _read_text(ex: dict) -> str:
    # C17-002: raw_output_ref arrives inside the provider payload dict --
    # the _generate seam (and any hostile/malformed provider path) lets a
    # caller set it to ANY path. Reading it blindly is an arbitrary file
    # read: the bytes become artifact_text, land in the artifact file, and
    # get sealed into receipts. Contain it: the ref must resolve inside
    # the adapter raw dir, name a regular non-symlink file. Anything else
    # is a named AdapterError (fail-closed), never a silent "" that would
    # launder the failure into an "empty output" retry.
    ref = ex.get("raw_output_ref") or ""
    if not ref:
        return ""
    if not isinstance(ref, str):
        raise AdapterError(
            "provider returned non-string raw_output_ref: "
            f"{type(ref).__name__}")
    try:
        resolved = Path(ref).resolve()
    except (OSError, ValueError) as exc:
        raise AdapterError(
            f"provider raw_output_ref unresolvable: {exc}") from exc
    try:
        raw_root = _raw_dir().resolve()
    except (OSError, ValueError) as exc:
        raise AdapterError(
            f"adapter raw dir unresolvable: {exc}") from exc
    if resolved.parent != raw_root:
        raise AdapterError(
            "provider raw_output_ref outside the adapter raw dir: refusing")
    if resolved.is_symlink() or not resolved.is_file():
        raise AdapterError(
            "provider raw_output_ref is not a regular file: refusing")
    try:
        return resolved.read_text()
    except (OSError, ValueError) as exc:
        raise AdapterError(
            f"provider raw output unreadable: {exc}") from exc


def _output_requirement(tier) -> str:
    """Tier-specific output instruction for the assembled prompt.

    MEDIUM track-c (2026-10-10): tier 1 re-generated instead of judging.
    The generic "return the artifact content" instruction plus the full
    objective led the model to treat T1 as "build the whole app". T1's
    job is integration: compose ONLY from the t3_artifact_texts evidence,
    mark gaps UNVERIFIED, never invent.
    """
    if tier == 1:
        return (
            "## Output requirement (tier-1 integration)\n"
            "Compose the final kit artifact ONLY from the t3_artifact_texts "
            "evidence in the machine context above. Do NOT generate new "
            "content and do NOT invent details absent from the evidence. "
            "For any checklist item with no supporting evidence, mark it "
            "UNVERIFIED -- never fill it in from the objective or from "
            "general knowledge. Return ONLY the artifact content: no "
            "preamble, no explanation, no markdown fences unless the "
            "artifact itself is markdown."
        )
    return (
        "## Output requirement\n"
        "Return ONLY the artifact content for this unit: no preamble, no "
        "explanation, no markdown fences unless the artifact itself is "
        "markdown. Stay within the assignment above."
    )


def _build_prompt(envelope: dict) -> str:
    """Deterministic prompt assembly: pinned prompt text + unit context.

    No semantic rewriting — concatenation only. The envelope's prompt_text
    (distributed from the pinned prompt registry, never authored here) is
    the instruction; the unit context grounds it to this assignment.

    Fail-closed: a non-dict envelope or an unserializable context raises
    AdapterError (never a raw TypeError/AttributeError), and prompts over
    MAX_PROMPT_CHARS are refused — an unbounded prompt_text is a cost
    bomb the adapter must not send (red-team 8D).
    """
    if not isinstance(envelope, dict):
        raise AdapterError(
            "malformed envelope for prompt assembly: "
            f"{type(envelope).__name__}")
    prompt_text = envelope.get("prompt_text") or ""
    scope = envelope.get("context_scope") or {}
    tier = envelope.get("tier")
    unit_ctx = {
        "tier": tier,
        "unit_ref": (envelope.get("unit_ref") or envelope.get("bundle_ref")
                     or envelope.get("kit_ref")),
        "item": scope.get("item") if isinstance(scope, dict) else None,
        "members": scope.get("members") if isinstance(scope, dict) else None,
        "objective": scope.get("objective") if isinstance(scope, dict)
        else None,
    }
    # HIGH track-h T1 grounding: the T1 prompt carries the actual T3
    # artifact texts (injected by the driver into the envelope). Without
    # this the final tier integrates digests it cannot read and
    # fabricates. Bounded by MAX_PROMPT_CHARS like everything else.
    if isinstance(scope, dict) and tier == 1:
        _t3t = scope.get("t3_artifact_texts")
        if isinstance(_t3t, dict) and _t3t:
            unit_ctx["t3_artifact_texts"] = _t3t
    # Drop None values for a compact, deterministic context block.
    unit_ctx = {k: v for k, v in unit_ctx.items() if v is not None}
    try:
        ctx_json = json.dumps(unit_ctx, indent=1, sort_keys=True)
    except (TypeError, ValueError) as exc:
        raise AdapterError(
            f"malformed envelope context (not JSON-serializable): {exc}"
        ) from exc
    prompt = (
        f"{prompt_text}\n\n"
        f"## Assigned unit (machine context, do not reinterpret)\n"
        f"{ctx_json}\n\n"
        f"{_output_requirement(tier)}"
    )
    if len(prompt) > MAX_PROMPT_CHARS:
        raise AdapterError(
            f"prompt over budget: {len(prompt)} chars "
            f"(cap {MAX_PROMPT_CHARS}); refusing cost bomb")
    return prompt


# ---------------------------------------------------------------------------
# DeepSeekDirectAdapter
# ---------------------------------------------------------------------------


class DeepSeekDirectAdapter:
    """Live adapter: deepseek-flash, one call per envelope. PROSE ONLY.

    Chain-of-thought leaks into the response and EATS the token budget, so
    max_tokens is budgeted generously (8192) and the usage log records
    reasoning vs visible tokens separately. DeepSeek is disqualified for
    codegen by this standing defect -- do not route code-writing units
    through this adapter.
    """

    # Quota-plane identity (red-team 8E): the driver passes this to the
    # quota guard so the pool matches the actual provider.
    provider_id = DEEPSEEK_PROVIDER_ID

    def __init__(self, _generate=None, usage_log: Path | None = None,
                 now_fn=None, sleep_fn=None):
        # _generate is the seam for tests: (prompt, max_tokens) -> dict.
        # now_fn/sleep_fn make the pacing interval testable (0 provider calls).
        self._generate = _generate
        self._usage_log = Path(usage_log) if usage_log else USAGE_LOG
        self._now = now_fn or time.monotonic
        self._sleep = sleep_fn or time.sleep
        self._last_call_t = None
        self.calls = 0

    # -- public contract -------------------------------------------------
    def execute(self, envelope: dict) -> dict:
        t0 = time.time()
        prompt = _build_prompt(envelope)
        try:
            ex = self._call_provider(prompt)
        except Exception as exc:
            # Same contract as GeminiDirectAdapter: provider failures are
            # logged (status "error") and raised as AdapterError. No
            # internal retry -- 429/402 is a hard stop; the driver's fixed
            # retry vocabulary owns retries.
            self._log_usage(envelope, "error", {}, time.time() - t0,
                            error=f"{type(exc).__name__}: {exc}"[:200])
            raise AdapterError(
                f"deepseek provider call raised {type(exc).__name__}: {exc}"
            ) from exc
        elapsed = time.time() - t0
        if not isinstance(ex, dict):
            self._log_usage(envelope, "error", {}, elapsed,
                            error=f"non-dict payload: {type(ex).__name__}")
            raise AdapterError(
                "deepseek provider returned non-dict payload: "
                f"{type(ex).__name__}")
        status = ex.get("status", "unknown")
        if status != "success":
            self._log_usage(envelope, status, ex, elapsed)
            raise AdapterError(
                f"deepseek {status}: "
                f"{(ex.get('error') or {}).get('message', '')[:200]}"
            )
        try:
            text = _read_text(ex)
        except AdapterError as exc:
            # The provider call happened (tokens spent) but the raw ref
            # was refused: log it so the usage log keeps its one-line-
            # per-call promise — accounting must never silently
            # understate spend (sibling of the 2026-10-10 usage-log
            # defect, found in the same investigation).
            self._log_usage(envelope, "read_refused", ex, elapsed,
                            error=f"{type(exc).__name__}: {exc}"[:200])
            raise
        if not text.strip():
            self._log_usage(envelope, "empty", ex, elapsed)
            raise AdapterError("deepseek success with empty artifact text")
        self._log_usage(envelope, status, ex, elapsed)
        self.calls += 1
        usage = {
            "prompt_tokens": (ex.get("cost") or {}).get("prompt_tokens"),
            "output_tokens": ex.get("output_tokens"),
            "reasoning_tokens": ex.get("reasoning_tokens"),
            "total_tokens": (ex.get("cost") or {}).get("total_tokens"),
        }
        return {
            "artifact_text": text,
            "response": {
                "summary": f"deepseek {DEEPSEEK_MODEL} live generation",
                "model": DEEPSEEK_MODEL,
                "provider": DEEPSEEK_PROVIDER_ID,
                "usage": usage,
                "execution_id": ex.get("execution_id"),
            },
            "elapsed_seconds": round(elapsed, 3),
        }

    # -- internals --------------------------------------------------------
    def _call_provider(self, prompt: str) -> dict:
        if self._generate is not None:
            return self._generate(prompt, DEEPSEEK_MAX_OUTPUT_TOKENS)
        self._pace()
        return _deepseek_request(prompt)

    def _pace(self) -> None:
        """Hold <=6 RPM: RPM/TPM ceilings are UNKNOWN, so pace conservatively.

        Fail-closed on a broken clock: NaN wait holds the full interval
        rather than skipping the sleep (red-team 8D).
        """
        now = self._now()
        if self._last_call_t is not None:
            wait = DEEPSEEK_MIN_INTERVAL_S - (now - self._last_call_t)
            if wait != wait:  # NaN clock
                wait = DEEPSEEK_MIN_INTERVAL_S
            if wait > 0:
                self._sleep(wait)
        self._last_call_t = self._now()

    def _log_usage(self, envelope: dict, status: str, ex: dict,
                   elapsed: float, error: str | None = None) -> None:
        line = {
            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "envelope_id": envelope.get("envelope_id"),
            # HIGH 2026-10-10 (run isolation): the shared live-usage.jsonl
            # is written by every concurrent driver; tag each row with the
            # run so usage stays attributable per run.
            "run_id": envelope.get("run_id"),
            "tier": envelope.get("tier"),
            "provider": DEEPSEEK_PROVIDER_ID,
            "model": DEEPSEEK_MODEL,
            "status": status,
            "prompt_tokens": (ex.get("cost") or {}).get("prompt_tokens"),
            "output_tokens": ex.get("output_tokens"),
            "reasoning_tokens": ex.get("reasoning_tokens"),
            "latency_ms": ex.get("latency_ms"),
            "elapsed_s": round(elapsed, 3),
            "execution_id": ex.get("execution_id"),
        }
        if error is not None:
            line["error"] = error
        with open(self._usage_log, "a") as fh:
            fh.write(json.dumps(line) + "\n")


def _ds_fail(execution_id: str, latency_ms: int, status: str,
             message: str) -> dict:
    return {
        "status": status,
        "execution_id": execution_id,
        "raw_output_ref": "",
        "output_tokens": None,
        "reasoning_tokens": None,
        "cost": {},
        "latency_ms": latency_ms,
        "error": {"message": message},
    }


def _write_raw_output(execution_id: str, text: str) -> Path:
    raw_dir = _raw_dir()
    raw_dir.mkdir(exist_ok=True)
    raw_path = raw_dir / f"{execution_id}.txt"
    raw_path.write_text(text)
    _prune_raw_dir(raw_dir)
    return raw_path


# LOW J-017 2026-10-10: the adapter raw dir is an unbounded sidecar
# corpus (11MB / 2732 files observed, no retention policy). Retention:
# keep at most RAW_DIR_MAX_FILES files and RAW_DIR_MAX_BYTES bytes,
# pruning oldest-first by mtime on every write.
RAW_DIR_MAX_FILES = 2000
RAW_DIR_MAX_BYTES = 100 * 1024 * 1024


def _prune_raw_dir(raw_dir: Path) -> int:
    """Delete oldest files until the raw dir is under both caps.

    Returns the number of files removed. Best-effort: I/O errors
    prune nothing (the dir keeps growing) rather than failing the run.
    """
    try:
        entries = [(p.stat().st_mtime, p.stat().st_size, p)
                   for p in raw_dir.iterdir() if p.is_file()]
    except OSError:
        return 0
    entries.sort(key=lambda e: (e[0], e[2].name))
    total = sum(size for _, size, _ in entries)
    removed = 0
    while ((len(entries) > RAW_DIR_MAX_FILES or total > RAW_DIR_MAX_BYTES)
           and entries):
        _, size, p = entries.pop(0)
        try:
            p.unlink()
        except OSError:
            continue
        total -= size
        removed += 1
    return removed


def _deepseek_request(prompt: str) -> dict:
    """One chat-completions call against api.deepseek.com.

    Returns the adapter payload dict. Never retries: a 429/402 is a hard
    stop surfaced to the driver. No credential material is logged or
    persisted -- the surrogate credential is attached to the request only.
    """
    sys.path.insert(0, "/opt/hatch/skills/skill-creator/bin")
    from dynamic_credentials import (  # noqa: E402
        add_surrogate_to_request, read_json_response, DynamicCredentialError,
    )
    t0 = time.time()
    execution_id = "ds-" + uuid.uuid4().hex[:12]
    payload = json.dumps({
        "model": DEEPSEEK_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": DEEPSEEK_MAX_OUTPUT_TOKENS,
        "temperature": 0.7,
    }).encode()
    req = urllib.request.Request(
        DEEPSEEK_API_URL, data=payload,
        headers={"Content-Type": "application/json"}, method="POST")
    try:
        add_surrogate_to_request(req, DEEPSEEK_CRED,
                                 entry_name="access_token",
                                 allowed_hosts=DEEPSEEK_ALLOWED_HOSTS)
    except DynamicCredentialError:
        # entry name may carry the triple-c typo seen on other connectors
        add_surrogate_to_request(req, DEEPSEEK_CRED,
                                 entry_name="acccess_token",
                                 allowed_hosts=DEEPSEEK_ALLOWED_HOSTS)
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            data = read_json_response(resp)
    except urllib.error.HTTPError as exc:
        lat = int((time.time() - t0) * 1000)
        if exc.code == 429:
            return _ds_fail(execution_id, lat, "rate_limited",
                             f"HTTP 429 from {DEEPSEEK_API_URL}")
        if exc.code == 402:
            return _ds_fail(execution_id, lat, "payment_required",
                             f"HTTP 402 from {DEEPSEEK_API_URL}")
        return _ds_fail(execution_id, lat, "error",
                         f"HTTP {exc.code} from {DEEPSEEK_API_URL}")
    except Exception as exc:
        lat = int((time.time() - t0) * 1000)
        return _ds_fail(execution_id, lat, "error",
                         f"{type(exc).__name__}: {exc}"[:200])
    lat = int((time.time() - t0) * 1000)
    try:
        msg = data["choices"][0]["message"]
        text = msg.get("content") or ""
        usage = data.get("usage") or {}
    except (KeyError, IndexError, TypeError) as exc:
        return _ds_fail(execution_id, lat, "error",
                         f"unparseable response: {exc}"[:200])
    details = usage.get("completion_tokens_details") or {}
    reasoning_tokens = details.get("reasoning_tokens")
    if not text.strip():
        # Budget eaten by chain-of-thought: no visible artifact. Fail
        # closed rather than shipping an empty file.
        return _ds_fail(execution_id, lat, "empty",
                         "empty visible content from model")
    raw_path = _write_raw_output(execution_id, text)
    return {
        "status": "success",
        "execution_id": execution_id,
        "raw_output_ref": str(raw_path),
        "output_tokens": usage.get("completion_tokens"),
        "reasoning_tokens": reasoning_tokens,
        "cost": {"prompt_tokens": usage.get("prompt_tokens"),
                 "total_tokens": usage.get("total_tokens")},
        "latency_ms": lat,
        "error": None,
    }
