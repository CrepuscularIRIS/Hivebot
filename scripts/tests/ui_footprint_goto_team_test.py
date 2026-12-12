#!/usr/bin/env python3
"""gui-footprint-check.sh 的 goto_team（界面三处核对第 3 项：打开设置窗的 Team 页）。
第 38 轮第六遍入库的验收清单第 7 步不过（R3 FAIL: 设置窗里没有打开 Team 页）：探针的「按文字点」是先比整段文字、比不上再退到「包含」——
设置窗左栏那一项的文字是「Team」加换行加角标，整段比不上，于是退到「包含」；那一遍 Chief 给成员 Bot 起的名字是 TeamTools，侧栏里它的会话行
先被「包含」命中，点过去开的是聊天页。成员叫 TEAM_TOOLS、Worker、Ops 的那几遍，「包含」命中的才是左栏那一项，所以一直没露出来。
做法：把函数从脚本里切下来，接在一个假的探针上用 bash 跑（sleep 换成不等）。假探针只认命令种类，不执行页面里的表达式——
所以「成功的条件」「点的是哪里」这两样靠静态断言钉住（第三次复核第 6 条：只靠行为测试，把条件改成恒真、把坐标固定成 1 1 都照样过）。
第 43 轮（K-083 的第 3 处）：在 0.4.7 的真界面上真的建了一个叫「Team」的成员 Bot，看到 goto_team 点到的是 Overview 页上它的卡片；而且
「整页里可见的标题正好是 Team」在 Overview 上就成立（那一节的小标题就是 Team）。改成只在设置窗自己的左栏里找、只认左栏把 Team 标成当前页。
找钮和认成功的两条页面表达式另外交给 node、配一个照 0.4.7 真界面结构搭的假页面求值（FAKE_DOM）。
只读审查（review-r43a）之后补三种情形：左栏里藏着一颗没画出来的、标成当前页的 Team 钮；Team 那一项后面还有一颗同名的钮；
开着 Team 里某个 Bot 的详情页时左栏仍标着 Team（已知局限，写成测试）。"""
import os
import re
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
FAKE_DOM = r'''
// 照 0.4.7 的真界面结构搭的假页面（第 43 轮在真界面上读到的祖先和坐标，证据 m34）：左栏 nav.bt-settings-nav < div.bt-settings-rail < div[role=dialog].bt-settings；
// Overview 页上的卡片 div.bt-ov-team < … < div[role=dialog]；侧栏的会话行在 dialog 外面。只认 goto_team 用到的那几种选择器（标签、[attr=v]、[attr*=v]、后代关系）。
// 用法：node fake-dom.mjs <场景> <表达式>；把表达式交给 new Function、配上 document 求值，打印结果。
const [scenario, expr] = process.argv.slice(2)
const el = (tag, attrs, text, rect, kids = []) => ({ tag: tag.toUpperCase(), attrs, innerText: text, rect, kids, parent: null,
  getClientRects() { return this.rect ? [this.rect] : [] }, getBoundingClientRect() { return this.rect }, getAttribute(n) { return n in this.attrs ? this.attrs[n] : null } })
const link = (p, kids) => { kids.forEach(k => { k.parent = p; p.kids.push(k) }); return p }
const adopt = (n) => { n.kids.forEach((k) => { k.parent = n; adopt(k) }) }   // 构造时就带着孩子的节点，父亲在这里补上
const R = (x, y, w, h) => ({ x, y, width: w, height: h, left: x, top: y })
const body = el("body", {}, "", R(0, 0, 1320, 860))
const row = el("button", {}, "Team\nOn it…", R(12, 256, 255, 44)); link(row, [el("span", { class: "bt-title" }, "Team", R(16, 258, 60, 18))])
link(body, [el("div", { class: "bt-leftcol" }, "", R(0, 0, 290, 860), [el("div", { class: "bt-side" }, "", R(0, 230, 290, 300), [el("div", { role: "region", class: "bt-list" }, "", R(8, 236, 280, 250), [row])])]),
             el("main", { class: "dsb-main" }, "", R(290, 0, 1030, 860), [el("div", { class: "dsb-head" }, "", R(290, 0, 1030, 60), [el("div", { class: "bt-head" }, "", R(360, 8, 900, 44), [el("button", {}, "Team\nMemory updated", R(582, 16, 115, 28))])])])])
const navBtn = (text, y, current, rect) => el("button", { type: "button", class: "bt-settings-item", ...(current ? { "aria-current": "page" } : {}) }, text, rect === undefined ? R(121, y, 187, 34) : rect)
const onTeam = scenario === "team-page" || scenario === "detail-page"      // detail-page：开着 Team 里「Team」这个 Bot 的详情页，左栏仍把 Team 标成当前页
const nav = link(el("nav", { class: "bt-settings-nav" }, "", R(109.5, 140, 211, 520)), [
  ...(scenario === "hidden-current" ? [navBtn("Team\n3", 322, true, null)] : []),      // hidden-current：左栏最前面藏着一颗没画出来的、标成当前页的 Team 钮
  navBtn("Overview", 148, !onTeam), navBtn("Account", 190, false), navBtn("Team\n3", 322, onTeam),
  ...(scenario === "two-in-nav" ? [navBtn("Team\n2", 500, false)] : [])])      // two-in-nav：Team 那一项后面还有一颗第一行也是 Team 的钮
const page = scenario === "team-page"
  ? link(el("div", { class: "bt-settings-page" }, "", R(322, 60, 890, 780)), [el("h2", {}, "Team", R(350, 90, 100, 30)),
      el("div", { class: "bt-main-bots" }, "", R(350, 200, 500, 300), [el("button", {}, "Chief\nglm-5.3-flash", R(367, 240, 120, 60)), el("button", {}, "TeamTools\nglm-5.3-flash", R(475, 240, 120, 60)), el("button", {}, "Team\nglm-5.3-flash", R(613, 240, 120, 60))])])
  : scenario === "detail-page" ? link(el("div", { class: "bt-settings-page" }, "", R(322, 60, 890, 780)), [el("h2", {}, "Team", R(350, 90, 100, 30)), el("h3", {}, "Profile", R(350, 140, 60, 24)),
      el("div", { class: "bt-ov-team" }, "", R(350, 170, 500, 130), [el("button", {}, "Team\nglm-5.3-flash", R(657, 174, 146, 116))])])
  : link(el("div", { class: "bt-settings-page" }, "", R(322, 60, 890, 780)), [el("h2", {}, "Overview", R(350, 90, 120, 30)), el("h3", {}, "Team", R(350, 140, 60, 24)),
      el("div", { class: "bt-ov-team" }, "", R(350, 170, 500, 130), [el("button", {}, "TeamTools\nglm-5.3-flash", R(504, 174, 146, 116)), el("button", {}, "Team\nglm-5.3-flash", R(657, 174, 146, 116))])])
if (scenario !== "no-dialog") link(body, [el("div", { class: "bt-settings-layer" }, "", R(110, 60, 1100, 740), [el("div", { role: "dialog", class: "bt-settings" }, "", R(110, 60, 1100, 740), [el("div", { class: "bt-settings-rail" }, "", R(110, 60, 211, 740), [nav]), el("div", { class: "bt-settings-main" }, "", R(321, 60, 889, 740), [page])])])])
function compound(e, c) {
  const m = /^([a-zA-Z][\w-]*)?((\[[^\]]+\])*)$/.exec(c); if (!m) throw new Error("看不懂的选择器：" + c)
  if (m[1] && e.tag !== m[1].toUpperCase()) return false
  for (const a of (m[2] ? m[2].match(/\[[^\]]+\]/g) : [])) {
    const am = /^\[\s*([\w-]+)\s*(\*=|=)\s*"?([^"\]]*)"?\s*\]$/.exec(a); if (!am) throw new Error("看不懂的属性选择器：" + a)
    const v = e.getAttribute(am[1]); if (v == null) return false
    if (am[2] === "=" ? v !== am[3] : !v.includes(am[3])) return false
  }
  return true
}
function matches(e, sel) {
  const parts = sel.trim().split(/\s+/); if (!compound(e, parts[parts.length - 1])) return false
  let n = e.parent
  for (let i = parts.length - 2; i >= 0; i--) { while (n && !compound(n, parts[i])) n = n.parent; if (!n) return false; n = n.parent }
  return true
}
adopt(body)
const nodes = []; (function walk(n) { nodes.push(n); n.kids.forEach(walk) })(body)
globalThis.document = { querySelectorAll: (sel) => nodes.filter((e) => matches(e, sel)) }
const v = new Function("document", "return " + expr)(globalThis.document)
console.log(JSON.stringify(v))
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

    def test_success_means_the_settings_left_nav_marks_team_as_the_current_page(self):
        """成功的条件：设置窗的左栏把 Team 标成当前页（aria-current="page"，0.4.7 实测）。不再按「整页里可见的标题正好是 Team」判——
        Overview 页上那一节的小标题就是 Team，侧栏里叫 Team 的成员也带一个，停在 Overview 上也算成功（第 43 轮实走到）。"""
        t = goto_team_text()
        self.assertIn('document.querySelectorAll("[role=dialog] nav[class*=settings-nav] button[aria-current=page]")', t)
        self.assertIn('=== "Team" ? "team" : "no"', t)
        self.assertNotIn("h1,h2,h3,[class*=title]", t)

    def test_a_hidden_button_marked_as_the_current_page_does_not_count(self):
        """左栏里藏着一颗没画出来的、标成当前页的 Team 钮（可见的那颗标的是 Overview）：认成功要回 no。
        （只读审查 review-r43a 的变异 mA：拿掉认成功那一条的可见过滤，补这条之前没有测试变红。）"""
        _, ok = self.exprs()
        self.assertEqual(self.run_dom("hidden-current", ok), '"no"')

    def test_only_the_first_team_button_in_the_left_nav_is_picked(self):
        """左栏里 Team 那一项后面还有一颗第一行也是 Team 的钮：取第一个（215 339），不取最后一个。
        （review-r43a 的变异 mB：all[0] 换成 all.at(-1)，补这条之前只靠一条静态断言钉着。）"""
        xy, _ = self.exprs()
        self.assertEqual(self.run_dom("two-in-nav", xy), '"215 339"')

    def test_on_a_bot_detail_page_the_left_nav_still_says_team(self):
        """已知局限（只读审查第 3 条）：开着 Team 里某个 Bot 的详情页时，左栏仍把 Team 标成当前页——认成功这一个条件是必要的、不是充分的。
        现在判得对靠的是找钮只在左栏里找（在详情页上点左栏那一项会回到 Team 列表页，见 m34 的 before-run.out）。"""
        xy, ok = self.exprs()
        self.assertEqual(self.run_dom("detail-page", xy), '"215 339"')
        self.assertEqual(self.run_dom("detail-page", ok), '"team"')

    def test_it_does_not_click_by_loose_text_match(self):
        """左栏那一项按「第一行正好是 Team」找坐标再点，不再用探针的按文字点（它会退到「包含」，命中侧栏里名字带着 Team 的会话行）。"""
        t = goto_team_text()
        self.assertNotIn("click button 'Team'", t)
        self.assertIn('.trim().split("\\n")[0]).trim() === "Team"', t)
        self.assertIn("$P xy $XY", t)

    def test_candidates_come_only_from_the_settings_dialog_left_nav(self):
        """只到设置窗自己的左栏里找（第 43 轮，K-083）：整个页面上同名的钮还有侧栏里叫 Team 的成员的会话行、聊天页顶上它的名字、
        Overview 页上它的卡片——原来取最后一个，取到的正是那张卡片。"""
        t = goto_team_text()
        self.assertIn('document.querySelectorAll("[role=dialog] nav[class*=settings-nav] button")', t)
        self.assertNotIn('document.querySelectorAll("button")', t)
        self.assertNotIn("all[all.length - 1]", t)

    def exprs(self):   # goto_team 里交给探针求值的两条页面表达式：找钮的、认成功的
        found = re.findall(r"\$P eval '(.+?)' 2>/dev/null\)", goto_team_text())
        self.assertEqual(len(found), 2, found)
        return found

    def run_dom(self, scenario, expr):   # 交给 node、配假页面求值，回打印出来的那一行
        with tempfile.TemporaryDirectory(prefix="ui-footprint-dom-") as d:
            js = Path(d) / "fake-dom.mjs"
            js.write_text(FAKE_DOM, encoding="utf-8")
            r = subprocess.run(["node", str(js), scenario, expr], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        return r.stdout.strip()

    def test_a_bot_named_team_elsewhere_is_not_picked(self):
        """成员 Bot 正好叫「Team」、设置窗停在 Overview 上：找到的是左栏那一项（中心点 215 339），不是 Overview 上它的卡片（730 232）。"""
        xy, _ = self.exprs()
        self.assertEqual(self.run_dom("overview-with-a-bot-named-team", xy), '"215 339"')
        self.assertEqual(self.run_dom("team-page", xy), '"215 339"')

    def test_without_the_settings_window_nothing_is_picked(self):
        """设置窗没开：侧栏里叫 Team 的会话行、聊天页顶上它的名字都不算。"""
        xy, ok = self.exprs()
        self.assertEqual(self.run_dom("no-dialog", xy), '""')
        self.assertEqual(self.run_dom("no-dialog", ok), '"no"')

    def test_success_needs_the_left_nav_to_say_team(self):
        """停在 Overview 上（那一节的小标题就是 Team、卡片也叫 Team）不算成功；左栏把 Team 标成当前页才算。"""
        _, ok = self.exprs()
        self.assertEqual(self.run_dom("overview-with-a-bot-named-team", ok), '"no"')
        self.assertEqual(self.run_dom("team-page", ok), '"team"')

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
