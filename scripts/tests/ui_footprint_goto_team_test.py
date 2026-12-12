#!/usr/bin/env python3
"""gui-footprint-check.sh 的 goto_team（界面三处核对第 3 项：打开设置窗的 Team 页）。
第 38 轮第六遍入库的验收清单第 7 步不过（R3 FAIL: 设置窗里没有打开 Team 页）：探针的「按文字点」是先比整段文字、比不上再退到「包含」——
设置窗左栏那一项的文字是「Team」加换行加角标，整段比不上，于是退到「包含」；那一遍 Chief 给成员 Bot 起的名字是 TeamTools，侧栏里它的会话行
先被「包含」命中，点过去开的是聊天页。成员叫 TEAM_TOOLS、Worker、Ops 的那几遍，「包含」命中的才是左栏那一项，所以一直没露出来。
做法：把函数从脚本里切下来，接在一个假的探针上用 bash 跑（sleep 换成不等）。假探针只认命令种类，不执行页面里的表达式——
所以「成功的条件」「点的是哪里」这两样靠静态断言钉住（第三次复核第 6 条：只靠行为测试，把条件改成恒真、把坐标固定成 1 1 都照样过）。"""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent.parent / "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"

FAKE = r'''
HERE=/nowhere/ui-probe.mjs; PORT=1; NEED=%d; CLICKS=0; TEAM=0; POLL_AFTER=%d
CNT="$GTT_CNT"      # 读标题的次数记在文件里：那一句是在 $(…) 里跑的，变量加了也带不出来。文件由 Python 在一个临时目录里给，跑完连目录一起删（K-083：以前写死在 /tmp 下、不看 TMPDIR，被打断会留一个文件）
P="node $HERE/ui-probe.mjs $PORT"      # 函数里用的是 $P（探针）：真的 node 换成下面这个函数，它先挪掉脚本路径和端口两个参数
sleep() { :; }
node() {
  shift 2
  case "$1" in
    eval) case "$2" in
            *Math.round*) if [ "$CLICKS" -ge "$NEED" ]; then echo ""; else echo "200 339"; fi ;;
            *) n=$(( $(cat "$CNT" 2>/dev/null || echo 0) + 1 )); echo "$n" > "$CNT"; if [ "$TEAM" = 1 ] || [ "$n" -ge "$POLL_AFTER" ]; then echo team; else echo no; fi ;;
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

    def run_it(self, need, poll_after=999):      # poll_after：点了之后第几次读标题才看到 Team 页（999 = 永远不；靠 CLICKS 达到 NEED 才切）
        code = (FAKE % (need, poll_after)) + goto_team_text() + '\ngoto_team; echo "rc=$? clicks=$CLICKS polls=$(cat "$CNT" 2>/dev/null || echo 0)"\n'
        with tempfile.TemporaryDirectory(prefix="ui-footprint-goto-team-") as d:      # 计数文件放在这里；这一段不管怎么退出（超时被杀也一样）目录都会删掉
            r = subprocess.run(["bash", "-c", code], capture_output=True, text=True, timeout=120,
                               env=dict(os.environ, GTT_CNT=os.path.join(d, "polls")))
            self.assertEqual(r.returncode, 0, r.stderr)
            return r.stdout.strip().splitlines()[-1]

    def test_the_poll_counter_lives_in_a_temp_dir_not_hardcoded_in_tmp(self):
        """计数文件不再写死在 /tmp 下：路径由 run_it 通过环境变量给（Python 的临时目录，跑完就删）。"""
        self.assertNotIn("/tmp/ui-footprint-goto-team-polls", FAKE)
        self.assertIn('CNT="$GTT_CNT"', FAKE)
        src = Path(__file__).read_text(encoding="utf-8")
        self.assertIn('GTT_CNT=os.path.join(d, "polls")', src)

    def test_only_visible_buttons_named_team_are_candidates(self):
        """找左栏那一项只看画出来的钮（K-083 的第一处）：把可见过滤拿掉，侧栏里藏着的同名钮也会进来。"""
        t = goto_team_text()
        self.assertIn(r'.filter(e => e.getClientRects().length > 0 && ((e.innerText || e.getAttribute("aria-label") || "").trim().split("\n")[0]).trim() === "Team")', t)

    def test_the_team_title_must_be_a_visible_heading(self):
        """等 Team 标题：在可见的 h1、h2、h3、[class*=title] 里找正好是「Team」的（K-083 的第二处）：选择器和可见过滤都钉住。"""
        t = goto_team_text()
        self.assertIn('document.querySelectorAll("h1,h2,h3,[class*=title]")', t)
        self.assertIn('].filter(e => e.getClientRects().length > 0).map(e => (e.innerText || "").trim()); return h.some(t => t === "Team") ? "team" : "no"', t)

    def test_it_does_not_click_by_loose_text_match(self):
        """左栏那一项按「第一行正好是 Team」找坐标再点，不再用探针的按文字点（它会退到「包含」，命中侧栏里名字带着 Team 的会话行）。"""
        t = goto_team_text()
        self.assertNotIn("click button 'Team'", t)
        self.assertIn('.trim().split("\\n")[0]).trim() === "Team"', t)
        self.assertIn("$P xy $XY", t)

    def test_it_takes_the_last_match_so_a_sidebar_row_called_team_is_not_clicked(self):
        """同名的钮取页面顺序里的最后一个：设置窗画在侧栏之后；成员 Bot 要是正好叫「Team」，先被找到的会是侧栏里它的会话行。"""
        t = goto_team_text()
        self.assertIn("const b = all[all.length - 1]", t)
        self.assertNotIn(".find(e => e.getClientRects().length > 0 && ((e.innerText", t)

    def test_success_means_the_team_title_is_visible(self):
        """成功的条件钉住：可见的标题里正好有一个是「Team」。假探针不执行页面里的表达式，这一条只能静态比。"""
        t = goto_team_text()
        self.assertIn('return h.some(t => t === "Team") ? "team" : "no"', t)

    def test_it_clicks_the_centre_of_that_button(self):
        """点的坐标钉住：那颗钮的中心。"""
        t = goto_team_text()
        self.assertIn('Math.round(r.x + r.width / 2) + " " + Math.round(r.y + r.height / 2)', t)

    def test_the_waits_are_pinned(self):
        """每轮最多等 10 次（每次 0.5 秒），最多试 3 轮。"""
        t = goto_team_text()
        self.assertIn("for i in 1 2 3; do", t)
        self.assertEqual(t.count("for _ in $(seq 1 10); do T="), 1)
        self.assertEqual(t.count("sleep 0.5"), 1)

    def test_it_waits_for_a_slow_page_switch_within_one_round(self):
        """页面切得慢（点了之后第 7 次读才看到 Team 页）也算这一轮成功，不再重点。"""
        self.assertEqual(self.run_it(99, poll_after=7), "rc=0 clicks=1 polls=7")

    def test_it_tries_again_when_the_page_did_not_switch(self):
        self.assertEqual(self.run_it(2), "rc=0 clicks=2 polls=11")      # 第一轮读满 10 次都是 no；第二轮点完第一次读就是 team

    def test_it_gives_up_after_three_tries(self):
        self.assertEqual(self.run_it(99), "rc=1 clicks=3 polls=30")


if __name__ == "__main__":
    unittest.main()
