#!/usr/bin/env python3
"""K-083：gui-footprint-check.sh 的三处改法（在 0.4.7 的真界面上实走到之后的定法，证据 m34）。每处旧文本要求正好出现 1 次；再跑一次都是「已有」。"""
import io, sys
p = sys.argv[1]
s = io.open(p, encoding="utf-8").read()
def rep(old, new, name):
    global s
    if new in s and old not in s:
        print("已有  " + name); return
    n = s.count(old)
    assert n == 1, (name, n)
    s = s.replace(old, new); print("已改  " + name)

# 1) open_settings 里等设置窗左栏：也只在设置窗自己的左栏里找（成员 Bot 正好叫 Team 时，侧栏里它的会话行会让这一条提前满足）
rep('''  page_wait_eval 15 "(() => [...document.querySelectorAll('button')].some(e => e.getClientRects().length > 0 && ((e.innerText || e.getAttribute(\\"aria-label\\") || '').trim().split('\\n')[0]).trim() === 'Team') ? 'yes' : '')()" $P''',
    '''  page_wait_eval 15 "(() => [...document.querySelectorAll('[role=dialog] nav[class*=settings-nav] button')].some(e => e.getClientRects().length > 0 && ((e.innerText || e.getAttribute(\\"aria-label\\") || '').trim().split('\\n')[0]).trim() === 'Team') ? 'yes' : '')()" $P''',
    "open_settings 的等待只在设置窗的左栏里找")

# 2) goto_team：找钮的那一段
rep('''    # 同名的钮取页面顺序里的最后一个：设置窗画在侧栏之后，成员 Bot 要是正好叫「Team」，先被找到的会是侧栏里它的会话行（第三次复核第 6 条）
    XY="$($P eval '(() => { const all = [...document.querySelectorAll("button")].filter(e => e.getClientRects().length > 0 && ((e.innerText || e.getAttribute("aria-label") || "").trim().split("\\n")[0]).trim() === "Team"); const b = all[all.length - 1]; if (!b) return ""; const r = b.getBoundingClientRect(); return Math.round(r.x + r.width / 2) + " " + Math.round(r.y + r.height / 2) })()' 2>/dev/null)"''',
    '''    # 只在设置窗自己的左栏里找，不到整个页面上找（第 43 轮，K-083；在 0.4.7 的真界面上实走到，证据 m34）。整个页面上「第一行正好是 Team」的可见的钮
    #   还有别处的：侧栏里叫 Team 的成员的会话行、聊天页顶上它的名字、设置窗 Overview 页上它的卡片。界面上真建得出叫「Team」的成员 Bot（New… → Create new Bot 不拦）；
    #   那时原来「取最后一个」取到的是 Overview 上那张卡片（它排在左栏那一项之后），点过去开的是那个 Bot 的详情页，不是 Team 页。
    XY="$($P eval '(() => { const all = [...document.querySelectorAll("[role=dialog] nav[class*=settings-nav] button")].filter(e => e.getClientRects().length > 0 && ((e.innerText || e.getAttribute("aria-label") || "").trim().split("\\n")[0]).trim() === "Team"); const b = all[0]; if (!b) return ""; const r = b.getBoundingClientRect(); return Math.round(r.x + r.width / 2) + " " + Math.round(r.y + r.height / 2) })()' 2>/dev/null)"''',
    "goto_team 找钮只在设置窗的左栏里找")

# 3) goto_team：成功的条件
rep('''    for _ in $(seq 1 10); do T="$($P eval '(() => { const h = [...document.querySelectorAll("h1,h2,h3,[class*=title]")].filter(e => e.getClientRects().length > 0).map(e => (e.innerText || "").trim()); return h.some(t => t === "Team") ? "team" : "no" })()' 2>/dev/null)"; [ "$T" = team ] && return 0; sleep 0.5; done''',
    '''    # 成功的条件改认「设置窗的左栏把 Team 标成当前页」（aria-current="page"；0.4.7 实测：停在 Overview 上标的是 Overview，点了 Team 之后标的是 Team）。
    #   以前按「整页里可见的标题正好有一个是 Team」判：Overview 页上那一节的小标题就是 Team，侧栏里叫 Team 的成员也带一个——停在 Overview 上也算成功
    #   （实走到：成员叫 Team 时改前三次调用都回 0，落点是「Team」那个 Bot 的详情页、Team 页、详情页；另有一遍引导框没点掉、停在 Overview 上也回 0。证据 m34）。
    #   这个条件在 Team 里某个 Bot 的详情页上也成立（左栏仍标着 Team），是必要的、不是充分的：现在判得对靠的是上面找钮只在左栏里找。
    for _ in $(seq 1 10); do T="$($P eval '(() => { const cur = [...document.querySelectorAll("[role=dialog] nav[class*=settings-nav] button[aria-current=page]")].find(e => e.getClientRects().length > 0); if (!cur) return "no"; return ((cur.innerText || cur.getAttribute("aria-label") || "").trim().split("\\n")[0]).trim() === "Team" ? "team" : "no" })()' 2>/dev/null)"; [ "$T" = team ] && return 0; sleep 0.5; done''',
    "goto_team 成功的条件改认左栏的当前页")
io.open(p, "w", encoding="utf-8").write(s)
