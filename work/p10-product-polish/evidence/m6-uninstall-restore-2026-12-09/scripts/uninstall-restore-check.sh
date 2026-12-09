#!/usr/bin/env bash
# uninstall-restore-check.sh —— AC-6：撤销后数据目录逐字节回到接入前（2026-12-09，第 16 轮）
# 口径（docs/product/SPEC.md §10）：撤销保留使用者接入之后在 DS-Bot 设置界面里做的改动；所以「清单 A = 清单 B」只在
# 「安装 → 操作 → 卸载」期间没有改过 DS-Bot 设置时成立。本判据按这个口径写：期间只做安装器自己的事（重装一次、
# 引擎起停一次），不碰设置界面。
#
# 做法：空 home 用 DS-Bot 0.4.7 的无界面引擎首启并退出 → 记清单 A（<home>/.ds-bot 下每个文件：路径 + sha256 + 权限）
#   → provision.sh → 重装一次（up to date）→ 引擎再起停一次 → 退出 → uninstall.sh（不带 --purge-state）
#   → 记清单 B。A 必须等于 B。另三条：① 插件状态目录在卸载后仍在（默认保留）；② --purge-state 才删它；
#   ③ 安装期间多出来的文件（插件、源副本、锁文件、安装记录、备份）卸载后一个都不剩。
# 只读被测对象之外的东西：引擎和安装器只动 <home>；本脚本自己的输出写 <out>。
#
# 用法：bash uninstall-restore-check.sh <试验目录> <输出目录>
#   <试验目录> 里要有 squashfs-root（DS-Bot 0.4.7 解包目录，可以是软链）。本脚本每次删掉重建 <试验目录>/home-restore。
#   被测的安装器取自仓库 REPO（默认按本文件的位置往上是仓库根；可用 HIVEBOT_REPO=<仓库> 指定，跑别的检出时用）。
#   基线守卫同 fresh-boot.sh：squashfs-root 的版本不是 verified-versions.txt 最后一行就拒绝（DSBOT_EXPECT_BASE=… 可放行）。
set -u
TRIAL="${1:?用法: uninstall-restore-check.sh <试验目录> <输出目录>}"
OUT="${2:?用法: uninstall-restore-check.sh <试验目录> <输出目录>}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="${HIVEBOT_REPO:-$(cd "$HERE/../../../../.." && pwd)}"   # evidence/<目录>/scripts → 仓库根是 5 级
APP="$TRIAL/squashfs-root/resources/app"
NODE="$TRIAL/squashfs-root/resources/primary-runtime/dependencies/node/bin/node"
PROV="$REPO/scripts/dsbot-provision/provision.sh"
UNIN="$REPO/scripts/dsbot-provision/uninstall.sh"
mkdir -p "$OUT"
# 本会话 shell 可能带着指向真实数据目录的 DSH_HOME / DSH_PROFILE（2026-12-08 事故）——一律清掉
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR ELECTRON_RUN_AS_NODE

FAILS=0; DONE=0; APP_V=""
row() { printf '%s\n' "$*"; }
ok()  { row "  OK    $*"; }
bad() { row "  FAIL  $*"; FAILS=$((FAILS+1)); }
step() { if [ "$2" = 0 ]; then ok "$1"; else bad "$1 — $3"; fi; }   # step <名称> <0|1> <失败时读数>

# manifest <目录> <输出文件>：目录下每个普通文件一行 "<权限> <sha256> <相对路径>"（按路径排序），
#   其后每个子目录一行 "d<路径>/"（不排序；只用来对比「多出来的目录」——目录权限和修改时间不比较）。
#   注意：输出文件不要放在被清单的目录里面。
manifest() {
  ( cd "$1" && find . -type f -printf '%m\t%P\n' | LC_ALL=C sort -t "$(printf '\t')" -k2 \
      | while IFS="$(printf '\t')" read -r m p; do printf '%s %s %s\n' "$m" "$(sha256sum -b "$p" | cut -d' ' -f1)" "$p"; done \
      ; find . -type d ! -path . -printf 'd%P/\n' ) > "$2"
}

stop_engine() { if [ -n "${ENGINE_PIDS:-}" ]; then engine_stop_all; fi; rm -f "$URLF"; }
boot_once() { # boot_once <标签>：起引擎、等就绪、再优雅退出
  engine_start "$H"
  if engine_wait 40; then ok "引擎起来了（$1：端口 $PORT）"; else bad "引擎 80 秒没就绪（$1；看 $ELOG）"; stop_engine; return 1; fi
  stop_engine
  [ -e "$H/.ds-bot/bot/state.lock" ] && { bad "引擎退出后 state.lock 还在（$1）"; return 1; }
  return 0
}

