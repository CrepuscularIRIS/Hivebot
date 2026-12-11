"""第 37 轮测试第二段（先红）：K-069（中位数）、K-070 ③（收引擎数引擎）、K-071（engine_pids 的反面诱饵；演示脚本里的引号写法）、K-072 ③（默认群名）、K-073（界面核对读早了）。"""
import sys
from pathlib import Path
R = Path(sys.argv[1]); WRITE = "--write" in sys.argv
def patch(rel, pairs):
    p = R / rel; s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        c = s.count(old); assert c == 1, (rel, c, old[:60]); s = s.replace(old, new)
    print("ok", rel, len(pairs))
    if WRITE: p.write_text(s, encoding="utf-8")
def insert_before(rel, starts_with, new_lines):
    p = R / rel; L = p.read_text(encoding="utf-8").split("\n")
    idx = [i for i, l in enumerate(L) if l.startswith(starts_with)]
    assert len(idx) == 1 and not any(l == new_lines[0] for l in L), (rel, starts_with, len(idx))
    L[idx[0]:idx[0]] = new_lines; print("ok insert-before", rel, len(new_lines))
    if WRITE: p.write_text("\n".join(L), encoding="utf-8")
E = "work/p10-product-polish/evidence/"

# ---- K-069：soak.mjs 的中位数要排序；加一条能跑的测试（把汇总那几行抽成能在 node 里调的函数）----
insert_before("scripts/tests/soak_wait_test.py", "class SoakUsesTheSharedWaits(unittest.TestCase):", [
    "class MedianIsSorted(unittest.TestCase):",
    "    \"\"\"K-069：汇总里的「中位数」原来取的是按时间顺序排在中间的那一个，不排序。\"\"\"",
    "",
    "    def test_the_median_sorts_and_handles_even_and_odd_counts(self):",
    "        code = (\"import { median } from \" + json.dumps(WAIT.as_uri()) + \"; \"",
    "                \"console.log(JSON.stringify([[12], [3, 1, 2], [4, 1, 3, 2], [5, 1, 9, 3, 7], []].map((a) => median(a.map((x) => x * 1000)))))\")",
    "        proc = subprocess.run([\"node\", \"--input-type=module\", \"-e\", code], capture_output=True, text=True, timeout=60)",
    "        self.assertEqual(proc.returncode, 0, proc.stderr[-400:])",
    "        self.assertEqual(json.loads(proc.stdout), [[12000], [2000], [2500], [5000], [0]])",
    "",
    "    def test_soak_uses_it_for_the_summary_and_the_slowdown_check(self):",
    "        text = SOAK.read_text(encoding=\"utf-8\")",
    "        self.assertIn(\"median, \", text[text.index(\"import {\"):text.index(\"} from './soak-wait.mjs'\")])",
    "        self.assertNotIn(\"const med = (arr) => (arr.length ? arr[Math.floor(arr.length / 2)] : 0)\", text)",
    "",
    "",
])

# ---- K-070 ③、K-071 E7：soak-20.sh 收引擎数引擎本身；演示脚本里不许再留一份只认 node 的 engine_pids ----
patch("scripts/tests/verdict_rerun_findings_test.py", [
    ("class SoakHealthCheckHome(unittest.TestCase):\n",
     "class SoakEnginesCounted(unittest.TestCase):\n"
    "    def test_the_engines_line_counts_engines_not_launchers(self):\n"
    "        # K-070：这一行原来数的是 engine-host.mjs（启动器），引擎本身（host.mjs）退没退并没有看\n"
    "        text = SOAK.read_text(encoding=\"utf-8\")\n"
    "        self.assertIn('ENGINES=\"$(. \"$REPO/scripts/lib/engine-pids.sh\"; engine_pids)\"', text)\n"
    "        self.assertIn('engines=$(echo $ENGINES | wc -w)', text)\n"
    "        self.assertNotIn(\"engines=$(pgrep -f '[e]ngine-host[.]mjs' | wc -l)\", text)\n"
    "        self.assertNotRegex(text, r\"\\bnode\\b.*comm=\")\n"),
])
patch("scripts/tests/engine_pids_test.py", [
    ("USERS = (\n    \"scripts/demo/demo-run.sh\",\n    \"work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/main-path-walk.sh\",\n    \"work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts/ac1-lib.sh\",\n)\n",
     "USERS = (\n    \"scripts/demo/demo-run.sh\",\n    \"work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/main-path-walk.sh\",\n"
     "    \"work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts/ac1-lib.sh\",\n    \"work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/soak-20.sh\",\n)\n"),
    ("                self.assertNotIn(\"= node ]\", text)             # 旧的只认 node 的那一份不能再留着\n",
     "                self.assertNotRegex(text, r\"[=\\\"']+\\s*node\\s*[]\\\"']+\")   # 旧的只认 node 的那一份不能再留着（带引号的写法也不行）\n"),
    ("        decoy = self.start(\"MainThread\", \"/x/something-else --trace\")  # 名字像、命令行不像\n",
     "        decoy = self.start(\"MainThread\", \"/x/something-else --trace\")  # 名字像、命令行不像\n"
     "        decoy2 = self.start(\"grep\", \"/usr/bin/node \" + PATTERN + \" --inspect\")  # 命令行像、名字不像：不能多认一个名字\n"
     "        decoy3 = self.start(\"MainThread\", \"/x/tools/hostXmjs \" + PATTERN[:12] + \"/src/hostXmjs\")  # 命令行里的点要按字面匹配\n"),
    ("        self.assertNotIn(str(decoy), got)\n",
     "        self.assertNotIn(str(decoy), got)\n        self.assertNotIn(str(decoy2), got)\n        self.assertNotIn(str(decoy3), got)\n"),
])
print("done")
