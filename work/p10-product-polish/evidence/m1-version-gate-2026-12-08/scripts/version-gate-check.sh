#!/usr/bin/env bash
# version-gate-check.sh —— 安装器的版本门槛与安装记录（已知缺陷 K-032 的修复）的端到端判据。2026-12-08，DS-Bot 0.4.7。
# 用法：bash version-gate-check.sh <试验目录> <仓库>
#   试验目录里要有 squashfs-root（DS-Bot 0.4.7 的解包目录，可以是软链）；脚本自己用 fresh-boot.sh 建一个干净 home。
#   可选环境变量：APPIMAGE（0.4.7 的 AppImage，给了才做 G5）；APP038（0.3.8 的解包目录，给了才做 G9）。
# 步骤：
#   G1  验证过的版本（--app-dir 0.4.7）：装、记录写成 verified、摘要对得上
#   G2  没验证过的版本（假的 9.9.9）：exit 2、说明原因、数据目录逐字节没变
#   G3  同上 + --allow-unverified：照装、记录如实写成 unverified、第一次安装时间不变
#   G4  装回 0.4.7：记录跟着变回 verified
#   G5  --appimage：版本读得到、来源记成 appimage:<路径>、临时目录清掉
#   G6  什么都不给（PATH 上的 node/pnpm，引擎没在跑）：版本读不到时如实说、记录写 unknown；再装回
#   G7  health-check：记录和运行中的版本一致
#   G8  health-check：记录被改成 0.3.8（模拟「装好之后换过版本」）→ 报不一致，RESULT 后面带提醒，退出码仍是 0
#   G9  真跨版本：0.4.7 上装好的 home 拷一份，用 0.3.8 的引擎启动 → health-check 报不一致
#   G10 uninstall.sh 删掉安装记录；重装后记录回来
#   G11 对照：改之前的安装器（git HEAD）遇到 9.9.9 不打招呼照装
set -u
# 参数个数不对、目录不存在就停（第 21 轮止血）：下面两行的 $1 $2 是在 $( ) 里展开的，set -u 只杀掉子 shell，脚本会带着空的 T、REPO 继续跑，
# 把 /vg-logs、/home-g6、/app-unverified 这些根目录下的路径当成试验目录去建、去删；试验目录不存在时 DSBOT_TRIAL 是空的，fresh-boot.sh 会落到它默认的 /tmp/dsbot-trial 上真跑一遍。完整接入判定库待迁。
[ "$#" = 2 ] && [ -d "$1" ] && [ -d "$2" ] || { echo "用法：bash version-gate-check.sh <试验目录（里面有 squashfs-root）> <仓库>——参数个数不对，或这两个目录不存在，就什么都不做（再往下会把空路径当成根目录，还会在默认的试验目录上真跑一遍回归）。" >&2; exit 2; }
T="$(cd "$1" && pwd)"; REPO="$(cd "$2" && pwd)"
APP="$T/squashfs-root/resources/app"
PROV="$REPO/scripts/dsbot-provision/provision.sh"; UNIN="$REPO/scripts/dsbot-provision/uninstall.sh"
RECORD_TOOL="$REPO/scripts/dsbot-provision/install-record.mjs"
NODE="$T/squashfs-root/resources/primary-runtime/dependencies/node/bin/node"
HOME_DIR="$T/home-fresh"; REC="$HOME_DIR/.ds-bot/profiles/ds-bot/.hivebot-install.json"
LOGS="$T/vg-logs"; mkdir -p "$LOGS"
export HIVEBOT_REPO="$REPO"
# 本机 shell 里带着别的 DSH_* 变量：引擎由 engine-host.mjs 自己设，这里先摘掉，免得漏进别的数据目录。
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR ELECTRON_RUN_AS_NODE
FAILS=0; NOTE=""
step() { # step <名字> <OK?> <说明>
  if [ "$2" = 0 ]; then echo "$1: OK — $3"; else echo "$1: FAIL — $3"; FAILS=$((FAILS + 1)); fi
}
snap() { ( cd "$1/.ds-bot" && find . -type f | LC_ALL=C sort | while IFS= read -r f; do printf '%s  %s\n' "$(sha256sum "$f" | cut -d' ' -f1)" "$f"; done ); }
field() { "$NODE" "$RECORD_TOOL" "$REC" get "$1" 2>/dev/null || echo "<missing>"; }
prov() { # prov <日志名> <参数…>：stdout+stderr 落日志，回显退出码
  local name="$1"; shift
  "$PROV" "$HOME_DIR" --state-dir "$T/sa-state-fresh" "$@" > "$LOGS/$name.out" 2>&1; local rc=$?
  echo "$rc"
}
line() { grep -m1 -- "$2" "$LOGS/$1.out" || true; }

