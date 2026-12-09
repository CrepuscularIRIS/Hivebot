#!/usr/bin/env bash
# auto-update.sh —— 查看、关掉、重新打开 DS-Bot 自己的自动更新（p10 第 24 轮，2026-12-09）。
#
# 为什么要有它：DS-Bot 0.4.7 带自动更新。装了 FUSE 的机器上直接运行 AppImage 时，它第一次启动后十几秒就自动下载
# 新版本，退出时把 AppImage 换成新的、删掉旧的（2026-12-09 实测 0.4.7 → 0.4.9）。换成没验证过的版本以后接入
# （provision.sh）会停下，README 里写的 AppImage 文件名也对不上了。想留在验证过的版本，就在第一次启动之前关掉它。
# 解包后用 AppRun 启动的不走这条路（只弹更新框、不换版本）；关不关由使用者定，安装器不替你动这个设置。
#
# 只动一个文件：<home>/.config/DS Bot/update-prefs.json（DS-Bot 自己的设置；界面开关在 Settings → About DS Bot →
# Automatic updates）。写出去的格式和 DS-Bot 自己写的一样（它的 update-prefs.mjs：writeAutoUpdate）。
#
# 用法：scripts/dsbot-provision/auto-update.sh status|off|on [<home>]      <home> 省略 = $HOME
# 退出码：0 做到了；1 没改——DS-Bot 正在这个 home 上运行（它启动时就读了这个设置，现在改对这一次运行不起作用），
#          或者这个文件里除了 autoUpdate 还有别的内容（不替你覆盖）；2 用法不对，或文件写不进去。
set -u

PROVISION_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# 两个库都在仓库里：runtime.sh（认「引擎正在这个 home 上运行」）、lib/dsbot_update.sh（读状态，只读）。
. "$PROVISION_DIR/runtime.sh"
. "$PROVISION_DIR/../lib/dsbot_update.sh"

usage() {
  cat <<'EOF' >&2
用法：scripts/dsbot-provision/auto-update.sh status|off|on [<home>]      <home> 省略 = $HOME
  status  现在是开还是关、有没有已下载待换上的版本（只读）
  off     关掉自动更新（留在当前的 DS-Bot 版本）；只写 <home>/.config/DS Bot/update-prefs.json
  on      重新打开（DS-Bot 的默认）
EOF
}

[ "$#" = 1 ] || [ "$#" = 2 ] || { usage; exit 2; }
ACTION="$1"
case "$ACTION" in status|off|on) ;; *) usage; exit 2 ;; esac
HOME_DIR="${2:-$HOME}"
case "$HOME_DIR" in /*) ;; *) HOME_DIR="$(pwd)/$HOME_DIR" ;; esac
HOME_DIR="${HOME_DIR%/}"
PREF_FILE="$HOME_DIR/.config/DS Bot/update-prefs.json"

if [ "$ACTION" = status ]; then
  auto="$(dsbot_update_auto "$HOME_DIR")"; pending="$(dsbot_update_pending "$HOME_DIR")"
  echo "home:   $HOME_DIR"
  echo "Automatic updates: $auto"
  if [ -r "$PREF_FILE" ]; then echo "  （偏好文件 $PREF_FILE）"; else echo "  （没有偏好文件 $PREF_FILE——没有这个文件 = 开）"; fi
  if [ -z "$pending" ]; then echo "已下载的更新：没有"
  elif [ "$auto" = off ]; then echo "已下载 DS-Bot $pending；Automatic updates 已关，退出时不替换"
  else echo "已下载 DS-Bot $pending，下次退出 DS-Bot 时自动换上"; fi
  exit 0
fi

pids="$(runtime_engine_pids_on "$HOME_DIR" | tr '\n' ' ')"
if [ -n "${pids// /}" ]; then
  echo "FAIL: DS-Bot 正在这个 home 上运行（引擎 pid: ${pids% }）：它启动时就已经读了这个设置，现在改文件对这一次运行不起作用——先完全退出 DS-Bot 再跑。" >&2
  exit 1
fi

# 文件里除了 autoUpdate 还有别的内容（上游以后的版本可能往里加设置；或者根本不是 JSON）就不动它。
prefs_have_other_keys() {
  local body
  [ -r "$PREF_FILE" ] || return 1
  body="$(tr -d '\n\r' < "$PREF_FILE" | sed -E 's/"autoUpdate"[[:space:]]*:[[:space:]]*(true|false)//' | tr -d '{}[:space:],')"
  [ -n "$body" ]
}
if prefs_have_other_keys; then
  echo "FAIL: $PREF_FILE 里除了 autoUpdate 还有别的内容（别的设置，或不是 JSON）——我没动它。要改请到 DS-Bot 的 Settings → About DS Bot 里改。" >&2
  exit 1
fi

# 先写临时文件再改名：DS-Bot 读到的要么是旧的、要么是新的完整文件。
write_pref() {   # $1 = true | false
  local f="$PREF_FILE" tmp="$PREF_FILE.tmp.$$"
  mkdir -p "$(dirname -- "$f")" || return 1
  printf '{\n  "autoUpdate": %s\n}\n' "$1" > "$tmp" && mv -f "$tmp" "$f" || { rm -f "$tmp"; return 1; }
}

want=true
if [ "$ACTION" = off ]; then want=false; fi
if ! write_pref "$want"; then echo "FAIL: 写不进去 $PREF_FILE" >&2; exit 2; fi
if [ "$want" = false ]; then
  echo "已关掉 DS-Bot 的自动更新：$PREF_FILE（内容 {\"autoUpdate\": false}）"
  echo "  从下一次启动起不再下载新版本。重新打开：bash scripts/dsbot-provision/auto-update.sh on，或在 DS-Bot 的 Settings → About DS Bot 里打开。"
else
  echo "已重新打开 DS-Bot 的自动更新：$PREF_FILE（内容 {\"autoUpdate\": true}）"
  echo "  直接运行 AppImage 时，它会自动下载新版本、退出时换上（解包后用 AppRun 启动的只弹更新框）。"
fi