"""Check a trusted local Poteto Wish v2 checkout and an installed Hivebot. No setup."""
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine03 import PSTACK

if len(sys.argv) != 3:
    raise SystemExit("Usage: python3 -B check-wish.py HIVEBOT_APP POTETO_CHECKOUT")
app, project = (Path(p).resolve(strict=True) for p in sys.argv[1:])
host = app / "resources/app/node_modules/ds-bot/src/host"
for name, expected in PSTACK.items():
    file = host / name
    if not file.is_file() or sha256(file.read_bytes()).hexdigest() != expected:
        raise SystemExit(f"Required Pstack v1 binding missing or changed: {name}")
    print(name, expected, flush=True)
if not (project / "dsbot/pstack-flow.test.mjs").is_file():
    raise SystemExit("Use a Poteto checkout with the Pstack Flow v1 host tests")
if (project / "dsbot/pstack-flow.mjs").read_bytes() != (host / "pstack-flow.mjs").read_bytes():
    raise SystemExit("Poteto and Hivebot have different flow implementations")
with tempfile.TemporaryDirectory() as home:
    subprocess.run(["node", "--test", "dsbot/pstack-flow.test.mjs"], cwd=project,
                   env={"HOME": home, "PATH": os.environ["PATH"], "TEST_DSBOT_APP": str(app)},
                   check=True)
