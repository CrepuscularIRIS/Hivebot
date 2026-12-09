#!/usr/bin/env bash
# verify-overlay-linux.sh —— 在 Linux 上等价验证 Windows 增强包（不带 Windows 机器时能做到的最强检验）。
# 跑的是 zip 里的真脚本：解压 dist/dsbot-superagent-<版本>-win-x64.zip，用 Linux 版 PowerShell（pwsh）执行
# install.ps1 / uninstall.ps1，合并配置用 DS-Bot 0.4.7 自带的 node 与 yaml 库（-NodeExe / -InstallDir 指过去）；
# 再起 DS-Bot 0.4.7 的无界面引擎，断言插件激活（/orchestrator/api/state 200 且绑到 Chief）、撤销后回到未接入。
# 与真机的差别只有两处，没在这里覆盖：注册表里找 DS-Bot 安装目录、用 DS Bot.exe 以 Node 模式跑合并脚本
# （Windows 虚拟机实测是 M4 的证据）。
# W6b / W6c（2026-12-08）：版本门槛——没验证过的 DS-Bot 版本停下且什么都不动、-AllowUnverified 才照装并如实记成 unverified；
# 只给 Node、读不到版本时记 unknown。安装记录 .hivebot-install.json 在 W1（写）和 W4（删）里核对。
#
# 用法：bash scripts/win-package/verify-overlay-linux.sh
#   先跑 build-win-package.sh；pwsh 在 PATH 上，或用 PWSH=/路径/pwsh 指定；试验目录同 fresh-boot.sh 的 DSBOT_TRIAL
#   （默认 /tmp/bot-demo-047，里面要有 0.4.7 的 squashfs-root）。约 4 分钟；退出码 0 = 全过。
set -u
TRIAL="${DSBOT_TRIAL:-/tmp/bot-demo-047}"
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
VERSION="$(sed -n 's/^DSBOT_VERSION="\(.*\)"$/\1/p' "$REPO/scripts/win-package/build-win-package.sh")"
ZIP="$REPO/dist/dsbot-superagent-$VERSION-win-x64.zip"
PWSH="${PWSH:-pwsh}"
SIM="$TRIAL/win-sim"
RT="$TRIAL/squashfs-root/resources/primary-runtime/dependencies/node/bin/node"
APP="$TRIAL/squashfs-root/resources/app"
ENGINE_NODE="$RT"
ENGINE_APP="$APP"
ENGINE_URLF="$SIM/engine.url"
ENGINE_LOG="$SIM/engine.log"
DSH_LITELLM_API_KEY="$(grep LITELLM_MASTER_KEY "$REPO/app/ui/.env" 2>/dev/null | cut -d= -f2 | tr -d '\"'\''')"
export DSH_LITELLM_API_KEY npm_config_registry=https://registry.npmmirror.com
. "$REPO/scripts/lib/headless-engine.sh"

