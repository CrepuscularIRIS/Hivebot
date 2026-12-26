"""Smoke test for a disposable Linux npm install. Never print a sign-in URL."""
import http.client
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tempfile
import time

def probe(modules, root):
    node = modules / "node-linux-x64/bin/node"
    cli = [node, modules / ".bin/dsh"]
    env = dict(HOME=str(root), DSH_HOME=str(root / ".dsh"), LANG="C.UTF-8",
               PATH=f"{node.parent}:/usr/bin:/bin")
    for cmd, expected in (([node], "v24.24.0"), (cli, "0.3.0-rc.4")):
        version = subprocess.check_output([*cmd, "--version"], cwd=root,
                                          env=env, timeout=20, text=True).strip()
        if version != expected:
            raise RuntimeError(f"Expected {expected}")
        print("version", version)
    for attempt in (1, 2):
        with tempfile.TemporaryFile(dir=root) as output:
            proc = subprocess.Popen([*cli, "web", "--no-open", "--host", "127.0.0.1",
                                     "--port", "0"], env=env, cwd=root, stdout=output,
                                    stderr=output, start_new_session=True)
            try:
                deadline = time.monotonic() + 35
                while time.monotonic() < deadline and proc.poll() is None:
                    data = os.pread(output.fileno(), 1024 * 1024, 0)
                    entry = re.search(rb"(?m)^dsh web: http://127\.0\.0\.1:(\d+)(/\?token=\S+)\r?\n", data)
                    if entry:
                        break
                    time.sleep(0.1)
                else:
                    raise RuntimeError("No loopback entry announced; raw output withheld")
                conn = http.client.HTTPConnection("127.0.0.1", int(entry[1]), timeout=5)
                try:
                    conn.request("GET", "/")
                    response = conn.getresponse()
                    response.read()
                    if response.status != 401:
                        raise RuntimeError("Expected anonymous access to be denied")
                    conn.request("GET", entry[2].decode("ascii"))
                    exchange = conn.getresponse()
                    exchange.read()
                    cookie = exchange.getheader("Set-Cookie", "").partition(";")[0]
                    if exchange.status != 303 or exchange.getheader("Location") != "./" or not cookie:
                        raise RuntimeError("Official startup sign-in failed")
                    conn.request("GET", "/", headers={"Cookie": cookie})
                    response = conn.getresponse()
                    if response.status != 200 or b"<html" not in response.read().lower():
                        raise RuntimeError(f"Unexpected web shell HTTP {response.status}")
                    print(f"web boot {attempt}: anonymous 401, official sign-in 303, session 200 HTML")
                finally:
                    conn.close()
            finally:
                if proc.poll() is None:
                    os.killpg(proc.pid, signal.SIGTERM)
                    try:
                        proc.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        os.killpg(proc.pid, signal.SIGKILL)
                        proc.wait()
                        raise

if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="hive-dsh-probe-") as home:
        probe(Path(sys.argv[1]).resolve() / "node_modules", Path(home))
