"""Product-hardening batch 6, cycle 17: code-identity expansion.

- MEDIUM code_version gaps (wave9): pipeline_code_ref hashed only
  pipeline/*.py but missed behavior-determining files loaded by path
  at runtime (compute/dispatch.py, compute/envelope.py,
  compute/adapters/*.py). The hashed set now covers them (kind
  pipeline-tree/2).
- MEDIUM measurer-not-measured (wave9): pins that the measurer
  (pipeline/driver.py, which contains _pipeline_code_ref) is inside
  the measured set, and that clean trees identify by git commit
  (identity_basis=git, the trust root for the measurer).
- LOW env/config gap (wave9): adapter/provider/seal-key presence are
  sealed alongside the hash (recorded, not hashed).

Zero provider calls: fake adapters only.
"""

import json
import subprocess
from pathlib import Path

import pytest

import driver
from driver import _pipeline_code_ref, _code_ref_files
from driver_dispatch import FakeAdapter, FakeDispatchClient


def _fake_tree(tmp_path):
    """tmp/compute/{pipeline/a.py, dispatch.py, envelope.py,
    adapters/x.py}."""
    cdir = tmp_path / "compute"
    pdir = cdir / "pipeline"
    pdir.mkdir(parents=True)
    (pdir / "a.py").write_text("x = 1\n", encoding="utf-8")
    (cdir / "dispatch.py").write_text("SUPERVISE = True\n", encoding="utf-8")
    (cdir / "envelope.py").write_text("SEAL = True\n", encoding="utf-8")
    adir = cdir / "adapters"
    adir.mkdir()
    (adir / "x.py").write_text("ADAPT = True\n", encoding="utf-8")
    return cdir, pdir


def test_c17_code_ref_covers_compute_files(tmp_path):
    """MIXED: behavior-determining files all hashed is a property; exact rel names and kind are pins"""
    cdir, pdir = _fake_tree(tmp_path)
    rels = [r for r, _ in _code_ref_files(pdir)]
    assert "pipeline/a.py" in rels
    assert "dispatch.py" in rels      # supervision protocol
    assert "envelope.py" in rels      # receipt envelope
    assert "adapters/x.py" in rels    # provider boundary
    ref = _pipeline_code_ref(pdir)
    assert ref["kind"] == "pipeline-tree/4"
    assert ref["files"] == 4
    base = ref["tree_sha256"]
    # Each compute-level file is load-bearing in the hash.
    (cdir / "dispatch.py").write_text("SUPERVISE = False\n", encoding="utf-8")
    assert _pipeline_code_ref(pdir)["tree_sha256"] != base
    (cdir / "dispatch.py").write_text("SUPERVISE = True\n", encoding="utf-8")
    (cdir / "envelope.py").write_text("SEAL = False\n", encoding="utf-8")
    assert _pipeline_code_ref(pdir)["tree_sha256"] != base
    (cdir / "envelope.py").write_text("SEAL = True\n", encoding="utf-8")
    (cdir / "adapters" / "x.py").write_text("ADAPT = False\n",
                                            encoding="utf-8")
    assert _pipeline_code_ref(pdir)["tree_sha256"] != base


def test_c17_measurer_inside_measured_set():
    """PROPERTY: the measurer is measured

pipeline/driver.py (which contains _pipeline_code_ref) is itself
    hashed: the measurer is measured. For clean trees the trust root is
    the git commit (identity_basis=git)."""
    pdir = Path(driver.__file__).resolve().parent
    rels = [r for r, _ in _code_ref_files(pdir)]
    assert "pipeline/driver.py" in rels
    assert "pipeline/live_adapters.py" in rels  # provider boundary module
    assert "dispatch.py" in rels
    assert "envelope.py" in rels
    assert any(r.startswith("adapters/") for r in rels)


