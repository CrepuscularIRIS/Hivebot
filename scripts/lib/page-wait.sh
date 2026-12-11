#!/usr/bin/env bash
# page-wait.sh —— 等页面文字里出现某一段，再让判据去读（2026-12-11 第 37 轮，K-073）。
# 为什么要有它：界面三处核对（gui-footprint-check.sh）原来点开 Plugins 页只等 2.5 秒就去读页面文字，只读一次。
#   PR #66 合并后的回测里那一次读早了（读到的文字里没有「Installed plugins」），同一个 home 单独重跑 3 遍都过。
#   「等固定秒数再只读一次」在机器负载高的时候就会这样假不过。
# 用法：. "$REPO/scripts/lib/page-wait.sh"; declare -F page_wait_text >/dev/null || { echo "<脚本名>：取不到 page-wait.sh" >&2; exit 2; }
#       page_wait_text <上限秒> <文字> <探针命令…>
#   探针命令：ui-probe.mjs 那样的、能响应「eval <js>」的命令（例：node …/ui-probe.mjs 9443）。这里只调它的 eval 'document.body.innerText'。
#   等到（页面文字里出现这一段）→ 返回 0，PAGE_TEXT 是最后读到的页面文字；到上限也没等到 → 返回 1，PAGE_TEXT 是最后读到的。
#   没读到（探针出错、输出是空的）不算出现，接着等。
page_wait_text() {
  local limit="$1" needle="$2"
  shift 2
  local t0=$SECONDS
  PAGE_TEXT=""
  while [ $((SECONDS - t0)) -lt "$limit" ]; do
    PAGE_TEXT="$("$@" eval 'document.body.innerText' 2>/dev/null)"
    case "$PAGE_TEXT" in *"$needle"*) return 0 ;; esac
    sleep 0.5
  done
  return 1
}