echo "== 建干净 home（fresh-boot.sh，含 A1.7 / A1.8） =="
DSBOT_TRIAL="$T" bash "$REPO/scripts/fresh-boot.sh" > "$T/fresh-boot.out" 2>&1; RC=$?
step "G0 fresh-boot" $([ $RC = 0 ] && grep -q 'A1.7 OK' "$T/fresh-boot.out" && grep -q 'A1.8 OK' "$T/fresh-boot.out" && echo 0 || echo 1) "exit=$RC；$(grep -E 'A1\.[78] (OK|FAIL)' "$T/fresh-boot.out" | cut -c1-120 | tr '\n' ' ')"

echo "== G1 验证过的版本（--app-dir 0.4.7） =="
RC=$(prov g1 --app-dir "$APP")
SRC=$(grep -oE 'source [0-9a-f]{64}' "$LOGS/g1.out" | head -n 1 | cut -d' ' -f2)
step "G1" $([ "$RC" = 0 ] && grep -q 'version: DS-Bot 0.4.7（验证过）' "$LOGS/g1.out" && [ "$(field dsBotVersion)" = 0.4.7 ] && [ "$(field versionState)" = verified ] \
  && [ "$(field pluginDigest)" = "$SRC" ] && [ "$(field source)" = "app-dir:$APP" ] && [ "$(field platform)" = linux ] && echo 0 || echo 1) \
  "rc=$RC；$(line g1 'version:')；记录 dsBotVersion=$(field dsBotVersion) versionState=$(field versionState) installedAt=$(field installedAt) source=$(field source)"
FIRST_AT="$(field installedAt)"; PLUGIN_SUM="$(snap "$HOME_DIR" | grep 'node_modules/dsh-superagent/' | sha256sum | cut -c1-16)"

echo "== G2 没验证过的版本（假的 9.9.9），不带开关 =="
FAKE="$T/app-unverified"; rm -rf "$FAKE"; mkdir -p "$FAKE/node_modules"; ln -s "$APP/node_modules/pnpm" "$FAKE/node_modules/pnpm"; ln -s "$APP/node_modules/yaml" "$FAKE/node_modules/yaml"
printf '{ "name": "dsbot", "version": "9.9.9" }\n' > "$FAKE/package.json"
snap "$HOME_DIR" > "$LOGS/before.snap"
RC=$(prov g2 --app-dir "$FAKE")
snap "$HOME_DIR" > "$LOGS/after.snap"; cmp -s "$LOGS/before.snap" "$LOGS/after.snap"; SAME=$?
step "G2" $([ "$RC" = 2 ] && grep -q 'FAIL: DS-Bot 9.9.9 还没验证过（验证过：0.3.8、0.4.7）——什么都没动' "$LOGS/g2.out" && grep -q -- '--allow-unverified 重跑' "$LOGS/g2.out" \
  && ! grep -q 'plugin:' "$LOGS/g2.out" && [ $SAME = 0 ] && echo 0 || echo 1) "rc=$RC（要 2）；$(line g2 'FAIL:')；$(line g2 '  -> 想继续试')；数据目录文件数 $(wc -l < "$LOGS/before.snap")，前后逐字节相同=$([ $SAME = 0 ] && echo yes || echo NO)"

echo "== G3 9.9.9 + --allow-unverified =="
RC=$(prov g3 --app-dir "$FAKE" --allow-unverified)
step "G3" $([ "$RC" = 0 ] && grep -q 'version: DS-Bot 9.9.9（没验证过；--allow-unverified 放行' "$LOGS/g3.out" && [ "$(field dsBotVersion)" = 9.9.9 ] && [ "$(field versionState)" = unverified ] \
  && [ "$(field installedAt)" = "$FIRST_AT" ] && echo 0 || echo 1) "rc=$RC；$(line g3 'version:')；记录 dsBotVersion=$(field dsBotVersion) versionState=$(field versionState) installedAt=$(field installedAt)（不变=$([ "$(field installedAt)" = "$FIRST_AT" ] && echo yes || echo NO)）"

