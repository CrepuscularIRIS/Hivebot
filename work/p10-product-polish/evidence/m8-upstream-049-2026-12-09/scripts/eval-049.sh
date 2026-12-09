#!/usr/bin/env bash
# 第 21 轮：上游 DS-Bot 0.4.9 的换基座预评（只读评估，不改仓库、不改 verified-versions.txt）。
set -u
SRC=/tmp/bot-demo-049; T=/tmp/dsbot-trial-049; R=/home/lingxufeng/bot
OUT=$SRC/eval-049.txt
export HIVEBOT_REPO=$R
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR ELECTRON_RUN_AS_NODE
exec > >(tee -a "$OUT") 2>&1
date '+== eval start %F %T'
cd "$SRC"
echo '== 0) 核对下载'
curl -fsSL --max-time 60 -o SHA256SUMS.txt https://github.com/Fei-Craft/DS-Bot/releases/download/v0.4.9/SHA256SUMS.txt; echo "SHA256SUMS.txt rc=$?"
grep 'linux-x86_64.AppImage' SHA256SUMS.txt | head -n 2
sha256sum DS-Bot-0.4.9-linux-x86_64.AppImage
echo '== 1) 解包'
[ -d squashfs-root ] || ./DS-Bot-0.4.9-linux-x86_64.AppImage --appimage-extract > extract.out 2>&1; echo "extract rc=$? size=$(du -sh squashfs-root | cut -f1)"
N=$SRC/squashfs-root/resources/primary-runtime/dependencies/node/bin/node
echo "node: $($N -v)"
$N -e 'const fs=require("fs");const a=JSON.parse(fs.readFileSync(process.argv[1]+"/resources/app/package.json","utf8"));console.log("app version:",a.version);const dirs=fs.readdirSync(process.argv[1]+"/resources/app/node_modules/@deepseek-ai");for(const d of dirs){try{console.log("  @deepseek-ai/"+d, JSON.parse(fs.readFileSync(process.argv[1]+"/resources/app/node_modules/@deepseek-ai/"+d+"/package.json","utf8")).version)}catch(e){console.log("  @deepseek-ai/"+d,"(no package.json)")}}' "$SRC/squashfs-root"
echo '-- 0.4.7 for comparison:'
/tmp/bot-demo-047/squashfs-root/resources/primary-runtime/dependencies/node/bin/node -e 'const fs=require("fs");const a=JSON.parse(fs.readFileSync(process.argv[1]+"/resources/app/package.json","utf8"));console.log("app version:",a.version);const dirs=fs.readdirSync(process.argv[1]+"/resources/app/node_modules/@deepseek-ai");for(const d of dirs){try{console.log("  @deepseek-ai/"+d, JSON.parse(fs.readFileSync(process.argv[1]+"/resources/app/node_modules/@deepseek-ai/"+d+"/package.json","utf8")).version)}catch(e){console.log("  @deepseek-ai/"+d,"(no package.json)")}}' /tmp/bot-demo-047/squashfs-root
rm -rf "$T"; mkdir -p "$T"; ln -s "$SRC/squashfs-root" "$T/squashfs-root"
echo '== 2) 安装器的版本门槛对真的 0.4.9 怎么说（不带 --allow-unverified）'
export REPO=$R
ENGINE_NODE="$N"; ENGINE_APP="$SRC/squashfs-root/resources/app"; ENGINE_URLF="$T/gate-engine.url"; ENGINE_LOG="$T/gate-engine.log"
. "$R/scripts/lib/headless-engine.sh"
mkdir -p "$T/home-gate"
engine_start "$T/home-gate"; engine_wait 40 && echo 'first boot: engine up' || echo 'first boot: engine not up'
engine_stop_all; for _ in $(seq 1 30); do [ -z "$(pgrep -u 1000 -f 'resources/app/src/host[.]mjs')" ] && break; sleep 1; done
env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR bash "$R/scripts/dsbot-provision/provision.sh" "$T/home-gate" --app-dir "$SRC/squashfs-root" > "$T/gate-real.out" 2>&1; echo "provision(0.4.9, no flag) rc=$?"
tail -n 6 "$T/gate-real.out"
echo '== 3) fresh-boot.sh（临时副本：给四处安装调用加 --allow-unverified；基线守卫用 DSBOT_EXPECT_BASE=0.4.9 放行）'
sed -e '96s/--state-dir "$TRIAL\/sa-state-fresh"/--state-dir "$TRIAL\/sa-state-fresh" --allow-unverified/' -e '105s/--state-dir "$TRIAL\/sa-state-fresh"/--state-dir "$TRIAL\/sa-state-fresh" --allow-unverified/' -e '107s/--state-dir "$TRIAL\/sa-state-fresh"/--state-dir "$TRIAL\/sa-state-fresh" --allow-unverified/' -e '130s/--state-dir "$TRIAL\/sa-state-fresh"/--state-dir "$TRIAL\/sa-state-fresh" --allow-unverified/' "$R/scripts/fresh-boot.sh" > "$T/fresh-boot-049.sh"
sed -i 's/"versionState": "verified"/"versionState": "unverified"/g' "$T/fresh-boot-049.sh"; echo "scratch: 0.4.9 是没验证过的版本，安装记录里是 unverified——A1.7 与 A1.8 末尾两处改成按 unverified 核对（评估用；改了 $(grep -c 'versionState": "unverified"' "$T/fresh-boot-049.sh") 处）"
echo "flag added on lines: $(grep -n 'allow-unverified' "$T/fresh-boot-049.sh" | cut -d: -f1 | tr '\n' ' ')"
bash -n "$T/fresh-boot-049.sh" && echo 'scratch copy: bash -n ok'
DSBOT_TRIAL="$T" DSBOT_EXPECT_BASE=0.4.9 bash "$T/fresh-boot-049.sh" > "$T/fresh-boot-049.out" 2>&1; echo "fresh-boot(0.4.9) rc=$?"
grep -n 'base:\|注意：\|^== A\|FAIL\|RESULT\|version:\|binding\|绑定\|prompt_chars\|tools=' "$T/fresh-boot-049.out" | cut -c1-200 | head -n 60
echo '== 4) 0.4.9 的图形界面首屏（已接入的 home-fresh）：更新框还在不在'
SHOT="$SRC/shots"; mkdir -p "$SHOT"
bash "$R/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts/gui-up.sh" "$T" "$T/home-fresh" :96 9337 "$T/gui-049.log" 2>&1 | tail -n 2 | cut -c1-160
sleep 9
H="$R/work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts"
NODE=/home/lingxufeng/.local/bin/node
DISPLAY=:96 xwd -root -silent | ffmpeg -loglevel error -y -i - -frames:v 1 "$SHOT/049-first-screen.png"; echo "shot rc=$?"
$NODE "$H/cdp.mjs" 9337 text '127.0.0.1' 2500 > "$SRC/gui-049-text.txt" 2>&1; echo "text rc=$?"
grep -n 'is out\|What\|new in\|Not now\|Turn all off\|glm-5.3-flash\|Pick a model\|Chief' "$SRC/gui-049-text.txt" | cut -c1-160 | head -n 14
$NODE "$H/cdp.mjs" 9337 close >/dev/null 2>&1
for _ in $(seq 1 40); do [ -z "$(ps -u 1000 -o cmd= | grep -E 'squashfs-root/dsbot|resources/app/src/host[.]mjs' | grep -v grep)" ] && break; sleep 1; done
X="$(pgrep -u 1000 -f '[X]vfb :96 ')"; [ -n "$X" ] && python3 "$R/scripts/bot-reap" $X >/dev/null 2>&1
echo "after: app/engine/xvfb = $(ps -u 1000 -o cmd= | grep -E 'squashfs-root/dsbot|resources/app/src/host[.]mjs|^Xvfb :96' | grep -vc grep)"
echo "real ~/.ds-bot: $(ls -d /home/lingxufeng/.ds-bot 2>/dev/null | wc -l)"
date '+== eval end %F %T'
