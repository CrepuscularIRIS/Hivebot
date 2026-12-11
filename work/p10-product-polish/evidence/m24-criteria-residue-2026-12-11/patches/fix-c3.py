"""soak-20.sh：取 engine_pids 的库要带守卫（和另外三份判据脚本同一个写法）；测试里中位数的期望写对了。"""
import sys
from pathlib import Path
R = Path(sys.argv[1]); WRITE = "--write" in sys.argv
def patch(rel, pairs):
    p = R / rel; s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        c = s.count(old); assert c == 1, (rel, c, old[:70]); s = s.replace(old, new)
    print("ok", rel, len(pairs))
    if WRITE: p.write_text(s, encoding="utf-8")
M3 = "work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/"
patch(M3 + "soak-20.sh", [
    ('[ -d "$T/squashfs-root/resources/app" ] || { echo "试验目录里没有 squashfs-root：$T"; exit 2; }\n',
     '[ -d "$T/squashfs-root/resources/app" ] || { echo "试验目录里没有 squashfs-root：$T"; exit 2; }\n'
     '# 认引擎进程的函数（收引擎那一行要数引擎本身，不数启动器；第 37 轮，K-070）\n'
     '. "$REPO/scripts/lib/engine-pids.sh" 2>/dev/null; declare -F engine_pids >/dev/null || { echo "soak-20.sh：取不到 $REPO/scripts/lib/engine-pids.sh，或者里面没有 engine_pids 函数（文件是空的，或者不是这一份）" >&2; exit 2; }\n'),
    ('ENGINES="$(. "$REPO/scripts/lib/engine-pids.sh"; engine_pids)"   # 数的是引擎本身（host.mjs），不是启动器 engine-host.mjs（K-070）；这份脚本只收自己起的进程，这里只读数\n',
     'ENGINES="$(engine_pids)"   # 数的是引擎本身（host.mjs），不是启动器 engine-host.mjs（K-070）；这份脚本只收自己起的进程，这里只读数\n'),
])
patch("scripts/tests/verdict_rerun_findings_test.py", [
    ("        self.assertIn('ENGINES=\"$(. \"$REPO/scripts/lib/engine-pids.sh\"; engine_pids)\"', text)\n",
     "        self.assertIn('ENGINES=\"$(engine_pids)\"', text)\n"),
])
patch("scripts/tests/soak_wait_test.py", [
    ('        self.assertEqual(json.loads(proc.stdout), [[12000], [2000], [2500], [5000], [0]])\n',
     '        self.assertEqual(json.loads(proc.stdout), [12000, 2000, 2500, 5000, 0])\n'),
])
print("done")
