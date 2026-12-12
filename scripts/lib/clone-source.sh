#!/usr/bin/env bash
# scripts/lib/clone-source.sh —— 判据脚本 clone 仓库时，「输出里怎么称呼 clone 的地址」只有这一份判断（p10 第 38 轮，K-075）。
#
# 三份脚本要用它：干净安装实走（ac1-walk.sh，经 ac1-lib.sh 取）、演示（scripts/demo/demo-run.sh，经 ac1-lib.sh 取）、
# 入库的验收清单（accept.sh）。第 38 轮只读审查指出：以前走查和清单各写一份、演示脚本没有——清单把被测的检出交给演示脚本之后，
# 它的输出里原样写着本机的路径。
#
# 用法：. "$REPO/scripts/lib/clone-source.sh"，然后确认函数在（文件是空的、或者不是这一份时 source 得进去，函数却没有）：
#     declare -F clone_kind >/dev/null || { … >&2; exit 2; }      —— 取不到就不要接着跑，不悄悄退回「地址原样写」
#   clone_kind <clone 的地址>
#     只打印一句话，用在输出里代替地址。地址本身原样交给 git clone（当位置参数传，不进模拟机的环境变量），不经过这里。
#       地址原样                         http:// https:// git:// ssh:// 开头，不带用户名或令牌，后面没有 ? 或 #；scp 的写法（git@主机:路径，后面没有 ? 或 #）
#       本地检出                         其余（路径，可能是个人目录；带着 ? 或 # 的路径也是路径）
#       地址（带着用户名或令牌，不写）    形如 https://用户:令牌@主机/…，哪一种协议都算；只有用户名的 ssh:// 也归在这里（分不清，宁可不写）
#       地址（后面带着 ? 或 #，不写）     查询串、片段里可能有令牌（协议地址和 scp 的写法都算）
#   clone_failed_note <git clone 的退出码> <clone_kind 打印的那句话>
#     clone 失败、而地址属于不进输出的那几种时，用它代替 git 的报错：git 的报错里带着地址（第 38 轮实测：本地的路径、查询串里的令牌；
#     用户名和令牌 git 自己会去掉）。地址本来就可以写的那几种，失败时 git 的报错照收，排错要靠它（收之前先问 clone_stderr_safe）。
#   clone_stderr_safe <收着 git clone 报错的文件>
#     第 40 轮，K-085：服务器把不带令牌的地址重定向到带令牌的地址之后又失败，git 的报错里带着重定向后的地址（第 39 轮 K-079 实测过它的近亲：
#     地址本身带令牌时，报错两行都带）。clone 失败时先问它：报错里同一串非空白字符里，:// 后面有 @（用户名或令牌）、或者有 ? 或 #
#     （查询串、片段）的，返回 1——这种报错不收；都没有返回 0。读不到文件也返回 1（宁可少收一句排错的话，不把令牌写进输出）。
#     路径段里带令牌的地址看不出来，不在这一条里。
#   只在 Linux 上的 git 上测过。
clone_kind() {   # clone_kind <clone 的地址>
  case "$1" in
    *://*@*) printf '%s\n' "地址（带着用户名或令牌，不写）" ;;            # 形如 https://用户:令牌@主机/…
    *://*\?*|*://*\#*) printf '%s\n' "地址（后面带着 ? 或 #，不写）" ;;   # 查询串、片段里可能有令牌
    http://*|https://*|git://*|ssh://*) printf '%s\n' "$1" ;;
    git@*\?*|git@*\#*) printf '%s\n' "地址（后面带着 ? 或 #，不写）" ;;     # scp 的写法后面带着查询串或片段（只读复核指出：以前漏了这一支）
    git@*) printf '%s\n' "$1" ;;                                          # scp 的写法，@ 前面是用户名
    *) printf '%s\n' "本地检出" ;;                                         # 路径不进输出（可能是个人目录）
  esac
}
clone_failed_note() {   # clone_failed_note <git clone 的退出码> <clone_kind 打印的那句话>
  printf 'git clone 失败（rc=%s）。它的报错不收：里面会带着 clone 的地址（clone 来源：%s）\n' "$1" "$2"
}
clone_stderr_safe() {   # clone_stderr_safe <收着 git clone 报错的文件>：报错里没有不该写的地址返回 0；有，或者读不到，返回 1
  [ -r "$1" ] || return 1
  ! grep -qE '://[^[:space:]]*@|://[^[:space:]]*[?#]' "$1"
}
