"""m27：PR #70 合并后回测的证据入库（只拷文本和截图；拷完逐字节核对、按类型数一遍；按值查 key）。
用法：M27_SRC=<回测输出目录> python3 mk27.py <检出> [--write]
收：顶层 summary.txt / run.out / driver.out；out/ 里的文本（.log 不收，被 .gitignore 挡着）；shots/ 里的截图；
     干净安装走查的每一步输出和 3 张截图、演示的每一步输出和截图（第 11、12 步是 K-075 的看点了，所以这次连它们一起收）；
     主工作区的全量和 model_check 输出；驱动脚本的副本。
不收：trial/、trial-fi/、模拟机里的 home、clone 出来的仓库。"""
import os, sys, hashlib
from pathlib import Path

REPO = Path(sys.argv[1]); SRC = Path(os.environ.get("M27_SRC", "/tmp/bot-r38-postmerge")); WRITE = "--write" in sys.argv
DST = REPO / "work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11"
RUN = Path(os.environ.get("R38_RUN", "/tmp/r38-run"))
EXTRA = [  # 回测之外、这一步自己产生的输出（跑完才存在）
    (RUN / "pytest-main.txt", "pytest-main.txt"),
    (RUN / "model-check-main.txt", "model-check-main.txt"),
    (RUN / "mk27.py", "patches/mk27.py"),
    (RUN / "accept-run.sh", "patches/accept-run.sh"),
    (RUN / "post-merge.sh", "patches/post-merge.sh"),
]
TEXT = (".txt", ".out", ".driver")
key = None
for line in Path("/home/lingxufeng/bot/app/ui/.env").read_text(encoding="utf-8").splitlines():
    if line.startswith("LITELLM_MASTER_KEY="): key = line.split("=", 1)[1].strip().strip('"').strip("'")
assert key and len(key) > 20

def kind_of(p):
    if p.suffix in TEXT: return "text"
    if p.suffix.lower() == ".png": return "png"
    return None

def add_tree(plan, top, prefix):
    for root, _, files in os.walk(top):
        for f in sorted(files):
            p = Path(root) / f; k = kind_of(p)
            if k == "text" and p.suffix == ".log": continue
            if k: plan.append((p, prefix + os.path.relpath(p, top), k))

plan = []   # (src, dst_rel, kind)
TREES = []  # (目录, 目标前缀)——截图清单也按它数
for p in sorted(SRC.iterdir()):
    if p.is_file() and p.suffix in TEXT and p.name != "README.md":
        plan.append((p, "run/" + p.name, "text"))
TREES += [(SRC / "out", "run/out/"), (SRC / "shots", "run/shots/"),
          (SRC / "ac1-run/steps", "run/clean-install-walk/steps/"), (SRC / "ac1-run/shots", "run/clean-install-walk/shots/"),
          (SRC / "demo-run/steps", "run/demo/steps/"), (SRC / "demo-run/shots", "run/demo/shots/")]
for d in sorted(SRC.glob("demo-run/run-*")):
    if d.is_dir(): TREES.append((d, "run/demo/" + d.name + "/"))
RERUN = sorted(x for x in SRC.glob("rerun-*") if x.is_dir())
for d in RERUN:
    assert not d.is_symlink(), d
    TREES.append((d, d.name + "/"))
for top, prefix in TREES:
    assert top.is_dir(), top
    add_tree(plan, top, prefix)
for s, rel in EXTRA:
    plan.append((s, rel, "text"))

src_png = sum(sum(1 for _, _, fs in os.walk(t) for f in fs if f.lower().endswith(".png")) for t, _ in TREES)
n_png = sum(1 for x in plan if x[2] == "png")
print("源目录", SRC)
print("计划：文本", sum(1 for x in plan if x[2] == "text"), "截图", n_png, "；源目录里的截图", src_png)
assert src_png == n_png, "截图清单和源目录对不上"
assert len({rel for _, rel, _ in plan}) == len(plan), "目标路径有重复"
for _, rel, _ in plan:
    assert not rel.startswith("/") and ".." not in rel.split("/"), rel
missing = [s for s, _, _ in plan if not s.is_file()]
bad = 0
if missing:
    print("还没有的（回测跑完才会有）：", [str(s) for s in missing])
for s, rel, k in plan:
    if not s.is_file(): continue
    b = s.read_bytes()
    if k == "text":
        try:
            t = b.decode("utf-8")          # 严格解码，解不了就停
        except UnicodeDecodeError as e:
            print("不是 UTF-8：", s, e); bad += 1; continue
        if key in t: print("KEY IN", s); bad += 1
    d = DST / rel
    if WRITE:
        assert not missing, "还有文件没到位，不写"
        d.parent.mkdir(parents=True, exist_ok=True); d.write_bytes(b)
        if hashlib.sha256(d.read_bytes()).digest() != hashlib.sha256(b).digest(): print("COPY DIFF", rel); bad += 1
assert bad == 0, bad
if WRITE:
    n = sum(1 for root, _, files in os.walk(DST) for f in files)
    print("入库", n, "个文件（计划", len(plan), "）；其中截图", sum(1 for root, _, files in os.walk(DST) for f in files if f.endswith(".png")))
    assert n == len(plan), "目录里有计划外的文件"