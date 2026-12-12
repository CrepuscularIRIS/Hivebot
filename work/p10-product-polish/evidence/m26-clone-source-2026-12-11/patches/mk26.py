"""m26：第 38 轮（K-075、K-078）的证据入库。只拷文本和截图；拷完逐字节核对、严格 UTF-8、按值查 key、不许有个人路径。
用法：python3 mk26.py <检出> [--write]
不收：trial/、trial-fi/、模拟机里的 home、clone 下来的仓库、*.log（被 .gitignore 挡着；内容在各自的 .txt 输出里）。"""
import hashlib, os, sys
from pathlib import Path

REPO = Path(sys.argv[1]); WRITE = "--write" in sys.argv
DST = REPO / "work/p10-product-polish/evidence/m26-clone-source-2026-12-11"
RUN = Path("/tmp/r38-run"); ACC = Path("/tmp/bot-r38-accept"); SOAK = Path("/tmp/bot-r38-soak")
key = None
for line in Path("/home/lingxufeng/bot/app/ui/.env").read_text(encoding="utf-8").splitlines():
    if line.startswith("LITELLM_MASTER_KEY="): key = line.split("=", 1)[1].strip().strip('"').strip("'")
assert key and len(key) > 20
plan = []   # (src, dst_rel)


def add(src, rel):
    assert src.is_file(), src
    assert src.suffix != ".log", src
    plan.append((src, rel))


def tree(top, prefix):
    for root, _, files in os.walk(top):
        for f in sorted(files):
            p = Path(root) / f
            if p.suffix in (".txt", ".out", ".png", ".json") and p.suffix != ".log":
                add(p, prefix + os.path.relpath(p, top))


# 先红后绿
for name, rel in (("tdd-red-1.out", "red-1-first-version-of-the-tests.txt"), ("tdd-red-1b.out", "red-1b-first-version-detail.txt"),
                  ("tdd-red-2.out", "red-2.txt"), ("tdd-green-1.out", "green-1-seven-tests-failed.txt"),
                  ("tdd-green-2.out", "green-2.txt"), ("tdd-green-3.out", "green-3.txt"), ("tdd-green-4.out", "green-4.txt"),
                  ("guards-a.out", "guards-after-implementation.txt")):
    add(RUN / name, "tdd/" + rel)
# 变异、全量（提交 B 的干净检出 /tmp/bot-wt/r38m）
M = RUN / "mut-b"
add(M / "mut-r38.txt", "mutations/on-d22d100f-mut-r38.txt")
add(M / "driver.out", "mutations/driver.out")
add(M / "pytest.txt", "mutations/on-d22d100f-pytest.txt")
add(M / "model-check.txt", "mutations/on-d22d100f-model-check.txt")
add(RUN / "readings-soak.out", "mutations/../rerun-soak/readings.txt".replace("mutations/../", ""))
# 20 单元（提交 B 的干净检出）
add(RUN / "rerun/driver.out", "rerun-soak/driver.out")
add(RUN / "rerun/soak.driver", "rerun-soak/soak.driver")
add(RUN / "rerun/soak/driver.out", "rerun-soak/soak-driver.out")
add(RUN / "rerun/soak/soak.out", "rerun-soak/soak.out")
tree(SOAK / "soak-out", "rerun-soak/soak-out/")
# 入库的验收清单整遍（提交 B 的干净检出；第 11、12 步 clone 的是这个检出）
add(RUN / "rerun/accept.driver", "rerun-accept/accept.driver")
for name in ("summary.txt", "run.out", "driver.out"):
    add(ACC / name, "rerun-accept/" + name)
tree(ACC / "out", "rerun-accept/out/")
tree(ACC / "shots", "rerun-accept/shots/")
tree(ACC / "ac1-run/steps", "rerun-accept/clean-install-walk/steps/")
tree(ACC / "ac1-run/shots", "rerun-accept/clean-install-walk/shots/")
tree(ACC / "demo-run/steps", "rerun-accept/demo/steps/")
tree(ACC / "demo-run/run-1", "rerun-accept/demo/run-1/")      # main-path.txt、mp-evidence.txt、page-after*.txt、launch.txt、main-path/shots/*.png
tree(ACC / "demo-run/shots", "rerun-accept/demo/shots/")
# 这一轮的脚本、任务书、提交说明
for p in sorted(RUN.iterdir()):
    if p.is_file() and p.suffix in (".py", ".sh") and not p.name.startswith("why"):
        add(p, "patches/" + p.name)
for name in ("msg-a.txt", "msg-c.txt", "sha-a.txt", "sha-b.txt", "pr-body.md", "review-prompt.md", "recheck-prompt.md"):
    if (RUN / name).is_file():
        add(RUN / name, "patches/" + name)
for d in sorted(RUN.glob("reviews")):
    tree(d, "reviews/")

rels = [r for _, r in plan]
assert len(rels) == len(set(rels)), sorted({r for r in rels if rels.count(r) > 1})
for r in rels:
    assert not r.startswith("/") and ".." not in r.split("/"), r
n_png = sum(1 for _, r in plan if r.endswith(".png"))
print("计划：文本", len(plan) - n_png, "截图", n_png, "；合计", len(plan))
bad = 0
for s, rel in plan:
    b = s.read_bytes()
    if rel.endswith(".png"):
        if not b.startswith(b"\x89PNG"): print("不是 PNG：", s); bad += 1
        continue
    try:
        t = b.decode("utf-8")
    except UnicodeDecodeError as e:
        print("不是 UTF-8：", s, e); bad += 1; continue
    if key in t: print("KEY IN", s); bad += 1
    if "/home/lingxufeng" in t and not rel.startswith("patches/"): print("个人路径：", s); bad += 1   # patches/ 里的驱动脚本写着读 key 的文件路径（不是 key），以前的证据也是这样
if not WRITE:
    print("干跑：有问题", bad, "处")
    sys.exit(1 if bad else 0)
assert bad == 0, bad
for s, rel in plan:
    d = DST / rel; d.parent.mkdir(parents=True, exist_ok=True); d.write_bytes(s.read_bytes())
    assert hashlib.sha256(d.read_bytes()).digest() == hashlib.sha256(s.read_bytes()).digest(), rel
n = sum(1 for root, _, files in os.walk(DST) for f in files)
print("入库", n, "个文件；其中截图", sum(1 for root, _, files in os.walk(DST) for f in files if f.endswith(".png")))