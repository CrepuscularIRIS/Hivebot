#!/usr/bin/env python3
"""m26 的第二批：第 38 轮返修（提交 E 到 J）的证据入库。只拷文本和截图；拷完逐字节核对、严格 UTF-8、按值查 key、不许有个人路径。
用法：python3 mk26b.py <检出> [--write]
收：返修先红后绿的输出（clone 的地址那三份；开场判据 A3 那一份）；提交 J（fa85326b）的干净检出上的变异、全量、model_check、
     入库的验收清单整遍（第 11、12 步 clone 的是这个检出）和 20 单元；这一批的脚本和提交说明。
第二批跑了三遍，前两遍的记录也收：
  rerun-stopped-1/    第一遍（8bbd5bc7）：被测提交自己带着一条红的全量（m26 的 SHA256SUMS 漏了 reviews/），清单起到第 1 步就停了；
                      只收总驱动的输出和那一遍全量的尾部。
  rerun-2-prev-*、    第二遍（e1de334c）：四段都跑完了；清单第 8 步不一致——开场判据 A3 把 Chief 回答里的「Chief of Staff」
  on-e1de334c-*       当成迟到的开场（判据的假 FAIL，K-080）。这一遍的变异、全量、model_check、清单、20 单元都收，数在 README 里单列；
                      对着它的会话文件重判的输出（旧判据 FAIL、修好的 PASS）和诊断脚本也收。
不收：trial/、模拟机里的 home、clone 下来的仓库、*.log（被 .gitignore 挡着）。
多查一条：被测检出的路径（这一遍 /tmp/bot-wt/r38k，前一遍 /tmp/bot-wt/r38i）不许出现在走查、演示的输出和清单自己的汇总里——返修修的就是它。
      第 2、8 步的输出里安装器（provision.sh）会打印插件的源码路径（在这个检出里），那是另一回事，不在查的范围。"""
import hashlib, os, re, sys
from pathlib import Path

REPO = Path(sys.argv[1]); WRITE = "--write" in sys.argv
DST = REPO / "work/p10-product-polish/evidence/m26-clone-source-2026-12-11"
RUN = Path("/tmp/r38-run")
H = RUN / "rerun-k"; ACC = Path("/tmp/bot-r38k-accept"); SOAK = Path("/tmp/bot-r38k-soak"); CHECKOUT = "/tmp/bot-wt/r38k"
P = RUN / "rerun-i"; PACC = Path("/tmp/bot-r38i-accept"); PSOAK = Path("/tmp/bot-r38i-soak"); PCHECKOUT = "/tmp/bot-wt/r38i"
OLD = RUN / "rerun-h"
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
            if p.suffix in (".txt", ".out", ".png", ".json"):
                add(p, prefix + os.path.relpath(p, top))


H8 = re.search(r"被测提交 ([0-9a-f]{8})", (H / "driver.out").read_text(encoding="utf-8")).group(1)
# ---- 返修的先红后绿（clone 的地址三份）
add(RUN / "tdd-red-3.txt", "tdd/red-3-rework-first-version.txt")
add(RUN / "tdd-green-5.txt", "tdd/green-5-rework-three-files.txt")
# ---- 返修的先红后绿（开场判据 A3）
add(RUN / "tdd-red-4.txt", "tdd/red-4-a3-first-version.txt")
add(RUN / "tdd-green-6.txt", "tdd/green-6-a3-three-files.txt")
add(RUN / "a3-rejudge.txt", "mutations/on-e1de334c-a3-rejudge.txt")
add(RUN / "a3-diag-old.txt", "mutations/on-e1de334c-a3-diag.txt")
# ---- 变异、全量（提交 J 的干净检出）
add(H / "mut-r38b.txt", "mutations/on-%s-mut-r38b.txt" % H8)
add(H / "mut-a3.txt", "mutations/on-%s-mut-a3.txt" % H8)
add(H / "full/pytest.txt", "mutations/on-%s-pytest.txt" % H8)
add(H / "full/model-check.txt", "mutations/on-%s-model-check.txt" % H8)
add(H / "driver.out", "rerun-2-driver.out")
# ---- 第二遍（e1de334c）的记录
add(P / "driver.out", "rerun-2-prev-driver.out")
add(P / "mut-r38b.txt", "mutations/on-e1de334c-mut-r38b.txt")
add(P / "full/pytest.txt", "mutations/on-e1de334c-pytest.txt")
add(P / "full/model-check.txt", "mutations/on-e1de334c-model-check.txt")
add(P / "accept.driver", "rerun-accept-2-prev/accept.driver")
for name in ("summary.txt", "run.out", "driver.out"):
    add(PACC / name, "rerun-accept-2-prev/" + name)
