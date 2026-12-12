#!/usr/bin/env python3
"""第五个提交的改法（只读审查 review-r43a 的处置）：判据脚本里 H-258 那句注释改准并补上「详情页上也成立」这一层；
假页面加三种情形（hidden-current、two-in-nav、detail-page）、补三条测试；m2 的清单那一行跟着改。每处旧文本要求正好出现 1 次；再跑一次都是「已有」。
用法：python3 patch-r43a.py <检出> <patch-k083.py 的路径>"""
import hashlib, io, sys
R = sys.argv[1].rstrip("/")
FP = R + "/work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
FS = R + "/work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/SHA256SUMS"
TP = R + "/scripts/tests/ui_footprint_goto_team_test.py"
PK = sys.argv[2]
def rep(path, old, new, name):
    s = io.open(path, encoding="utf-8").read()
    # 「已有」：新文本在。旧文本如果是新文本的一部分（新文本以它开头），旧文本只许作为新文本的一部分出现一次——
    # 第一版只看「旧文本不在」，这两处每重跑一遍就多一个分支和三条重复定义的测试（复查 review43-2 的不阻塞 2）
    if (old in new and s.count(new) == 1 and s.count(old) == 1) or (old not in new and new in s and old not in s):
        print("已有  " + name); return s
    assert s.count(old) == 1, (name, s.count(old))
    s = s.replace(old, new)
    io.open(path, "w", encoding="utf-8").write(s); print("已改  " + name); return s
OLD_C = "    #   （实走到：成员叫 Team 时三次调用都回 0，设置窗三次都停在 Overview 上）。\n"
NEW_C = ("    #   （实走到：成员叫 Team 时改前三次调用都回 0，落点是「Team」那个 Bot 的详情页、Team 页、详情页；另有一遍引导框没点掉、停在 Overview 上也回 0。证据 m34）。\n"
         "    #   这个条件在 Team 里某个 Bot 的详情页上也成立（左栏仍标着 Team），是必要的、不是充分的：现在判得对靠的是上面找钮只在左栏里找。\n")
s = rep(FP, OLD_C, NEW_C, "判据脚本：注释里 H-258 那句改准，补上详情页这一层")
rep(PK, OLD_C, NEW_C, "patch-k083.py：替换文本里的同一句跟着改")
h = hashlib.sha256(s.encode("utf-8")).hexdigest()
ls = io.open(FS, encoding="utf-8").read().split("\n")
k = [i for i, l in enumerate(ls) if l.endswith("  ./scripts/gui-footprint-check.sh")]
assert len(k) == 1, k
if ls[k[0]].split("  ")[0] == h: print("已有  m2 的 SHA256SUMS 那一行")
else:
    ls[k[0]] = h + "  ./scripts/gui-footprint-check.sh"; io.open(FS, "w", encoding="utf-8").write("\n".join(ls)); print("已改  m2 的 SHA256SUMS 那一行")

rep(TP, "搭的假页面求值（FAKE_DOM）。\"\"\"",
        "搭的假页面求值（FAKE_DOM）。\n只读审查（review-r43a）之后补三种情形：左栏里藏着一颗没画出来的、标成当前页的 Team 钮；Team 那一项后面还有一颗同名的钮；\n开着 Team 里某个 Bot 的详情页时左栏仍标着 Team（已知局限，写成测试）。\"\"\"", "测试：模块说明")
rep(TP, r'''const navBtn = (text, y, current) => el("button", { type: "button", class: "bt-settings-item", ...(current ? { "aria-current": "page" } : {}) }, text, R(121, y, 187, 34))''',
        r'''const navBtn = (text, y, current, rect) => el("button", { type: "button", class: "bt-settings-item", ...(current ? { "aria-current": "page" } : {}) }, text, rect === undefined ? R(121, y, 187, 34) : rect)''', "测试：左栏的钮可以不带矩形（藏着）")
rep(TP, r'''const nav = link(el("nav", { class: "bt-settings-nav" }, "", R(109.5, 140, 211, 520)), [
  navBtn("Overview", 148, scenario !== "team-page"), navBtn("Account", 190, false), navBtn("Team\n3", 322, scenario === "team-page")])''',
        r'''const onTeam = scenario === "team-page" || scenario === "detail-page"      // detail-page：开着 Team 里「Team」这个 Bot 的详情页，左栏仍把 Team 标成当前页
const nav = link(el("nav", { class: "bt-settings-nav" }, "", R(109.5, 140, 211, 520)), [
  ...(scenario === "hidden-current" ? [navBtn("Team\n3", 322, true, null)] : []),      // hidden-current：左栏最前面藏着一颗没画出来的、标成当前页的 Team 钮
  navBtn("Overview", 148, !onTeam), navBtn("Account", 190, false), navBtn("Team\n3", 322, onTeam),
  ...(scenario === "two-in-nav" ? [navBtn("Team\n2", 500, false)] : [])])      // two-in-nav：Team 那一项后面还有一颗第一行也是 Team 的钮''', "测试：假页面的左栏加两种情形")
rep(TP, r'''  : link(el("div", { class: "bt-settings-page" }, "", R(322, 60, 890, 780)), [el("h2", {}, "Overview", R(350, 90, 120, 30)), el("h3", {}, "Team", R(350, 140, 60, 24)),''',
        r'''  : scenario === "detail-page" ? link(el("div", { class: "bt-settings-page" }, "", R(322, 60, 890, 780)), [el("h2", {}, "Team", R(350, 90, 100, 30)), el("h3", {}, "Profile", R(350, 140, 60, 24)),
      el("div", { class: "bt-ov-team" }, "", R(350, 170, 500, 130), [el("button", {}, "Team\nglm-5.3-flash", R(657, 174, 146, 116))])])
  : link(el("div", { class: "bt-settings-page" }, "", R(322, 60, 890, 780)), [el("h2", {}, "Overview", R(350, 90, 120, 30)), el("h3", {}, "Team", R(350, 140, 60, 24)),''', "测试：假页面加详情页一种情形")
rep(TP, r'''    def test_it_does_not_click_by_loose_text_match(self):''',
        r'''    def test_a_hidden_button_marked_as_the_current_page_does_not_count(self):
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

    def test_it_does_not_click_by_loose_text_match(self):''', "测试：补三条")