echo "== G4 装回 0.4.7 =="
RC=$(prov g4 --app-dir "$APP")
step "G4" $([ "$RC" = 0 ] && [ "$(field dsBotVersion)" = 0.4.7 ] && [ "$(field versionState)" = verified ] && [ "$(field installedAt)" = "$FIRST_AT" ] \
  && [ "$(snap "$HOME_DIR" | grep 'node_modules/dsh-superagent/' | sha256sum | cut -c1-16)" = "$PLUGIN_SUM" ] && echo 0 || echo 1) "rc=$RC；记录 dsBotVersion=$(field dsBotVersion) versionState=$(field versionState)；已装插件文件与 G1 相同=$([ "$(snap "$HOME_DIR" | grep 'node_modules/dsh-superagent/' | sha256sum | cut -c1-16)" = "$PLUGIN_SUM" ] && echo yes || echo NO)"

if [ -n "${APPIMAGE:-}" ]; then
  echo "== G5 --appimage =="
  TMP_BEFORE=$(ls -d /tmp/tmp.* 2>/dev/null | wc -l)
  RC=$(prov g5 --appimage "$APPIMAGE"); sleep 1
  TMP_AFTER=$(ls -d /tmp/tmp.* 2>/dev/null | wc -l)
  step "G5" $([ "$RC" = 0 ] && grep -q 'version: DS-Bot 0.4.7（验证过）' "$LOGS/g5.out" && [ "$(field source)" = "appimage:$(cd "$(dirname "$APPIMAGE")" && pwd)/$(basename "$APPIMAGE")" ] \
    && [ "$TMP_BEFORE" = "$TMP_AFTER" ] && echo 0 || echo 1) "rc=$RC；$(line g5 'version:')；记录 source=$(field source)；/tmp/tmp.* 前后 $TMP_BEFORE → $TMP_AFTER"
fi

echo "== G6 什么都不给（PATH 上的 node / pnpm）：在一个只启动过一次的空骨架 home 上 =="
# 已接入过的 home 不带 --appimage / --app-dir 重跑，并入现有 patch 要 DS-Bot 自带的 yaml 库（原有行为，和门槛无关）；
# 「版本读不到」这条路径只需要一个首启骨架：起一次引擎、等骨架、停、再装。
H6="$T/home-g6"; rm -rf "$H6"; mkdir -p "$H6/tmp" "$H6/run"
source "$REPO/scripts/lib/headless-engine.sh"
ENGINE_NODE="$NODE"; ENGINE_APP="$APP"; ENGINE_URLF="$T/engine-g6.url"; ENGINE_LOG="$T/engine-g6.log"
engine_start "$H6"; READY=1
for _ in $(seq 1 30); do [ -f "$H6/.ds-bot/profiles/ds-bot/cordis.patch.yml" ] && READY=0 && break; sleep 2; done
sleep 2; for p in $ENGINE_PIDS; do engine_stop "$p"; done; ENGINE_PIDS=""; rm -f "$ENGINE_URLF"
REC_SAVE="$REC"; REC="$H6/.ds-bot/profiles/ds-bot/.hivebot-install.json"
if [ $READY = 0 ]; then RC=$("$PROV" "$H6" > "$LOGS/g6.out" 2>&1; echo $?); else RC=99; fi
step "G6" $([ "$RC" = 0 ] && grep -q 'version: 没读到 DS-Bot 的版本' "$LOGS/g6.out" && [ "$(field dsBotVersion)" = unknown ] && [ "$(field versionState)" = unknown ] && echo 0 || echo 1) \
  "rc=$RC；$(line g6 'version:')；$(line g6 'runtime:')；$(line g6 'patch:')；记录 dsBotVersion=$(field dsBotVersion) versionState=$(field versionState)"
REC="$REC_SAVE"; rm -rf "$H6"

