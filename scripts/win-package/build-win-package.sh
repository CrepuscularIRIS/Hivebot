#!/usr/bin/env bash
# build-win-package.sh —— 组装 DS-Bot 0.4.7 + DSH SuperAgent 的 Windows 增强包（一个 zip）
# 产物：dist/dsbot-superagent-0.4.7-win-x64.zip
#   ├── DS-Bot-0.4.7-win-x64.exe      官方安装器（sha256 钉死防漂移）
#   ├── setup.bat                     一键：官方安装向导 → install.ps1
#   ├── install.ps1                   增强包安装器：插件 + 配置合并 + bundle 注册 + key（幂等；与 Linux 的 provision.sh 同语义）
#   ├── uninstall.ps1                 撤销接入（与 Linux 的 uninstall.sh 同语义：按条目摘除、逐字节还原接入前的配置）
#   ├── hivebot-common.ps1            上面两个脚本共用的函数
#   ├── patch-merge.mjs               条目级合并脚本（与 Linux 同一份，原样拷自 scripts/dsbot-provision/）
#   ├── cordis.patch.win.yml          配置模板（占位符由 install.ps1 替换）
#   ├── README.md                     中文使用说明
#   └── overlay/dsh-superagent/       预构建插件（lib+skills+包内 bundle 层+vendored 运行时依赖）
#
# 用法：bash scripts/win-package/build-win-package.sh
# 自检：末段 zip 内容断言（缺文件、缺 BOM / CRLF、模板缺标记）——失败 exit 1。
# 目标机不需要 Node/npm/pnpm：合并配置用的是 DS-Bot 自带的运行环境（DS Bot.exe 以 Node 模式运行，见 install.ps1）。
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SRC="$REPO_ROOT/app/superagent"
HERE="$REPO_ROOT/scripts/win-package"
MERGE_SRC="$REPO_ROOT/scripts/dsbot-provision/patch-merge.mjs"
OUT_DIR="$REPO_ROOT/dist/win-package"
CACHE="$OUT_DIR/cache"
STAGE="$OUT_DIR/stage"
DSBOT_VERSION="0.4.7"
ZIP="$REPO_ROOT/dist/dsbot-superagent-$DSBOT_VERSION-win-x64.zip"

EXE_NAME="DS-Bot-$DSBOT_VERSION-win-x64.exe"
EXE_URL="https://github.com/Fei-Craft/DS-Bot/releases/download/v$DSBOT_VERSION/$EXE_NAME"
EXE_SHA256="d07bc29336b4a44bc8578b01f1bf83d5cf8cac7ef3b362c44f97e4d880076e0e"  # v0.4.7 官方 release（2026-12-08 下载实测，363,747,294 字节）

# 1) 官方安装器：缓存优先（dist/win-package/cache 或 ~/.cache/hivebot-demo），缺则下载，sha256 校验防上游漂移
mkdir -p "$CACHE"
if [ ! -f "$CACHE/$EXE_NAME" ] && [ -f "$HOME/.cache/hivebot-demo/$EXE_NAME" ]; then
  cp "$HOME/.cache/hivebot-demo/$EXE_NAME" "$CACHE/$EXE_NAME"
fi
if [ ! -f "$CACHE/$EXE_NAME" ]; then
  echo "downloading $EXE_URL ..."
  curl -fL --retry 3 -o "$CACHE/$EXE_NAME" "$EXE_URL"
fi
echo "$EXE_SHA256  $CACHE/$EXE_NAME" | sha256sum -c - || {
  echo "FAIL: $EXE_NAME sha256 不匹配（上游 release 变了？更新 EXE_SHA256 并重验插件兼容性）" >&2; exit 1; }

# 2) 插件构建校验（同 provision.sh 步骤 0）：lib/ 缺失、或 src/ 与构建输入比 lib/index.js 新，就重建——
#    否则 git pull 之后打出来的包里还是旧构建。只认 mtime，没动过的 checkout 不会多构建。
BUILD_INPUTS="src tsdown.config.ts tsconfig.json package.json pnpm-lock.yaml"
BUILD_REASON=""
if [ ! -f "$SRC/lib/index.js" ]; then
  BUILD_REASON="lib/ missing"
elif [ -n "$(cd "$SRC" && find $BUILD_INPUTS -newer lib/index.js -print -quit 2>/dev/null)" ]; then
  BUILD_REASON="source newer than lib/index.js"
fi
if [ -n "$BUILD_REASON" ]; then
  echo "building superagent ($BUILD_REASON)"
  BUILD_LOG="$(mktemp)"
  # 走包自己的锁文件（npm 装会 ERESOLVE——provision.sh 2026-11-24 干净 clone 实测），失败时打日志尾部
  ( cd "$SRC" && pnpm install --frozen-lockfile ${NPM_CONFIG_REGISTRY:+--registry="$NPM_CONFIG_REGISTRY"} && pnpm run build ) >"$BUILD_LOG" 2>&1 || {
    echo "FAIL: superagent build —— 构建日志尾部：" >&2; tail -n 25 "$BUILD_LOG" >&2; rm -f "$BUILD_LOG"; exit 1; }
  rm -f "$BUILD_LOG"
fi

