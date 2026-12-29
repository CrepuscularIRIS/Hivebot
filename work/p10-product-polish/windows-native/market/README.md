# P1-08 · Windows Native 插件市场

[安装、授权与回退](../START-HERE.md#插件市场与成员权限) · [Windows 核对单](../WIN11-CHECK.md) · [本地测试摘录](linux.txt)

## 看一次实际操作

按 I 时从上游获取 [Rakazo 固定提交](https://github.com/elie222/rakazo/tree/ed5775f18219387c9f31d97cae4e241a1c96ea2e)。安装器核对 LICENSE 和 NOTICE，在临时目录复用 Local 4 市场构建入口和 DS Bot 锁定的 esbuild、yaml、zod。没有运行 Rakazo 工作区脚本。编译、导入或界面检查失败会放弃候选目录，保留原程序。应用内的实验版 CU 仍由 DS Bot 的 DSH 依赖提供。

| 步骤 | 观察与证据 |
|---|---|
| 1. 设置 → 插件 → 插件市场 | [四个离线条目](market.png)。没有主动加载公开目录 |
| 2. 搜 mc serv，点预览 | [来源、摘要、技能和连接器](market-preview.png)。预先保存同名 docs，尝试双组件安装，宿主拒绝覆盖，库中没有部分安装 |
| 3. 去掉 MCP 连接器后重试 | [已安装](market-installed.png)。库中只有新增的 search-docs，尚未分配给任何 Bot |
| 4. 选 Tester → 管理权限 → 常驻 | [DS Bot 原生权限页](market-access.png)。原有 docs 保持关闭，只有 Tester 分配到 search-docs。回环模型请求 skill 后收到 DSH 返回的示例正文 |
| 5. 将常驻改为关，再选清单。移除并确认 | 检查撤权后仍保留库条目，移除后清单引用消失，原 docs 正文保留。见[回放读数](linux.txt) |

## 复验

2026-12-28 使用临时 HOME 和双 Xvfb。Native ZIP 在 Linux 用 DS Bot 0.4.15 源码和隔离桌面复建界面、市场与宿主，内嵌 DSH 0.2.2-rc.5。Local 4 ZIP 另走 Linux 构建，内嵌 DSH 0.3.0-rc.5。首次 Local 4 的组件检查拒绝 HTML 下拉框，改为 DS Bot 的 SelectMenu 后复跑。两组测试只有 Windows kernel32 探针在 Linux 跳过。

用仓库根目录的脚本检查已构建的 Native 候选。Windows 托管任务会从 ZIP 全新构建，另存 native-shots 截图，见 [CI 工作流](../../../../.github/workflows/windows-native.yml)。仅在隔离测试用户或虚拟机执行下列回放。

```powershell
$root = Join-Path $env:LOCALAPPDATA 'HivebotNative'
$id = (Get-Content (Join-Path $root 'builds.json') -Raw | ConvertFrom-Json).current
$env:HIVE_TEST_APP = Join-Path $root "$id/app"
node --test --test-force-exit integrations/windows-native/plugin-host.test.mjs integrations/windows-native/plugin-patch.test.mjs
node work/p10-product-polish/plugin-market/verify.mjs "$env:HIVE_TEST_APP/node_modules/ds-bot/src/host"
python -m pip install --only-binary=:all: playwright==1.62.0
python -X utf8 -IB integrations/windows-native/market_smoke.py native-shots
```

- [回放脚本](../../../../integrations/windows-native/market_smoke.py)使用临时团队和回环模型。创建测试 Bot 和同名技能走本机 API，授权和移除使用鼠标点击原生控件，逐步回读状态。成功要求回环模型收到真实工具正文，不能只看问候。未连接 MCP 服务，未调用付费模型。
- [宿主测试](../../../../integrations/windows-native/plugin-host.test.mjs)使用实际安装的 DS Bot 路由和模拟插件管理器，注入拒绝查询、检查期间启用、安装失败后原版仍在、恢复失败和重试。只允许停用的兼容插件选择同系列补丁。没有执行第三方代码，未测真实外部账号和仓库升级。市场中的技能与连接器不会被这个开关自动更新。
- 回滚前先撤销成员权限并移除市场组件。R 切回上一个程序版本，团队数据不随之倒退。托管机和 Linux 的结果均不能替代 Windows 11 真机签字。

## Windows 托管回放

[126f6085c 的构建与测试](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52384732860/job/162033946639) · [日志摘录](windows.txt) · [安装后](windows-installed.png) · [成员权限](windows-access.png)

Windows Server 2025 上从 86 文件安装包构建。安装冲突后仅选技能重试，分配给 Tester。DSH 读取技能，回环模型收到结果。撤权并移除后，原有本地技能保留。补丁故障由测试管理器模拟。

## 普通 DSH 包的补丁回放

[操作指南](../START-HERE.md#可选插件更新) · [Linux 摘录](patch-linux.txt) · [回放脚本](../../../../integrations/windows-native/patch_smoke.py)

普通包从「添加插件」安装。Rakazo 市场中的技能和连接器仍按上面的流程维护。DSH 实验版 CU 必须与驱动一起通过 **I** 安装或修复。

| 检查点 | 结果与证据 |
|---|---|
| [安装 1.0.0](patch-install.png) | 直接填写包名和版本，默认关闭「安装后启用」。在已安装详情中确认手动更新和可选自动更新都可见 |
| [尝试 1.0.1](patch-recovered.png) | 本机仓库宣称有 DSH 声明，实际压缩包缺失声明。确认下载、更新报错并读回 1.0.0。核对界面、磁盘清单、插件状态与授权记录 |
| [发布 1.0.2 后重试](patch-applied.png) | 更新成功，跳过仓库标为 latest 的 1.1.0，保留停用，未给成员授权。没有兼容补丁时开关保留，手动关闭后重启，核对状态，再从界面移除 |

初次接真实管理器时能安装却看不到更新入口。DS Bot 0.4.15 的 host/plugins/index.js 读 updatable，之前的替身也给这个值。内嵌 @deepseek-ai/dsh-plugin-manager 0.2.2-rc.5 在 src/types.ts 定义 update，在 src/index.ts 的 listBundles 返回 registry 或 git 等状态。现在仅识别已安装、可写且状态正常的 registry 包，并在写入前复读实际清单。检查通过后仍走宿主原有禁用清单、写锁和 DSH 更新流程。Git 来源不按 registry 版本更新。

临时仓库仅监听 127.0.0.1。测试包由脚本生成，不包含脚本、代码或依赖，禁止把样例名当作公开包安装。测试使用真实的 Electron、DS Bot、内嵌 DSH 和 pnpm，未连接外部发布者，也没有等待一小时或验证外部包构建脚本。宿主测试保留拒绝查询、并发状态变化和无法确认恢复的故障注入。Windows 11 实机核对见[验收单](../WIN11-CHECK.md)。

在已构建的隔离测试机上运行以下命令。Windows 使用当前 Native 安装，Linux 指向应用可执行文件。需要 Python Playwright 和仓库测试脚本。

```powershell
python -X utf8 -IB integrations/windows-native/patch_smoke.py native-shots
```

```bash
bash work/p10-product-polish/quiet-replay/run.sh python -IB integrations/windows-native/patch_smoke.py /tmp/native-shots /path/to/desktop/dsbot
```

### Windows 补丁复验

[669f652f5 Windows Server 2025 托管记录](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52417925767/job/162146182774) · [日志摘录](patch-windows.txt) · [停用安装](windows-patch-install.png) · [失败后](windows-patch-recovered.png) · [重试成功](windows-patch-applied.png)

从 90 个文件的 Native ZIP 构建，安装步骤用时 17 分 55 秒。相同的本机临时仓库、损坏补丁恢复、同系列重试、重启和移除通过。还验证了 CU 缺失时提示修复、恢复后就绪且未留授权。
