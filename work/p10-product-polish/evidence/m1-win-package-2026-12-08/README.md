# M1 · Windows 增强包换到 DS-Bot 0.4.7，安装 / 合并 / 撤销语义与 Linux 对齐（2026-12-08，goal 第 5 轮）

## 改了什么

- **包**：`scripts/win-package/build-win-package.sh` 打的是 DS-Bot 0.4.7 官方安装器（363,747,294 字节，sha256 d07bc29336b4a44bc8578b01f1bf83d5cf8cac7ef3b362c44f97e4d880076e0e），产物 `dist/dsbot-superagent-0.4.7-win-x64.zip`（349M，846 个文件，摘要见 `zip.sha256`，清单见 `zip-listing.txt`）。
  包里新增 `uninstall.ps1`、`hivebot-common.ps1`、`patch-merge.mjs`（原样拷自 `scripts/dsbot-provision/`，与 Linux 同一份）。
  构建前检查「lib/ 缺失或源码比 lib/index.js 新就重建」（同 provision.sh），不再无条件信任本机的旧构建。
- **install.ps1**（重写）：
  - 插件目录先拷到 `.new`、复检（入口、包内 bundle 层、skills、随包依赖，再按内容摘要整体比），最后一步才换入；文件没变就报 up to date。
  - `cordis.patch.yml` 不再整份覆盖：已有文件时只并入安装器管的三项（llm-pi-ai 的 providers.litellm、agent-default-model 的 provider/model、dsh-superagent 的 stateDir/dataDir），第一次接入时原文件备份为 `cordis.patch.yml.pre-hivebot`。
  - bundle 注册和 JSON 改写走 `patch-merge.mjs bundle-add`，写回格式与 Linux 相同。
  - DS-Bot 还没启动过时，按 0.4.7 首启自己生成的骨架逐字建好 profile（四个文件，只多注册一个 bundle）。旧脚本写的是 0.3.8 的清单（含 `@deepseek-ai/dsh-web-app`，缺 `dsbot-engine`）。
  - DS-Bot 正在运行时拒绝执行（旧脚本只警告）。参数新增 `-InstallDir`、`-NodeExe`。
- **uninstall.ps1**（新增）：只摘安装器写的条目，接入前就有的值按备份放回；没改过配置时逐字节还原；摘 bundle 注册、删插件目录（node_modules 空了也删）；`-PurgeState`、`-PurgeKey`。找不到运行环境时 JSON 改写退到 PowerShell 自己做。
- **patch-merge.mjs**（Linux 与 Windows 共用）：标记行的措辞改成安装器无关（原来写死 provision.sh 和 Linux 的 README 路径）；新增 `bundle-add` / `bundle-remove` 两个子命令。Linux 的 provision.sh / uninstall.sh 没改，仍是各自等价的内联写法。
- **cordis.patch.win.yml**：首行是标记；头部只留一行（撤销后不会在你的配置上面留一段安装器的说明注释）。
- **setup.bat、scripts/win-package/README.md**：换 0.4.7；README 写明参数、撤销、排查、与 Linux 的对应关系、验证状态。
- **其它文档**：根 README、docs-public/README.md、docs-public/RELEASE-NOTES.md（新增「Windows 增强包」一节）、安装教程里的 Windows 一句。

## 为什么

- 目标要求 Windows 与 Linux 用同一套安装、合并、卸载、回滚语义。旧 Windows 包按 0.3.8 制作，且 `cordis.patch.yml` 整份覆盖、不备份、不做条目级合并（Linux 侧这三件都做），DS-Bot 运行中只警告不拒绝，没有卸载脚本。

## 验证（命令与原始输出都在本目录）

