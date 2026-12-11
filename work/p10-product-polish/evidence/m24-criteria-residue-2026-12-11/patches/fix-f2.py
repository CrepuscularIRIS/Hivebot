#!/usr/bin/env python3
"""第 37 轮返修（只读审查不阻塞的 1、2、3 条）：实现。用法：python3 fix-f2.py <检出> [--write]"""
import sys
from pathlib import Path

REPO = Path(sys.argv[1]); WRITE = "--write" in sys.argv
n = 0


def rep(rel, old, new, times=1):
    global n
    p = REPO / rel; t = p.read_text(encoding="utf-8")
    assert t.count(old) == times, (rel, t.count(old), old[:70])
    t = t.replace(old, new); n += 1
    if WRITE:
        p.write_text(t, encoding="utf-8")


# ---------- 1. 「没等到」和「页面出错」分得开 ----------
L = "scripts/lib/page-wait.sh"
rep(L, "#   探针出错（退出码不是 0）的那一次不算有，接着等；到上限它还在出错：返回它最后一次的退出码——判据据此说「页面出错」。\n",
    "#   探针出错（退出码不是 0）的那一次不算有，接着等；到上限它还在出错：返回它最后一次的退出码——判据据此说「页面出错」。\n"
    "#     探针自己的退出码是 1 时返回 125：1 只留给「没等到」。以前这两种都是 1，判据先看退出码，把「找不到成员 Bot」说成了「页面出错」（第 37 轮只读审查）。\n")
rep(L, '''  printf '%s\\n' "$out"
  [ "$rc" = 0 ] && return 1
  return "$rc"
''', '''  printf '%s\\n' "$out"
  [ "$rc" = 0 ] && return 1
  [ "$rc" = 1 ] && return 125
  return "$rc"
''')

# ---------- 2. 等菜单的上限 3 秒 → 8 秒 ----------
F = "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
rep(F, "#   左下角那个钮每点一次，菜单开或关一次：所以先等菜单里的 Settings 出现（最多 3 秒），没出现再点一次，最多 8 轮。\n",
    "#   左下角那个钮每点一次，菜单开或关一次：所以先等菜单里的 Settings 出现（最多 8 秒），没出现再点一次，最多 8 轮。\n"
    "#   （原来只等 3 秒：nav-dump 那一遍点了 2 秒菜单还没出来，不宽裕——第 37 轮只读审查。）\n")
rep(F, 'page_wait_eval 3 "(() =>', 'page_wait_eval 8 "(() =>')
rep(F, "  # 页面出错和「找不到」分开判：探针出错时不看返回是不是空。名字按 JSON 字面量带进表达式（带引号、反斜杠也不会弄坏它）。\n",
    "  # 页面出错和「找不到」分开判：探针出错时不看返回是不是空；探针自己的退出码是 1 时 page_wait_eval 回 125（1 只表示「没等到」），下面按退出码分。\n"
    "  #   名字按 JSON 字面量带进表达式（带引号、反斜杠也不会弄坏它）。\n")

# ---------- 3. soak.mjs：没做成那一步之后把引擎拉起来；轮转前等 Chief 的结果有人接 ----------
K = "work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/soak.mjs"
rep(K, "    if (!stopped) { fail('单元 ' + i + '：' + (rec.kind === 'graceful-stop' ? '正常退出' : '崩溃') + '这一步没做成（看上面那行日志）'); return }\n",
    "    if (!stopped) {\n"
    "      fail('单元 ' + i + '：' + (rec.kind === 'graceful-stop' ? '正常退出' : '崩溃') + '这一步没做成（看上面那行日志）')\n"
    "      // 这一步没做成，这个单元就到这里。但引擎这时多半已经停了（或者只剩一个没有引擎的 launcher）：先把旧的清掉、把引擎拉起来，\n"
    "      // 后面的单元才不会都报「30 秒内会话尾没加载出来」（第 37 轮只读审查）。拉不起来就停，和下面重启失败一样。\n"
    "      if (!launcherExit) { try { process.kill(-launcher.pid, 'SIGKILL') } catch {}; await waitLauncherExit(5000) }\n"
    "      if (!(await startEngine('没做成那一步之后'))) throw new Error('ENGINE_DOWN')\n"
    "      return\n"
    "    }\n")
rep(K, "  await waitQuiet(chief, 120000, '轮转前等 Chief')\n",
    "  // 等 Chief 空下来的结果要接住：超时了就记一条（轮转多半也会跟着不成，那是另一条）（第 37 轮只读审查）\n"
    "  if ((await waitQuiet(chief, 120000, '轮转前等 Chief')) < 0) fail('轮转：轮转前 Chief 120 秒内没有空下来')\n")
print(("wrote " if WRITE else "dry-run ok ") + str(n) + " edits")

