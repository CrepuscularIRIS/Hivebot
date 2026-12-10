#!/usr/bin/env bash
# 只读：在 DS-Bot 0.4.7 的界面代码里核对三处文案的上下文（只截取命中处前后一小段）
A=/tmp/bot-demo-047/squashfs-root/resources/app
for s in 'Waiting for your answer' 'New Bot' 'Make admin' 'Choose the group admin' 'Create group chat'; do
  echo "=== $s"
  grep -rIlF -- "$s" "$A" --include='*.js' --include='*.mjs' --include='*.html' 2>/dev/null | sed "s#$A/##" | head -n 4
  f=$(grep -rIlF -- "$s" "$A" --include='*.js' --include='*.mjs' 2>/dev/null | head -n 1)
  [ -n "$f" ] && grep -oF -- "$s" "$f" | wc -l && grep -o ".\{0,160\}$s.\{0,200\}" "$f" | head -n 2 | cut -c1-420
done
