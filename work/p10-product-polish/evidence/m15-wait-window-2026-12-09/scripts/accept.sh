#!/usr/bin/env bash
# PR #59 的验收命令清单：从被验收的检出把七份判据按顺序各跑一遍，每步的输出写进 <工作目录>/out/<步骤>.txt，最后一行是 rc；
# 汇总在 <工作目录>/summary.txt。2026-12-10 第一次验收（4 步不过）之后改了排法：要求 worker 空闲的判据之前先「安顿」home，
# 界面核对的成员 Bot 名字从崩溃恢复的输出里取，不写死。
# 用法：export DSH_LITELLM_API_KEY=<网关 key>；设下面三个变量；bash accept.sh        （key 只进环境，脚本不打印它）
#   HIVEBOT_REPO     被验收的检出（默认：这份脚本所在的检出）
#   ACCEPT_APPIMAGE  DS-Bot 0.4.7 的 AppImage（干净安装实走和演示脚本要用）
#   ACCEPT_SQUASHFS_ROOT  0.4.7 解开的目录（squashfs-root 本身）
#   ACCEPT_DIR       工作目录（默认 /tmp/hivebot-accept）；要留原始时序样本再设 STARTUP_TIMING_KEEP=<证据目录下的目录>
#   ACCEPT_CLONE_URL 第 11 步（干净安装实走）和第 12 步（演示）从哪里 clone 仓库。不设就是这个检出——这两步测到的才是被测的提交
#                    （第 38 轮，K-075：以前这两步克隆的是公开仓库当时的主干，合并前跑的清单测不到手上的提交）。
#                    合并之后要按新人走的路测，就设成公开仓库的地址。汇总里怎么称呼它见 scripts/lib/clone-source.sh：地址原样；本地检出（不写路径，
#                    可能是个人目录）；带着用户名或令牌的、后面带着 ? 或 # 的地址不写。
#                    不设的时候，结尾清单自己核对这两步克隆到的提交（各自最后一行 RESULT 里的 repo）是不是被测的提交；对不上，每一步多算一步不一致。
# 占用：显示号 :96、调试口 9443–9447、代理口 4105、工作目录下的 trial 与 trial-fi。跑的期间这台机器上不要同时起别的 DS-Bot 判据。
# 期望：除 04（退出码 4 实走，期望 rc=4）以外每步 rc=0；各判据的最后一行 RESULT: PASS。
#       汇总里每一步那一行只留 RESULT 行的前 110 个字符，按字符截（第 32 轮，K-059：以前 cut -c 按字节截，截出过半个字符）；每一步自己的输出不截。
#       跑完机器上的 Xvfb :96 不能比起跑时多（第 32 轮，K-058：以前跑完留一个）：「结束时」那一行写着起跑时和结束时各几个。
# 退出码：0 = 每步都和期望一致、Xvfb 没有多出来；1 = 有一步不一致，或者多出了 Xvfb；2、3 = 配置不对（见上面）。
set -u
SELF="$(cd "$(dirname "$0")" && pwd)"
REPO="${HIVEBOT_REPO:-$(cd "$SELF/../../../../.." && pwd)}"
R="${ACCEPT_DIR:-/tmp/hivebot-accept}"; OUT=$R/out; T=$R/trial; F=$R/trial-fi
APPIMAGE="${ACCEPT_APPIMAGE:?先设 ACCEPT_APPIMAGE=<DS-Bot 0.4.7 的 AppImage>}"
SQUASH="${ACCEPT_SQUASHFS_ROOT:?先设 ACCEPT_SQUASHFS_ROOT=<0.4.7 解开的目录>}"
E=$REPO/work/p10-product-polish/evidence
# 各步自己清自己起的 Xvfb（scripts/lib/xvfb.sh）；这份清单只管 04 那一步（它直接调启动器）和结尾的清点
. "$REPO/scripts/lib/xvfb.sh" 2>/dev/null; declare -F xvfb_reap_pidfile >/dev/null || { echo "accept.sh：取不到 $REPO/scripts/lib/xvfb.sh，或者里面没有 xvfb_reap_pidfile 函数（文件是空的，或者不是这一份），什么都没跑（退出码 2）。" >&2; exit 2; }
. "$REPO/scripts/lib/clone-source.sh" 2>/dev/null; declare -F clone_kind >/dev/null || { echo "accept.sh：取不到 $REPO/scripts/lib/clone-source.sh，或者里面没有 clone_kind 函数，什么都没跑（退出码 2）。" >&2; exit 2; }
DISP=:96
xvfb_n() { pgrep -u "$(id -u)" -f "^Xvfb $DISP( |$)" 2>/dev/null | wc -l; }   # 这个显示号上现在有几个 Xvfb
trap 'xvfb_reap_pidfile "${XVF04:-/nonexistent}" "$DISP" "$REPO"' EXIT   # 04 那一步起的 Xvfb：中途被打断也要清
SUMMARY=$R/summary.txt
PASS_N=0; FAIL_N=0
mkdir -p "$OUT" "$T" "$F" "$R/shots"
[ -f "$APPIMAGE" ] || { echo "找不到 AppImage：$APPIMAGE" >&2; exit 2; }
[ -f "$SQUASH/resources/app/package.json" ] || { echo "ACCEPT_SQUASHFS_ROOT 不像解开的目录（里面没有 resources/app/package.json）：$SQUASH" >&2; exit 2; }
[ -e "$T/squashfs-root" ] || ln -s "$SQUASH" "$T/squashfs-root"
[ -e "$F/squashfs-root" ] || ln -s "$SQUASH" "$F/squashfs-root"
[ -x "$R/stuck-curl" ] || { printf '%s\n' '#!/usr/bin/env bash' 'echo "[{\"type\":\"page\",\"title\":\"DS Bot\",\"url\":\"file:///x/squashfs-root/resources/app/src/start/start.html\",\"webSocketDebuggerUrl\":\"ws://127.0.0.1:1/devtools/page/1\"}]"' > "$R/stuck-curl"; chmod +x "$R/stuck-curl"; }
[ -n "${DSH_LITELLM_API_KEY:-}" ] || { echo '先 export DSH_LITELLM_API_KEY（值不打印）' >&2; exit 3; }
: > "$SUMMARY"
cd "$REPO"
X0=$(xvfb_n)   # 起跑时显示号上有几个 Xvfb（不是我们起的，不动；跑完不能比这个多）
{ echo "repo: $(git rev-parse --short HEAD) $(git branch --show-current)"; echo "dirty: $(git status --porcelain | wc -l) 个文件"; echo "DS-Bot: $(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["version"])' "$SQUASH/resources/app/package.json")"; } | tee -a "$SUMMARY"
CLONE="${ACCEPT_CLONE_URL:-$REPO}"   # 第 11、12 步 clone 的来源：默认是这个检出（被测的提交），K-075
CLONE_KIND="$(clone_kind "$CLONE")"   # 汇总里只写这个（三份脚本共用的那一份判断在 scripts/lib/clone-source.sh）：本地的路径、带着用户名或令牌的地址不写
echo "第 11、12 步 clone 自：$CLONE_KIND（没设 ACCEPT_CLONE_URL 时，结尾会核对这两步克隆到的提交）" | tee -a "$SUMMARY"
step() {   # step <名字> <期望退出码> <命令…>
  local n="$1" want="$2"; shift 2; local t0; t0=$(date +%s)
  { echo "start $(date +%T)"; "$@"; echo "rc=$? $(date +%T)"; } > "$OUT/$n.txt" 2>&1
  local rc; rc=$(sed -n 's/^rc=\([0-9]*\).*/\1/p' "$OUT/$n.txt" | tail -n 1)
  if [ "$rc" = "$want" ]; then PASS_N=$((PASS_N + 1)); local v=一致; else FAIL_N=$((FAIL_N + 1)); local v=不一致; fi
  printf '%-22s rc=%s（期望 %s）%s  用时 %s 秒  %s\n' "$n" "$rc" "$want" "$v" "$(( $(date +%s) - t0 ))" "$(grep -E 'RESULT|passed|failed' "$OUT/$n.txt" | tail -n 1 | python3 -c 'import sys; print(sys.stdin.buffer.read().decode("utf-8", "replace").rstrip()[:110])')" | tee -a "$SUMMARY"
  [ "$rc" = "$want" ]
}
count() { echo "app=$(pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)' | wc -l) engines=$(pgrep -u "$(id -u)" -f 'resources/app/src/host[.]mjs' | wc -l)"; }
step 01-pytest 0 python3 -m pytest -q scripts/tests
if step 02-fresh-boot 0 env DSBOT_TRIAL="$T" bash scripts/fresh-boot.sh; then
  # fresh-boot 收尾时可能打断了 worker 的收尾：先把 home 安顿好，再跑要求 worker 空闲的判据（见 settle-home.sh 的头注释）
  step 02b-settle 0 bash "$E/m15-wait-window-2026-12-09/scripts/settle-home.sh" "$T" "$T/home-fresh" :96 9443 240
  step 03-startup-timing 0 bash "$E/m15-wait-window-2026-12-09/scripts/startup-timing.sh" "$T" "$T/home-fresh"
  XVF04="$R/xvfb-04.pid"; rm -f "$XVF04"   # 启动器起了 Xvfb 才会往里写进程号；上一次跑剩下的先删掉
  step 04-exit-code-4 4 env HIVEBOT_REPO="$REPO" WAIT_WINDOW_CURL="$R/stuck-curl" XVFB_PIDFILE="$XVF04" bash "$E/m3-crash-recovery-2026-12-08/scripts/gui-up.sh" "$T" "$T/home-fresh" :96 9446 "$OUT/exit4-gui.log"
  xvfb_reap_pidfile "$XVF04" "$DISP" "$REPO"   # 函数读完就把这个文件删了（scripts/lib/xvfb.sh）；没清掉也不打断清单，结尾的清点会报
  echo "04 之后：$(count)" | tee -a "$SUMMARY"
  # 采样和退出码 4 实走都是「起了界面又很快退出」：DS-Bot 会记成反复重启打断，把没收完的活停下来等人确认。再安顿一次。
  step 04b-settle 0 bash "$E/m15-wait-window-2026-12-09/scripts/settle-home.sh" "$T" "$T/home-fresh" :96 9443 240
  step 05-crash-recovery 0 bash "$E/m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh" "$T" "$T/home-fresh" :96 9445 "$R/shots/crash"
  # 界面核对第 3 项要看「成员 Bot」的预设下拉。成员 Bot 的名字是 Chief 在每个 home 里自己起的（见过 Ops、TEAM_TOOLS、Worker），
  # 从崩溃恢复的输出里取，取不到才退回 TEAM_TOOLS。
  MEMBER="$(sed -n 's/.*worker=[^ ]*（\([^，]*\)，last turn.*/\1/p' "$OUT/05-crash-recovery.txt" | head -n 1)"
  [ -n "$MEMBER" ] || { MEMBER=TEAM_TOOLS; echo "注意：没从崩溃恢复的输出里取到成员 Bot 的名字，界面核对按 TEAM_TOOLS 找" | tee -a "$SUMMARY"; }
  step 06-idle-look 0 bash "$E/m2-idle-look-2026-12-08/scripts/idle-look-check.sh" "$T" "$T/home-fresh" :96 9447 "$R/shots/idle"
  step 07-ui-footprint 0 bash "$E/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh" "$T" "$T/home-fresh" "$R/shots/foot" "$MEMBER"
