#!/usr/bin/env bash
# K-079 实测：带令牌的远程地址 clone 时，git 的输出里会不会出现地址或令牌。全在本机回环上做，令牌是假的（FAKE.token.for-K079）。
# 成功的几种（rc=0）里令牌一行都不出现，才算「不回显」。
# 用法：k079.sh   输出 /tmp/r39-k079/out/<名字>/{stdout.txt,stderr.txt,rc.txt} 和 summary.txt
set -u
W=/tmp/r39-k079; rm -rf "$W"; mkdir -p "$W/www" "$W/out" "$W/src" "$W/home"
T="FAKE.token.for-K079"
git init -q "$W/src" && git -C "$W/src" -c user.name=k079 -c user.email=k079@example.invalid commit -q --allow-empty -m init
git init -q --bare "$W/www/repo.git" && git -C "$W/src" push -q "$W/www/repo.git" master
git -C "$W/www/repo.git" update-server-info
openssl req -x509 -newkey rsa:2048 -nodes -keyout "$W/key.pem" -out "$W/cert.pem" -days 2 -subj "/CN=127.0.0.1" -addext "subjectAltName=IP:127.0.0.1" > "$W/out/openssl.out" 2>&1
python3 /tmp/r39-run/k079-server.py http 18765 "$W/www" > "$W/out/server-http.log" 2>&1 & H1=$!
K079_AUTH="user:$T" python3 /tmp/r39-run/k079-server.py https 18766 "$W/www" "$W/cert.pem" "$W/key.pem" > "$W/out/server-https.log" 2>&1 & H2=$!
trap '/home/lingxufeng/bot/scripts/bot-reap $H1 $H2 >/dev/null 2>&1' EXIT
sleep 1.5
SUM="$W/out/summary.txt"
one() {   # one <名字> <地址> [给 env 的参数…]；第一个参数是 -q 时 git clone 带 -q（演示脚本的写法）；HOME 是空的
  local name="$1" url="$2" q="" a="" x
  shift 2
  for x in "$@"; do if [ "$x" = -q ]; then q="-q"; else a="$a $x"; fi; done
  set -- $a
  local d="$W/out/$name"; mkdir -p "$d"
  ( cd "$d" && env -u GIT_ASKPASS -u SSH_ASKPASS HOME="$W/home" GIT_TERMINAL_PROMPT=0 "$@" git clone $q "$url" clone > stdout.txt 2> stderr.txt ); echo $? > "$d/rc.txt"
  printf '%-24s rc=%s  令牌：出 %s 行、误 %s 行  地址：出 %s 行、误 %s 行  stderr %4s 字节：%s\n' "$name" "$(cat "$d/rc.txt")" \
    "$(grep -c -F -- "$T" "$d/stdout.txt")" "$(grep -c -F -- "$T" "$d/stderr.txt")" \
    "$(grep -c '127.0.0.1:1876' "$d/stdout.txt")" "$(grep -c '127.0.0.1:1876' "$d/stderr.txt")" "$(wc -c < "$d/stderr.txt")" \
    "$(head -n 1 "$d/stderr.txt" | sed "s/$T/<令牌>/g" | cut -c1-96)" | tee -a "$SUM"
}
{
echo "git $(git --version)；$(date '+%F %T')；令牌是假的：$T；地址里带 user:令牌@ 的那一种，令牌和用户名一起算"
echo "--- 不带认证的 http（18765）"
one http-plain           "http://127.0.0.1:18765/repo.git"
one http-userinfo        "http://user:$T@127.0.0.1:18765/repo.git"
one http-userinfo-q      "http://user:$T@127.0.0.1:18765/repo.git" -q
one http-query           "http://127.0.0.1:18765/repo.git?token=$T"
one http-fragment        "http://127.0.0.1:18765/repo.git#x$T"
one http-redirect        "http://127.0.0.1:18765/redir.git?token=$T"
one http-404             "http://user:$T@127.0.0.1:18765/nope.git"
echo "--- 要认证的 https（18766；自签证书，认证书用 GIT_SSL_CAINFO，不进命令行）"
one https-plain-ca       "https://user:$T@127.0.0.1:18766/repo.git" GIT_SSL_CAINFO="$W/cert.pem"
one https-userinfo-q-ca  "https://user:$T@127.0.0.1:18766/repo.git" GIT_SSL_CAINFO="$W/cert.pem" -q
one https-query-ca       "https://127.0.0.1:18766/repo.git?token=$T" GIT_SSL_CAINFO="$W/cert.pem"
one https-userinfo-wrong "https://user:WRONG$T@127.0.0.1:18766/repo.git" GIT_SSL_CAINFO="$W/cert.pem"
one https-query-wrong    "https://127.0.0.1:18766/repo.git?token=WRONG$T" GIT_SSL_CAINFO="$W/cert.pem"
one https-userinfo-noca  "https://user:$T@127.0.0.1:18766/repo.git"
} > "$SUM" 2>&1
echo "--- 成功的几种里，令牌出现在输出里的行数（应当是 0）" | tee -a "$SUM"
n=0; s=0
for d in "$W"/out/*/; do
  [ -f "$d/rc.txt" ] || continue
  if [ "$(cat "$d/rc.txt")" = 0 ]; then
    s=$((s+1)); k=$(( $(grep -c -F -- "$T" "$d/stdout.txt") + $(grep -c -F -- "$T" "$d/stderr.txt") )); n=$((n+k))
    c=$(grep -c -F -- "$T" "$d/clone/.git/config" 2>/dev/null); [ -n "$c" ] || c=0
    echo "  $(basename "$d")：rc=0，输出里令牌 $k 行；克隆下来的 .git/config 里令牌 $c 行；stderr 里除了进度行之外的东西：$(grep -v '^remote: \(Enumerating\|Counting\|Compressing\|Total\|Receiving\|Resolving\)' "$d/stderr.txt" | sed "s/$T/<令牌>/g" | tr '\n' '|' | cut -c1-150)" | tee -a "$SUM"
  fi
done
echo "K079 RESULT: 成功 $s 种，令牌出现 $n 行（0 = clone 成功时 git 不回显地址里的令牌）" | tee -a "$SUM"
echo "--- 失败的几种里 git 怎么写地址（令牌换成 <令牌>）" | tee -a "$SUM"
for d in "$W"/out/*/; do
  [ -f "$d/rc.txt" ] || continue
  if [ "$(cat "$d/rc.txt")" != 0 ]; then
    echo "  $(basename "$d")：rc=$(cat "$d/rc.txt")，$(sed "s/$T/<令牌>/g" "$d/stderr.txt" | head -n 3 | tr '\n' '|' | cut -c1-330)" | tee -a "$SUM"
  fi
done
echo "服务器日志里被请求的行数（不含查询串）：http $(grep -c . "$W/out/server-http.log")，https $(grep -c . "$W/out/server-https.log")" | tee -a "$SUM"
