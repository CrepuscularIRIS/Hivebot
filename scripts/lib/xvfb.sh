#!/usr/bin/env bash
# scripts/lib/xvfb.sh —— 判据脚本清掉「启动器替它起的那个 Xvfb」（p10 第 32 轮，K-058）。
#
# 约定（写在 gui-up.sh 的头注释里）：启动器发现显示号上还没有 Xvfb 才起一个；起了的话把进程号写进 XVFB_PIDFILE（设了才写），留给调用方收尾时清。
# 调用方两件事都要做：调启动器时设 XVFB_PIDFILE；收尾时调下面这个函数。少了后一件，机器上就多一个 Xvfb。
# 2026-12-10 合并后回测时查出来：清单里直接或间接调启动器的五处（安顿脚本、空闲观感、界面三处核对、故障注入、清单自己直接调的那一步）
# 都只做了前一件，清单跑完留下一个 :96。以前几遍看不出来，是因为机器上一直有一个更早的 :96 被所有判据复用。
#
# 用法：. "$REPO/scripts/lib/xvfb.sh" —— 取不到这个文件时调用方当场退出（exit 2），不要接着起界面（清不了还不说）。
#   xvfb_reap_pidfile <pidfile> <显示号> <仓库>
#     pidfile 里没有进程号（显示号上原来就有 Xvfb，启动器没起）→ 什么都不做、什么都不打。
#     有 → 只有这个进程的命令行正好是「Xvfb <显示号> -screen 0 1320x860x24」才清：用 scripts/bot-reap，不直接 kill。
#       清完还在（bot-reap 只清工作目录或命令行在它白名单里的进程，别的会拒绝）→ 往 stderr 说一声。
#     不改退出码，调用方决定算不算失败；显示号上原来就有的那个 Xvfb 不是我们的，不碰。
#   pidfile 用一次性的或者每次跑之前先删掉：留着上一次的进程号，这一次可能已经被别的进程用了（命令行对不上就不会清，但白查一遍）。
#   只在 Linux 上用（看 /proc）。
xvfb_reap_pidfile() {   # <pidfile> <显示号> <仓库>
  local f="$1" disp="$2" repo="$3" x
  [ -s "$f" ] || return 0
  x="$(head -n 1 "$f" 2>/dev/null)"
  case "$x" in ''|*[!0-9]*) return 0 ;; esac
  [ "$(ps -o cmd= -p "$x" 2>/dev/null)" = "Xvfb $disp -screen 0 1320x860x24" ] || return 0
  python3 "$repo/scripts/bot-reap" "$x" >/dev/null 2>&1
  # 「还在不在」还是看命令行是不是一模一样：刚被清掉的进程可能还以僵尸的身份占着进程号（父进程还没收尸，ps 里是「[Xvfb] <defunct>」），
  # 进程号被别的进程用了时命令行也对不上——这两种都算清掉了
  if [ "$(ps -o cmd= -p "$x" 2>/dev/null)" = "Xvfb $disp -screen 0 1320x860x24" ]; then
    echo "xvfb_reap_pidfile：没清掉自己起的 Xvfb（进程号 $x，显示号 $disp）——scripts/bot-reap 拒绝了：它只清工作目录或命令行在白名单里的进程。按进程号处理，不要按名字杀。" >&2
  fi
  return 0
}
