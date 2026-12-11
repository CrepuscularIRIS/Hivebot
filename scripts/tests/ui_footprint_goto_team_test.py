#!/usr/bin/env python3
"""gui-footprint-check.sh 的 goto_team（界面三处核对第 3 项：打开设置窗的 Team 页）。
第 38 轮第六遍入库的验收清单第 7 步不过（R3 FAIL: 设置窗里没有打开 Team 页）：探针的「按文字点」是先比整段文字、比不上再退到「包含」——
设置窗左栏那一项的文字是「Team」加换行加角标，整段比不上，于是退到「包含」；那一遍 Chief 给成员 Bot 起的名字是 TeamTools，侧栏里它的会话行
先被「包含」命中，点过去开的是聊天页，不是 Team 页。成员叫 TEAM_TOOLS、Worker、Ops 的那几遍，「包含」命中的才是左栏那一项，所以一直没露出来。
做法：把函数从脚本里切下来，接在一个假的探针上用 bash 跑（sleep 换成不等）。"""
import subprocess
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent.parent / "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"

FAKE = r'''
HERE=/nowhere/ui-probe.mjs; PORT=1; NEED=%d; CLICKS=0; TEAM=0
P="node $HERE/ui-probe.mjs $PORT"      # 函数里用的是 $P（探针）：真的 node 换成下面这个函数，它先挪掉脚本路径和端口两个参数
sleep() { :; }
node() {
  shift 2
  case "$1" in
    eval) case "$2" in
            *Math.round*) if [ "$CLICKS" -ge "$NEED" ]; then echo ""; else echo "200 339"; fi ;;
            *) if [ "$TEAM" = 1 ]; then echo team; else echo no; fi ;;
          esac ;;
    xy) CLICKS=$((CLICKS + 1)); if [ "$CLICKS" -ge "$NEED" ]; then TEAM=1; fi; echo ok ;;
    click) CLICKS=$((CLICKS + 1)); echo "Reply from TeamTools" ;;     # 旧的写法：按文字点，点到了侧栏里 TeamTools 的会话行
  esac
}
'''


def goto_team_text():
    text = SCRIPT.read_text(encoding="utf-8")
    a = text.index("goto_team() {")
    b = text.index("\n}\n", a) + 3
    return text[a:b]


class GotoTeam(unittest.TestCase):

    def run_it(self, need):
        code = (FAKE % need) + goto_team_text() + '\ngoto_team; echo "rc=$? clicks=$CLICKS"\n'
        r = subprocess.run(["bash", "-c", code], capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip().splitlines()[-1]

    def test_it_does_not_click_by_loose_text_match(self):
        """左栏那一项按「第一行正好是 Team」找坐标再点，不再用探针的按文字点（它会退到「包含」，命中侧栏里名字带着 Team 的会话行）。"""
        t = goto_team_text()
        self.assertNotIn("click button 'Team'", t)
        self.assertIn('trim().split("\\n")[0]).trim() === "Team"', t)
        self.assertIn("$P xy $XY", t)

    def test_it_tries_again_when_the_page_did_not_switch(self):
        self.assertEqual(self.run_it(2), "rc=0 clicks=2")

    def test_it_gives_up_after_three_tries(self):
        self.assertEqual(self.run_it(99), "rc=1 clicks=3")


if __name__ == "__main__":
    unittest.main()