pass=0; fail=0
ok()  { echo "  OK    $*"; pass=$((pass + 1)); }
no()  { echo "  FAIL  $*"; fail=$((fail + 1)); }
chk() { if [ "$1" = "$2" ]; then ok "$3"; else no "$3 —— 期望「$2」，实际「$1」"; fi; }
sha() { sha256sum "$1" | cut -c1-64; }
spawn_engine() { engine_start "$1"; }
kill_own() { engine_stop_all; rm -f "$SIM"/home*/.ds-bot/bot/state.lock 2>/dev/null; }
# ps1 <脚本> <home> [参数…]：跑 zip 里的脚本（指好假的安装目录和 node），输出进 $OUT，回显退出码
ps1() {
  local script="$1" home="$2"; shift 2
  local rc=0
  "$PWSH" -NoLogo -NoProfile -File "$SIM/pkg/$script" -DataRoot "$home/.ds-bot" -InstallDir "$SIM/install" -NodeExe "$RT" "$@" >"$OUT" 2>&1 || rc=$?
  echo "$rc"
}
# bare <脚本> <home>：不指安装目录也不指 node（= 真机上找不到 DS-Bot 时的情形）
bare() {
  local rc=0
  "$PWSH" -NoLogo -NoProfile -File "$SIM/pkg/$1" -DataRoot "$2/.ds-bot" >"$OUT" 2>&1 || rc=$?
  echo "$rc"
}
ps1_at() {   # ps1_at <脚本> <home> <安装目录> [参数…]：换一个假的安装目录（版本门槛用）
  local rc=0
  local script="$1" home="$2" inst="$3"; shift 3
  "$PWSH" -NoLogo -NoProfile -File "$SIM/pkg/$script" -DataRoot "$home/.ds-bot" -InstallDir "$inst" -NodeExe "$RT" "$@" >"$OUT" 2>&1 || rc=$?
  echo "$rc"
}
ps1_node() { # ps1_node <脚本> <home> [参数…]：只给 Node、不给安装目录（读不到 DS-Bot 的版本）
  local rc=0
  local script="$1" home="$2"; shift 2
  "$PWSH" -NoLogo -NoProfile -File "$SIM/pkg/$script" -DataRoot "$home/.ds-bot" -NodeExe "$RT" "$@" >"$OUT" 2>&1 || rc=$?
  echo "$rc"
}
profile_of() { echo "$1/.ds-bot/profiles/ds-bot"; }
# recfield <home> <键>：读安装记录里的一个键（没有记录或没有这个键时回 <missing>）
recfield() {
  node -e 'const fs=require("fs");let m;try{m=JSON.parse(fs.readFileSync(process.argv[1],"utf8"))}catch{process.exit(1)}
    console.log(process.argv[2] in m?String(m[process.argv[2]]):"<missing>")' "$1/.ds-bot/profiles/ds-bot/.hivebot-install.json" "$2" 2>/dev/null || echo "<no record>"
}
ids_in() { grep -c '^- id: ' "$1/cordis.patch.yml"; }
# probe <chief|->：问引擎——编排面状态码、绑没绑到 Chief、Chief 会话的权限与装饰
probe() {
  PORT="$PORT" TOKEN="$(printf '%s' "$URL" | grep -oP 'token=\K[^ ]+')" node "$SIM/probe-orch.mjs" "$1" 2>"$SIM/probe.err" || true
}

command -v "$PWSH" >/dev/null 2>&1 || { echo "FAIL: 找不到 pwsh（Linux 版 PowerShell）。装法见脚本头注释，或用 PWSH= 指定。" >&2; exit 2; }
[ -f "$ZIP" ] || { echo "FAIL: 先跑 build-win-package.sh（缺 $ZIP）" >&2; exit 2; }
[ -x "$RT" ] || { echo "FAIL: $TRIAL 下没有 0.4.7 的 squashfs-root" >&2; exit 2; }
rm -rf "$SIM"; mkdir -p "$SIM/install/resources" "$SIM/bin"
# 假的 DS-Bot 安装目录：只需要 resources/app（patch-merge 从它的 node_modules 里加载 yaml）
ln -s "$APP" "$SIM/install/resources/app"
# 假的「正在运行的 DS Bot」：可执行文件就叫这个名字，Get-Process -Name 'DS Bot' 能看见
cp /bin/sleep "$SIM/bin/DS Bot"
unzip -q "$ZIP" -d "$SIM/pkg"
PKG="$SIM/pkg"
OUT="$SIM/ps.out"
cat > "$SIM/probe-orch.mjs" <<'EOF'
const { PORT, TOKEN } = process.env;
const BASE = "http://127.0.0.1:" + PORT;
const r1 = await fetch(BASE + "/?token=" + TOKEN, { redirect: "manual" });
const cookie = (r1.headers.get("set-cookie") || "").split(";")[0];
const post = (endpoint, payload) => fetch(BASE + "/api/bot", { method: "POST", headers: { "content-type": "application/json", cookie }, body: JSON.stringify({ endpoint, payload }) }).then((r) => r.json());
let chiefId = null;
const wantChief = process.argv[2] === "chief";
if (wantChief) { const st = await post("state", { since: 0 }); chiefId = st.value ? (st.value.mainBotIds || [])[0] : null; }
let orch = null, status = 0;
for (let i = 0; i < 45; i++) {
  const res = await fetch(BASE + "/orchestrator/api/state", { headers: { "x-orchestrator-request": "1", cookie, origin: BASE } });
  status = res.status;
  if (status === 200) orch = await res.json().catch(() => null);
  if (!wantChief || (orch && chiefId && orch.masterId === chiefId)) break;
  await new Promise((r) => setTimeout(r, 2000));
}
const s = (orch && orch.permissions && orch.permissions.sessions) || [];
const m = s.find((x) => x.role === "master") || {};
console.log("chief=" + (chiefId ? chiefId.slice(0, 8) : "-") + " orch=" + status + " bound=" + (orch && chiefId && orch.masterId === chiefId ? "yes" : "no") + " master=" + String(m.sandbox) + "/" + String(m.approval) + "/decorated=" + m.decorated);
EOF

