#!/usr/bin/env python3
"""nim296 compute rows 253-258 wire + adversarial (night lane Q):
253 twotier CLI (route/escalate/brief, mutation, malformed denial),
254 krx-etl cargo test (sealed manifest, tamper/check-abort denials),
255 organelles adapter (--once + unix-socket serve equal receipt,
unknown/malformed denials, single-owner refusal, SIGKILL restart
stale-socket reclaim), 256 track-k collectors + gate_runner on a
temp git repo (BLOCKED without reviewer, usage exit 2), 257 track-g
six CLIs on temp fixtures, 258 contactnotes add/list + empty denial.
Temp-isolated; no provider call (no NIM), live logs untouched.
Run: python3 compute_rows253_258_wire_e2e.py
"""
import json
import os
import signal
import socket
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path

CDIR = Path(__file__).resolve().parent
TMP = Path(tempfile.mkdtemp(prefix="compute-253-258-wire-"))
ENV = {**os.environ, "PATH": str(Path.home() / ".cargo/bin") + ":" + os.environ["PATH"],
       "CARGO_BUILD_JOBS": "2"}
CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f" :: {detail}"))


def run(argv, inp=None, env=None, cwd=None, timeout=180):
    return subprocess.run(argv, input=inp, capture_output=True, text=True,
                          env=env or ENV, cwd=cwd or CDIR, timeout=timeout)


def jrun(argv, inp=None, **kw):
    p = run(argv, inp=inp, **kw)
    try:
        return p, json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        return p, {}