echo "== G7 / G8 health-check：引擎起着（0.4.7） =="
REPO_H="$REPO"; TRIAL_H="$T"; source "$REPO/scripts/lib/headless-engine.sh"
ENGINE_NODE="$NODE"; ENGINE_APP="$APP"; ENGINE_URLF="$T/engine.url"; ENGINE_LOG="$T/engine.log"
engine_start "$HOME_DIR"; engine_wait 30; READY=$?
if [ $READY = 0 ]; then
  TOKEN=$(head -n 1 "$ENGINE_URLF" | grep -oE 'token=[^ ]+' | cut -d= -f2-)
  TOKEN="$TOKEN" BASE="http://127.0.0.1:$PORT" node --input-type=module -e '
    const r=await fetch(process.env.BASE+"/?token="+process.env.TOKEN,{redirect:"manual"});
    const cookie=(r.headers.get("set-cookie")||"").split(";")[0];
    for(let i=0;i<40;i++){const s=await (await fetch(process.env.BASE+"/api/bot",{method:"POST",headers:{"content-type":"application/json",cookie},body:JSON.stringify({endpoint:"state",payload:{since:0}})})).json();
      if(s.value&&(s.value.mainBotIds||[]).length){process.exit(0)} await new Promise(r=>setTimeout(r,500));}
    process.exit(1);' 2>/dev/null; CHIEF=$?
else CHIEF=1; fi
HC() { DSBOT_TRIAL="$T" DSBOT_HOME="$1" bash "$REPO/scripts/health-check.sh" > "$LOGS/$2.out" 2>&1; echo $?; }
RC=$(HC "$HOME_DIR" hc-g7)
step "G7" $([ $CHIEF = 0 ] && [ "$RC" = 0 ] && grep -q '^\[0/5 版本\] 装插件时 DS-Bot 0.4.7，现在运行的也是 0.4.7' "$LOGS/hc-g7.out" && grep -q '^RESULT: 全链健康$' "$LOGS/hc-g7.out" && echo 0 || echo 1) \
  "chief=$CHIEF rc=$RC；$(grep '^\[0/5' "$LOGS/hc-g7.out")；$(grep '^RESULT' "$LOGS/hc-g7.out")"
"$NODE" "$RECORD_TOOL" "$REC" set dsBotVersion=0.3.8
RC=$(HC "$HOME_DIR" hc-g8)
step "G8" $([ "$RC" = 0 ] && grep -q '^\[0/5 版本\] \*\*不一致\*\*：装插件时 DS-Bot 0.3.8，现在运行的是 0.4.7' "$LOGS/hc-g8.out" && grep -q '^RESULT: 全链健康（注意：现在运行的 DS-Bot 是 0.4.7，装插件时是 0.3.8' "$LOGS/hc-g8.out" && echo 0 || echo 1) \
  "rc=$RC（读数都正常时仍是 0）；$(grep '^\[0/5' "$LOGS/hc-g8.out")；$(grep '^RESULT' "$LOGS/hc-g8.out" | cut -c1-110)…"
"$NODE" "$RECORD_TOOL" "$REC" set dsBotVersion=0.4.7
rm -f "$REC"; RC=$(HC "$HOME_DIR" hc-g8b)
step "G8b 没有安装记录（旧安装器装的）" $([ "$RC" = 0 ] && grep -q '^\[0/5 版本\] 没有安装记录（没装插件，或是旧安装器装的）；现在运行的 DS-Bot 0.4.7' "$LOGS/hc-g8b.out" && echo 0 || echo 1) "rc=$RC；$(grep '^\[0/5' "$LOGS/hc-g8b.out")"
for p in $ENGINE_PIDS; do engine_stop "$p"; done; ENGINE_PIDS=""; rm -f "$ENGINE_URLF"
RC=$(prov g8c --app-dir "$APP"); [ "$RC" = 0 ] || { echo "装回失败 rc=$RC"; FAILS=$((FAILS + 1)); }

