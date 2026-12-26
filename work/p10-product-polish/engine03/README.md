# Linux x64 · DS-Bot 内嵌 DSH 0.3 验证版

2026-12-26 · [任务计划](../comparison/PLAN.md) · [操作录像](desktop.mp4) · [实际版本](versions.json) · [构建和测试](build.txt) · [回退复验](old-version.txt)

**本轮结果**　从 DS-Bot 0.4.15 独立构建，在实际 Electron 窗口启动 DSH 0.3.0-rc.4，分别验证本机电脑与带 Rakazo 入口的团队窗口。默认安装和日用数据保持原样。本轮没有切换默认发行版。真模型操控、Windows 原生桌面、外部 Rakazo 服务、长任务和全量迁移仍然待验。

## 在这台 Linux 机器试用

在图形终端运行下方任一入口。使用不同的空白资料目录，两者不共享账号、会话或项目。旧版应用菜单仍指向原安装。

```bash
app="$HOME/.local/opt/hivebot-dsh03"
# 本机专用桌面。Computer → Hive Desk → Take control → New task
"$app/hivebot/integrations/rakazo/local-start.sh"
# 退出后可选另一入口。团队窗口含 Rakazo 连接器，需要自己的服务地址和凭据
"$app/hivebot/integrations/rakazo/start.sh"
```

不填密钥仍可用本机看板、笔记和导出。Chief 显示未配置模型时，可按提示用接收方自有的模型配置。仅连接本人信任的服务。启动器清空继承的模型环境，构建不会导入开发者的 .env、服务账号或项目授权。

## 从 Git 和自己的安装包构建

使用 Ubuntu x64 图形会话，支持 X11、用户命名空间、bubblewrap 和 Electron 沙箱。先自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[安装说明](../local/README.md)准备一个能正常打开、含 dsbot 和 resources/app 的目录。以下假定安装根是 `/.local/opt/dsbot-0.4.15。只在 Hivebot 仓库根执行。需要 Git、Python 3.12、可用的 npm 以及 GitHub 和 npm registry 连接。下载与编译需要足够临时空间，计时不代表新人安装成绩。

```bash
set -eu
sudo apt-get install bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
node --version
npm --version
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-dsh03"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

- **兼容方式**　基座仍是 e818174f。构建器在一次性检出目录拉取 [上游 PR #3955](https://github.com/Fei-Craft/DS-Bot/pull/3955) 的固定提交。只应用 57841196 到 7b471ddb 的运行与测试差异，另取 beb216a1 的引擎修正。未采用整个开发分支。此 PR 尚未合并，因此验证版单独交付。DS-Bot 的源码和桌面包由使用者自行下载，仓库不重新分发这些文件。
- **引擎**　参照 [latest 读数](../comparison/evidence/dsh.txt)，[依赖锁](../../../integrations/rakazo/engine03/package-lock.json)中 383 条 DSH 包记录均锁为 0.3.0-rc.4。Node 24.24.0、Cordis 4.2.1。使用官方授权模块、原生及 PTC 工具注册表、新版文档工具和会话修复版本。构建中看到 mafs 间接依赖对 React 19 的 peer 警告，未使用强制安装。公式组件视觉兼容仍待专测。
- **Pstack**　原安装已有兼容的 v1 时，仅恢复 goals.js、tasks.js 和 pstack-flow.mjs，写入前和安装后逐一核对摘要。普通基座没有这些绑定，保留普通行为。当前 Autopilot Dev 的 c230a27f 是本机提交，未推送或打包该仓库。额外的个人入群授权、项目脚本和本机团队配置不迁入。
- **失败与回退**　构建只接受全新路径。失败先按首个错误修正 Node、网络、包版本或不完整的 Pstack 组合，再用相同空目标重跑。已存在的安装禁止覆盖。新目录通过构建、宿主与工具测试、启动和重启校验后才发布。使用中退出验证版，重开旧的 Hivebot Local 即可切回。验证版数据分别在 `/.local/share/hivebot-local-03 与 `/.local/share/hivebot-rakazo-03。卸载只移走新建的程序目录，需要保留的产物先备份。两版资料不互相迁移。

## 实测与局限

| 测试 | 证据与范围 |
|---|---|
| 构建 | [摘录](build.txt) 宿主 167 项通过，Windows kernel32 1 项跳过。工具、审批、作用域 226 项通过。构建阶段使用上游选择的测试文件，不是上游全套测试 |
| 授权 | [实际安装宿主](../../../integrations/rakazo/engine03/smoke.mjs) 空 HOME 与重启都检查匿名 HTML/API 401、官方登录 303、带会话 HTML 与 Bot 状态 200、电脑控制默认关闭。宿主测试拒绝账号代理请求，不使用真实账号 |
| 原生窗口 | [回放日志](native.txt) · [建群选目录](create-room.png) · [工作中](activity.png) · [跟进结果](result.png)。回环模型 litellm/ui-replay 和本地 Rakazo HTTP/SSE 测试服务，覆盖 401、任务、跟进、断开、减少动效、重启后团队目录与权限 |
| 真实 CU | [动作记录](cu.txt) · [看板](board.png) · [预览](preview.png) · [重启](restart.png) · [直接操作内层桌面](direct.png) · [中文](chinese.png)。无模型网关。驱动真实点击，校验笔记、截图、导出和持久化文件权限。测试机另复用本机 Fluxbox、xterm 依赖目录 |
| 回归定位 | [首次 36/37](pstack-before.txt) → [修复后 37/37](pstack.txt)。依赖重新安装曾丢失 Pstack 任务证据绑定。已重跑两阶段交付和定向返工，尚未验证真模型长任务 |
| 保护与回退 | [错误 Node、覆盖拒绝、同目录重试](guard.txt) · [实际运行文件摘要](runtime.txt) · [旧版本摘要及 CU 回放](old-version.txt)。重试时以固定上游源码恢复测试副本的原版 host 目录，确认不带 Pstack 也能构建。这不等于新人从未安装的机器开始计时。旧版重开是并排切换，尚未验证原位跨版本数据升级 |

## 复核

```bash
app="$HOME/.local/opt/hivebot-dsh03"
e=work/p10-product-polish/engine03
(cd "$e" && sha256sum -c SHA256SUMS)
# runtime.txt 对应本轮含 Pstack 的安装，普通基座文件摘要不同
(cd "$app" && sha256sum -c "$OLDPWD/$e/runtime.txt")
python3 -B integrations/rakazo/engine03_test.py
"$app/resources/primary-runtime/dependencies/node/bin/node" integrations/rakazo/engine03/smoke.mjs "$app"
out=$(mktemp -d)
bash work/p10-product-polish/local/replay.sh "$app" "$out/cu"
# 另需当前 Python 环境安装 playwright 与 websocket-client
xvfb-run -a -s '-screen 0 1320x860x24 -nolisten tcp' python3 -B work/p10-product-polish/rakazo/replay_native.py "$app" "$out/native"
```

CI 两平台只跑接口、清单、脚本及适用的组件检查。上面的桌面、构建和 Pstack 实走另行记录。持有匹配 Autopilot Dev 模板时，在相同 Node 下令 TEST_DSBOT_APP 指向验证版安装根，执行 node --test 及该模板 dsbot 目录的全部 *.test.mjs。