| 检查 | 结果 | 文件 |
|---|---|---|
| `verify-overlay-linux.sh`：解压 zip，用 Linux 版 PowerShell 7.4.6 跑包里的真 `install.ps1` / `uninstall.ps1`，合并用 DS-Bot 0.4.7 自带的 node 与 yaml 库 | pass=81 fail=0，exit 0 | `verify-overlay-linux.txt` |
| W1：DS-Bot 从没启动过就装，然后首启（setup.bat 的路径） | 引擎用预置的 profile 起来了；插件激活并绑到 Chief；Chief 会话是 profile 默认权限、没被装饰 | 同上 |
| W2：先首启后装；再跑一遍 | 备份逐字节等于原文件；package.json 只多一行；幂等（第二次运行后所有文件逐字节不变） | 同上 |
| W3 / W4：接入后你在设置里加过东西，换模型重装再撤销 | 你加的 provider 与停用开关都在；安装器写的一点不剩；状态目录默认保留、`-PurgeState` 才删 | 同上 |
| W5：撤销后起引擎 | 编排面 404（插件不再加载） | 同上 |
| W6：DS-Bot 正在运行 | 两个脚本都退出 1，文件没被碰 | 同上 |
| W7：找不到 DS-Bot 的运行环境 | install.ps1 退出 2，原配置没动、插件没装；指对后重跑成功，没改过配置时逐字节还原 | 同上 |
| W8：接入前你已配好默认模型 | 接入时不丢，撤销后逐字节回到接入前的文件 | 同上 |
| W9：DS-Bot 已卸载、也没有 Node | PowerShell 退路摘掉了 bundle 与依赖键，JSON 仍合法 | 同上 |
| Linux 侧回归（patch-merge.mjs 改过）：fresh-boot | exit 0，98 秒，A3 / A4 / A5 / A6 / A7 全过 | `fresh-boot-047.txt` |
| pytest `scripts/tests`；`patch-merge-fixtures.sh` | 52 passed；exit 0 | `tooling.txt` |

复现：

```bash
bash scripts/win-package/build-win-package.sh
PWSH=/path/to/pwsh bash scripts/win-package/verify-overlay-linux.sh     # 试验目录同 fresh-boot.sh 的 DSBOT_TRIAL
bash scripts/fresh-boot.sh && python3 -m pytest -q scripts/tests
DSBOT_APP_DIR=<DS-Bot 的 resources/app> bash scripts/dsbot-provision/tests/patch-merge-fixtures.sh
```

## 合并后回测（main=51e57969，PR #11 的合并提交）

- 重新打包：exit 0（zip 摘要见 `zip.sha256.post-merge`；与提交前那份只差文件时间戳）。
- `verify-overlay-linux.sh`：pass=81 fail=0（`verify-overlay-linux-post-merge.txt`）。
- `fresh-boot.sh`：exit 0，318 秒（与等价验证同时跑，所以比单独跑慢），A3 / A4 / A5 / A6 / A7 全过（`fresh-boot-post-merge-047.txt`）。
- pytest `scripts/tests`：52 passed。

## 没做的、没覆盖的（如实）

- **0.4.7 包没有在 Windows 上跑过。** 上一版（按 0.3.8 制作）2026-11-22 在 Win11 上实测过一次。等价测试覆盖不到的两处：注册表里找安装目录；用 `DS Bot.exe` 以 Node 模式跑合并脚本（Windows 上没有独立的 node.exe，引擎就是这样跑的——见 DS-Bot 源码 src/host-process.mjs）。
- **等价测试用的是 PowerShell 7.4.6，目标机是 Windows PowerShell 5.1。** 脚本按 5.1 的语法写（没有三元、??、ConvertFrom-Json -Depth），但没在 5.1 上执行过。
- `%APPDATA%\DS Bot\host-port.json` 这个位置是按 DS-Bot 源码推的，Windows 上没核对。
- 安装中途被强行打断（拷到 `.new` 时断电等）没做故障注入；靠的是「先在旁边备好、最后一步才换入，开头先清残留」的顺序。
- 独立审查仍未拿到（见 work/LOG.md 第 4 轮）。