echo "== W0: 包内容 =="
for f in install.ps1 uninstall.ps1 hivebot-common.ps1 patch-merge.mjs cordis.patch.win.yml setup.bat README.md verified-versions.txt "DS-Bot-$VERSION-win-x64.exe"; do
  [ -f "$PKG/$f" ] && ok "zip 里有 $f" || no "zip 里缺 $f"
done
for f in install.ps1 uninstall.ps1 hivebot-common.ps1; do
  chk "$(head -c 3 "$PKG/$f" | od -An -tx1 | tr -d ' ')" "efbbbf" "$f 带 UTF-8 BOM"
done
chk "$(sha "$PKG/DS-Bot-$VERSION-win-x64.exe")" "d07bc29336b4a44bc8578b01f1bf83d5cf8cac7ef3b362c44f97e4d880076e0e" "官方安装器 sha256"
chk "$(sha "$PKG/overlay/dsh-superagent/lib/index.js")" "$(sha "$REPO/app/superagent/lib/index.js")" "包里的插件 = 仓库当前构建"
chk "$(sha "$PKG/patch-merge.mjs")" "$(sha "$REPO/scripts/dsbot-provision/patch-merge.mjs")" "包里的合并脚本 = Linux 用的那份"
chk "$(sha "$PKG/verified-versions.txt")" "$(sha "$REPO/scripts/dsbot-provision/verified-versions.txt")" "包里的版本清单 = Linux 安装器的那份"
chk "$(head -n 1 "$PKG/cordis.patch.win.yml" | grep -c '^# hivebot-provision')" 1 "模板首行是标记"
chk "$(cat "$PKG/install.ps1" "$PKG/uninstall.ps1" "$PKG/setup.bat" | grep -c '0\.3\.8')" 0 "脚本里没有 0.3.8 的字样"

