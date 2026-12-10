#!/usr/bin/env bash
# scripts/lib/xvfb.sh —— 判据脚本清掉「启动器替它起的那个 Xvfb」（p10 第 32 轮，K-058）。
#
# 约定（写在 gui-up.sh 的头注释里）：启动器发现显示号上还没有 Xvfb 才起一个（在仓库根目录下起，见下面「清不掉的一种情况」）；
# 起了的话把进程号写进 XVFB_PIDFILE（设了才写），调用方收尾时清。
# 调用方三件事都要做：调启动器时设 XVFB_PIDFILE；用固定路径的话，调之前先删掉上一次留下的文件；收尾时调下面这个函数。
# 少了最后一件，机器上就多一个 Xvfb。
# 2026-12-10 合并后回测时查出来：清单里直接或间接调启动器的五处（安顿脚本、空闲观感、界面三处核对、故障注入、清单自己直接调的那一步）
# 都没有清，清单跑完留下一个 :96。以前几遍看不出来，是因为机器上一直有一个更早的 :96 被所有判据复用。
#
# 用法：. "$REPO/scripts/lib/xvfb.sh"，然后确认函数在（文件是空的、或者不是这一份时 source 得进去，函数却没有）：
#     declare -F xvfb_reap_pidfile >/dev/null || { … >&2; exit 2; }      —— 取不到就不要接着起界面（清不了还不说）
#   xvfb_reap_pidfile <pidfile> <显示号> <仓库>
#     pidfile 里没有进程号（显示号上原来就有 Xvfb，启动器没起）→ 什么都不做、什么都不打。
#     有 → 只有这个进程的命令行正好是「Xvfb <显示号> -screen 0 1320x860x24」才清：用 scripts/bot-reap，不直接 kill。
#       清完还在 → 往 stderr 说一声，带上 scripts/bot-reap 的原话（它比我们清楚为什么没清），返回 1；
#       调用方自己决定算不算失败（清单靠结尾的清点，单份判据不打断结果）。
#     pidfile 读一次就删：留着上一次的进程号没好处（这一次可能已经被别的进程用了——命令行对不上不会清，但白查一遍）。
#     显示号上原来就有的那个 Xvfb 不是我们的，不碰。
#   清不掉的一种情况（第 32 轮只读审查 A4）：scripts/bot-reap 只清工作目录或命令行落在它白名单里的进程。启动器在仓库根目录下起 Xvfb，
#     所以只要检出放在白名单的前缀下（/tmp/bot-wt、~/bot 等，见 scripts/bot-reap 的 ALLOWED_ROOTS），不管调用方当时在哪个目录都清得掉；
#     检出放在别处就永远清不掉——函数会说一声，清单结尾会报「多出了 Xvfb」并退出 1。
#   只在 Linux 上用（看 /proc）。
xvfb_reap_pidfile() {   # <pidfile> <显示号> <仓库>
  local f="$1" disp="$2" repo="$3" x why
  x="$(head -n 1 "$f" 2>/dev/null)"; rm -f -- "$f" 2>/dev/null
  case "$x" in ''|*[!0-9]*) return 0 ;; esac
  [ "$(ps -o cmd= -p "$x" 2>/dev/null)" = "Xvfb $disp -screen 0 1320x860x24" ] || return 0
  why="$(python3 "$repo/scripts/bot-reap" "$x" 2>&1)"; why="${why//$'\n'/ }"
  # 「还在不在」看命令行是不是一模一样：刚被清掉的进程可能还以僵尸的身份占着进程号（父进程还没收尸，ps 里是「[Xvfb] <defunct>」），
  # 进程号被别的进程用了时命令行也对不上——这两种都算清掉了
  if [ "$(ps -o cmd= -p "$x" 2>/dev/null)" = "Xvfb $disp -screen 0 1320x860x24" ]; then
    echo "xvfb_reap_pidfile：没清掉自己起的 Xvfb（进程号 $x，显示号 $disp）。scripts/bot-reap 说：${why:-（它什么都没说）}。按进程号处理，不要按名字杀。" >&2
    return 1
  fi
  return 0
}