cleanup() {
  stop_engine
  # 本脚本起的引擎都停了；数据目录留着给失败后看现场
  if [ "$DONE" = 1 ]; then
    if [ "$FAILS" = 0 ]; then echo "RESULT: PASS on DS-Bot $APP_V（repo $(git -C "$REPO" rev-parse --short HEAD)；试验目录 $TRIAL）"
    else echo "RESULT: FAIL ($FAILS) on DS-Bot $APP_V（repo $(git -C "$REPO" rev-parse --short HEAD)；试验目录 $TRIAL）"; exit 1; fi
  else
    echo "RESULT: ABORTED on DS-Bot $APP_V（试验目录 $TRIAL）——判据没有跑完，不能当通过。"; exit 2
  fi
}
trap cleanup EXIT
trap 'exit 130' INT; trap 'exit 143' TERM

# 被测对象 + 基线守卫（守卫拒绝时 DONE 仍是 0 → 收尾打 ABORTED；它自己的 FAIL 行在上面）
H="$TRIAL/home-restore"; P="$H/.ds-bot/profiles/ds-bot"
STATE="$TRIAL/sa-state-restore"
URLF="$TRIAL/restore-engine.url"; ELOG="$TRIAL/restore-engine.log"
# engine_* 函数在调用时才读 ENGINE_NODE / ENGINE_APP / ENGINE_URLF / ENGINE_LOG（本脚本开着 set -u，必须都先有值）
ENGINE_NODE="$NODE"; ENGINE_APP="$APP"; ENGINE_URLF="$URLF"; ENGINE_LOG="$ELOG"
. "$REPO/scripts/lib/headless-engine.sh"

. "$REPO/scripts/dsbot-provision/runtime.sh"
BASE_V="$(grep -vE '^\s*(#|$)' "$VERIFIED_FILE" | tail -n 1 | tr -d '[:space:]')"
APP_V="$(dsbot_version "$APP")"
echo "base: DS-Bot ${APP_V:-?}（基线 $BASE_V；试验目录 $TRIAL）"
if [ -z "$APP_V" ] || [ "$APP_V" != "$BASE_V" ]; then
  if [ "${DSBOT_EXPECT_BASE:-}" = "$APP_V" ]; then
    echo "注意：这次判据跑在 DS-Bot $APP_V 上，不是基线 $BASE_V——结论只对这个版本成立。"
  else
    echo "FAIL: 这份判据要跑在 DS-Bot $BASE_V 上，试验目录里的是 ${APP_V:-读不到版本}（$TRIAL/squashfs-root）。"
    echo "  -> 把 $BASE_V 的 AppImage 解包到别的目录，把 squashfs-root 软链过去再跑；或 DSBOT_EXPECT_BASE=$APP_V 放行。"
    DONE=1; FAILS=1; exit 1        # 拒绝也算一条不通过：否则收尾会按「不通过数 0」打出 PASS
  fi
fi

# R0 干净起点
if [ -n "$ENGINE_PIDS" ]; then stop_engine; fi
[ -e "$H" ] && { rm -rf "$H"; row "  （删掉上一次的 $H）"; }
rm -rf "$STATE" "$URLF" "$ELOG"
mkdir -p "$H"
[ -x "$NODE" ] && [ -f "$APP/package.json" ] || { bad "试验目录里没有 DS-Bot 的 node / resources/app（$TRIAL/squashfs-root）"; DONE=1; exit 1; }

# R1 首启（产 profile 骨架）并退出
export HOME="$H" DSH_HOME="$H/.ds-bot"
if boot_once "首启"; then ok "首启并退出"; else bad "首启失败"; DONE=1; exit 1; fi
if [ ! -f "$P/cordis.patch.yml" ]; then bad "首启后没有 profile 骨架 cordis.patch.yml"; DONE=1; exit 1; fi
manifest "$H/.ds-bot" "$OUT/manifest-A.txt"
NA=$(wc -l < "$OUT/manifest-A.txt")
row "  清单 A：$NA 个文件"

# R2 安装 → 重装 → 引擎起停一次 → 退出
if bash "$PROV" "$H" --app-dir "$APP" --state-dir "$STATE" > "$OUT/R2-provision.out" 2>&1; then ok "provision.sh rc=0"; else bad "provision.sh 失败（$OUT/R2-provision.out）"; DONE=1; exit 1; fi
if bash "$PROV" "$H" --app-dir "$APP" --state-dir "$STATE" > "$OUT/R2b-provision-again.out" 2>&1; then ok "重装 rc=0（$(grep -E 'plugin:  (installed|up to date)' "$OUT/R2b-provision-again.out" | head -n 1 | sed 's/^ *//')）"; else bad "重装失败"; DONE=1; exit 1; fi
unset HOME DSH_HOME
export HOME="$H" DSH_HOME="$H/.ds-bot"
boot_once "接入后" || { DONE=1; exit 1; }
unset HOME DSH_HOME
[ -e "$H/.ds-bot/bot/state.lock" ] && bad "接入后的引擎退出后 state.lock 还在" || ok "接入后的引擎退出干净（无 state.lock）"

