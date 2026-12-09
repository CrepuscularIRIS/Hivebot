#!/usr/bin/env bash
# scripts/lib/verdict.sh —— 判据脚本共用的「结论行与退出码」（2026-12-09 第 21 轮起）。
#
# 为什么要有它：这个项目里「判据脚本在事情没做成时打出 RESULT: PASS、或退出码是 0」出过至少四次
# （docs/product/AI-HALLUCINATION-LOG.md 的 H-18、H-22、H-27、H-33），第 21 轮的独立调查又指出四处还在的
# （KNOWN-ISSUES 的 K-046）。每次都是某一份脚本自己的收尾写法有洞。现在结论只从这里出：
#   · 脚本没有显式走到末尾（v_done）        → RESULT: ABORTED，退出码 4；被信号打断也一样。
#   · 前提不成立（v_refuse）                → RESULT: REFUSED，退出码照给定的保留，永远不会是 0。
#   · 有失败                                → RESULT: FAIL (n)，退出码 1。
#   · 必需的检查没有结论                    → RESULT: INCOMPLETE，退出码 1。
#     （v_require 登记过的检查项，既没有 v_ok 也没有 v_fail——「没验到」不等于「通过」。）
#   · 跑完了、没失败，脚本却以非零退出码结束 → RESULT: FAIL，退出码 1（这本身就是一条缺陷）。
#   · 以上都不是                            → RESULT: PASS，退出码 0。
#
# 用法（脚本开头）：
#   . "$REPO/scripts/lib/verdict.sh"
#   verdict_init "<标签>"            装上 trap。之后脚本里不要再 trap EXIT、不要自己打印 RESULT:、不要自己记 DONE / FAILS。
#   verdict_label "<标签>"           等知道版本号、目录之后再换标签（RESULT 行里用）。
#   verdict_cleanup <函数名>          登记收尾（关应用、清 Xvfb）；只会被调一次，里面不要 exit。
#   V_SAY=mark                       可选：用它来打印（默认 printf）。它只收一个参数。
# 判定：
#   v_ok <检查项|-> <说明>            v_fail <检查项|-> <说明>       v_note <说明>
#   v_require <检查项>...            这些检查项必须有结论，否则不能 PASS。
#   v_rc <检查项> <退出码> <说明>     退出码不是 0 就记一条失败。辅助程序异常退出、又没打印任何 FAIL 行的时候用（只记账，返回值恒为 0）。
#   v_done                           只在脚本的最后一步之后调一次。
#   v_abort <说明>                   中途做不下去：退出码 4。
#   v_refuse <退出码> <说明>         前提不成立：按给定的退出码退出（给 0 或不是数字，按 2）。
# 退出码：0 全过；1 有失败或没验完；给定的码（2、3…）前提不成立；4 没跑完。被 kill -9 时 trap 不会运行，退出码是 137、没有 RESULT 行。
#
# 约束：只用 bash 内建；在 set -u 下可用；在 set -e 下可用。

verdict_init() {
  V_FAILS=0; V_DONE=0; V_ABORTED=0; V_REFUSED_RC=""; V_REQUIRED=""; V_SEEN=""; V_SIG=""
  V_LABEL="${1:-check}"; V_CLEANUP=""; V_CLEANED=0; V_FINISHED=0; V_FINAL_RC=""
  trap 'verdict_signal TERM' TERM
  trap 'verdict_signal INT' INT
  trap 'verdict_signal HUP' HUP
  trap verdict_finish EXIT
}
verdict_label()  { V_LABEL="$*"; }
verdict_cleanup() { V_CLEANUP="$1"; }
verdict_say() { if [ -n "${V_SAY:-}" ]; then "$V_SAY" "$*"; else printf '%s\n' "$*"; fi; }
verdict_exit() { V_FINISHED=1; V_FINAL_RC="$1"; exit "$1"; }

v_ok()   { local m; if [ "$1" = - ]; then m="  OK   ${2:-}"; else m="  OK   $1  ${2:-}"; V_SEEN="$V_SEEN $1"; fi; verdict_say "$m"; }
v_fail() { local m; V_FAILS=$((V_FAILS + 1)); if [ "$1" = - ]; then m="  FAIL ${2:-}"; else m="  FAIL $1  ${2:-}"; V_SEEN="$V_SEEN $1"; fi; verdict_say "$m"; }
v_note() { verdict_say "  NOTE $*"; }
v_require() { V_REQUIRED="$V_REQUIRED $*"; }
v_rc()   { if [ "${2:-1}" != 0 ]; then v_fail "$1" "${3:-}（退出码 $2）"; fi; return 0; }
v_done() { V_DONE=1; }
v_abort() { V_ABORTED=1; verdict_say "ABORTED：$*"; exit 4; }
v_refuse() {
  local rc="$1"; shift
  case "$rc" in ''|*[!0-9]*|0) rc=2;; esac
  V_REFUSED_RC="$rc"; verdict_say "REFUSED：$*"; exit "$rc"
}

# 被信号打断：bash 要等当前前台命令结束才跑 trap；等在 wait / read 这类内建上时会立刻进来。
verdict_signal() {
  local n=0
  case "$1" in TERM) n=15;; INT) n=2;; HUP) n=1;; esac
  V_SIG="$1"; V_ABORTED=1
  exit $((128 + n))
}

verdict_finish() {
  local rc=$? id missing=""
  [ "$V_FINISHED" = 1 ] && exit "$V_FINAL_RC"
  V_FINISHED=1
  if [ "$V_CLEANED" != 1 ]; then V_CLEANED=1; [ -n "$V_CLEANUP" ] && "$V_CLEANUP" || true; fi
  if [ -n "$V_REFUSED_RC" ]; then
    verdict_say "RESULT: REFUSED on $V_LABEL（退出码 $V_REFUSED_RC）——前提不成立，不能当通过"
    verdict_exit "$V_REFUSED_RC"
  fi
  if [ "$V_DONE" != 1 ] || [ "$V_ABORTED" = 1 ]; then
    if [ -n "$V_SIG" ]; then verdict_say "RESULT: ABORTED on $V_LABEL（SIG$V_SIG）——判据没跑完，只到上面最后一行为止；不能当通过"
    else verdict_say "RESULT: ABORTED on $V_LABEL——判据没跑完，只到上面最后一行为止；不能当通过"; fi
    verdict_exit 4
  fi
  if [ "$V_FAILS" -gt 0 ]; then verdict_say "RESULT: FAIL ($V_FAILS) on $V_LABEL"; verdict_exit 1; fi
  for id in $V_REQUIRED; do
    case " $V_SEEN " in *" $id "*) ;; *) missing="$missing $id";; esac
  done
  if [ -n "$missing" ]; then
    verdict_say "RESULT: INCOMPLETE on $V_LABEL——这些必需的检查没有结论：$missing；不能当通过"
    verdict_exit 1
  fi
  if [ "$rc" != 0 ]; then
    verdict_say "RESULT: FAIL on $V_LABEL——脚本以退出码 $rc 结束，却没有记录任何失败（这本身就是一条缺陷）"
    verdict_exit 1
  fi
  verdict_say "RESULT: PASS on $V_LABEL"
  verdict_exit 0
}