tree(PACC / "out", "rerun-accept-2-prev/out/")
add(P / "soak.driver", "rerun-soak-2-prev/soak.driver")
add(P / "soak/driver.out", "rerun-soak-2-prev/soak-driver.out")
add(P / "soak/soak.out", "rerun-soak-2-prev/soak.out")
tree(PSOAK / "soak-out", "rerun-soak-2-prev/soak-out/")
# ---- 第一遍（8bbd5bc7）停掉的记录
add(OLD / "driver.out", "rerun-stopped-1/driver.out")
add(RUN / "rerun-stopped-1-pytest-tail.txt", "rerun-stopped-1/pytest-tail.txt")
# ---- 入库的验收清单整遍（提交 J）
add(H / "accept.driver", "rerun-accept-2/accept.driver")
for name in ("summary.txt", "run.out", "driver.out"):
    add(ACC / name, "rerun-accept-2/" + name)
tree(ACC / "out", "rerun-accept-2/out/")
tree(ACC / "shots", "rerun-accept-2/shots/")
tree(ACC / "ac1-run/steps", "rerun-accept-2/clean-install-walk/steps/")
tree(ACC / "ac1-run/shots", "rerun-accept-2/clean-install-walk/shots/")
tree(ACC / "demo-run/steps", "rerun-accept-2/demo/steps/")
tree(ACC / "demo-run/run-1", "rerun-accept-2/demo/run-1/")
tree(ACC / "demo-run/shots", "rerun-accept-2/demo/shots/")
# ---- 20 单元（提交 J）
add(H / "soak.driver", "rerun-soak-2/soak.driver")
add(H / "soak/driver.out", "rerun-soak-2/soak-driver.out")
add(H / "soak/soak.out", "rerun-soak-2/soak.out")
tree(SOAK / "soak-out", "rerun-soak-2/soak-out/")
# ---- 这一批的脚本、任务书、提交说明（只收新的：已经在库里的不碰）
NEW = ["mutate-r38b.py", "mutate-a3.py", "a3-diag.py", "rerun-2.sh", "rerun-3.sh", "mk26b.py", "mk26facts-b.py", "docs-r38b.py", "docs-r38c.py",
       "recheck-prompt.md", "msg-e.txt", "msg-f.txt", "msg-g.txt", "msg-h.txt", "msg-i.txt", "msg-j.txt",
       "sha-e.txt", "sha-f.txt", "sha-h.txt", "sha-i.txt", "sha-j.txt"]
for name in NEW:
    if (RUN / name).is_file():
        add(RUN / name, "patches/" + name)

SCOPE2 = {r for r in [x for _, x in plan] if r.startswith(("rerun-accept-2/clean-install-walk/", "rerun-accept-2/demo/"))} | {
    "rerun-accept-2/summary.txt", "rerun-accept-2/run.out", "rerun-accept-2/accept.driver", "rerun-accept-2/driver.out", "rerun-2-driver.out"}
SCOPEP = {r for r in [x for _, x in plan] if r.startswith("rerun-accept-2-prev/out/1")} | {
    "rerun-accept-2-prev/summary.txt", "rerun-accept-2-prev/run.out", "rerun-accept-2-prev/accept.driver", "rerun-accept-2-prev/driver.out", "rerun-2-prev-driver.out"}
rels = [r for _, r in plan]
assert len(rels) == len(set(rels)), sorted({r for r in rels if rels.count(r) > 1})
for r in rels:
    assert not r.startswith("/") and ".." not in r.split("/"), r
already = [r for r in rels if (DST / r).exists()]
n_png = sum(1 for _, r in plan if r.endswith(".png"))
print("计划：文本", len(plan) - n_png, "截图", n_png, "；合计", len(plan), "；库里已有的", len(already), already[:6])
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
    if "/home/lingxufeng" in t and not rel.startswith("patches/"): print("个人路径：", s); bad += 1   # patches/ 里的驱动脚本写着读 key 的文件路径（不是 key）
    # 被测检出的路径不许进输出：第三遍的清单、走查、演示和驱动；第二遍的也是（修已经在 e1de334c 里）
    if rel in SCOPE2 and CHECKOUT in t: print("被测检出的路径进了输出：", s); bad += 1
    if rel in SCOPEP and PCHECKOUT in t: print("前一遍被测检出的路径进了输出：", s); bad += 1
if not WRITE:
    print("干跑：有问题", bad, "处")
    sys.exit(1 if bad else 0)
assert bad == 0, bad
for s, rel in plan:
    d = DST / rel; d.parent.mkdir(parents=True, exist_ok=True); d.write_bytes(s.read_bytes())
    assert hashlib.sha256(d.read_bytes()).digest() == hashlib.sha256(s.read_bytes()).digest(), rel
n = sum(1 for root, _, files in os.walk(DST) for f in files)
print("入库", n, "个文件；其中截图", sum(1 for root, _, files in os.walk(DST) for f in files if f.endswith(".png")))