echo "== W1: DS-Bot 从没启动过（setup.bat 的路径：先装增强包，后首启）=="
H="$SIM/home1"
rc="$(ps1 install.ps1 "$H" -ApiKey test-key-not-a-real-key)"; chk "$rc" 0 "install.ps1 退出码"
grep -q 'patch:   written .*（profile 是本脚本新建的）' "$OUT" && ok "输出：profile 是新建的" || no "输出里没有「profile 是本脚本新建的」"
grep -q '已设进当前进程的环境变量' "$OUT" && ok "输出：key 的去向说清楚了" || no "输出里没有 key 那一行"
P="$(profile_of "$H")"
chk "$(ls -A "$P" | LC_ALL=C sort | tr '\n' ' ')" ".hivebot-install.json cordis.patch.yml cordis.yml node_modules package.json pnpm-workspace.yaml " "profile 是四个骨架文件、安装记录加 node_modules（没有多余东西）"
grep -q 'version: DS-Bot 0.4.7（验证过）' "$OUT" && ok "输出：版本门槛认出 0.4.7（验证过）" || no "输出里没有版本那一行: $(grep 'version' "$OUT" | head -n 2)"
chk "$(recfield "$H" dsBotVersion),$(recfield "$H" versionState),$(recfield "$H" platform),$(recfield "$H" pluginDigest)" "0.4.7,verified,other,$(grep -oE 'overlay [0-9a-f]{16}' "$OUT" | head -n 1 | cut -d' ' -f2)" "安装记录：版本、状态、平台、插件摘要"
chk "$(recfield "$H" source)" "install-dir:$SIM/install" "安装记录：从哪份 DS-Bot 装的"
chk "$(ls "$P/node_modules" | tr '\n' ' ')" "dsh-superagent " "node_modules 里只有插件"
chk "$(node -e 'console.log(JSON.stringify(JSON.parse(require("fs").readFileSync(process.argv[1],"utf8")).dsh.profile.bundles))' "$P/package.json")" '["@deepseek-ai/dsh-base","dsbot-engine","@deepseek-ai/dsh-experimental-voice-input-bundle","ds-bot","dsh-superagent"]' "bundle 注册 = 0.4.7 首启骨架 + dsh-superagent"
chk "$(ls "$P" | grep -c 'hivebot\|\.new$\|\.old$\|pre-hivebot')" 0 "没有临时文件残留"
chk "$(sha "$P/cordis.patch.yml")" "$(sed -e "s|__STATE_DIR__|$H/.ds-bot/superagent-state|g" -e "s|__DATA_DIR__|$H/.ds-bot|g" -e 's|__BASE_URL__|http://127.0.0.1:4001/v1|g' -e 's|__MODEL_ID__|glm-5.3-flash|g' "$PKG/cordis.patch.win.yml" | sha256sum | cut -c1-64)" "cordis.patch.yml = 模板渲染结果"
spawn_engine "$H"
engine_wait 60 || { no "预置 profile 的首启没起来（看 $ENGINE_LOG）"; kill_own; }
S="$(probe chief)"; echo "        $S"
case "$S" in *"orch=200 bound=yes master=workspace-write/ask/decorated=false"*) ok "首启：引擎用预置 profile 起来了，插件激活并绑到 Chief；Chief 会话是 profile 默认权限、没被插件装饰";; *) no "首启后插件没激活 / 没绑到 Chief / 权限或装饰读数不对"; [ -s "$SIM/probe.err" ] && head -n 3 "$SIM/probe.err";; esac
kill_own