# 3) staging：插件带 vendored 运行时依赖（proper-lockfile/zod 精确钉版；@deepseek-ai/* 为 peerDependencies
#    由引擎供给，不 vendor——版本跟 0.4.7 引擎走）。
#    只搬 package.json "files" 声明的运行时内容（同 provision.sh；清单里列了但仓库没有的条目跳过）。
rm -rf "$STAGE"; mkdir -p "$STAGE/overlay/dsh-superagent"
FILES="$(cd "$SRC" && node -e 'console.log((require("./package.json").files || []).join(" "))')"
( cd "$SRC" && for item in package.json $FILES; do
    if [ -e "$item" ]; then mkdir -p "$STAGE/overlay/dsh-superagent/$(dirname "$item")" && cp -r "$item" "$STAGE/overlay/dsh-superagent/$(dirname "$item")/"; fi
  done )
# 入口与包内 bundle 层必须有——后者缺了插件静默不激活（引擎经 dsh.profile.bundles 注册加载它）
[ -f "$STAGE/overlay/dsh-superagent/lib/index.js" ] && [ -f "$STAGE/overlay/dsh-superagent/cordis.patch.yml" ] || {
  echo "FAIL: staged plugin incomplete（需要 lib/index.js 与 cordis.patch.yml；先跑 pnpm run build）" >&2; exit 1; }
(
  cd "$STAGE/overlay/dsh-superagent"
  # --legacy-peer-deps：npm 默认会自动装全部 @deepseek-ai/* peer（alpha 版、错误来源），必须跳过
  npm install --omit=dev --legacy-peer-deps --ignore-scripts --no-audit --no-fund \
    --registry="${NPM_CONFIG_REGISTRY:-https://registry.npmmirror.com}" >/dev/null 2>&1 \
    || { echo "FAIL: vendor runtime deps" >&2; exit 1; }
  [ -f node_modules/proper-lockfile/package.json ] && [ -f node_modules/zod/package.json ] \
    || { echo "FAIL: vendored deps missing" >&2; exit 1; }
  rm -f package-lock.json
)

# 4) 组装 zip 根
cp "$CACHE/$EXE_NAME" "$STAGE/$EXE_NAME"
cp "$HERE/cordis.patch.win.yml" "$HERE/README.md" "$MERGE_SRC" "$STAGE/"
# 验证过的 DS-Bot 版本清单：与 Linux 安装器同一份文件（install.ps1 的版本门槛用）。
cp "$REPO_ROOT/scripts/dsbot-provision/verified-versions.txt" "$STAGE/"
sed -e 's/$/\r/' "$HERE/setup.bat" > "$STAGE/setup.bat"
# PowerShell 脚本加 UTF-8 BOM：PS5.1 对无 BOM 文件按 ANSI 解码，中文里的 UTF-8 字节会被当成
# 弯引号截断字符串导致解析失败（2026-11-22 Win11 26200 实测）；BOM 后按 UTF-8 读，无此问题。
for ps in install.ps1 uninstall.ps1 hivebot-common.ps1; do
  printf '\xef\xbb\xbf' > "$STAGE/$ps"; cat "$HERE/$ps" >> "$STAGE/$ps"
done

# 5) 打包 + 自检（zip 内容断言）
rm -f "$ZIP"
( cd "$STAGE" && zip -qr9 "$ZIP" . )
unzip -l "$ZIP" > "$OUT_DIR/zip-listing.txt"
sha256sum "$ZIP" > "$OUT_DIR/zip.sha256"
check() { grep -q "$1" "$OUT_DIR/zip-listing.txt" || { echo "FAIL: zip 缺 $1" >&2; exit 1; }; }
check "$EXE_NAME"
for f in install.ps1 uninstall.ps1 hivebot-common.ps1 setup.bat patch-merge.mjs cordis.patch.win.yml README.md verified-versions.txt; do check "$f"; done
check 'overlay/dsh-superagent/lib/index.js'
check 'overlay/dsh-superagent/cordis.patch.yml'
check 'overlay/dsh-superagent/node_modules/proper-lockfile/package.json'
check 'overlay/dsh-superagent/node_modules/zod/package.json'
# 模板首行必须是标记（uninstall.ps1 靠 hivebot-provision 认出安装器写的文件）
head -n 1 "$HERE/cordis.patch.win.yml" | grep -q '^# hivebot-provision' || { echo "FAIL: 模板首行缺 hivebot-provision 标记" >&2; exit 1; }
# 编码自检：ps1 必须 BOM 开头（PS5.1 ANSI 解码坑），setup.bat 必须 CRLF（cmd goto 兼容）
for ps in install.ps1 uninstall.ps1 hivebot-common.ps1; do
  head -c 3 "$STAGE/$ps" | od -An -tx1 | grep -q 'ef bb bf' || { echo "FAIL: $ps 缺 UTF-8 BOM" >&2; exit 1; }
done
grep -q $'\r' "$STAGE/setup.bat" || { echo "FAIL: setup.bat 缺 CRLF" >&2; exit 1; }

echo "OK: $ZIP ($(du -h "$ZIP" | cut -f1))"
echo "    listing: $OUT_DIR/zip-listing.txt"
echo "    sha256:  $(cut -c1-64 "$OUT_DIR/zip.sha256")"
