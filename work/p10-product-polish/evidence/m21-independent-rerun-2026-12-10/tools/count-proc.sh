#!/usr/bin/env bash
# count-proc.sh —— 只读盘点（验收子代理自己用的仪器，不属于判据脚本）。
# 只看本人 uid 的进程。environ 只取 DSH_HOME、HOME 两个变量（sed 过滤），别的不读不打印。
# 「我的」= DSH_HOME 或 HOME 在 /tmp/bot-r35-* 下，或命令行里带 /tmp/bot-r35-（排除本脚本自己和它的祖先）。
echo "== $(date '+%F %T %Z') 进程盘点（uid $(id -u)）=="
echo "-- Xvfb --"
pgrep -a -u "$(id -u)" -x Xvfb || echo "(无)"
echo "-- DS-Bot 图形应用（命令行以 /…/squashfs-root/dsbot 开头）--"
found=0
for p in $(pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)'); do found=1; echo "$p $(tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | cut -c1-160)"; done
[ "$found" = 1 ] || echo "(无)"
echo "-- 全部 host.mjs 引擎进程（任何 home；本机 node 进程的 ps comm 是 MainThread，不按 node 认）--"
eng_all=0; eng_mine=0
for p in $(pgrep -u "$(id -u)" -f 'resources/app/src/host[.]mjs'); do
  eng_all=$((eng_all+1))
  dh="$(tr '\0' '\n' < /proc/$p/environ 2>/dev/null | sed -n 's/^DSH_HOME=//p' | head -n 1)"
  case "$dh" in /tmp/bot-r35-*) eng_mine=$((eng_mine+1)); tag=MINE;; *) tag=OTHER;; esac
  echo "$p comm=$(ps -o comm= -p "$p" | tr -d ' ') etimes=$(ps -o etimes= -p "$p" | tr -d ' ') DSH_HOME=${dh:-<未设>} [$tag]"
done
echo "host.mjs 引擎总数=$eng_all，其中 DSH_HOME 在 /tmp/bot-r35-* 下的=$eng_mine"
echo "-- 我的进程全量（DSH_HOME/HOME 在 /tmp/bot-r35-* 下，或命令行带 /tmp/bot-r35-）--"
mine=0
for p in $(ps -u "$(id -u)" -o pid=); do
  p="$(printf '%s' "$p" | tr -d ' ')"
  [ "$p" = "$$" ] && continue
  case " $PPID " in *" $p "*) continue;; esac
  cmd="$(tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null)"
  [ -n "$cmd" ] || continue
  dh="$(tr '\0' '\n' < /proc/$p/environ 2>/dev/null | sed -n 's/^DSH_HOME=//p' | head -n 1)"
  hm="$(tr '\0' '\n' < /proc/$p/environ 2>/dev/null | sed -n 's/^HOME=//p' | head -n 1)"
  tag=""
  case "$dh" in /tmp/bot-r35-*) tag=MINE;; esac
  case "$hm" in /tmp/bot-r35-*) tag=MINE;; esac
  case "$cmd" in *count-proc.sh*) continue;; esac
  case "$cmd" in *token=*) cmd="$(printf '%s' "$cmd" | sed -E 's/token=[A-Za-z0-9_-]{8,}/token=<hidden>/g')";; esac
  if [ -z "$tag" ]; then
    case "$cmd" in *bash\ -c*) continue;; esac
    case "$cmd" in *"/tmp/bot-r35-"*) tag=MINE;; esac
  fi
  [ -n "$tag" ] || continue
  mine=$((mine+1))
  echo "$p ppid=$(ps -o ppid= -p "$p" 2>/dev/null | tr -d ' ') comm=$(ps -o comm= -p "$p" 2>/dev/null | tr -d ' ') etimes=$(ps -o etimes= -p "$p" 2>/dev/null | tr -d ' ') DSH_HOME=${dh:-<未设>} HOME=${hm:-<未设>}"
  echo "     cmd: $(printf '%s' "$cmd" | cut -c1-230)"
done
echo "我的进程数=$mine（含引擎、它的子进程、启动器；Xvfb 单列在上面）"
