# Hivebot Local 4 · 主线与 Windows 套件

[PR #164](https://github.com/CrepuscularIRIS/Hivebot/pull/164) 的集成功能统一进入 main。原 [Local 3](https://github.com/CrepuscularIRIS/Hivebot/tree/0177dd25f9cb81aa95bbd121b85e3df6afe5d04b) 只留作历史参考和回退。应用、公开更新清单、安装检查与套件均使用 Local 4。版本号变更只针对 Hivebot，DS-Bot 0.4.15 与 DSH 0.3.0-rc.5 保持不变。

## 拿到同一版

[按 Windows 教程安装](../windows-local/START-HERE.md)。Git 和 ZIP 使用[同一份安装包](../../../downloads/Hivebot-Windows-Local.zip)。Local 3 使用者先备份，退出后重新运行新版安装入口。Doctor 应显示 `Hivebot Local 4 | Chats / Activity / Computer` 和 `Source matches kit: 98ddb4ee25bf`。回退程序后用旧版安装目录做诊断。其他空间、团队和密钥随原 WSL 用户保留，数据恢复单独处理。

| 聊天 Chats | 动态 Activity | 电脑 Computer |
|---|---|---|
| [![聊天](wide.png)](wide.png) | [![动态](activity.png)](activity.png) | [![电脑](computer.png)](computer.png) |

以上为 Linux 隔离环境下新建预览团队的实测截图。切换时，操作入口位于[完整侧栏](wide.png)、[头像列](rail.png)或[底栏](narrow.png)。[电脑抽屉](drawer.png)中的 Hive Desk 可打开[独立桌面](desk.png)。[导航回放](navigation.txt)检查按钮未被遮挡，实点三页，核对 768、620、390 像素宽度，验证[向左看](look-left.png)、[向右看](look-right.png)及减少动效。Hive Desk 取到 960 × 600 画面。

## 验证范围与复现

[构建及本机检查摘录](checks.txt)含 327 个套件条目、ZIP 和源码标识、两个构建测试组 252 和 605 项通过，跳过 1 项 Windows 内核探针。模型路由使用模拟传输。[模拟 WSL 升级测试](upgrade.txt)检查旧版拒绝、构建失败保留当前程序、重试、升级和回退。桌面回放使用 Linux、临时 HOME、Xvfb 和 Fluxbox。此处未验证 Windows 真实安装、原生窗口控制或真实五模型账单。主线替换不改变[验收清单](../comparison/TRIAGE.md)。

使用 [Windows 构建说明](../../../integrations/windows/README.md) 中的装配结果，APP 为应用目录，在已准备 Playwright 的 Linux 测试环境执行。

```bash
p=work/p10-product-polish
python3 -B integrations/windows/package.py --check
python3 -B integrations/windows/navigation_test.py
python3 -B integrations/windows/navigation.py "$APP"
python3 -IBu "$p/windows-local/navigation_test.py" "$APP" "$(mktemp -d)"
xvfb-run -a python3 -IB "$p/local-3/upgrade.py" "$APP"
(cd "$p/local-4" && sha256sum -c SHA256SUMS)
```
