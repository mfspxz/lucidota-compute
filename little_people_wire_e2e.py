#!/usr/bin/env python3
"""nim296 rows 115/118 wire/trace/production-E2E (night lane S).

Row 115 = KEEPER local-ops agent v2 (little-people/v2/keeper,
Rust stdlib, 127.0.0.1:8742). Row 118 = FORGE builder agent v2
(little-people/v2/forge, Flask). Owner tree is non-git, so this
harness lives in compute (git custody) and hash-pins both owner
sources. Nothing live is touched: keeper runs from a temp HOME
with throwaway keys and a PATH curl shim (heartbeat + chat lanes
answered locally, every outbound URL logged — zero external
calls); forge runs from a temp copy with a throwaway FORGE_KEY
in a temp venv. Denials: 401 wrong/absent key, 400 secret-looking
chat/build input, 400 bad check/traversal/target, 404 unknown,
503 unconfigured forge, keeper empty-key fail-closed exit.
SIGKILL restart: keeper calls + forge builds counters preserved.
Residuals kept: live deploys unprobed, forge chat success lane
(external) unexercised, keeper inference is the curl shim.
No NIM. Run: python3 little_people_wire_e2e.py
"""
import hashlib
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

W = Path.home() / "workspace"
KEEPER_SRC = W / "little-people/v2/keeper/src/main.rs"
FORGE_SRC = W / "little-people/v2/forge/app.py"
KEEPER_SHA = "e5d2a334e4cda7e4f4ecf57044492bfabfa8bb761b659417ee177029fc2c47a9"
FORGE_SHA = "6af0e4c21ecae261625e6d81e7096e0f88a69a4908dc7e0ddeb66079023ae7b7"
TMP = Path(tempfile.mkdtemp(prefix="little-people-wire-"))
CHECKS = []


def check(name, cond, detail=""):
    CHECKS.append(name)
    print(("PASS" if cond else "FAIL"), name, detail)
    if not cond:
        raise AssertionError(f"{name}: {detail}")


def http(method, url, body=None, key=None):
    req = urllib.request.Request(url, method=method)
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        req.add_header("Content-Type", "application/json")
    if key:
        req.add_header("x-agent-key", key)
    try:
        with urllib.request.urlopen(req, data=data, timeout=10) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            return e.code, json.loads(raw or b"{}")
        except json.JSONDecodeError:
            return e.code, {"raw": raw.decode(errors="replace")}


