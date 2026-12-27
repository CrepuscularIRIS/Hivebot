# 2026-12-26 · 对照核查与 DSH 启动试验

[任务计划](PLAN.md) · [版本与安装摘要校验](evidence/baseline.txt) · [CU 动作节选](evidence/actions.txt) · [新版 DSH 实测](evidence/dsh.txt) · [核验结果](evidence/tests.txt)

## Computer Use · 两个独立测试桌面

[官方稳定通道](https://api2.cursor.sh/updates/api/download/stable/linux-x64/sand) 对应 Grok Bot 1.15.1，使用同版本 amd64 deb 的临时解包副本，不替换系统版本。Hivebot 使用已安装的 Local 副本，13 个运行文件与[上一版清单](../local/style/runtime.txt)相符。两端使用独立空 HOME、Xvfb 1320×860、Fluxbox、独立 D-Bus、英文默认界面。由 @trycua/cua-driver 0.28.0 定位实际窗口并前台点击、输入和按键。日志只留测试操作，不含登录地址。外屏坐标见动作记录，复跑以控件位置为准。

| Grok Bot 未登录 | Hivebot 未配置模型 |
|---|---|
| ![官方初始页](evidence/grok-launch.png) | ![Hivebot 初始页](evidence/hive-launch.png) |
| 最大化 → [Tab 聚焦](evidence/grok-tab.png) → [回车触发浏览器登录等待](evidence/grok-signin.png)。未登录，无会话区实测 | Chief 提示登录或配置模型，[Computer → Hive Desk](evidence/hive-computer.png) 仍能直接进入桌面。未使用模型、Key 或开发者配置 |

| 记录 | 复现、观察与建议复验 |
|---|---|
| E01 发现入口 | 首屏显示 Computer use Off，没有说明免 Key 可查看桌面。建议在保留 Chief 提示的同时给出本地体验入口，明确区分模型权限和人工操作。新人可发现性尚未做计时实验 |
| E02 搜索范围 | 点搜索，键入 Hive Desk，出现 [No results](evidence/hive-empty.png)。DS-Bot 原生提示找 Bot 和消息。建议新增可搜索的本地动作，按回车直达且保持只读 |
| 对照 | 打开[桌面](evidence/hive-desk.png)，只读时点 New task，[点击后](evidence/hive-locked.png)画面摘要一致。接管后同位置可以打开编辑窗。此处仅证明一次可见结果 |
| E03 Esc | 接管 → New task → 输入 [Plan draft](evidence/hive-draft.png) → Esc [关闭整层桌面](evidence/hive-escape.png) → [重开](evidence/hive-reopen.png)仍见草稿，已回只读。建议先处理内层取消和未保存提示，关闭不可自动放宽 Bot 权限 |
| E04 Tab | 再接管，点任务名，按 Tab，[焦点跳到底部外层输入框](evidence/hive-tabkey.png)。建议让编辑器内键盘顺序可达日期与保存，保留明确的退出接管快捷键。核对[键盘处理](../../../integrations/rakazo/local.js) |

复跑时先按 [Local 构建与演示](../local/README.md) 准备独立副本。另开干净 Linux 测试账号或一次性虚拟机，禁用自动登录，不使用日常资料目录。按表中控件顺序操作，每次等待画面稳定再截图。只测本地应用可用下方既有自动回放，它不包含 E01–E04，也不代替真模型或官方登录后实测。

```bash
bash work/p10-product-polish/local/replay.sh "$HOME/.local/opt/hivebot-local" "$(mktemp -d)/proof"
```

## M0 · 新引擎与宿主的边界

[前次升级试验](../rakazo/DSH.md) 发现旧版直接升级缺包、配置解析接口变更、Cordis 子路径不再导出和宿主连接 API 变化。此次重新安装 npm latest 的准确版本。仅使用独立 DSH web profile，绑定 127.0.0.1 动态端口，空 HOME 启动再用同一 HOME 重启。首次探测发现匿名 GET / 返回 401，按官方登录流程补充了正向断言。两次均为匿名 401、官方启动登录 303、带会话访问 200 HTML。临时凭据不写入测试报告。没有实测 DS-Bot 内嵌会话、工具、模型推理或 Windows。

```bash
# 仓库根目录，Linux x64
v=work/p10-product-polish/comparison
sandbox=$(mktemp -d)
npm install --prefix "$sandbox" --no-audit --no-fund --ignore-scripts --save-exact \
  node-linux-x64@24.24.0 @deepseek-ai/dsh@0.3.0-rc.4 @deepseek-ai/dsh-host-authentication-token@0.3.0-rc.4
python3 -B "$v/probe_dsh.py" "$sandbox"
```

下一份引擎 PR 先在独立构建目录跑以下步骤。

1. 固定 Node、Cordis 和完整依赖树。处理旧 PTC executor、Office 和 macOS 可选驱动缺包。对照新版预设逐项验证功能还在，不能靠删除模块通过。
2. DS-Bot 的 `app/src/host.mjs` 调用旧 `connection.authenticatedUrl`。新版 `dsh-web-app/src/index.ts` 发出 `webserver/entry-url`，`dsh-host-authentication-token/src/index.ts` 注册授权入口。用官方事件和 owner peer 适配启动，入口缺失时拒绝启动，检查错误凭据和旧会话被拒。不得打印带凭据 URL。
3. 复验工具注册、真实执行、Computer Use、Pstack、审批拒绝和恢复。对照旧副本跑回归，保留失败样例和切回记录。只有独立启动通过不足以切换基线。

## 清单核验

```bash
v=work/p10-product-polish/comparison
python3 "$v/verify.py"
(cd "$v" && sha256sum -c SHA256SUMS)
# 可选的上游重算，参数为受信任的干净 checkout
sandbox=$(mktemp -d)
git clone https://github.com/elie222/rakazo.git "$sandbox/rakazo"
git -C "$sandbox/rakazo" checkout --detach ed5775f18219387c9f31d97cae4e241a1c96ea2e
npm install --prefix "$sandbox/ts" --ignore-scripts typescript@5.9.3
NODE_PATH="$sandbox/ts/node_modules" python3 "$v/verify.py" "$sandbox/rakazo"
```

离线核对数量、重复、归组、链接、证据和摘要。传入上游仓库才重跑上游脚本并逐项比对。两者均不证明功能已实现。