if [ -n "${APP038:-}" ]; then
  echo "== G9 真跨版本：拷一份 home，用 0.3.8 的引擎启动 =="
  H2="$T/home-on038"; rm -rf "$H2"; cp -a "$HOME_DIR" "$H2"
  TRIAL_H="$T/on038"; mkdir -p "$TRIAL_H"; [ -e "$TRIAL_H/squashfs-root" ] || ln -s "$APP038" "$TRIAL_H/squashfs-root"
  ENGINE_NODE="$APP038/../primary-runtime/dependencies/node/bin/node"; ENGINE_APP="$APP038"; ENGINE_URLF="$TRIAL_H/engine.url"; ENGINE_LOG="$TRIAL_H/engine.log"
  engine_start "$H2"; engine_wait 30; READY=$?
  if [ $READY = 0 ]; then
    RC=$(DSBOT_TRIAL="$TRIAL_H" DSBOT_HOME="$H2" bash "$REPO/scripts/health-check.sh" > "$LOGS/hc-g9.out" 2>&1; echo $?)
    step "G9" $([ "$RC" = 0 ] && grep -q '^\[0/5 版本\] \*\*不一致\*\*：装插件时 DS-Bot 0.4.7，现在运行的是 0.3.8' "$LOGS/hc-g9.out" && echo 0 || echo 1) \
      "rc=$RC；$(grep '^\[0/5' "$LOGS/hc-g9.out")；$(grep '^RESULT' "$LOGS/hc-g9.out" | cut -c1-90)"
    echo "--- health-check 全文（带 token 的行已去掉）"; grep -v 'token=' "$LOGS/hc-g9.out"
  else step "G9" 1 "0.3.8 引擎没起来（看 $TRIAL_H/engine.log）"; fi
  for p in $ENGINE_PIDS; do engine_stop "$p"; done; ENGINE_PIDS=""; rm -f "$ENGINE_URLF"; rm -rf "$H2" "$TRIAL_H"
else echo "G9: 跳过（没给 APP038）"; fi

echo "== G10 uninstall.sh 删安装记录；重装后回来 =="
RC=$("$UNIN" "$HOME_DIR" --app-dir "$APP" > "$LOGS/g10.out" 2>&1; echo $?)
step "G10" $([ "$RC" = 0 ] && grep -q 'record:  removed' "$LOGS/g10.out" && [ ! -e "$REC" ] && echo 0 || echo 1) "rc=$RC；$(line g10 'record:')；记录文件还在=$([ -e "$REC" ] && echo yes || echo no)"
RC=$(prov g10b --app-dir "$APP")
step "G10b 重装" $([ "$RC" = 0 ] && [ -e "$REC" ] && [ "$(field versionState)" = verified ] && echo 0 || echo 1) "rc=$RC；记录 dsBotVersion=$(field dsBotVersion) versionState=$(field versionState)"

echo "== G11 对照：改之前的安装器（git HEAD）遇到 9.9.9 =="
MUT="$T/mut-repo"; rm -rf "$MUT"; mkdir -p "$MUT"; git -C "$REPO" archive HEAD scripts | tar -x -C "$MUT"; ln -s "$REPO/app" "$MUT/app"
OLD="$MUT/scripts/dsbot-provision/provision.sh"
if grep -q 'allow-unverified' "$OLD"; then echo "（HEAD 已经是新安装器，这份数据是提交之后跑的：改用 git log 里加门槛之前的提交）"
  BASE=$(git -C "$REPO" log --format=%H -S'allow-unverified' -- scripts/dsbot-provision/provision.sh | tail -n 1); [ -n "$BASE" ] && git -C "$REPO" archive "${BASE}^" scripts | tar -x -C "$MUT"
fi
if grep -q 'allow-unverified' "$OLD"; then step "G11" 1 "找不到改之前的安装器"; else
  "$OLD" "$HOME_DIR" --app-dir "$FAKE" --state-dir "$T/sa-state-fresh" > "$LOGS/g11.out" 2>&1; RC=$?
  step "G11" $([ "$RC" = 0 ] && ! grep -q 'FAIL' "$LOGS/g11.out" && grep -q 'up to date' "$LOGS/g11.out" && echo 0 || echo 1) \
    "旧安装器 rc=$RC、不打招呼就装了（$(line g11 'plugin:')）——门槛是新加的行为"
  RC=$(prov g11b --app-dir "$APP"); [ "$RC" = 0 ] || { echo "装回失败 rc=$RC"; FAILS=$((FAILS + 1)); }
fi

echo "engines-after=$(pgrep -f '[e]ngine-host[.]mjs' | wc -l) lock=$([ -e "$HOME_DIR/.ds-bot/bot/state.lock" ] && echo 1 || echo 0) real-dsbot=$(ls -d "$HOME/.ds-bot" 2>/dev/null | wc -l)"
echo "RECORD FINAL: dsBotVersion=$(field dsBotVersion) versionState=$(field versionState) installedAt=$(field installedAt) source=$(field source)"
if [ $FAILS = 0 ]; then echo "RESULT: PASS"; else echo "RESULT: FAIL ($FAILS)"; fi
exit $FAILS