def wait_port(port, proc, timeout=30):
    deadline = time.time() + timeout
    while time.time() < deadline:
        if proc.poll() is not None:
            raise AssertionError(f"proc exited {proc.returncode}")
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=1):
                return
        except OSError:
            time.sleep(0.2)
    raise AssertionError(f"port {port} never listened")


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def keeper():
    check("115 keeper source sha pinned",
          hashlib.sha256(KEEPER_SRC.read_bytes()).hexdigest()
          == KEEPER_SHA)
    home = TMP / "keeper-home"
    base = home / "workspace/little-people/v2"
    (base / "keeper").mkdir(parents=True)
    (base / "keys").mkdir(parents=True)
    (base / "keys/keeper.key").write_text("throwaway-keeper-key\n")
    (base / "keys/gate.key").write_text("throwaway-gate-key\n")
    shim = TMP / "shim"
    shim.mkdir()
    curl_log = TMP / "curl.log"
    (shim / "curl").write_text(
        "#!/usr/bin/env python3\n"
        "import sys\n"
        "data = sys.stdin.read()\n"
        f"open({str(curl_log)!r}, 'a').write(' '.join(sys.argv[1:])"
        " + ' BODY ' + data + '\\n')\n"
        "url = sys.argv[-1]\n"
        "body = ('{\"ok\":true}' if 'gate.cutecity.cc' in url else "
        "'{\"choices\":[{\"message\":{\"content\":\"pong\"}}]}')\n"
        "sys.stdout.write(body + '\\n200')\n")
    (shim / "curl").chmod(0o755)
    cargo_bin = Path.home() / ".cargo/bin"
    rustc = cargo_bin / "rustc"
    binary = TMP / "keeper"
    p = subprocess.run([str(rustc), "-O", str(KEEPER_SRC), "-o",
                        str(binary)], capture_output=True, text=True,
                       timeout=300)
    check("115 keeper rustc builds", p.returncode == 0, p.stderr[-300:])
    env = {**os.environ, "HOME": str(home),
           "PATH": f"{shim}:{os.environ['PATH']}"}
    proc = subprocess.Popen([str(binary)], env=env,
                            stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True)
    try:
        wait_port(8742, proc)
        root = "http://127.0.0.1:8742"
        code, body = http("GET", root + "/")
        check("115 GET /", code == 200 and body["agent"] == "keeper",
              str(body)[:120])
        code, body = http("GET", root + "/health")
        check("115 GET /health", code == 200 and body["ok"] is True)
        code, _ = http("GET", root + "/status")
        check("115 /status no key 401", code == 401, str(code))
        code, _ = http("GET", root + "/status", key="wrong")
        check("115 /status wrong key 401", code == 401, str(code))
        code, body = http("GET", root + "/status",
                          key="throwaway-keeper-key")
        check("115 /status keyed", code == 200
              and body["agent"] == "keeper", str(body)[:160])
        code, body = http("GET", root + "/local",
                          key="throwaway-keeper-key")
        check("115 /local facts", code == 200
              and "vm_uptime_s" in body.get("facts", {}),
              str(body)[:160])
        code, _ = http("POST", root + "/v1/chat",
                       {"messages": [{"role": "user",
                                      "content": "sk-abcdefghijklmnop"}]},
                       key="throwaway-keeper-key")
        check("115 chat secret refused 400", code == 400, str(code))
        code, body = http("POST", root + "/v1/chat",
                          {"messages": [{"role": "user",
                                         "content": "ping"}]},
                          key="throwaway-keeper-key")
        check("115 chat via curl shim pong",
              code == 200 and body.get("response") == "pong",
              str(body)[:160])
        code, _ = http("GET", root + "/nope")
        check("115 unknown route 404", code == 404, str(code))
        # SIGKILL restart: durable counters preserved.
        proc.send_signal(signal.SIGKILL)
        proc.wait(timeout=10)
        proc = subprocess.Popen([str(binary)], env=env,
                                stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True)
        wait_port(8742, proc)
        code, body = http("GET", root + "/status",
                          key="throwaway-keeper-key")
        durable = body.get("durable", {})
        check("115 SIGKILL restart calls preserved",
              code == 200 and durable.get("calls", 0) >= 1,
              str(durable))
        check("115 heartbeat pushed via shim",
              durable.get("heartbeats", 0) >= 1, str(durable))
    finally:
        if proc.poll() is None:
            proc.send_signal(signal.SIGKILL)
            proc.wait(timeout=10)
    log = curl_log.read_text() if curl_log.exists() else ""
    check("115 outbound only gate+pollinations (shimmed)",
          "gate.cutecity.cc/ingest/heartbeat" in log
          and "text.pollinations.ai" in log, log[:200])
    # Empty key fail-closed.
    (base / "keys/keeper.key").write_text("\n")
    p = subprocess.run([str(binary)], env=env, capture_output=True,
                       text=True, timeout=30)
    check("115 empty key fail-closed exit 1", p.returncode == 1,
          p.stderr[-200:])


def forge_python():
    try:
        import flask  # noqa: F401
        import requests  # noqa: F401
        return sys.executable
    except ImportError:
        venv = TMP / "venv"
        subprocess.run([sys.executable, "-m", "venv", str(venv)],
                       check=True, capture_output=True, timeout=300)
        py = venv / "bin/python"
        subprocess.run([str(py), "-m", "pip", "install", "-q",
                        "flask", "requests"], check=True,
                       capture_output=True, timeout=600)
        return str(py)


