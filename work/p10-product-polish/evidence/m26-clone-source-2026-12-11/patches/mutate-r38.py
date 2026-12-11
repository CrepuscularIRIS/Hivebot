#!/usr/bin/env python3
"""第 38 轮的变异检查（K-075、K-078）。用法：python3 mutate-r38.py <干净检出> <输出文件>

每一项：改一处 -> 跑三份测试（clone_source、engine_pids、verdict_rerun_findings）-> 按字节还原。
pytest 退出码不是 0 记 KILLED，是 0 记 SURVIVED；锚点对不上记 SKIPPED（算作者的错，不算变异通过）。
第 0 项反过来：把五份脚本还原成实现之前的样子（08b0d635），三份测试必须变红——「先红后绿」的红是在最后的测试上重新取的。
跑完断言检出是干净的。
"""
import os
import subprocess
import sys
from pathlib import Path

R = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2])
assert subprocess.run(["git", "-C", str(R), "status", "--porcelain"], capture_output=True, text=True).stdout.strip() == "", "检出不干净"
HEAD = subprocess.run(["git", "-C", str(R), "rev-parse", "--short=8", "HEAD"], capture_output=True, text=True).stdout.strip()
E = "work/p10-product-polish/evidence/"
WALK = E + "m1-clean-install-2026-12-09/scripts/ac1-walk.sh"
LIB1 = E + "m1-clean-install-2026-12-09/scripts/ac1-lib.sh"
ACCEPT = E + "m15-wait-window-2026-12-09/scripts/accept.sh"
SOAK = E + "m3-soak-20-2026-12-08/scripts/soak-20.sh"
EP = "scripts/lib/engine-pids.sh"
TESTS = ["scripts/tests/clone_source_test.py", "scripts/tests/engine_pids_test.py", "scripts/tests/verdict_rerun_findings_test.py"]
OLD = "08b0d635"      # 实现之前的 main
URL = "https://github.com/CrepuscularIRIS/Hivebot"

MUTS = [
    ("A01", WALK, 'git clone "$1" Hivebot', "git clone " + URL, 1, "clone 的命令又写死公开地址"),
    ("A02", WALK, '  *://*@*) CLONE_KIND="地址（带着用户名或令牌，不写）" ;;   # 形如 https://用户:令牌@主机/…：地址不进输出\n', "", 1, "带着令牌的地址照写"),
    ("A03", WALK, '  *) CLONE_KIND="本地检出" ;;', '  *) CLONE_KIND="$AC1_CLONE_URL" ;;', 1, "本地路径照写"),
    ("A04", WALK, 'http://*|https://*|git://*|ssh://*) CLONE_KIND="$AC1_CLONE_URL" ;;', 'http://*|https://*|git://*|ssh://*) CLONE_KIND="本地检出" ;;', 1, "地址一律写成「本地检出」"),
    ("A05", WALK, ':-' + URL + '}"   # 要测某个提交', ':-}"   # 要测某个提交', 1, "默认值改没了"),
    ("A06", WALK, "运行目录 $AC1；clone 来源：$CLONE_KIND）", "运行目录 $AC1）", 2, "结论行不写 clone 的来源"),
    ("A07", WALK, 'git clone（$os；clone 来源：$CLONE_KIND）"', "git clone（$os）", 1, "clone 那一步不写来源"),
    ("A08", WALK, '  git@*) CLONE_KIND="$AC1_CLONE_URL" ;;                   # scp 的写法，@ 前面是用户名\n', "", 1, "scp 写法的地址被当成路径"),
    ("B01", LIB1, 'bash --noprofile --norc -c "$@"', 'bash --noprofile --norc -c "$*"', 1, "user 又把参数拼成一个字符串"),
    ("C01", ACCEPT, 'env AC1_CLONE_URL="$CLONE" bash "$E/m1-clean-install', 'bash "$E/m1-clean-install', 1, "清单不把 clone 地址传给第 11 步"),
    ("C02", ACCEPT, 'env DEMO_CLONE_URL="$CLONE" bash scripts/demo/demo-run.sh', "bash scripts/demo/demo-run.sh", 1, "清单不把 clone 地址传给第 12 步"),
    ("C03", ACCEPT, 'CLONE="${ACCEPT_CLONE_URL:-$REPO}"', 'CLONE="${ACCEPT_CLONE_URL:-' + URL + '}"', 1, "清单的默认值又是公开仓库"),
    ("C04", ACCEPT, "clone 自：$CLONE_KIND（这两步", "clone 自：$CLONE（这两步", 1, "汇总里原样写 clone 的地址"),
    ("C05", ACCEPT, '  *://*@*) CLONE_KIND="地址（带着用户名或令牌，不写）" ;;   # 形如 https://用户:令牌@主机/…：地址不进汇总\n', "", 1, "汇总里照写带着令牌的地址"),
    ("C06", ACCEPT, '  *) CLONE_KIND="这个检出（不写本地的路径）" ;;', '  *) CLONE_KIND="$REPO" ;;', 1, "汇总里照写本地的路径"),
    ("C07", ACCEPT, '  git@*) CLONE_KIND="$CLONE" ;;                           # scp 的写法，@ 前面是用户名\n', "", 1, "scp 写法的地址在汇总里被当成路径"),
    ("C08", ACCEPT, '（这两步克隆到的提交应当等于上面 repo 那一行的）" | tee -a "$SUMMARY"', '（这两步克隆到的提交应当等于上面 repo 那一行的）" | cat > /dev/null', 1, "汇总里不写 clone 的来源"),
    ("D01", EP, 'if [ -n "${1:-}" ]; then want=', 'if [ -n "" ]; then want=', 1, "给了 home 也不过滤"),
    ("D02", EP, '''[ "$(readlink -f -- "$eh" 2>/dev/null || printf '%s' "$eh")" = "$want" ] || continue''', '''[ "$eh" = "$want" ] || continue''', 1, "引擎记的 home 不先过 readlink"),
    ("D03", EP, '''want="$(readlink -f -- "$1/.ds-bot" 2>/dev/null || printf '%s/.ds-bot' "$1")"''', '''want="$1/.ds-bot"''', 1, "要找的 home 不先过 readlink"),
    ("E01", SOAK, 'ENGINES="$(engine_pids "$T/home-fresh")"', 'ENGINES="$(engine_pids)"', 1, "收后又数全机器的"),
    ("E02", SOAK, 'BEFORE="$(engine_pids "$T/home-fresh")"', 'BEFORE=""', 1, "收之前不数"),
    ("E03", SOAK, 'LINE:[ "$(echo $BEFORE | wc -w)" -ge 1 ] || echo "注意', "", 1, "收之前数不到也不出「注意」"),
    ("E04", SOAK, '[ "$(echo $BEFORE | wc -w)" -ge 1 ] || echo "注意', '[ "$(echo $BEFORE | wc -w)" -eq 0 ] || echo "注意', 1, "「注意」的条件反了"),
    ("E05", SOAK, '收之前数到 $(echo $BEFORE | wc -w) 个，应不少于 1）"', "收之前数到 1 个，应不少于 1）", 1, "收之前的个数写死成 1"),
    ("E06", SOAK, 'kill -TERM -- "-$LP" 2>/dev/null', 'kill -TERM "$LP" 2>/dev/null', 1, "只杀启动器，不杀它那一组"),
]