def main():
    # ---- 253 twotier: build once, drive the real CLI over stdin JSON
    p = run(["cargo", "build", "--offline"], cwd=CDIR / "twotier")
    check("253 twotier builds", p.returncode == 0, p.stderr[-400:])
    tt = str(CDIR / "twotier/target/debug/twotier")
    p, r = jrun([tt, "route"], '{"task_class":"reasoning","task_id":"t-1"}')
    check("253 route reasoning->thinking", r.get("tier") == "thinking", r)
    p, r = jrun([tt, "route"], '{"task_class":"lookup","task_id":"t-2"}')
    check("253 route mutation lookup->fast", r.get("tier") == "fast", r)
    p, r = jrun([tt, "escalate"], '{"status":"success","confidence":0.3}')
    check("253 escalate low-confidence", r.get("decision") == "escalate", r)
    p, r = jrun([tt, "escalate"], '{"status":"success","confidence":0.99}')
    check("253 clean pass stays", r.get("decision") == "stay", r)
    p = run([tt, "brief"],
            inp='{"brief":"Do X.","reason":"verifier_rejection","failure_note":"empty"}')
    check("253 brief carries failure", p.returncode == 0
          and "Do X." in p.stdout and "empty" in p.stdout, p.stdout + p.stderr)
    p = run([tt, "escalate"], inp='{"status":"bogus"}')
    check("253 unknown status denied (no silent success)", p.returncode == 2,
          p.stdout + p.stderr)
    p = run([tt, "route"], inp="not json")
    check("253 malformed stdin denied", p.returncode != 0, p.stdout + p.stderr)
    p = run([tt, "bogus"], inp="{}")
    check("253 unknown subcommand denied", p.returncode != 0, p.stdout + p.stderr)

    # ---- 254 krx-etl: unit suite is the sealed-manifest proof
    p = run(["cargo", "test", "--offline", "-p", "krx-etl"],
            cwd=CDIR / "etl-scaffold")
    check("254 krx-etl tests (chain/tamper/check-abort)",
          p.returncode == 0 and "5 passed" in p.stdout, (p.stdout + p.stderr)[-400:])

    # ---- 255 adapter: --once vs socket serve, equal receipt
    seal_file = TMP / "sealme.txt"
    seal_file.write_text("adapter wire body\n")
    req = {"id": 1, "codon": "ci", "op": "seal", "input": {"path": str(seal_file)}}
    p, r1 = jrun([sys.executable, "organelles/adapter.py", "--once"],
                 json.dumps(req))
    check("255 adapter --once seal ok", r1.get("ok") is True, r1)
    req2 = {"id": 2, "codon": "ci", "op": "verify_seal",
            "input": {"path": str(seal_file)}}
    p, r = jrun([sys.executable, "organelles/adapter.py", "--once"],
                 json.dumps(req2))
    check("255 adapter verify_seal ok", r.get("ok") is True, r)
    seal_file.write_text("tampered\n")
    p, r = jrun([sys.executable, "organelles/adapter.py", "--once"],
                 json.dumps(req2))
    out = r.get("output")
    ok_flag = out[0] if isinstance(out, list) else (out or {}).get("ok")
    check("255 tampered seal not ok", ok_flag is False or r.get("ok") is False, r)
    p, r = jrun([sys.executable, "organelles/adapter.py", "--once"],
                 json.dumps({"id": 3, "codon": "zz", "op": "nope", "input": {}}))
    check("255 unknown op rejected", r.get("ok") is False, r)
    p, r = jrun([sys.executable, "organelles/adapter.py", "--once"],
                 json.dumps({"codon": "ci"}))
    check("255 malformed request rejected", r.get("ok") is False, r)

    sock = str(TMP / "adapter.sock")
    srv = subprocess.Popen([sys.executable, "organelles/adapter.py", "--sock", sock],
                           cwd=CDIR, env=ENV, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True)
    try:
        for _ in range(50):
            if os.path.exists(sock):
                break
            time.sleep(0.1)

        def ask(payload):
            s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            s.settimeout(10)
            s.connect(sock)
            s.sendall((json.dumps(payload) + "\n").encode())
            data = b""
            while b"\n" not in data:
                data += s.recv(65536)
            s.close()
            return json.loads(data.splitlines()[0])

        seal_file.write_text("adapter wire body\n")
        r_sock = ask(req)
        check("255 socket seal equal receipt to --once",
              r_sock.get("ok") is True and r_sock.get("receipt") == r1.get("receipt"),
              (r_sock, r1))
        p = run([sys.executable, "organelles/adapter.py", "--sock", sock], timeout=20)
        check("255 second instance refused (single-owner)",
              p.returncode != 0 and "live adapter" in (p.stdout + p.stderr),
              p.stdout + p.stderr)
        srv.send_signal(signal.SIGKILL)
        srv.wait(timeout=10)
        srv = subprocess.Popen(
            [sys.executable, "organelles/adapter.py", "--sock", sock],
            cwd=CDIR, env=ENV, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True)
        for _ in range(50):
            try:
                r = ask({"id": 9, "codon": "ci", "op": "suspend", "input": {}})
                break
            except OSError:
                time.sleep(0.1)
        check("255 SIGKILL restart reclaims stale socket", r.get("ok") is True, r)
    finally:
        srv.kill()
        srv.wait(timeout=10)

    # ---- 256 track-k: collectors + gate on a temp git repo
    repo = TMP / "repo"
    repo.mkdir()
    (repo / "LICENSE").write_text("MIT License\n")
    (repo / "Cargo.toml").write_text('[package]\nname="x"\nversion="0.1.0"\n')
    (repo / "main.py").write_text("print('hi')\n")
    for argv in (["git", "init", "-q"], ["git", "add", "-A"],
                 ["git", "-c", "user.email=a@b.c", "-c", "user.name=t",
                  "commit", "-qm", "init"]):
        run(argv, cwd=repo)
    ev = TMP / "evidence"
    ev.mkdir()
    tk = CDIR / "operator-artifacts/track-k"
    for coll, out_name in [("collect_license.py", "license.json"),
                           ("collect_deps.py", "deps.json"),
                           ("collect_secrets.py", "secrets.json"),
                           ("collect_build.py", "build.json")]:
        p = run([sys.executable, str(tk / "collectors" / coll),
                 str(repo), str(ev / out_name), "60"], timeout=120)
        check(f"256 {coll} writes evidence",
              p.returncode == 0 and (ev / out_name).exists(),
              (p.stdout + p.stderr)[-300:])
    p, r = jrun([sys.executable, str(tk / "gate_runner.py"),
                 str(ev), "laneq", "PASS", str(TMP / "verdict.json")])
    check("256 gate BLOCKED without reviewer decision (fail-closed)",
          r.get("verdict") == "BLOCKED", r)
    p = run([sys.executable, str(tk / "gate_runner.py"), "--help"])
    check("256 gate usage exit 2, no traceback",
          p.returncode == 2 and "Traceback" not in p.stderr, p.stderr)
    p = run([sys.executable, str(tk / "collectors/collect_deps.py")])
    check("256 collector usage exit 2, no traceback",
          p.returncode == 2 and "Traceback" not in p.stderr, p.stderr)

    # ---- 257 track-g six CLIs
    g = CDIR / "operator-artifacts/track-g"
    photo = TMP / "a.jpg"
    photo.write_bytes(b"\xff\xd8fake")
    p = run([sys.executable, str(g / "media-tagger/tagger.py"),
             "add", str(photo), "sunset"])
    q = run([sys.executable, str(g / "media-tagger/tagger.py"),
             "list", str(photo)])
    check("257 tagger add/list", p.returncode == 0 and "sunset" in q.stdout,
          p.stdout + p.stderr + q.stdout)
    p = run([sys.executable, str(g / "album-curator/curator.py"),
             str(TMP), "--out", str(TMP / "album.json")])
    check("257 curator manifest", p.returncode == 0
          and (TMP / "album.json").exists(), p.stdout + p.stderr)
    transcript = TMP / "t.txt"
    transcript.write_text(
        "[00:01] The harbour lights came on at dusk over the water.\n"
        "[00:20] A ferry crossed the harbour slowly toward the lights.\n"
        "[00:40] Dinner was soup and bread by the window.\n")
    p = run([sys.executable, str(g / "audio-summarizer/summarizer.py"),
             str(transcript), "--sentences", "1"])
    check("257 summarizer verbatim bullet", p.returncode == 0
          and p.stdout.strip() != "", p.stdout + p.stderr)
    p = run([sys.executable, str(g / "podcast-clipper/clipper.py"),
             str(transcript), "--keywords", "harbour"])
    check("257 clipper finds harbour clip", p.returncode == 0
          and "harbour" in p.stdout, p.stdout + p.stderr)
    wav_in = TMP / "in.wav"
    with wave.open(str(wav_in), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(8000)
        w.writeframes(b"\x00\x00" * 8000 * 5)
    p = run([sys.executable, str(g / "ringtone-maker/ringtone.py"),
             str(wav_in), "--out", str(TMP / "r.wav"), "--seconds", "2"])
    dur = None
    if (TMP / "r.wav").exists():
        with wave.open(str(TMP / "r.wav"), "rb") as w:
            dur = w.getnframes() / w.getframerate()
    check("257 ringtone trimmed to 2s", p.returncode == 0 and dur == 2.0,
          (p.stdout + p.stderr, dur))
    p = run([sys.executable, str(g / "voice-memo-log/memolog.py"),
             "--logdir", str(TMP / "memos"), "add", "lane q memo"])
    q = run([sys.executable, str(g / "voice-memo-log/memolog.py"),
             "--logdir", str(TMP / "memos"), "search", "lane"])
    check("257 memolog add/search", p.returncode == 0 and "lane q memo" in q.stdout,
          p.stdout + p.stderr + q.stdout)

    # ---- 258 contactnotes
    cn = CDIR / "dogfood-inputs/track-c/contactnotes/contactnotes.py"
    env = {**ENV, "CONTACTNOTES_STORE": str(TMP / "contacts.jsonl")}
    p = run([sys.executable, str(cn), "add", "Fictional Fern",
             "--note", "wire"], env=env)
    q = run([sys.executable, str(cn), "list"], env=env)
    check("258 contactnotes add/list persists",
          p.returncode == 0 and "Fictional Fern: wire" in q.stdout,
          p.stdout + p.stderr + q.stdout)
    p = run([sys.executable, str(cn), "add", "  "], env=env)
    check("258 empty name denied", p.returncode == 1, p.stdout + p.stderr)

    print(f"compute_rows253_258_wire_e2e: "
          f"{sum(ok for _, ok in CHECKS)}/{len(CHECKS)} checks PASS")
    return 0 if all(ok for _, ok in CHECKS) else 1


if __name__ == "__main__":
    sys.exit(main())
