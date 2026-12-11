"""把修好之后的那一遍重跑的输出收进 m22/rerun-2/。文本严格按 UTF-8 解码；按值查 key（字节），命中就停。"""
import sys
from pathlib import Path
dst = Path(sys.argv[1]) / "rerun-2"
key = [l.split("=", 1)[1].strip().strip('"').strip("'") for l in Path("/home/lingxufeng/bot/app/ui/.env").read_text().splitlines() if l.startswith("LITELLM_MASTER_KEY=")][0].encode()
files = {
 "driver.out": "/tmp/r36-accept/driver.out", "soak.out": "/tmp/r36-accept/soak.out", "demo.out": "/tmp/r36-accept/demo.out",
 "soak-out/soak.json": "/tmp/bot-r36-soak/soak-out/soak.json", "soak-out/health-check.out": "/tmp/bot-r36-soak/soak-out/health-check.out",
 "soak-out/fresh-boot.out": "/tmp/bot-r36-soak/soak-out/fresh-boot.out", "soak-out/no-echo.out": "/tmp/bot-r36-soak/soak-out/no-echo.out",
 "soak-out/chief-native.out": "/tmp/bot-r36-soak/soak-out/chief-native.out", "soak-out/authorship.out": "/tmp/bot-r36-soak/soak-out/authorship.out",
}
for n in (1, 2, 3):
    files["demo/run-%d/main-path.txt" % n] = "/tmp/bot-r36-demo/run-%d/main-path.txt" % n
for p in sorted(Path("/tmp/bot-r36-demo/steps").glob("*.txt")):
    files["demo/steps/" + p.name] = str(p)
shots = {"demo/shots/result-1.png": "result-1.png", "demo/shots/result-2.png": "result-2.png", "demo/shots/result-3.png": "result-3.png",
         "demo/shots/new-bot-1.png": "new-bot-1.png", "demo/shots/chief-opening-1.png": "chief-opening-1.png"}
n = 0
for rel, src in files.items():
    b = Path(src).read_bytes()
    assert key not in b, "key 命中：" + src
    if not rel.endswith(".png"): b.decode("utf-8", "strict")
    out = dst / rel; out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(b); n += 1
print("copied", n)
