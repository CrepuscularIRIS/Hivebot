"""Capture actual launcher diagnostics in a disposable Linux terminal."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

from PIL import ImageGrab

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "quiet-replay"))
from guard import verify

verify()
home = Path.home()
out = Path(sys.argv[2]).resolve()
out.mkdir()
app = Path(sys.argv[1]).resolve(strict=True)
fake = home / "incompatible"
manifest = fake / "resources/app/package.json"
manifest.parent.mkdir(parents=True)
manifest.write_text(json.dumps({"version": "0.4.7"}))
adapter = root.parents[1] / "integrations/rakazo"
xterm = shutil.which("xterm") or app / "hive-deps/bin/xterm"
env = dict(os.environ, LD_LIBRARY_PATH=str(app / "hive-deps/lib/x86_64-linux-gnu"))
# Use the original scripts for both checks. Only the bad package manifest is synthetic.
script = """
set -e
if bash "$1/local-start.sh" "$2" 2>&1 | tee "$4/failed.txt"; then exit 2; fi
test ! -e "$HOME/.local/share/hivebot-local"
echo
echo 'Checking the replacement build'
python3 -IB "$1/runtime_check.py" "$3" | tee "$4/repaired.txt"
"""
proc = subprocess.Popen(
    [
        xterm,
        "-hold",
        "-geometry",
        "96x9+0+0",
        "-fa",
        "monospace",
        "-fs",
        "13",
        "-e",
        "/bin/bash",
        "-o",
        "pipefail",
        "-c",
        script,
        "--",
        adapter,
        fake,
        app,
        out,
    ],
    env=env,
)
try:
    for _ in range(90):
        if (out / "repaired.txt").exists() and (out / "repaired.txt").stat().st_size:
            break
        assert proc.poll() is None
        time.sleep(0.1)
    assert "DS-Bot version 0.4.7, expected 0.4.15" in (out / "failed.txt").read_text()
    assert "DS-Bot 0.4.15 + DSH 0.3.0-rc.5" in (out / "repaired.txt").read_text()
    time.sleep(0.6)
    ImageGrab.grab(xdisplay=os.environ["DISPLAY"], bbox=(0, 0, 1220, 258)).save(
        out / "version.png"
    )
    print(
        "PASS incompatible version stopped before profile creation, replacement manifests accepted"
    )
finally:
    if proc.poll() is None:
        proc.terminate()
    proc.wait(timeout=7)