def forge():
    check("118 forge source sha pinned",
          hashlib.sha256(FORGE_SRC.read_bytes()).hexdigest()
          == FORGE_SHA)
    py = forge_python()
    work = TMP / "forge"
    work.mkdir()
    shutil.copy(FORGE_SRC, work / "app.py")
    port = free_port()
    env = {**os.environ, "FORGE_KEY": "throwaway-forge-key",
           "PORT": str(port)}
    proc = subprocess.Popen([py, "app.py"], cwd=work, env=env,
                            stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True)
    root = f"http://127.0.0.1:{port}"
    try:
        wait_port(port, proc)
        code, body = http("GET", root + "/")
        check("118 GET /", code == 200 and body["agent"] == "forge"
              and "py_compile" in body["checks"], str(body)[:160])
        code, body = http("GET", root + "/health")
        check("118 GET /health", code == 200 and body["ok"] is True)
        code, _ = http("GET", root + "/status")
        check("118 /status no key 401", code == 401, str(code))
        code, body = http("GET", root + "/status",
                          key="throwaway-forge-key")
        check("118 /status keyed", code == 200
              and body["agent"] == "forge", str(body)[:160])
        code, body = http("POST", root + "/build",
                          {"files": {"a.py": "x = 1\n"},
                           "check": "py_compile", "target": "a.py"},
                          key="throwaway-forge-key")
        check("118 /build py_compile ok",
              code == 200 and body.get("ok") is True, str(body)[:200])
        code, body = http("POST", root + "/build",
                          {"files": {"a.py": "x = (\n"},
                           "check": "py_compile", "target": "a.py"},
                          key="throwaway-forge-key")
        check("118 /build syntax error ok=false",
              code == 200 and body.get("ok") is False, str(body)[:200])
        code, _ = http("POST", root + "/build",
                       {"files": {"a.py": "x=1\n"}, "check": "shell",
                        "target": "a.py"}, key="throwaway-forge-key")
        check("118 /build bad check 400", code == 400, str(code))
        code, _ = http("POST", root + "/build",
                       {"files": {"../evil.py": "x=1\n"},
                        "check": "py_compile", "target": "../evil.py"},
                       key="throwaway-forge-key")
        check("118 /build traversal 400", code == 400, str(code))
        code, _ = http("POST", root + "/build",
                       {"files": {"a.py": "k='sk-abcdefghijklmnop1234'\n"},
                        "check": "py_compile", "target": "a.py"},
                       key="throwaway-forge-key")
        check("118 /build secret refused 400", code == 400, str(code))
        code, _ = http("POST", root + "/v1/chat",
                       {"messages": [{"role": "user",
                                      "content": "sk-abcdefghijklmnop1234"}]},
                       key="throwaway-forge-key")
        check("118 chat secret refused 400", code == 400, str(code))
        code, _ = http("POST", root + "/v1/chat", {"messages": []},
                       key="throwaway-forge-key")
        check("118 chat no messages 400", code == 400, str(code))
        proc.send_signal(signal.SIGKILL)
        proc.wait(timeout=10)
        proc = subprocess.Popen([py, "app.py"], cwd=work, env=env,
                                stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True)
        wait_port(port, proc)
        code, body = http("GET", root + "/status",
                          key="throwaway-forge-key")
        check("118 SIGKILL restart builds preserved",
              code == 200
              and body.get("durable", {}).get("builds", 0) >= 2,
              str(body)[:200])
    finally:
        if proc.poll() is None:
            proc.send_signal(signal.SIGKILL)
            proc.wait(timeout=10)
    # Unconfigured key: 503 fail-closed.
    port2 = free_port()
    env2 = {k: v for k, v in os.environ.items() if k != "FORGE_KEY"}
    env2["PORT"] = str(port2)
    proc = subprocess.Popen([py, "app.py"], cwd=work, env=env2,
                            stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True)
    try:
        wait_port(port2, proc)
        code, _ = http("GET", f"http://127.0.0.1:{port2}/status",
                       key="anything")
        check("118 unconfigured 503", code == 503, str(code))
    finally:
        if proc.poll() is None:
            proc.send_signal(signal.SIGKILL)
            proc.wait(timeout=10)


def main():
    keeper()
    forge()
    print(f"PASS {len(CHECKS)}/{len(CHECKS)} checks "
          f"(rows 115/118, state {TMP})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
