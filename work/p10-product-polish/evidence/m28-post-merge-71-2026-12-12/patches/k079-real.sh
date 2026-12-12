#!/usr/bin/env bash
# K-079 的远程对照：真的 GitHub。地址里放令牌的那一种用 gh 的登录令牌：只作为 git clone 的参数，不打印、不落盘；
# 这里数的是「git 的输出里有没有出现令牌」。克隆目录的 .git/config 里会带令牌，所以数完就 shred 掉；输出文件确认没有令牌才留一份。
# 用法：k079-real.sh   结果写 /tmp/r39-k079/out/real-summary.txt
set -u
D=/tmp/r39-k079/real; rm -rf "$D"; mkdir -m 700 -p "$D/home"
TOK="$(gh auth token 2>/dev/null)"; [ -n "$TOK" ] || { echo "gh 没有登录令牌，这一段做不了"; exit 3; }
FAKE="FAKE.token.for-K079"
SUM=/tmp/r39-k079/out/real-summary.txt
one() {   # one <名字> <地址> <要找的令牌> [git clone 的参数…]
  local name="$1" url="$2" tok="$3"; shift 3
  local d="$D/$name"; mkdir -p "$d"
  ( cd "$d" && HOME="$D/home" GIT_TERMINAL_PROMPT=0 git -c credential.helper= clone "$@" "$url" clone > stdout.txt 2> stderr.txt ); echo $? > "$d/rc.txt"
  local a b c e
  a=$(grep -c -F -- "$tok" "$d/stdout.txt"); b=$(grep -c -F -- "$tok" "$d/stderr.txt")
  c=$(grep -c -F 'CrepuscularIRIS/Hivebot' "$d/stdout.txt"); e=$(grep -c -F 'CrepuscularIRIS/Hivebot' "$d/stderr.txt")
  printf '%-20s rc=%s  令牌：出 %s 行、误 %s 行  仓库地址：出 %s 行、误 %s 行  stderr %s 字节：%s\n' "$name" "$(cat "$d/rc.txt")" "$a" "$b" "$c" "$e" \
    "$(wc -c < "$d/stderr.txt")" "$(head -n 1 "$d/stderr.txt" | sed "s/$tok/<令牌>/g" | cut -c1-90)"
  if [ "$a$b" = 00 ] && [ "$(cat "$d/rc.txt")" = 0 ]; then
    mkdir -p "/tmp/r39-k079/out/$name"; cp "$d/stdout.txt" "$d/stderr.txt" "$d/rc.txt" "/tmp/r39-k079/out/$name/"
  fi
}
{
  echo "--- 真的 GitHub（$(date '+%F %T')）；用户名和令牌在地址里的那两种用 gh 的登录令牌（不打印、不留文件）；查询串那一种用假令牌"
  one github-userinfo    "https://x-access-token:$TOK@github.com/CrepuscularIRIS/Hivebot" "$TOK"
  one github-userinfo-q  "https://x-access-token:$TOK@github.com/CrepuscularIRIS/Hivebot" "$TOK" -q
  one github-query-fake  "https://github.com/CrepuscularIRIS/Hivebot?token=$FAKE" "$FAKE"
  echo "--- 用令牌克隆到的提交：$(git -C "$D/github-userinfo/clone" log --format=%h -1 2>/dev/null)（公开仓库当时的主干）"
  n=0; s=0
  for d in "$D"/github-*/; do
    [ -f "$d/rc.txt" ] || continue
    if [ "$(cat "$d/rc.txt")" = 0 ]; then
      s=$((s+1))
      n=$((n + $(grep -c -F -- "$TOK" "$d/stdout.txt") + $(grep -c -F -- "$TOK" "$d/stderr.txt") + $(grep -c -F -- "$FAKE" "$d/stdout.txt") + $(grep -c -F -- "$FAKE" "$d/stderr.txt")))
    fi
  done
  echo "K079 REAL RESULT: 成功 $s 种，输出里令牌出现 $n 行（0 = 成功时 git 不回显地址里的令牌）"
} 2>&1 | tee "$SUM"
find "$D" -type f -size -8M -exec shred -u {} + 2>/dev/null; rm -rf "$D"
[ -e "$D" ] && echo "工作目录还在：$D" || echo "工作目录已清掉"
echo "留下的输出里找真令牌：$(grep -r -l -F -- "$TOK" /tmp/r39-k079/out 2>/dev/null | wc -l) 个文件（应为 0）"
