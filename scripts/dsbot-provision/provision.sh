#!/usr/bin/env bash
# provision.sh —— DS-Bot 预配置安装器（goal-15d2a544）
# 把 R1-R18 验证过的 SuperAgent 接入配方（litellm provider + agent-default-model +
# 插件条目 + pnpm 安装）应用到目标 home。接入后 Chief 仍是 DS-Bot 原生主 bot，多 bot 编排走
# DS-Bot 原生 TEAM_TOOLS；SuperAgent 提供 watch 记账、评估与 ticket 异步兜底（2026-11-23 实测形态）。
#
# 用法：
#   provision.sh <home> [--appimage FILE | --app-dir DIR] [--state-dir DIR] [--base-url URL] [--model ID] [--superagent-src DIR]
#     <home>            目标 home 目录（.ds-bot 在其下；就是启动 DS-Bot 时用的那个 HOME）
#     --appimage FILE   DS-Bot 的 AppImage：构建与安装都用它自带的 node + pnpm（推荐，不必另装 node/pnpm）
#     --app-dir DIR     AppImage 解包目录（squashfs-root）或安装目录下的 resources/——作用同上
#     --state-dir       SuperAgent 状态目录（默认 <home>/.ds-bot/superagent-state）
#     --base-url        LLM 网关（默认 http://127.0.0.1:4001/v1）
#     --model           默认模型 id（默认 glm-5.3-flash）
#     --superagent-src  superagent 包源（默认 <repo>/app/superagent）
#                       安装时按包的 files 清单复制到 <home>/.ds-bot/superagent-src，profile 引用这份副本（挪走仓库不影响）
#     --allow-unverified  DS-Bot 的版本不在验证过的清单里（scripts/dsbot-provision/verified-versions.txt）时照装；默认停下、什么都不动
#
# 前置：DS-Bot 用这个 home 启动过一次并已完全退出（profile 骨架：package.json /
#       pnpm-workspace.yaml / cordis.patch.yml）——步骤 2 的 pnpm add 与步骤 3 的 bundle 注册都写在骨架上。
# 前置：能访问 npm registry（依赖按 pnpm-lock.yaml 下载；构建与安装两步默认都走 npmmirror 镜像，
#       换源设环境变量 NPM_CONFIG_REGISTRY）。
# 前置：网关 key 要交给 DS-Bot（二选一，见同目录 README.md 第 2 步）：A) 启动后在 DS-Bot 的 Settings → Models →
#       LiteLLM (local) 里粘进去；B) 环境变量 DSH_LITELLM_API_KEY 对 DS-Bot 进程本身可见——本脚本不读它的值，只把
#       变量名写进模型路由（桌面启动的 DS-Bot 看不到终端里临时 export 的值）。
# 更新：DS-Bot 0.4.7 自带自动更新，直接运行 AppImage 时会自动换成没验证过的版本——安装器只在结尾提醒，不拦
#       （读法在 scripts/lib/dsbot_update.sh；怎么留在验证过的版本见 README.md「自动更新」）。
# 运行时：优先用 DS-Bot 自带的 node + pnpm——给 --appimage / --app-dir；都没给时从正在运行的引擎的
#       命令行里找；都没有才退到 PATH 上的 node / pnpm（此时 pnpm 主版本必须与 profile 的 store 一致）。详见 runtime.sh。
# 版本门槛：先读 DS-Bot 的版本（--appimage / --app-dir 指的那一份；都没给时从正在运行的引擎找）。不在验证过的清单里
#       （verified-versions.txt）就停下，什么都不动——加 --allow-unverified 才照装。装完把「装的时候是哪个版本」写进
#       <profile>/.hivebot-install.json（install-record.mjs），scripts/health-check.sh 拿它和正在运行的版本比；uninstall.sh 删掉它。
# 幂等：重跑安全。源码变了会原地重装插件：lib/ 缺失、或 src/ 与构建输入比 lib/index.js 新（git pull 之后）
#       时先重建再装；已装目录里的包文件和源码对不上（被删改过）也重装。每次重装都把源码副本整个换入
#       node_modules/dsh-superagent 并核对摘要（pnpm 只负责依赖与锁文件，见步骤 2）。cordis.patch.yml 只并入/
#       更新安装器写的那三项（patch-merge.mjs）——DS-Bot 设置界面和插件启停开关写进同一文件的条目原样保留；
#       接入前的原文件备份为 cordis.patch.yml.pre-hivebot。撤销接入用同目录的 uninstall.sh。
# 验收：scripts/fresh-boot.sh（A1/A1.5/A1.6/A2/A2.5/A5/A2.7/A3/A4，全过 exit 0）。
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TEMPLATE="$REPO_ROOT/scripts/dsbot-provision/cordis.patch.template.yml"
MERGE="$REPO_ROOT/scripts/dsbot-provision/patch-merge.mjs"
source "$REPO_ROOT/scripts/dsbot-provision/runtime.sh"
# 读 DS-Bot 自动更新状态的两个函数：只在结尾提醒时用；库文件不在就不提醒。
[ -r "$REPO_ROOT/scripts/lib/dsbot_update.sh" ] && . "$REPO_ROOT/scripts/lib/dsbot_update.sh"