def test_c17_runtime_config_recorded(tmp_path, monkeypatch):
    """MIXED: config recorded not hashed is a property; exact keys are pins"""
    _cdir, pdir = _fake_tree(tmp_path)
    monkeypatch.delenv("PIPELINE_SEAL_KEY", raising=False)
    ref = _pipeline_code_ref(pdir, adapter="MOD:CLS", provider="deepseek")
    assert ref["adapter"] == "MOD:CLS"
    assert ref["provider"] == "deepseek"
    assert ref["seal_keyed"] is False
    monkeypatch.setenv("PIPELINE_SEAL_KEY", "k" * 32)
    ref2 = _pipeline_code_ref(pdir, seal_keyed=None)
    assert ref2["seal_keyed"] is True
    # Explicit injection wins over the environment.
    ref3 = _pipeline_code_ref(pdir, seal_keyed=False)
    assert ref3["seal_keyed"] is False
    # Config is recorded, never hashed: same bytes, different config.
    assert ref["tree_sha256"] == ref2["tree_sha256"] == ref3["tree_sha256"]


def _git(cdir, *args):
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t",
                    "-C", str(cdir)] + list(args),
                   check=True, capture_output=True, timeout=30)


def test_c17_identity_basis_git_vs_tree(tmp_path):
    # MEDIUM git trust-root minting (wave11, batch8-cycle23): "git" is
    # no longer granted for any clean tree -- a commit is mintable by
    # anyone with commit access. A clean-but-unpinned-unsigned tree
    # falls back to "tree" with the honest rejection label.
    """MIXED: honest trust-root labeling is a property; exact labels are pins"""
    cdir, pdir = _fake_tree(tmp_path)
    _git(cdir, "init", "-q")
    _git(cdir, "add", "-A")
    _git(cdir, "commit", "-qm", "init")
    ref = _pipeline_code_ref(pdir)
    assert ref["identity_basis"] == "tree"
    assert ref["git_basis_rejected"] == "unpinned-unsigned"
    assert len(ref.get("git_head", "")) == 40
    assert ref["git_dirty"] is False
    # An uncommitted edit flips the basis to the self-attested tree hash.
    (pdir / "a.py").write_text("x = 999\n", encoding="utf-8")
    ref2 = _pipeline_code_ref(pdir)
    assert ref2["identity_basis"] == "tree"
    assert ref2["git_dirty"] is True
    assert ref2["tree_sha256"] != ref["tree_sha256"]


def test_c17_receipt_carries_expanded_ref(tmp_path, monkeypatch):
    """MIXED: receipt sealing the expanded ref is a property; exact keys are pins

A live driver run seals the expanded code ref into the receipt."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("PIPELINE_SEAL_KEY", raising=False)
    wo = tmp_path / "wo.txt"
    wo.write_text(
        "Objective: Seal the expanded code identity.\n"
        "\n"
        "Development rules:\n"
        "- Preserve existing work.\n"
        "- Reuse the existing stack.\n"
        "- Keep deterministic logic deterministic.\n"
        "- Do not exceed assigned resource limits.\n"
        "\n"
        "Goal 1 [implement]: Write the probe unit.\n"
        "Done-When: probe unit yields one artifact\n",
        encoding="utf-8")
    rd = tmp_path / "runs"
    args = driver.parse_args([str(wo), "--live", "--run-dir", str(rd),
                              "--provider", "deepseek"])
    adapter = FakeAdapter(
        text_fn=lambda env: "the probe unit writes and yields probe "
                            "artifact bytes as specified")
    rc = driver.run_exec(args, "live", wo, wo.read_bytes(), adapter=adapter,
                         dispatch_client=FakeDispatchClient(),
                         sleep_fn=lambda s: None)
    assert rc == 0
    receipt = json.loads((rd / "run-receipt.json").read_text(
        encoding="utf-8"))
    ref = receipt["pipeline_code_ref"]
    assert ref["kind"] == "pipeline-tree/4"
    assert ref["provider"] == "deepseek"
    assert ref["seal_keyed"] is False
    assert ref["tree_sha256"] == _pipeline_code_ref(
        adapter=None, provider=None)["tree_sha256"]
    assert ref["files"] > 50  # pipeline/*.py + dispatch/envelope/adapters
