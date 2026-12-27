"""Compare public OpenCode catalogs with this install. Read no user credentials."""
import json
from pathlib import Path
import re
import sys
import subprocess

root = Path(sys.argv[1]).resolve() / "resources/app"
models = root / "node_modules/@earendil-works/pi-ai/dist/providers/data"
for provider, path, ids in [
    ("opencode-go","zen/go",["kimi-k3.1-pro","deepseek-v4.1-flash","glm-5.4","hy4-flash","minimax-m4"]),
    ("opencode","zen",["hy4-flash-free"]),
]:
    url = "https://opencode.ai/" + path + "/v1/models"
    print(url)
    response = subprocess.check_output(["curl","-q","--fail","--silent","--show-error","--max-time","25",url])
    catalog = {m["id"]:m for m in json.loads(response)["data"]}
    data = json.loads((models / (provider+".json")).read_text())
    packaged = {m["id"]:m for entries in data.values() for m in entries.values()}
    for model in ids:
        entry = catalog[model]
        assert entry["capabilities"]["tools"]["supported"] is True
        assert "image/png" in entry["modalities"]["input"]
        assert "image" in packaged[model]["input"]
        if model.startswith("hy4"):
            assert "hy4.1 flash" in entry["name"].lower()
            assert "hy4.1 flash" in packaged[model]["name"].lower()
        print(provider+"/"+model, entry["name"], "tools=yes image=yes packaged=yes")
assert not (root / "node_modules/dsh-superagent").exists()
files = [root / "package.json",root / "hive-engine.json"]
for folder in [root/"src",root/"node_modules/ds-bot/src/host"]:
    files.extend(f for f in folder.rglob("*") if f.suffix in (".js",".cjs",".mjs",".py"))
assert not any(re.search("superagent",f.read_text(),re.I) for f in files)
print("PASS no dsh-superagent package or SuperAgent references in app manifest, engine stamp, shell and host code")