def run_tests():
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *TESTS], cwd=R, env=env,
                       capture_output=True, text=True, timeout=900)
    tail = [l for l in r.stdout.splitlines() if l.strip()]
    return r.returncode, (tail[-1] if tail else "")


def git(*a):
    subprocess.run(["git", "-C", str(R), *a], check=True, capture_output=True)


OUT.parent.mkdir(parents=True, exist_ok=True)
lines = ["# 被测提交 %s（干净检出 %s）；三份测试：%s" % (HEAD, R, "、".join(t.split("/")[-1] for t in TESTS))]
rc, tail = run_tests()
lines.append("BASELINE rc=%d %s" % (rc, tail))
assert rc == 0, "没改之前就有不过的，变异检查没有意义"
killed = survived = skipped = 0
for mid, rel, old, new, n, what in MUTS:
    p = R / rel
    orig = p.read_bytes()
    text = orig.decode("utf-8")
    if old.startswith("LINE:"):
        head = old[5:]
        hit = [l for l in text.split("\n") if l.startswith(head)]
        if len(hit) != 1:
            lines.append("SKIPPED %s %s（以这一行开头的有 %d 行）" % (mid, rel, len(hit)))
            skipped += 1
            continue
        text = text.replace(hit[0] + "\n", "", 1)
    else:
        if text.count(old) != n:
            lines.append("SKIPPED %s %s（锚点对上 %d 处，应 %d 处）" % (mid, rel, text.count(old), n))
            skipped += 1
            continue
        text = text.replace(old, new)
    p.write_bytes(text.encode("utf-8"))
    rc, tail = run_tests()
    p.write_bytes(orig)
    if rc != 0:
        killed += 1
        lines.append("KILLED   %s %s" % (mid, what))
    else:
        survived += 1
        lines.append("SURVIVED %s %s" % (mid, what))
    lines.append("         %s" % tail)

# 第 0 项：实现都不要（还原成 08b0d635 的五份脚本），三份测试必须红
files = [WALK, LIB1, ACCEPT, SOAK, EP]
git("checkout", OLD, "--", *files)
rc, tail = run_tests()
git("checkout", "HEAD", "--", *files)
lines.append("%s M00 五份脚本还原成 %s 的样子（实现都没有）" % ("KILLED  " if rc != 0 else "SURVIVED", OLD))
lines.append("         %s" % tail)
if rc != 0:
    killed += 1
else:
    survived += 1
assert subprocess.run(["git", "-C", str(R), "status", "--porcelain"], capture_output=True, text=True).stdout.strip() == "", "跑完检出不干净"
lines.append("# 合计 %d 项：KILLED %d，SURVIVED %d，SKIPPED %d" % (killed + survived + skipped, killed, survived, skipped))
OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
sys.exit(1 if (survived or skipped) else 0)
