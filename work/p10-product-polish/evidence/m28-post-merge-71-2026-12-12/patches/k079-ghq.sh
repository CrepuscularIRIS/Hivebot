#!/usr/bin/env bash
# K-079 补一条：真的 GitHub、查询串里放假令牌 → clone 失败时 git 怎么写地址（只有假令牌，可以留文件）。
set -u
D=/tmp/r39-k079/ghq; rm -rf "$D"; mkdir -p "$D/home" /tmp/r39-k079/out/github-query-fake
FAKE="FAKE.token.for-K079"
( cd "$D" && HOME="$D/home" GIT_TERMINAL_PROMPT=0 git -c credential.helper= clone "https://github.com/CrepuscularIRIS/Hivebot?token=$FAKE" clone > /tmp/r39-k079/out/github-query-fake/stdout.txt 2> /tmp/r39-k079/out/github-query-fake/stderr.txt ); echo $? > /tmp/r39-k079/out/github-query-fake/rc.txt
rm -rf "$D"
echo "rc=$(cat /tmp/r39-k079/out/github-query-fake/rc.txt)；stderr 里假令牌 $(grep -c -F -- "$FAKE" /tmp/r39-k079/out/github-query-fake/stderr.txt) 行："
sed "s/$FAKE/<令牌>/g" /tmp/r39-k079/out/github-query-fake/stderr.txt | cut -c1-200
echo "$(date '+%F %T') github-query-fake（真 GitHub，查询串里是假令牌）：见 out/github-query-fake/stderr.txt" >> /tmp/r39-k079/out/real-summary.txt