HOME_DIR=""
STATE_DIR=""
BASE_URL="http://127.0.0.1:4001/v1"
MODEL_ID="glm-5.3-flash"
SUPERAGENT_SRC="$REPO_ROOT/app/superagent"
ALLOW_UNVERIFIED=0
RECORD_TOOL="$REPO_ROOT/scripts/dsbot-provision/install-record.mjs"

while [ $# -gt 0 ]; do
  case "$1" in
    --state-dir)      STATE_DIR="$2"; shift 2 ;;
    --base-url)       BASE_URL="$2"; shift 2 ;;
    --model)          MODEL_ID="$2"; shift 2 ;;
    --superagent-src) SUPERAGENT_SRC="$2"; shift 2 ;;
    --allow-unverified) ALLOW_UNVERIFIED=1; shift ;;
    --appimage)       runtime_set_appimage "$2"; shift 2 ;;
    --app-dir)        runtime_set_app_dir "$2"; shift 2 ;;
    -*) echo "unknown flag: $1" >&2; exit 2 ;;
    *)  if [ -z "$HOME_DIR" ]; then HOME_DIR="$1"; shift; else echo "extra arg: $1" >&2; exit 2; fi ;;
  esac
done
[ -n "$HOME_DIR" ] || { echo "usage: provision.sh <home> [flags]" >&2; exit 2; }
# 相对路径补成绝对路径（引擎进程的 DSH_HOME 是绝对路径，下面按它判「引擎在跑」）。
case "$HOME_DIR" in /*) ;; *) HOME_DIR="$(pwd)/$HOME_DIR" ;; esac
HOME_DIR="${HOME_DIR%/}"
[ -d "$HOME_DIR" ] || { echo "FAIL: home 目录不存在: $HOME_DIR" >&2; exit 2; }
[ -f "$TEMPLATE" ] || { echo "template missing: $TEMPLATE" >&2; exit 2; }
[ -d "$SUPERAGENT_SRC" ] || { echo "superagent src missing: $SUPERAGENT_SRC" >&2; exit 2; }

DSH_HOME_DIR="$HOME_DIR/.ds-bot"
PROFILE_DIR="$DSH_HOME_DIR/profiles/ds-bot"
STATE_DIR="${STATE_DIR:-$DSH_HOME_DIR/superagent-state}"
# --state-dir 是相对路径就补成绝对路径（要原样写进 patch 给引擎用）；不能是 .ds-bot 本身或它的上级——
# uninstall.sh --purge-state 删的就是这个目录。
case "$STATE_DIR" in /*) ;; *) STATE_DIR="$(pwd)/$STATE_DIR" ;; esac
STATE_DIR="${STATE_DIR%/}"
[ -n "$STATE_DIR" ] || { echo "FAIL: --state-dir 不能是 /" >&2; exit 2; }
case "$DSH_HOME_DIR" in "$STATE_DIR"|"$STATE_DIR"/*)
  echo "FAIL: --state-dir 不能是 .ds-bot 本身或它的上级目录: $STATE_DIR" >&2; exit 2 ;;
esac
# 这里不检查 key：模型路由里只写环境变量名（apiKeyEnv）。key 有两种给法（README.md 第 2 步）——环境变量对 DS-Bot 进程
# 可见（桌面启动看不到终端里临时 export 的值），或在 DS-Bot 的 Settings → Models → LiteLLM (local) 里粘进去。
if [ ! -f "$PROFILE_DIR/package.json" ]; then
  echo "FAIL: DS-Bot profile skeleton missing: $PROFILE_DIR/package.json" >&2
  echo "  -> 先用这个 home 启动一次 DS-Bot（桌面双击 AppImage），窗口出来后完全退出，再重跑本脚本。" >&2
  exit 2
fi

# 前置：node + pnpm。优先用 DS-Bot 自带的——和引擎自己装插件是同一套工具，store 位置与 pnpm 大版本
# 天然一致（见 runtime.sh）。不走 npm：装 superagent 的依赖会 ERESOLVE（见步骤 0）。
# 解包出来的运行时（约 134 MB）在退出时删——trap 要在 runtime_resolve 之前装好：解包之后才失败、或中途 Ctrl-C，
# 否则会把临时目录留在 /tmp（2026-11-24 只读审查 #4）。INT/TERM 先走 exit，才会触发 EXIT trap。
# 退出时一并清掉 patch 的两个临时文件、pnpm 的两个输出日志、拷到一半的插件源副本 superagent-src.new（中途失败 / Ctrl-C /
# 被信号打断时都不留下；变量还没赋值时跳过）
# installed_cleanup：换入已装目录的两步之间被打断（旧目录已挪开、新目录还没放进来）时把旧的放回去；
# .new / .old 不留在 node_modules 里（变量还没赋值时跳过）。
installed_cleanup() {
  [ -n "${INSTALLED_REAL:-}" ] || return 0
  rm -rf "${INSTALLED_REAL}.new"
  if [ -d "${INSTALLED_REAL}.old" ]; then
    [ -e "$INSTALLED_REAL" ] || mv "${INSTALLED_REAL}.old" "$INSTALLED_REAL"
    rm -rf "${INSTALLED_REAL}.old"
  fi
  return 0
}
trap 'runtime_cleanup; installed_cleanup; rm -f "${PATCH_TMP:-}" "${PATCH_MERGED:-}" "${BUILD_LOG:-}" "${INSTALL_LOG:-}"; [ -z "${STAGE:-}" ] || rm -rf "${STAGE}.new"' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
runtime_resolve || {
  echo "FAIL: 找不到可用的 node + pnpm——加 --appimage <DS-Bot 的 AppImage 路径> 用它自带的运行时，或 npm i -g pnpm@11" >&2
  exit 2; }
runtime_describe

# 版本门槛（2026-12-08，已知缺陷 K-032）：没在这个 DS-Bot 版本上验证过就不装。放在动任何文件之前——走到 FAIL 那一步时
# 数据目录原样。清单在 verified-versions.txt；要试没验证过的版本加 --allow-unverified（装完跑 health-check，读数不对就换回）。
DSBOT_VERSION="$(dsbot_version "$APP_DIR")"
VERSION_STATE="unknown"
if [ -z "$DSBOT_VERSION" ]; then
  echo "  version: 没读到 DS-Bot 的版本（没给 --appimage / --app-dir，也没有正在运行的引擎）——这次不核对；下次带上其中一个就能核对"
elif dsbot_verified "$DSBOT_VERSION"; then
  VERSION_STATE="verified"
  echo "  version: DS-Bot $DSBOT_VERSION（验证过）"
elif [ "$ALLOW_UNVERIFIED" = 1 ]; then
  VERSION_STATE="unverified"
  echo "  version: DS-Bot $DSBOT_VERSION（没验证过；--allow-unverified 放行——装完跑 scripts/health-check.sh，读数不对就换回验证过的版本）"
else
  echo "FAIL: DS-Bot $DSBOT_VERSION 还没验证过（验证过：$(dsbot_verified_list)）——什么都没动。" >&2
  echo "  -> 想继续试：加 --allow-unverified 重跑；装完跑 scripts/health-check.sh，读数不对就换回验证过的版本。" >&2
  echo "  -> 想稳妥：换用验证过的 DS-Bot（下载地址和核对命令见 scripts/dsbot-provision/README.md「准备」）。" >&2
  echo "  -> 如果是被 DS-Bot 的自动更新换了版本：想留在验证过的版本，见 README.md「自动更新」。" >&2
  exit 2
fi

# 更新提醒（p10 第 23 轮，2026-12-09）：DS-Bot 0.4.7 带自动更新——直接运行 AppImage 时，第一次启动后就会自动下载新版本、
# 退出时换上（实测 0.4.7 → 0.4.9：原 AppImage 被删）；解包后用 AppRun 启动只弹更新框、不换。已下载的那份如果没验证过，
# 换上以后接入就没有在这个版本上跑过。只提醒，不拦：关不关自动更新由使用者定（README.md「自动更新」）。
# 读法见 scripts/lib/dsbot_update.sh；库文件不在（只拷了本目录）就不提醒。
UPDATE_NOTE=""
if declare -F dsbot_update_auto >/dev/null 2>&1; then
  UPDATE_AUTO="$(dsbot_update_auto "$HOME_DIR")"
  UPDATE_PENDING="$(dsbot_update_pending "$HOME_DIR")"
  KEEP="现在这个版本"; [ "$VERSION_STATE" = verified ] && KEEP="验证过的 $DSBOT_VERSION"
  if [ -n "$UPDATE_PENDING" ]; then
    if [ "$UPDATE_AUTO" = off ]; then
      UPDATE_NOTE="update:  DS-Bot 下载过 DS-Bot $UPDATE_PENDING；Automatic updates 已关，退出时不替换（实测）。"
    elif dsbot_verified "$UPDATE_PENDING"; then
      UPDATE_NOTE="update:  DS-Bot 已下载 DS-Bot $UPDATE_PENDING（验证过），下次退出 DS-Bot 时自动换上。"
    else
      UPDATE_NOTE="update:  **注意** DS-Bot 已下载 DS-Bot $UPDATE_PENDING，下次退出 DS-Bot 时会自动换上——这个版本没验证过。想留在$KEEP：退出 DS-Bot 前在 Settings → About DS Bot 里关掉 Automatic updates（实测关掉后退出不替换）。"
    fi
  elif [ "$UPDATE_AUTO" = on ]; then
    UPDATE_NOTE="update:  DS-Bot 的 Automatic updates 开着：直接运行 AppImage 时，它会自动下载新版本、退出时换上（换上的版本多半没验证过）；解包启动不换，只弹更新框。想留在$KEEP：第一次启动前关掉它，做法见 scripts/dsbot-provision/README.md「自动更新」。"
  fi
fi

# npm registry：构建（devDependencies）与安装（插件依赖）两步统一用它。npm 直连不通，默认 npmmirror 镜像。
# 2026-11-24 实测：此前只有 pnpm add 带了镜像，首次构建的 pnpm install 直连 registry.npmjs.org（国内 2–47 KiB/s）。
NPM_CONFIG_REGISTRY="${NPM_CONFIG_REGISTRY:-https://registry.npmmirror.com}"
export NPM_CONFIG_REGISTRY
# 引擎还在这个 home 上跑就拒绝：它的插件管理器会改写 profile，和这里对写会互相覆盖。
ENGINE_PIDS="$(runtime_engine_pids_on "$HOME_DIR")"
if [ -n "$ENGINE_PIDS" ]; then
  echo "FAIL: DS-Bot 正在这个 home 上运行（引擎 pid: $(echo "$ENGINE_PIDS" | tr '\n' ' ')）——先完全退出再重跑。" >&2
  exit 2
fi

# 0) superagent 构建产物校验/构建（纠错轮 Codex 审查 #3：干净 checkout 无 lib/——安装器不能依赖本机已构建产物）
# 纠错轮二（Codex 复测 #4）：干净导出树 devDependencies 也不在（tsdown: not found）——build 前先装齐 devDeps，
# --ignore-scripts 防生命周期脚本。
# 2026-11-24 干净 clone 实测：用 npm 装会 ERESOLVE（@deepseek-ai/cordis 4.0.5-alpha.1 与
# cordis-plugin-include 声明的 peer ~4.0.5 冲突），旧写法还把 npm 的输出 >/dev/null 吞了，只剩一句
# tsdown: not found。改走包自己的锁文件（pnpm-lock.yaml + --frozen-lockfile），失败时打出日志尾部。
# 2026-11-24 补：光看 lib/ 在不在还不够——git pull 之后产物还在，但已经是旧的，「更新 = 重跑本脚本」装进去的
# 就是旧构建。所以源码（src/ 与构建输入）比 lib/index.js 新也重建；只认 mtime，没动过的 checkout 不会多构建。
BUILD_INPUTS="src tsdown.config.ts tsconfig.json package.json pnpm-lock.yaml"
BUILD_REASON=""
if [ ! -f "$SUPERAGENT_SRC/lib/index.js" ]; then
  BUILD_REASON="lib/ missing"
elif [ -n "$(cd "$SUPERAGENT_SRC" && find $BUILD_INPUTS -newer lib/index.js -print -quit 2>/dev/null)" ]; then
  BUILD_REASON="source newer than lib/index.js"
fi
ENTRY="$SUPERAGENT_SRC/lib/index.js"
if [ -n "$BUILD_REASON" ]; then
  echo "building superagent ($BUILD_REASON)"
  BUILD_LOG="$(mktemp)"
  build_fail() {
    echo "FAIL: superagent build ($1) —— 构建日志尾部：" >&2
    tail -n 25 "$BUILD_LOG" >&2
    rm -f "$BUILD_LOG"
    exit 1
  }
  # devDependencies：node_modules 里那份锁文件副本与 pnpm-lock.yaml 一致就不重装（git pull 只改了源码的常见
  # 情形）——少一次联网，也不拿安装器的 pnpm 去动开发者自己的 node_modules。
  if cmp -s "$SUPERAGENT_SRC/node_modules/.pnpm/lock.yaml" "$SUPERAGENT_SRC/pnpm-lock.yaml"; then
    echo "  deps:   up to date"
  else
    echo "  deps:   pnpm install --frozen-lockfile"
    ( cd "$SUPERAGENT_SRC" && PATH="$RUNTIME_PATH" "${PNPM[@]}" install --frozen-lockfile --ignore-scripts --registry="$NPM_CONFIG_REGISTRY" >"$BUILD_LOG" 2>&1 ) || build_fail "pnpm install --frozen-lockfile"
  fi
  ( cd "$SUPERAGENT_SRC" && PATH="$RUNTIME_PATH" "${PNPM[@]}" run build >>"$BUILD_LOG" 2>&1 ) || build_fail "pnpm run build"
  rm -f "$BUILD_LOG"
fi
[ -f "$ENTRY" ] || { echo "FAIL: superagent entry missing after build: $ENTRY" >&2; exit 1; }

mkdir -p "$PROFILE_DIR" "$STATE_DIR"

# 1) 渲染 patch yml 到临时文件（纠错轮：失败不得覆盖原配置——安装成功才原子替换）
esc() { printf '%s' "$1" | sed -e 's/[&/]/\\&/g'; }
PATCH_TMP="$PROFILE_DIR/cordis.patch.yml.provision-tmp"
sed -e "s/__STATE_DIR__/$(esc "$STATE_DIR")/g" \
    -e "s/__DATA_DIR__/$(esc "$DSH_HOME_DIR")/g" \
    -e "s/__BASE_URL__/$(esc "$BASE_URL")/g" \
    -e "s/__MODEL_ID__/$(esc "$MODEL_ID")/g" \
    "$TEMPLATE" > "$PATCH_TMP"
# 1b) 并入现有 patch（scripts/dsbot-provision/patch-merge.mjs）。DS-Bot 的设置界面和插件启停开关也往这个文件里写
#     条目——整份替换会把它们丢掉（2026-11-24 只读审查 #1）。现有文件是首启的空骨架时整份采用渲染结果；否则只
#     并入/更新安装器写的那三项。同样先落临时文件，安装成功才替换。yaml 库用 DS-Bot 自带的（APP_DIR，见 runtime.sh）。
PATCH="$PROFILE_DIR/cordis.patch.yml"
PATCH_MERGED="$PROFILE_DIR/cordis.patch.yml.provision-merged"
PATCH_ACTION="written"; PATCH_STATE="new"
if [ -f "$PATCH" ]; then
  if MERGE_OUT="$("$NODE_BIN" "$MERGE" apply "$PATCH" "$PATCH_TMP" "$PATCH_MERGED" "${APP_DIR:--}" 2>&1)"; then
    PATCH_STATE="$(printf '%s\n' "$MERGE_OUT" | tr ' ' '\n' | sed -n 's/^state=//p' | head -n 1)"
    if cmp -s "$PATCH_MERGED" "$PATCH"; then PATCH_ACTION="unchanged"; else PATCH_ACTION="replaced"; fi
  else
    MERGE_RC=$?
    rm -f "$PATCH_TMP" "$PATCH_MERGED"
    echo "FAIL: 合并 cordis.patch.yml 失败——原文件没动。" >&2
    printf '%s\n' "$MERGE_OUT" >&2
    if [ "$MERGE_RC" = 3 ]; then
      echo "  -> 现有文件里有 DS-Bot 或你写入的条目，需要 DS-Bot 自带的 yaml 库做条目级合并：加 --appimage <AppImage 路径> 重跑。" >&2
    fi
    exit 2
  fi
else
  cp "$PATCH_TMP" "$PATCH_MERGED"; chmod 600 "$PATCH_MERGED"; PATCH_STATE="skeleton"
fi

# 1.5) package.json 的原件备份（给 uninstall.sh 逐字节还原用，2026-12-09 AC-6）：下面第 2 步的 pnpm add 会往里写
#      dependencies，撤销时 pnpm remove 把（空的）dependencies 键整个删掉——语义相同、字节不同。只在「还没有备份、文件里也没有
#      我们加的东西」时备份（= 第一次接入，所以必须排在 pnpm add 之前）；已有备份不覆盖（uninstall.sh 留下它，是因为使用者接入后
#      改过别的东西，见 manifest-restore.mjs）。cp 失败不算安装失败：只是撤销时没法逐字节还原。
PKG_BACKUP="$PROFILE_DIR/package.json.pre-hivebot"
if [ -f "$PROFILE_DIR/package.json" ] && [ ! -e "$PKG_BACKUP" ] \
   && ! grep -q '"dsh-superagent"' "$PROFILE_DIR/package.json"; then
  { cp -p "$PROFILE_DIR/package.json" "$PKG_BACKUP" && echo "  bundle:  backed up the original package.json to package.json.pre-hivebot"; } \
    || echo "  warn: package.json 的原件没备份成——撤销时只能按条目摘除，不能逐字节还原" >&2
fi

# 2) 安装/升级 superagent 插件包进 profile（registry 同上：默认 npmmirror）
#    触发安装：已装目录里的包文件和源码的摘要对不上（没装过、git pull / 重新构建之后、装好的文件被删改过）。
#    分工：pnpm add 只负责解析插件依赖、写锁文件；包文件由本脚本把源码副本（STAGE）整个换入已装目录，再核对摘要。
#    2026-12-08 实测（DS-Bot 0.4.7 自带 pnpm 11.7.0）：file: 目录依赖在锁文件里的说明符没变，重跑 pnpm add
#    认为「已满足」、不重新拷贝——源码重建后（新 inode）已装目录还是旧的，安装器却打了 installed。pnpm 装出来的
#    是逐文件硬链接，原地改源文件两边一起变，所以以前「追加一行再重装」的测试没能发现。
#    新目录复制完整后旧目录才挪走：失败或 Ctrl-C 时旧包仍在，patch 也不动。
#    包源先按 package.json 的 files 清单复制到 home 里（STAGE），profile 的 file: 引用指向这份副本——
#    2026-11-24 实测：引用仓库路径时，仓库被挪走/删掉后引擎再对这个 profile 跑 pnpm install 会 ENOENT。
# package.json 的 files 清单（逐项；通配条目留给 bash 展开）——stage_source 复制什么，tree_digest 就对什么算摘要
FILES="$("${NODE_BIN}" -e 'console.log(JSON.parse(require("fs").readFileSync(process.argv[1],"utf8")).files.join(" "))' "$SUPERAGENT_SRC/package.json")"
# tree_digest <dir>：目录里按 files 清单列出的全部文件的摘要。只算 lib/ 时，只改了 prompts / locale / 包内
# cordis.patch.yml 的更新会被判成一致，装进去的还是旧的（2026-11-24 只读审查 #2）。清单里目录里没有的条目跳过。
# 整条管道都在目标目录里跑：find 给出的是相对路径，sha256sum 若在外面跑会找不到文件（2026-11-24 集成测试踩到）。
tree_digest() {
  (
    cd "$1" || exit 1
    shopt -s nullglob
    set -- package.json $FILES
    { for item in "$@"; do
        if [ -e "$item" ]; then find "$item" -type f; fi
      done
      true; } | LC_ALL=C sort | xargs -d '\n' sha256sum | sha256sum | cut -d" " -f1
  )
}
INSTALLED="$PROFILE_DIR/node_modules/dsh-superagent"
STAGE="${DSH_HOME_DIR}/superagent-src"
stage_source() {
  rm -rf "${STAGE}.new"
  mkdir -p "${STAGE}.new"
  ( cd "${SUPERAGENT_SRC}" && shopt -s nullglob && set -- package.json ${FILES} \
    && for item in "$@"; do
         if [ -e "$item" ]; then mkdir -p "${STAGE}.new/$(dirname "$item")" && cp -a "$item" "${STAGE}.new/$(dirname "$item")/"; fi
       done )
  # files 清单里可能列了仓库里没有的文件（如 README.md），跳过；通配条目（locale/*.json）保持原目录结构。
  # 但入口与包内 bundle 层必须有——后者缺了插件会静默不激活（见步骤 3 的说明）。
  [ -f "${STAGE}.new/lib/index.js" ] && [ -f "${STAGE}.new/cordis.patch.yml" ] || {
    echo "FAIL: staged plugin source incomplete: ${STAGE}（需要 lib/index.js 与 cordis.patch.yml）" >&2; exit 1; }

  rm -rf "${STAGE}"
  mv "${STAGE}.new" "${STAGE}"
}
DIGEST="$(tree_digest "$SUPERAGENT_SRC")"
NEED_INSTALL=0
[ -f "$INSTALLED/lib/index.js" ] && [ "$(tree_digest "$INSTALLED")" = "$DIGEST" ] || NEED_INSTALL=1
# 旧版安装器把 file: 引用指向仓库路径：源码没变也要改指到 home 里的副本
grep -qF '"dsh-superagent": "file:'"${STAGE}"'"' "${PROFILE_DIR}/package.json" 2>/dev/null || NEED_INSTALL=1
# 副本目录被删了也要重装：profile 的 file: 引用指着它，缺了以后引擎对这个 profile 跑 pnpm install 会 ENOENT
# （2026-11-24 只读审查 #5）
[ -f "$STAGE/package.json" ] || NEED_INSTALL=1
if [ "${NEED_INSTALL}" = 1 ]; then
  [ -d "${INSTALLED}" ] && [ ! -f "${INSTALLED}/lib/index.js" ] && rm -rf "${INSTALLED}"
  stage_source
  INSTALL_LOG="$(mktemp)"
  ( cd "${PROFILE_DIR}" && HOME="${HOME_DIR}" PATH="${RUNTIME_PATH}" "${PNPM[@]}" add "file:${STAGE}" --registry="${NPM_CONFIG_REGISTRY}" >"${INSTALL_LOG}" 2>&1 ) || {
    echo "FAIL: superagent install (原 patch 未动) —— pnpm add 输出尾部：" >&2
    tail -n 15 "$INSTALL_LOG" >&2
    # 中断时 pnpm 往往什么都没打：子进程自己接住 SIGINT 后以 1 退出，bash 就不再执行 INT trap，所以会走到这里
    [ -s "$INSTALL_LOG" ] || echo "  （pnpm 没留下输出。如果是你按了 Ctrl-C：什么都没改，直接重跑就行）" >&2
    rm -f "$PATCH_TMP" "$PATCH_MERGED" "$INSTALL_LOG"
    exit 1; }
  rm -f "$INSTALL_LOG"
  # 换入包文件。已装目录按真实路径处理：pnpm 的 node_modules 布局若改成符号链接，换的也得是链接指向的那份。
  INSTALLED_REAL="$(readlink -f -- "${INSTALLED}")" || { rm -f "${PATCH_TMP}" "${PATCH_MERGED}"; echo "FAIL: installed package dir missing after pnpm add（原 patch 未动）" >&2; exit 1; }
  sync_installed() {
    rm -rf "${INSTALLED_REAL}.new" "${INSTALLED_REAL}.old"
    mkdir -p "${INSTALLED_REAL}.new"
    ( cd "${STAGE}" && for item in package.json $FILES; do
        if [ -e "$item" ]; then mkdir -p "${INSTALLED_REAL}.new/$(dirname "$item")" && cp -a "$item" "${INSTALLED_REAL}.new/$(dirname "$item")/"; fi
      done ) || return 1
    # pnpm 在版本冲突时会把插件自己的依赖嵌在包目录的 node_modules 里——那不是包文件，换目录时原样带过去
    if [ -d "${INSTALLED_REAL}/node_modules" ]; then
      mkdir -p "${INSTALLED_REAL}.new/node_modules" && cp -a "${INSTALLED_REAL}/node_modules/." "${INSTALLED_REAL}.new/node_modules/"
    fi
    [ ! -e "${INSTALLED_REAL}" ] || mv "${INSTALLED_REAL}" "${INSTALLED_REAL}.old"
    mv "${INSTALLED_REAL}.new" "${INSTALLED_REAL}"
    rm -rf "${INSTALLED_REAL}.old"
  }
  sync_installed || { rm -f "${PATCH_TMP}" "${PATCH_MERGED}"; echo "FAIL: 插件文件换入失败（原 patch 未动）" >&2; exit 1; }
  [ "$(tree_digest "${INSTALLED}")" = "${DIGEST}" ] || { rm -f "${PATCH_TMP}" "${PATCH_MERGED}"; echo "FAIL: 已装插件文件与源码不一致（原 patch 未动）" >&2; exit 1; }
  echo "  plugin:  installed dsh-superagent from ${SUPERAGENT_SRC} (source $DIGEST)"
  echo "  plugin:  source staged to ${STAGE}"
else
  echo "  plugin:  up to date (source $DIGEST)"
fi
[ -f "$PROFILE_DIR/node_modules/dsh-superagent/lib/index.js" ] || {
  rm -f "$PATCH_TMP" "$PATCH_MERGED"; echo "FAIL: installed package entry missing" >&2; exit 1; }

# 3) skills/ 目录必须随包（packaged() 运行时校验 skills/dsh-superagent-feishu/SKILL.md）
if [ -d "$SUPERAGENT_SRC/skills" ] && [ ! -d "$PROFILE_DIR/node_modules/dsh-superagent/skills" ]; then
  cp -r "$SUPERAGENT_SRC/skills" "$PROFILE_DIR/node_modules/dsh-superagent/skills"
fi

# 4) 注册 bundle 层：引擎只对 dsh.profile.bundles 列出的包应用包内 cordis.patch.yml
#    （profile-boot: bundle layers → cordis.patch.yml → --patch）。pnpm 直装不走插件管理器的
#    reconcile，不注册的话瘦身模板的 id-targeted override 无锚点，插件静默不激活（2026-11-22 实证）。
"$NODE_BIN" -e '
const fs = require("fs"); const p = process.argv[1];
const m = JSON.parse(fs.readFileSync(p, "utf8"));
m.dsh ??= {}; m.dsh.profile ??= {}; m.dsh.profile.bundles ??= [];
if (!m.dsh.profile.bundles.includes("dsh-superagent")) {
  m.dsh.profile.bundles.push("dsh-superagent");
  fs.writeFileSync(p, JSON.stringify(m, undefined, 2) + "\n", { mode: 0o600 });
  console.log("  bundle:  registered dsh-superagent into dsh.profile.bundles");
}' "$PROFILE_DIR/package.json"

# 5) 最后才替换 patch——走到这里插件、skills、bundle 注册都已成功，此后不会再有会失败的步骤
#    （上面每条失败路径都已退出，原配置保持完整）。
#    现有文件没有 hivebot-provision 标记 = 未接入状态下的最新原件（可能已经被你在 DS-Bot 里改过）：备份一份给
#    uninstall.sh 按条目还原用。已有的旧备份不覆盖、改名留档：uninstall.sh 留下它，是因为里面还有没放回的东西
#    （2026-11-24 只读复审 #2）。
if [ "$PATCH_ACTION" = unchanged ]; then
  echo "  patch:   up to date（安装器写的那三项没变，其余条目没动）"
else
  if [ -f "$PATCH" ] && ! grep -q 'hivebot-provision' "$PATCH"; then
    BACKUP="$PROFILE_DIR/cordis.patch.yml.pre-hivebot"
    if [ -f "$BACKUP" ]; then
      STAMP="$(date +%Y%m%d-%H%M%S)"
      mv -f "$BACKUP" "$BACKUP.$STAMP"
      echo "  patch:   旧备份改名留档为 cordis.patch.yml.pre-hivebot.$STAMP"
    fi
    cp -p "$PATCH" "$BACKUP"
    echo "  patch:   backed up the original to cordis.patch.yml.pre-hivebot"
  fi
  mv -f "$PATCH_MERGED" "$PATCH"
  case "$PATCH_STATE" in
    skeleton) echo "  patch:   written $PATCH（原来是首启的空骨架）" ;;
    *)        echo "  patch:   merged the 3 hivebot entries into $PATCH（其余条目原样保留）" ;;
  esac
fi
rm -f "$PATCH_TMP"

# 6) 崩溃自愈前置：清 stale 锁（kill -9 残留——runtime.ts 已有重试，这里双保险）
rm -f "$DSH_HOME_DIR/bot/state.lock" 2>/dev/null || true

# 安装记录：装的时候 DS-Bot 是哪个版本。第一次装的时间沿用旧记录里的（重跑、升级安装器不会把它刷成今天）。
RECORD="$PROFILE_DIR/.hivebot-install.json"
NOW="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
FIRST="$("$NODE_BIN" "$RECORD_TOOL" "$RECORD" get installedAt 2>/dev/null || true)"
if [ -n "$APPIMAGE" ]; then RECORD_SOURCE="appimage:$APPIMAGE"; elif [ -n "$APP_DIR" ]; then RECORD_SOURCE="app-dir:$APP_DIR"; else RECORD_SOURCE=""; fi
# 记录只是给 health-check 对照用的，写不成不算安装失败（上面几步都已落盘）：打警告、退出码不变。
if "$NODE_BIN" "$RECORD_TOOL" "$RECORD" set "dsBotVersion=${DSBOT_VERSION:-unknown}" "versionState=$VERSION_STATE" "installedAt=${FIRST:-$NOW}" "updatedAt=$NOW" \
     "pluginDigest=$DIGEST" "source=$RECORD_SOURCE" "platform=linux"; then
  echo "  record:  wrote $RECORD"
else
  RECORD_WARN=1
  echo "  record:  WARN 没写成 $RECORD（不影响安装；health-check 的 [0/5 版本] 会显示没有安装记录）" >&2
fi

echo "provisioned: $HOME_DIR"
echo "  patch:   $PROFILE_DIR/cordis.patch.yml ($(grep -c 'id:' "$PROFILE_DIR/cordis.patch.yml") id refs)"
echo "  plugin:  $PROFILE_DIR/node_modules/dsh-superagent"
echo "  state:   $STATE_DIR"
if [ -z "${RECORD_WARN:-}" ]; then echo "  record:  $RECORD"; fi
if [ -z "${DSH_LITELLM_API_KEY:-}" ]; then
  echo "提示：当前这个终端的环境里没有 DSH_LITELLM_API_KEY——不影响安装。给 DS-Bot key 有两种办法（scripts/dsbot-provision/README.md 第 2 步）："
  echo "      A) 启动后在 DS-Bot 的 Settings → Models → LiteLLM (local) → API key 里粘进去，不用配环境变量"
  echo "         （0.4.7 实测：明文存在 ~/.ds-bot/.credentials.yaml，权限 600）；"
  echo "      B) 让 DS-Bot 进程看到环境变量 DSH_LITELLM_API_KEY（桌面启动看不到终端里临时 export 的值）。"
fi
[ -n "$UPDATE_NOTE" ] && echo "$UPDATE_NOTE"
echo "next: 1) 启动 DS-Bot（home: $HOME_DIR）；环境里没有 DSH_LITELLM_API_KEY 时，在 Settings → Models → LiteLLM (local) 里粘 key，"
echo "      2) 在界面里给 Chief 选模型「$MODEL_ID · LiteLLM (local)」，"
echo "      3) 开发验收跑 scripts/fresh-boot.sh（它要的是方法 B 的环境变量）；撤销接入跑 scripts/dsbot-provision/uninstall.sh。"