echo "== W2: DS-Bot 先首启、后装增强包（README 手动安装的路径）=="
H="$SIM/home2"
spawn_engine "$H"; engine_wait 60 || { no "首启没起来"; kill_own; }
kill_own
P="$(profile_of "$H")"; mkdir -p "$SIM/snap"
for f in package.json cordis.patch.yml cordis.yml pnpm-workspace.yaml; do cp "$P/$f" "$SIM/snap/$f.orig"; done
rc="$(ps1 install.ps1 "$H" -ApiKey test-key-not-a-real-key)"; chk "$rc" 0 "install.ps1 退出码"
grep -q 'patch:   backed up the original to cordis.patch.yml.pre-hivebot' "$OUT" && ok "输出：备份了原文件" || no "输出里没有备份"
grep -q 'patch:   written .*（原来是首启的空骨架）' "$OUT" && ok "输出：原文件是空骨架" || no "输出里没有「原来是首启的空骨架」"
chk "$(sha "$P/cordis.patch.yml.pre-hivebot")" "$(sha "$SIM/snap/cordis.patch.yml.orig")" "备份 = 接入前的原文件（逐字节）"
chk "$(ids_in "$P")" 3 "patch 里三条安装器条目"
node -e 'const fs=require("fs");const m=JSON.parse(fs.readFileSync(process.argv[1],"utf8"));m.dsh.profile.bundles.push("dsh-superagent");fs.writeFileSync(process.argv[2],JSON.stringify(m,undefined,2)+"\n")' "$SIM/snap/package.json.orig" "$SIM/snap/package.json.expect"
chk "$(sha "$P/package.json")" "$(sha "$SIM/snap/package.json.expect")" "package.json 只多了一行注册（其余逐字节）"
chk "$(sha "$P/cordis.yml"),$(sha "$P/pnpm-workspace.yaml")" "$(sha "$SIM/snap/cordis.yml.orig"),$(sha "$SIM/snap/pnpm-workspace.yaml.orig")" "cordis.yml / pnpm-workspace.yaml 没动"
chk "$(sha "$P/node_modules/dsh-superagent/lib/index.js")" "$(sha "$PKG/overlay/dsh-superagent/lib/index.js")" "插件入口 = 包里的"
chk "$(find "$P/node_modules/dsh-superagent" -type f | wc -l),$(find "$PKG/overlay/dsh-superagent" -type f | wc -l | tr -d ' ')" "$(find "$PKG/overlay/dsh-superagent" -type f | wc -l),$(find "$PKG/overlay/dsh-superagent" -type f | wc -l | tr -d ' ')" "插件目录文件数 = overlay 的"
before="$(sha "$P/cordis.patch.yml") $(sha "$P/package.json") $(find "$P/node_modules" -type f -exec sha256sum {} + | sort | sha256sum)"
rc="$(ps1 install.ps1 "$H" -ApiKey test-key-not-a-real-key)"; chk "$rc" 0 "再跑一次 install.ps1 退出码"
chk "$(grep -c 'up to date' "$OUT")" 2 "输出：插件与配置都是 up to date"
grep -q 'bundle:  already registered' "$OUT" && ok "输出：bundle 已注册" || no "第二次运行又去注册 bundle"
chk "$(sha "$P/cordis.patch.yml") $(sha "$P/package.json") $(find "$P/node_modules" -type f -exec sha256sum {} + | sort | sha256sum)" "$before" "第二次运行后所有文件逐字节不变（幂等）"
chk "$(ls "$P" | grep -c 'hivebot-\|\.new$\|\.old$')" 0 "没有临时文件残留"

echo "== W3: 你在 DS-Bot 设置界面里改过的东西，重装与撤销都不丢 =="
cp "$P/cordis.patch.yml" "$SIM/snap/patch.installed"
python3 - "$P/cordis.patch.yml" <<'EOF'
import sys
p = sys.argv[1]; s = open(p, encoding="utf-8").read()
# 设置界面在同一条里加了一个自己的 provider（和 litellm 平级）；插件管理器写了一条停用开关
old = "      litellm:\n"
assert s.count(old) == 1, s.count(old)
s = s.replace(old, "      deepseek:\n        apiKeyEnv: DEEPSEEK_API_KEY\n" + old)
s += "- id: dsh-superagent-github\n  disabled: true\n"
open(p, "w", encoding="utf-8").write(s)
EOF
ok "模拟：llm-pi-ai 里多了你自己的 provider，文件尾多了一条停用开关"
rc="$(ps1 install.ps1 "$H" -Model glm-5.3-pro)"; chk "$rc" 0 "换 -Model 重跑 install.ps1 退出码"
grep -q 'patch:   merged the 3 hivebot entries' "$OUT" && ok "输出：条目级合并" || no "输出里没有 merged"
grep -q 'deepseek:$' "$P/cordis.patch.yml" && grep -q 'apiKeyEnv: DEEPSEEK_API_KEY' "$P/cordis.patch.yml" && ok "你加的 provider 还在" || no "你加的 provider 被冲掉了"
grep -q '^- id: dsh-superagent-github$' "$P/cordis.patch.yml" && ok "停用开关那条还在" || no "停用开关那条被冲掉了"
chk "$(grep -c 'model: glm-5.3-pro$' "$P/cordis.patch.yml"),$(grep -c 'glm-5.3-flash' "$P/cordis.patch.yml")" "1,0" "默认模型换成 glm-5.3-pro，旧的模型名不再出现"
chk "$(sha "$P/cordis.patch.yml.pre-hivebot")" "$(sha "$SIM/snap/cordis.patch.yml.orig")" "备份没有被第二次接入覆盖"
mkdir -p "$H/.ds-bot/superagent-state"; echo x > "$H/.ds-bot/superagent-state/orchestrator.sqlite"

