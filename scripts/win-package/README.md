> **当前桌面请从仓库根目录运行 [Install-Hivebot.cmd](../../Install-Hivebot.cmd)**。这里保留旧版 0.4.7 增强包说明，安装后没有 Hivebot 的聊天、动态和电脑导航。见[新版教程](../../work/p10-product-polish/windows-local/START-HERE.md)。

# DS-Bot 0.4.7 · DSH SuperAgent 增强包（Windows）

一个包 = 官方 DS-Bot 0.4.7 Windows 安装器 + DSH SuperAgent 插件 + 增强包安装器。
**exe 本身是官方原版安装器，不带 SuperAgent**——SuperAgent 由其后的增强包安装（`setup.bat` 会把两步串起来）。
装完后 Chief 仍是 DS-Bot 原生主 bot，多 bot 协作走 DS-Bot 原生的 TEAM_TOOLS；SuperAgent 在旁边监听、记账，不替 Chief 派活，也不往 Chief 的对话里插话。
安装、合并、撤销的语义与 Linux 版（`scripts/dsbot-provision/`）是同一套，合并配置用的是同一份 `patch-merge.mjs`。

## 安装（推荐：一键）

1. 解压后双击 `setup.bat`：输入 LiteLLM ApiKey（直接回车 = 沿用已经保存的）→ 官方安装向导 → 完全退出自动启动的 DS-Bot（托盘图标 → Exit）→ 按任意键 → 自动装增强包 → 完成。
2. 启动 DS-Bot。第一次启动弹出「Help improve DS Bot」时点 Continue（不想参与匿名统计就点 Turn all off）。
3. Chief 的第一句话下面点 `glm-5.3-flash`（LiteLLM (local) 分组）给 Chief 选模型——选了它才能开口。之后就可以正常用了。

## 手动安装（等价三步）

1. **装 DS-Bot**：双击 `DS-Bot-0.4.7-win-x64.exe`（官方安装向导，可选安装目录）。
2. **装增强包**：在本目录右键 `install.ps1` →「使用 PowerShell 运行」，或：
   ```powershell
   powershell -ExecutionPolicy Bypass -File install.ps1 -ApiKey <你的网关key> `
       -BaseUrl http://<网关地址>/v1 -Model glm-5.3-flash
   ```
   DS-Bot 装好以后，先启动过一次还是没启动过都可以（重复运行收敛到同一状态）。
3. **启动 DS-Bot**，按上面第 2、3 步做。

## 参数（install.ps1）

| 参数 | 默认 | 说明 |
|---|---|---|
| `-ApiKey` | 无 | 网关 key，写进**用户环境变量** `DSH_LITELLM_API_KEY`（key 不落任何文件；DS-Bot 进程启动时自己读） |
| `-BaseUrl` | `http://127.0.0.1:4001/v1` | 网关地址（Windows 本机要有网关，或指向局域网内的网关） |
| `-Model` | `glm-5.3-flash` | 模型 id（网关里要存在；模型清单里的 id 和默认模型都用它） |
| `-DataRoot` | `%USERPROFILE%\.ds-bot` | 只在 DS-Bot 里把数据目录挪过位置时才需要传 |
| `-InstallDir` | 自动找 | DS-Bot 的安装目录（里面有 `resources\app`）。自动找不到时传它 |
| `-NodeExe` | 不用 | 机器上装了 Node 的话，可以让它来跑配置合并（不用 DS-Bot 自带的运行环境） |
| `-AllowUnverified` | 不加 | 你的 DS-Bot 版本不在验证过的清单里（包里的 `verified-versions.txt`，与 Linux 安装器同一份）时照装。默认是停下、什么都不动 |

安装目录的自动查找顺序：注册表里 DS-Bot 的「卸载程序」项 → `%LOCALAPPDATA%\Programs\DS Bot` → `%ProgramFiles%\DS Bot`。

## 装了什么

