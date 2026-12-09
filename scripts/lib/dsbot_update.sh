#!/usr/bin/env bash
# dsbot_update.sh —— 读 DS-Bot 自己的更新状态（p10 第 23 轮，2026-12-09）。只读，只用 grep / sed / basename。
# 背景：DS-Bot 0.4.7 带自动更新。直接运行 AppImage（机器上有 libfuse2）时，它第一次启动后约 15 秒就自动下载新版本，
# 退出时把 AppImage 换成新的（实测 0.4.7 → 0.4.9：原文件被删，文件名变成新版本的）；解包后用 AppRun 启动只弹
# 「DS Bot x.y.z is out」、不下载。两个读数都来自 DS-Bot 0.4.7 的文件布局——上游改了名字或格式就不准，所以调用方只提醒，
# 不拿它改退出码。证据：work/p10-product-polish/evidence/m9-first-run-2026-12-09/。
#   dsbot_update_auto <home>      打印 on / off：自动更新开着吗。偏好文件缺失或读不出来 = 开（和 DS-Bot 自己的读法一致）
#   dsbot_update_pending <home>   打印已下载、等下次重启时换上的版本号；没有就什么都不打印
#   dsbot_update_channel <home>  打印设置里选的更新通道（stable / alpha；0.4.9 起有这个设置）；没选或文件里没有就什么都不打印
# 偏好文件：<home>/.config/DS Bot/update-prefs.json，内容形如 {"autoUpdate": false}
#（界面：Account → Settings → About DS Bot → Automatic updates）。下载目录：<home>/.cache/dsbot-updater/pending/。
dsbot_update_auto() {
  local f="$1/.config/DS Bot/update-prefs.json"
  if [ -r "$f" ] && grep -Eq '"autoUpdate"[[:space:]]*:[[:space:]]*false' "$f" 2>/dev/null; then echo off; else echo on; fi
}
dsbot_update_pending() {
  local f
  for f in "$1"/.cache/dsbot-updater/pending/DS-Bot-*-linux-*.AppImage; do
    [ -e "$f" ] || continue
    basename "$f" | sed -E 's/^DS-Bot-(.+)-linux-[^-]+\.AppImage$/\1/'
    return 0
  done
  return 0
}
# 0.4.9 的 update-prefs.mjs：writeUpdateChannel 把 autoUpdate 和 channel 两个键一起写；writeAutoUpdate 保留已有的 channel。
dsbot_update_channel() {
  local f="$1/.config/DS Bot/update-prefs.json" ch
  [ -r "$f" ] || return 0
  ch="$(tr -d '\n\r' < "$f" | sed -nE 's/.*"channel"[[:space:]]*:[[:space:]]*"(stable|alpha)".*/\1/p')"
  [ -z "$ch" ] || echo "$ch"
  return 0
}