# R3 卸载（不带 --purge-state）
if bash "$UNIN" "$H" --app-dir "$APP" > "$OUT/R3-uninstall.out" 2>&1; then ok "uninstall.sh rc=0"; else bad "uninstall.sh 失败（$OUT/R3-uninstall.out）"; DONE=1; exit 1; fi
manifest "$H/.ds-bot" "$OUT/manifest-B.txt"
NB=$(wc -l < "$OUT/manifest-B.txt")
row "  清单 B：$NB 个文件"
# 比较口径（两层）：
#   ① 安装器管的位置 = profile 目录（profiles/ds-bot）下的全部文件 + 目录：必须逐字节相同（内容与权限）。
#   ② 其余位置（sessions/、storages/、bot/ 等）：期间引擎只起停、不选模型、不建 bot，DS-Bot 自己不往这里写
#      （对照实验：不接入、只起停两次，清单差异 0 行）。所以撤销后多出来的只可能是插件留下的——2026-12-09 第 17 轮起计分
#      （K-040：此前这里有插件自建的兜底编排会话，和一个指向插件状态目录的工作区登记）。
#      使用者接入之后自己建的会话不在本判据口径里：这里不产生它们（见文首「口径」）。
sub() { grep -v ' profiles/ds-bot/\|^dprofiles' "$1"; }
if cmp -s <(grep ' profiles/ds-bot/\|^dprofiles' "$OUT/manifest-A.txt") <(grep ' profiles/ds-bot/\|^dprofiles' "$OUT/manifest-B.txt"); then
  ok "R3 安装器管的位置逐字节还原：profiles/ds-bot 下 $(grep -c ' profiles/ds-bot/' "$OUT/manifest-A.txt") 个文件、$(grep -c '^dprofiles' "$OUT/manifest-A.txt") 个目录，A = B"
else
  bad "R3 profiles/ds-bot 下 A ≠ B（$OUT/manifest-{A,B}.txt）"
  diff <(grep ' profiles/ds-bot/\|^dprofiles' "$OUT/manifest-A.txt") <(grep ' profiles/ds-bot/\|^dprofiles' "$OUT/manifest-B.txt") | head -n 12 | sed 's/^/        /'
fi
LEFT_OVER="$(diff <(sub "$OUT/manifest-A.txt") <(sub "$OUT/manifest-B.txt") | grep '^>' | sed 's/^> //' | cut -c1-140)"
if [ -z "$LEFT_OVER" ]; then ok "R3b .ds-bot 其余位置没有多出来的文件/目录（插件没有留下自建的会话或工作区登记）"; else
  bad "R3b .ds-bot 其余位置撤销后多出来了 $(printf '%s\n' "$LEFT_OVER" | wc -l) 项（插件留下的会话 / 工作区登记；K-040）"
  printf '%s\n' "$LEFT_OVER" | head -n 12 | sed 's/^/        /'
fi

# R4 安装期间多出来的东西一个都不剩
LEFT="$(cd "$H" && find .ds-bot -maxdepth 5 \( -name 'dsh-superagent' -o -name 'superagent-src' -o -name '.hivebot-install.json' -o -name 'cordis.patch.yml.pre-hivebot*' -o -name 'pnpm-lock.yaml' -o -name 'node_modules' -o -name '*.new' -o -name '*.old' -o -name '*.uninstall-tmp' \) 2>/dev/null | tr '\n' ' ')"
step "R4 卸载后安装痕迹清干净" "$([ -z "$LEFT" ] && echo 0 || echo 1)" "还剩：$LEFT"
# R5 状态目录默认保留；--purge-state 才删
if [ -d "$STATE" ]; then ok "R5a 插件状态目录默认保留（$STATE）"; else bad "R5a 插件状态目录被默认卸载删掉了（$STATE）"; fi
if bash "$PROV" "$H" --app-dir "$APP" --state-dir "$STATE" > "$OUT/R5-provision.out" 2>&1; then ok "R5b 重新接入 rc=0"; else bad "R5b 重新接入失败"; DONE=1; exit 1; fi
if bash "$UNIN" "$H" --app-dir "$APP" --purge-state > "$OUT/R5-uninstall-purge.out" 2>&1; then ok "R5c --purge-state 卸载 rc=0"; else bad "R5c --purge-state 卸载失败"; DONE=1; exit 1; fi
[ -e "$STATE" ] && bad "R5d --purge-state 后状态目录还在（$STATE）" || ok "R5d --purge-state 删掉了状态目录"
# R6 撤销后引擎还能按原样起来（回到接入前的 home）
export HOME="$H" DSH_HOME="$H/.ds-bot"
boot_once "卸载后" || { DONE=1; exit 1; }
unset HOME DSH_HOME
manifest "$H/.ds-bot" "$OUT/manifest-C.txt"
NC=$(wc -l < "$OUT/manifest-C.txt")
step "R6 卸载后的引擎首启正常（清单 C $NC 个文件；会话数据不在 A/B 口径内）" 0 ""
grep -q 'dsh-superagent' "$P/package.json" 2>/dev/null && bad "R6b package.json 里还登记着 dsh-superagent" || ok "R6b 卸载后 package.json 里没有 dsh-superagent"

DONE=1