- `%USERPROFILE%\.ds-bot\profiles\ds-bot\node_modules\dsh-superagent\`——预构建插件（目标机**不需要** Node/npm/pnpm）
- `…\profiles\ds-bot\cordis.patch.yml`——只并入安装器管的三项：模型路由（litellm）、默认模型、SuperAgent 的 stateDir/dataDir。
  这个文件里原有的其它条目与键（你在 DS-Bot 设置界面里改的）原样保留；第一次接入时的原文件备份为 `cordis.patch.yml.pre-hivebot`
- `…\profiles\ds-bot\package.json` 的 `dsh.profile.bundles` 注册 `dsh-superagent`（漏了插件静默不激活）
- 用户环境变量 `DSH_LITELLM_API_KEY`（传了 `-ApiKey` 时）

DS-Bot 还没启动过就装增强包时，会按 DS-Bot 0.4.7 首次启动自己生成的骨架原样建好 profile，再装上面这些。
所以**本包只配 0.4.7**：DS-Bot 换了版本，骨架可能不一样，要重新制作增强包。`install.ps1` 动手之前会核对版本，不在清单里的版本直接停下（退出码 2）。

- `…\profiles\ds-bot\.hivebot-install.json`——安装记录：装的时候 DS-Bot 是哪个版本、验证过没有、什么时候装的。撤销时一并删掉。

## 撤销 SuperAgent（回到原生 DS-Bot）

```powershell
powershell -ExecutionPolicy Bypass -File uninstall.ps1                # 配置、注册、插件目录；状态目录和 key 默认保留
powershell -ExecutionPolicy Bypass -File uninstall.ps1 -PurgeState    # 连 SuperAgent 状态目录（watch 记账 / ticket / 评估库）一起删
powershell -ExecutionPolicy Bypass -File uninstall.ps1 -PurgeKey      # 连用户环境变量 DSH_LITELLM_API_KEY 一起删
```

撤销前先完全退出 DS-Bot。你接入之后在 DS-Bot 设置界面里加的东西照留；接入前就有的值按备份放回——
没改过配置的话，`cordis.patch.yml` 逐字节回到接入前。`-DataRoot` / `-InstallDir` / `-NodeExe` 含义同安装。

## 验证与排查

- **插件激活了吗**：DS-Bot 运行中，在 PowerShell 里执行（端口在 `%APPDATA%\DS Bot\host-port.json` 的 `port` 里；0.4.x 不再往日志里打印地址）：
  ```powershell
  $port = (Get-Content "$env:APPDATA\DS Bot\host-port.json" -Raw | ConvertFrom-Json).port
  Invoke-WebRequest -Uri "http://127.0.0.1:$port/orchestrator/api/state" -Headers @{"x-orchestrator-request"="1"} -UseBasicParsing | Select-Object -ExpandProperty StatusCode
  ```
  200 = 已激活；404 = 没激活 → 完全退出 DS-Bot，重跑 `install.ps1`（幂等修复），再启动。不带这个头恒为 403，不能当判据。
- **Chief 下面没有 LiteLLM 模型**：DS-Bot 进程没读到 `DSH_LITELLM_API_KEY`。重跑 `install.ps1 -ApiKey …`，然后从开始菜单重新启动 DS-Bot（已经开着的进程读不到新变量）。
- **安装器说「需要 DS-Bot 自带的运行环境」**：profile 里已经有配置、需要合并，但没找到 DS-Bot 的安装目录。
  什么都没改。用 `-InstallDir` 指过去（非默认安装位置），或用 `-NodeExe` 指一个 node.exe。
- **安装器说「DS Bot 正在运行」**：从托盘图标完全退出后重跑。这是有意的：引擎运行时会和安装器对写同一个文件。
- **安装器说「DS-Bot x.y.z 还没验证过（验证过：0.3.8、0.4.7）——什么都没动」**：你的 DS-Bot 版本我们还没验证过。想稳妥就换用 0.4.7；想试试加 `-AllowUnverified` 重跑，装完先用一阵，不对就换回验证过的版本。
- **日志里出现 `declares no dsh.bundle`**：bundle 注册没生效 → 看 `profiles\ds-bot\package.json` 的 `dsh.profile.bundles` 里有没有 `dsh-superagent`，没有就重跑 `install.ps1`。
- **模型 401 / 连不上**：key 或 `-BaseUrl` 不对，或网关没起。

## 和 Linux 版的对应关系

| 事情 | Linux | Windows（本包） |
|---|---|---|
| 安装 | `scripts/dsbot-provision/provision.sh` | `install.ps1` |
| 撤销 | `scripts/dsbot-provision/uninstall.sh` | `uninstall.ps1` |
| 配置的条目级合并 / bundle 注册 | `patch-merge.mjs` | 同一份 `patch-merge.mjs`（用 DS-Bot 自带的 yaml 库） |
| 版本门槛 | `verified-versions.txt`、`--allow-unverified` | 同一份 `verified-versions.txt`、`-AllowUnverified` |
| 安装记录（装的时候是哪个版本） | `install-record.mjs` 写 `.hivebot-install.json` | `install.ps1` 写同一个文件、同一组键 |
| 插件怎么装 | pnpm 从源码副本安装 | 预构建目录整个换入（目标机不需要 pnpm） |
| 配置里的 key | 环境变量（自己写进 `~/.profile` 等） | 用户环境变量（`-ApiKey`） |
| 自动回归 | `scripts/fresh-boot.sh` | `verify-overlay-linux.sh`（在 Linux 上用 pwsh 跑本包的真脚本） |

**验证状态（如实）**：本包的安装 / 合并 / 撤销语义已在 Linux 等价环境逐项断言（`scripts/win-package/verify-overlay-linux.sh`）；
Windows 真机上只实测过上一版（按 DS-Bot 0.3.8 制作，2026-11-22 一次）。0.4.7 包在 Windows 上的实测还没做，
没覆盖的两处是：注册表里找安装目录、用 `DS Bot.exe` 以 Node 模式跑合并脚本。
