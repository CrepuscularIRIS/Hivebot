#!/usr/bin/env bash
# page-wait.sh —— 等页面文字里出现某一段，再让判据去读（2026-12-11 第 37 轮，K-073）。
# 为什么要有它：界面三处核对（gui-footprint-check.sh）原来点开 Plugins 页只等 2.5 秒就去读页面文字，只读一次。
#   PR #66 合并后的回测里那一次读早了（读到的文字里没有「Installed plugins」），同一个 home 单独重跑 3 遍都过。
#   「等固定秒数再只读一次」在机器负载高的时候就会这样假不过。
# 用法：. "$REPO/scripts/lib/page-wait.sh"; declare -F page_wait_text >/dev/null || { echo "<脚本名>：取不到 page-wait.sh" >&2; exit 2; }
#       page_wait_text <上限秒> <文字> <探针命令…>
#       page_wait_eval <上限秒> <js 表达式> <探针命令…>   （同一天补的，给 R3 用）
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


# page_wait_eval <上限秒> <js 表达式> <探针命令…>
#   每 0.5 秒让探针求一次这个表达式的值（调它的 eval <表达式>），输出不是空的就停：回显这个值、返回 0。
#   到上限输出一直是空的：回显最后读到的（空）、返回 1——判据据此说「找不到」。
#   探针出错（退出码不是 0）的那一次不算有，接着等；到上限它还在出错：返回它最后一次的退出码——判据据此说「页面出错」。
#     探针自己的退出码是 1 时返回 125：1 只留给「没等到」。以前这两种都是 1，判据先看退出码，把「找不到成员 Bot」说成了「页面出错」（第 37 轮只读审查）。
#   探针的 stderr 原样往外写，判据自己接。
#   为什么要有它：界面三处核对的 R3 读 Team 页的成员行、读 Bot 详情里的下拉，原来点完各等固定秒数读一次，
#   页面慢一点就读到空，判成「找不到成员 Bot」「找不到下拉」。
page_wait_eval() {
  local limit="$1" expr="$2"
  shift 2
  local t0=$SECONDS out="" rc=0
  while :; do
    out="$("$@" eval "$expr")"
    rc=$?
    if [ "$rc" = 0 ] && [ -n "$out" ]; then printf '%s\n' "$out"; return 0; fi
    [ $((SECONDS - t0)) -ge "$limit" ] && break
    sleep 0.5
  done
  printf '%s\n' "$out"
  [ "$rc" = 0 ] && return 1
  [ "$rc" = 1 ] && return 125
  return "$rc"
}
