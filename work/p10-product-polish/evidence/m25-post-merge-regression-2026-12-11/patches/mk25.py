"""m25：PR #68 合并后回测的证据入库（只拷文本和截图；拷完逐字节核对、按类型数一遍；按值查 key）。
用法：M25_SRC=<回测输出目录> python3 mk25.py <检出> [--write]
收：顶层 summary.txt / run.out / driver.out；out/ 里的文本（.log 不收，被 .gitignore 挡着）；shots/ 里的截图；
     rerun-*/ 里的文本和截图（如果有）；主工作区的全量和 model_check 输出；驱动脚本的副本。
不收：trial/、trial-fi/、ac1-run/、demo-run/（里面有 home、clone 出来的仓库）。"""
import os, sys, hashlib
from pathlib import Path

REPO = Path(sys.argv[1]); SRC = Path(os.environ.get("M25_SRC", "/tmp/bot-r37-postmerge")); WRITE = "--write" in sys.argv
DST = REPO / "work/p10-product-polish/evidence/m25-post-merge-regression-2026-12-11"
EXTRA = [  # 回测之外、这一步自己产生的输出（跑完才存在）
    (Path("/tmp/r37-run/pytest-main.txt"), "pytest-main.txt"),
    (Path("/tmp/r37-run/model-check-main.txt"), "model-check-main.txt"),
    (Path("/tmp/r37-run/mk25.py"), "patches/mk25.py"),
    (Path("/tmp/r32-run/accept-run.sh"), "patches/accept-run.sh"),
    (Path("/tmp/r37-run/post-merge.sh"), "patches/post-merge.sh"),
    (Path("/tmp/r37-run/run-g.sh"), "patches/run-g.sh"),
    (Path("/tmp/r37-run/mk25readme.py"), "patches/mk25readme.py"),
    (Path("/tmp/r37-run/docs-r37log.py"), "patches/docs-r37log.py"),
    (Path("/tmp/r37-run/m25-facts.json"), "patches/m25-facts.json"),
    (Path("/tmp/r37-run/run-g/pytest.txt"), "pre-merge/on-928a10f5-pytest.txt"),
    (Path("/tmp/r37-run/run-g/model-check.txt"), "pre-merge/on-928a10f5-model-check.txt"),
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
            if k: plan.append((p, prefix + os.path.relpath(p, top) if prefix else os.path.relpath(p, top), k))

plan = []   # (src, dst_rel, kind)
for p in sorted(SRC.iterdir()):
    if p.is_file() and p.suffix in TEXT and p.name != "README.md":
        plan.append((p, "run/" + p.name, "text"))
add_tree(plan, SRC / "out", "run/out/")
add_tree(plan, SRC / "shots", "run/shots/")
RERUN = sorted(x for x in SRC.glob("rerun-*") if x.is_dir())   # 顶层的 rerun-*.driver 是文件，上面第一轮已经收了
for d in RERUN:
    assert not d.is_symlink(), d
    add_tree(plan, d, d.name + "/")
SUPP = Path("/tmp/r37-run/m24-supp")   # 演示里主路径走查自己拍的、m24 当时没收的截图（合并后补收）
if SUPP.is_dir():
    add_tree(plan, SUPP, "m24-supplement/")
for s, rel in EXTRA:
    plan.append((s, rel, "text"))

# 截图清单要和源目录里「清单自己的」截图对上：只数 shots/ 和 rerun-*/，trial、ac1-run、demo-run 里的不算
src_png = 0
for top in [SRC / "shots"] + RERUN:
    for root, _, files in os.walk(top):
        src_png += sum(1 for f in files if f.lower().endswith(".png"))
if SUPP.is_dir():   # 补收的那 12 张也算
    src_png += sum(1 for _, _, fs in os.walk(SUPP) for f in fs if f.lower().endswith(".png"))
n_png = sum(1 for x in plan if x[2] == "png")
print("源目录", SRC)
print("计划：文本", sum(1 for x in plan if x[2] == "text"), "截图", n_png, "；源目录里清单自己的截图", src_png)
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
    print(sorted(str(Path(r).parent) for _, r, k in plan if k == "png"))
