"""Depenaudit H-2: gemini_gate_review.py is opt-in red-team only and MUST
NEVER gate a release. These tests pin that contract."""
import os
import subprocess
import sys
from pathlib import Path

CDIR = Path(__file__).resolve().parent
SCRIPT = CDIR / "gemini_gate_review.py"


def test_refuses_without_optin():
    """Without GEMINI_REDTEAM_OPTIN=1 the script exits non-zero, no API calls."""
    env = {k: v for k, v in os.environ.items() if k != "GEMINI_REDTEAM_OPTIN"}
    p = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True,
                       text=True, timeout=60, env=env, cwd=str(CDIR))
    assert p.returncode == 2, f"must refuse without opt-in, got {p.returncode}: {p.stderr[:300]}"
    assert "OPT-IN" in p.stdout or "OPT-IN" in p.stderr


def _references_script(text):
    # Match the module/script itself, not its output artifact
    # (gemini_gate_reviews.json is read-only analysis input, not a gate).
    return ("gemini_gate_review.py" in text
            or "from gemini_gate_review import" in text
            or "import gemini_gate_review" in text)


def test_nothing_imports_gate_review_as_module():
    """No production module may depend on the gate review script."""
    offenders = []
    for py in CDIR.rglob("*.py"):
        if py.name in ("gemini_gate_review.py", "test_gemini_gate_not_a_release_gate.py"):
            continue
        try:
            text = py.read_text()
        except OSError:
            continue
        if _references_script(text):
            offenders.append(str(py.relative_to(CDIR)))
    assert not offenders, f"release-path files reference the gate review: {offenders}"


def test_no_release_script_invokes_it():
    """Shell/Makefile release paths must not invoke the script either."""
    offenders = []
    for pat in ("*.sh", "Makefile", "*.mk"):
        for f in CDIR.rglob(pat):
            try:
                text = f.read_text()
            except OSError:
                continue
            if "gemini_gate_review" in text:
                offenders.append(str(f.relative_to(CDIR)))
    assert not offenders, f"release scripts invoke the gate review: {offenders}"