echo "== W4: 撤销（你加过东西：只摘安装器的，其余保留）=="
rc="$(ps1 uninstall.ps1 "$H")"; chk "$rc" 0 "uninstall.ps1 退出码"
grep -q 'patch:   removed the hivebot entries .*（其余 2 条设置原样保留）' "$OUT" && ok "输出：只摘安装器条目、其余 2 条保留" || no "输出里没有「其余 2 条设置原样保留」: $(grep 'patch:' "$OUT" | head -n 2)"
grep -q 'bundle:  unregistered dsh-superagent' "$OUT" && ok "输出：摘掉 bundle 注册" || no "输出里没有 unregistered"
grep -q 'record:  removed ' "$OUT" && ok "输出：删了安装记录" || no "输出里没有 record: removed"
[ ! -e "$P/.hivebot-install.json" ] && ok "安装记录文件已删" || no "安装记录还在"
grep -q 'state:   kept ' "$OUT" && ok "输出：状态目录默认保留" || no "输出里没有 kept"
chk "$(grep -c 'deepseek:$\|apiKeyEnv: DEEPSEEK_API_KEY\|^- id: dsh-superagent-github$\|disabled: true' "$P/cordis.patch.yml")" 4 "你加的 provider 和停用开关都还在"
chk "$(grep -c 'litellm\|hivebot-provision\|^- id: agent-default-model\|^- id: dsh-superagent$\|stateDir\|dataDir' "$P/cordis.patch.yml")" 0 "安装器写的东西一点不剩"
chk "$(sha "$P/package.json")" "$(sha "$SIM/snap/package.json.orig")" "package.json 逐字节回到接入前"
[ ! -e "$P/node_modules" ] && ok "插件目录连同空的 node_modules 一起删了" || no "node_modules 还在: $(ls "$P/node_modules" 2>&1 | head -n 2)"
[ ! -e "$P/cordis.patch.yml.pre-hivebot" ] && ok "备份已清掉" || no "备份还在"
[ -e "$H/.ds-bot/superagent-state/orchestrator.sqlite" ] && ok "状态目录没动" || no "状态目录被删了"
rc="$(ps1 uninstall.ps1 "$H" -PurgeState)"; chk "$rc" 0 "uninstall.ps1 -PurgeState 退出码"
[ ! -e "$H/.ds-bot/superagent-state" ] && ok "状态目录已删" || no "状态目录还在"
grep -q 'bundle:  was not registered' "$OUT" && ok "重复撤销是空操作" || no "重复撤销的输出不对"

echo "== W5: 撤销后引擎回到未接入状态 =="
spawn_engine "$H"; engine_wait 60 || { no "撤销后引擎没起来"; kill_own; }
S="$(probe -)"; echo "        $S"
case "$S" in "chief=- orch=404 bound=no"*) ok "编排面 404（插件不再加载）";; *) no "撤销后编排面不是 404: $S";; esac
kill_own

echo "== W6: DS-Bot 正在运行时拒绝，什么都不改 =="
"$SIM/bin/DS Bot" 120 & GUARD=$!
sleep 0.5
before="$(sha "$P/cordis.patch.yml") $(sha "$P/package.json")"
rc="$(ps1 install.ps1 "$H")"; chk "$rc" 1 "install.ps1 退出码"
grep -q '正在运行' "$OUT" && ok "输出：DS-Bot 正在运行" || no "没说原因: $(head -n 3 "$OUT")"
rc="$(ps1 uninstall.ps1 "$H")"; chk "$rc" 1 "uninstall.ps1 退出码"
chk "$(sha "$P/cordis.patch.yml") $(sha "$P/package.json")" "$before" "文件没被碰"
[ ! -e "$P/node_modules/dsh-superagent" ] && ok "插件没装进去" || no "插件装进去了"
kill "$GUARD" 2>/dev/null; wait "$GUARD" 2>/dev/null