else echo '02 没过：02b 到 07 没有跑（没有可用的 home）' | tee -a "$SUMMARY"; fi
if step 08-fresh-boot-fi 0 env DSBOT_TRIAL="$F" bash scripts/fresh-boot.sh && step 09-provision-fi 0 bash scripts/dsbot-provision/provision.sh "$F/home-fresh" --app-dir "$F/squashfs-root/resources/app" --state-dir "$F/sa-state-fresh" --base-url http://127.0.0.1:4105/v1; then
  step 10-fault-injection 0 bash "$E/m3-fault-injection-2026-12-08/scripts/fault-injection-check.sh" "$F" "$F/home-fresh" :96 9445 4105 "$R/shots/fi"
else echo '08 或 09 没过：10 没有跑' | tee -a "$SUMMARY"; fi
step 11-clean-install-walk 0 env AC1_CLONE_URL="$CLONE" bash "$E/m1-clean-install-2026-12-09/scripts/ac1-walk.sh" "$R/ac1-run" "$APPIMAGE"   # clone 的地址传给走查脚本和演示脚本：测被测的提交
step 12-demo 0 env DEMO_CLONE_URL="$CLONE" bash scripts/demo/demo-run.sh "$R/demo-run" "$APPIMAGE" 1
# 第 11、12 步克隆到的提交（各自最后一行 RESULT 里的「repo <短 sha>」）应当就是被测的提交——K-075 说的就是这两步悄悄测了别的提交，
# 以前只有人读输出才看得出来。设了 ACCEPT_CLONE_URL 的不比（那是冲着别的仓库去的）。对不上：每一步多算一步不一致；
# 没读到（这一步没走到带 repo 的结论行）只说一声，不重复算（那一步 rc 对不对已经算过一遍了）。
if [ -z "${ACCEPT_CLONE_URL:-}" ]; then
  HEAD_SHA="$(git rev-parse --short=8 HEAD 2>/dev/null || true)"
  if [ -z "$HEAD_SHA" ]; then
    echo "注意：读不到被测的提交（这里不是 git 检出？），第 11、12 步克隆到的提交没有核对" | tee -a "$SUMMARY"
  else
  for n in 11-clean-install-walk 12-demo; do
    # 结论行有两种：PASS 的「RESULT: PASS on DS-Bot …」和走查不过的「RESULT: FAIL (N) on DS-Bot …」（N 是不过的条数）——两种都读
    GOT="$(grep -E 'RESULT: [A-Z]+( \([0-9]+\))? on DS-Bot ' "$OUT/$n.txt" | sed -n 's/.*（repo \([0-9a-f]\{7,40\}\)[；）].*/\1/p' | tail -n 1)"
    if [ -z "$GOT" ]; then v='没读到（这一步没有走到带 repo 的结论行），不算'
    elif [ "${HEAD_SHA:0:${#GOT}}" = "$GOT" ] || [ "${GOT:0:${#HEAD_SHA}}" = "$HEAD_SHA" ]; then v=一致    # 两边缩写的长短可以不一样（按各自的仓库算）：一个是另一个的开头就是同一个提交
    else v=不一致; FAIL_N=$((FAIL_N + 1)); fi
    echo "第 $n 步克隆到的提交：${GOT:-无}；被测的提交：$HEAD_SHA；$v" | tee -a "$SUMMARY"
  done
  fi
fi
X1=$(xvfb_n)
# 「多出了 Xvfb」这一行放在「结束时」前面：读汇总的脚本取的是最后两行，形状不变
if [ "$X1" -gt "$X0" ]; then echo "注意：跑完多出了 $((X1 - X0)) 个 Xvfb $DISP（起跑时 $X0 个，结束时 $X1 个）——有一步没清自己起的 Xvfb（K-058）" | tee -a "$SUMMARY"; fi
echo "结束时：$(count) Xvfb $DISP=$X1（起跑时 $X0） 代理口 4105 监听数=$(ss -ltn | grep -c ':4105 ') 调试口监听数=$(ss -ltn | grep -cE ':944[0-9] ') $(date +%T)" | tee -a "$SUMMARY"
echo "和期望一致的步骤：$PASS_N；不一致的步骤：$FAIL_N" | tee -a "$SUMMARY"
[ "$FAIL_N" = 0 ] && [ "$X1" -le "$X0" ]
