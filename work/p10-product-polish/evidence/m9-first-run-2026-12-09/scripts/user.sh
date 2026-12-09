#!/usr/bin/env bash
# 「使用者的终端」：以一个没用过这个项目的人的身份跑一条命令——全新的 HOME、只有系统目录的 PATH、不继承任何 DSH_* 变量、没有 DBus、自己的显示号。
# 用法：bash user.sh '<命令>'      默认不带网关 key（桌面上新开的终端就是这样）；WITH_KEY=1 表示做过教程第 2 步（这个终端里 export 了 key）
#       APP=1 照教程的样子让 $APPIMAGE 有值——只是这个 shell 自己的变量，不导出（教程里写的是 APPIMAGE=…，没有 export）。
#       第 23 轮踩到：把它导出成环境变量后，AppRun 不会再改写它，DS-Bot 就把自己当成「从 AppImage 里启动的」，去走自动下载、退出时自动安装那条路。
set -u
E=/tmp/k017/e1; H="$E/home"
EXEC=(env -i HOME="$H" PATH=/usr/bin:/bin LANG=C.UTF-8 DISPLAY="${DISP:-:96}" TMPDIR="$H/tmp" XDG_RUNTIME_DIR="$H/run" DBUS_SESSION_BUS_ADDRESS="unix:path=$H/run/no-bus" XDG_SESSION_TYPE=x11)
[ "${WITH_KEY:-0}" = 1 ] && EXEC+=(DSH_LITELLM_API_KEY="$(cat /tmp/k017/gateway/key)")
PRE=''
[ "${APP:-0}" = 1 ] && PRE='APPIMAGE="$HOME/DS-Bot-0.4.7-linux-x86_64.AppImage"; '
cd "$H/Hivebot" && "${EXEC[@]}" bash --noprofile --norc -c "$PRE$*"