echo "== W6b: 版本门槛——没验证过的 DS-Bot 版本停下且什么都不动；-AllowUnverified 才照装并如实记成 unverified =="
H="$SIM/home5"; P="$(profile_of "$H")"
FAKE9="$SIM/install-999"; rm -rf "$FAKE9"; mkdir -p "$FAKE9/resources/app"
printf '{ "name": "dsbot", "version": "9.9.9" }\n' > "$FAKE9/resources/app/package.json"
rc="$(ps1_at install.ps1 "$H" "$FAKE9" -ApiKey test-key-not-a-real-key)"; chk "$rc" 2 "install.ps1 退出码"
grep -q 'FAIL: DS-Bot 9.9.9 还没验证过（验证过：0.3.8、0.4.7）——什么都没动' "$OUT" && ok "输出：说明版本没验证过、什么都没动" || no "没说原因: $(head -n 4 "$OUT")"
[ ! -e "$H/.ds-bot/profiles/ds-bot" ] && ok "profile 目录都没建（什么都没动）" || no "拦下之后却建了 profile"
rc="$(ps1_at install.ps1 "$H" "$FAKE9" -ApiKey test-key-not-a-real-key -AllowUnverified)"; chk "$rc" 0 "带 -AllowUnverified 重跑 install.ps1 退出码"
grep -q 'version: DS-Bot 9.9.9（没验证过；-AllowUnverified 放行' "$OUT" && ok "输出：如实说明是放行" || no "输出里没有放行那一句: $(grep 'version' "$OUT" | head -n 2)"
chk "$(recfield "$H" dsBotVersion),$(recfield "$H" versionState)" "9.9.9,unverified" "安装记录如实写成 9.9.9 / unverified"
chk "$(ids_in "$P")" 3 "配置照常写进去（三条安装器条目）"
rc="$(ps1 uninstall.ps1 "$H")"; chk "$rc" 0 "uninstall.ps1 退出码"
[ ! -e "$P/.hivebot-install.json" ] && ok "撤销后安装记录已删" || no "安装记录还在"

echo "== W6c: 只给 Node、找不到安装目录时版本读不到：如实说不核对，记录写 unknown =="
H="$SIM/home6"; P="$(profile_of "$H")"
rc="$(ps1_node install.ps1 "$H" -ApiKey test-key-not-a-real-key)"; chk "$rc" 0 "install.ps1 退出码"
grep -q 'version: 没读到 DS-Bot 的版本' "$OUT" && ok "输出：没读到版本、这次不核对" || no "输出里没有「没读到」: $(grep 'version' "$OUT" | head -n 2)"
chk "$(recfield "$H" dsBotVersion),$(recfield "$H" versionState)" "unknown,unknown" "安装记录写 unknown / unknown"
rc="$(ps1 uninstall.ps1 "$H")"; chk "$rc" 0 "uninstall.ps1 退出码"

