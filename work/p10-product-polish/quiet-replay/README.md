# Linux 桌面回放的隔离检查

2026-12-26 · [迁移计划](../comparison/PLAN.md) · [安装与运行时](../chat-pages/README.md) · [实走日志](run.txt) · [会话截图](card.png) · [自动检查](checks.txt)

## 使用

在仓库根目录运行，APP 指向上一轮已装好测试依赖的独立目录。不要直接在登录桌面运行回放脚本里的单个操作。

```bash
bash work/p10-product-polish/quiet-replay/test.sh
bash work/p10-product-polish/inbox/replay.sh "$APP" "$(mktemp -d)/demo" chat-pages
```

第一条在真实 Xvfb 上验证正常启动，再分别替换 11 组配置。错误显示器、同屏、复用或交换授权文件、继承宿主服务等情况必须在注入输入之前退出。第二条在空 HOME 中启动两层虚拟桌面，内层运行隔离的 Hive Desk，外层运行 DS-Bot。每次点击仍校验 DS-Bot 可执行文件、工作目录、窗口和坐标。

在 run.sh 后紧接 `--hidpi` 可用 2560×1440 的隔离显示器验证高缩放。默认仍为 1320×860，内部来宾、临时 HOME 和显示隔离检查不变。见[三档缩放复现](../windows-native/parallel/c046d4747/README.md)。

## 变更与范围

- [入口](run.sh)只传入运行所需环境，设置临时 HOME、临时运行目录和内存偏好设置。测试环境不接入登录会话的 D-Bus、辅助技术桥或音频服务，Electron 额外使用 `--mute-audio`。正常安装与使用不受影响。测试代码不修改系统快捷键、输入法或用户的辅助功能配置。
- [检查](guard.py)通过 Linux 进程、X 锁、授权文件和父进程链确认两台 Xvfb 均由本次启动。环境异常或无法核实就退出。适用入口为 agent-cu、group-cu、stop 和 inbox（含会话页面等分支）。其他历史工具不在这次验收范围内。
- [本次实走](run.txt)使用 Ubuntu 24.04 x64、DS-Bot 0.4.15、DSH 0.3.0-rc.5、Pstack v1 和本机模拟模型。核对 [#103 运行时摘要](../chat-pages/runtime.txt)后，实走创建、读取、改版、引用、置顶、重启和删除。结束后未发现残留 Xvfb。未测音响输出、真实模型、Windows 桌面或屏幕阅读器兼容性。没有证据将系统朗读的启动归因于某次回放。
- 仅更改测试环境，本轮没有增加 Rakazo 已迁移功能数。若宿主不支持检查，停用相应回放，在独立 Linux 测试机上复现。回退可直接检出上一轮 `4f6e788c` 的测试代码，无需改应用或迁移数据。

[桌面回放隔离草稿 PR #104](https://github.com/CrepuscularIRIS/Hivebot/pull/104) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/104/checks) · [实现 65c63007](https://github.com/CrepuscularIRIS/Hivebot/commit/65c63007a2cb82b9ed6bc3441c36a959c92be62c)