echo "== W7: 找不到 DS-Bot 的运行环境时停下，不覆盖配置 =="
H="$SIM/home3"; P="$(profile_of "$H")"
spawn_engine "$H"; engine_wait 60 || { no "首启没起来"; kill_own; }
kill_own
cp "$P/cordis.patch.yml" "$SIM/snap/patch.h3"
rc="$(bare install.ps1 "$H")"; chk "$rc" 2 "不带 -NodeExe / -InstallDir 时 install.ps1 退出码"
grep -q '需要 DS-Bot 自带的运行环境' "$OUT" && ok "输出：需要 DS-Bot 的安装目录或 Node" || no "没说原因: $(head -n 3 "$OUT")"
chk "$(sha "$P/cordis.patch.yml")" "$(sha "$SIM/snap/patch.h3")" "原配置没动"
[ ! -e "$P/node_modules/dsh-superagent" ] && ok "插件没装进去" || no "插件装进去了"
rc="$(ps1 install.ps1 "$H")"; chk "$rc" 0 "指对安装目录后重跑 install.ps1 退出码"
rc="$(ps1 uninstall.ps1 "$H")"; chk "$rc" 0 "uninstall.ps1 退出码"
grep -q 'patch:   restored .* from cordis.patch.yml.pre-hivebot（逐字节回到接入前）' "$OUT" && ok "输出：整份还原备份" || no "输出里没有 restored: $(grep 'patch:' "$OUT" | head -n 2)"
chk "$(sha "$P/cordis.patch.yml")" "$(sha "$SIM/snap/patch.h3")" "没改过配置的话：cordis.patch.yml 逐字节回到接入前"

echo "== W8: 接入前你已配好默认模型：接入时不丢，撤销后逐字节还原 =="
cat > "$P/cordis.patch.yml" <<'EOF'
# Your patch layer for this dsh profile, applied after every bundle layer:
# a top-level YAML array of loader patch entries (id-targeted config
# overrides, disables, and insert lists; `!!js` expressions allowed).
- id: ui-settings-models
  config:
    credentialOnboarding: false
- id: agent-default-model
  config:
    provider: deepseek
    model: deepseek-chat
EOF
cp "$P/cordis.patch.yml" "$SIM/snap/patch.h3.user"
rc="$(ps1 install.ps1 "$H")"; chk "$rc" 0 "install.ps1 退出码"
chk "$(grep -c '^- id: ui-settings-models$\|credentialOnboarding: false\|model: glm-5.3-flash$\|provider: litellm$' "$P/cordis.patch.yml")" 4 "接入后：你的设置条目在，默认模型换成我们的"
rc="$(ps1 uninstall.ps1 "$H")"; chk "$rc" 0 "uninstall.ps1 退出码"
grep -q 'patch:   removed the hivebot entries .*（其余 2 条设置原样保留）' "$OUT" && ok "输出：只摘安装器条目、其余 2 条保留" || no "输出里没有「其余 2 条设置原样保留」: $(grep 'patch:' "$OUT" | head -n 2)"
chk "$(sha "$P/cordis.patch.yml")" "$(sha "$SIM/snap/patch.h3.user")" "撤销后：cordis.patch.yml 逐字节回到你接入前的文件（含默认模型 deepseek）"

echo "== W9: DS-Bot 已卸载、也没有 Node 时的退路（PowerShell 自己改 JSON）=="
H="$SIM/home4"; P="$(profile_of "$H")"; mkdir -p "$P/node_modules/dsh-superagent/lib"
printf '{\n  "name": "dsh-profile-ds-bot",\n  "private": true,\n  "dependencies": {\n    "dsh-superagent": "file:x"\n  },\n  "dsh": {\n    "profile": {\n      "bundles": [\n        "ds-bot",\n        "dsh-superagent"\n      ]\n    }\n  }\n}\n' > "$P/package.json"
rc="$(bare uninstall.ps1 "$H")"; chk "$rc" 0 "uninstall.ps1 退出码"
node -e 'const m=JSON.parse(require("fs").readFileSync(process.argv[1],"utf8"));console.log(JSON.stringify([m.dsh.profile.bundles,Object.keys(m.dependencies)]))' "$P/package.json" > "$SIM/w9"
chk "$(cat "$SIM/w9")" '[["ds-bot"],[]]' "bundle 与依赖键都摘掉了，JSON 仍合法"
[ ! -e "$P/node_modules" ] && ok "插件目录删了" || no "插件目录还在"

echo "pass=$pass fail=$fail"
[ "$fail" = 0 ] || exit 1
echo "== PASS: Windows 增强包的安装 / 合并 / 卸载语义在 Linux 等价环境验证通过（未覆盖：注册表找安装目录、DS Bot.exe 以 Node 模式跑合并脚本）=="
