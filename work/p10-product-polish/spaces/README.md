# 本机空间 · Linux 桌面实测

本页只记录本地空间。共享空间的邀请、成员管理和规则查看见[双账号联测](../team-members/README.md)。

2026-12-27 · [PR #164](https://github.com/CrepuscularIRIS/Hivebot/pull/164) · [验收表](../comparison/FEATURES.md)中的 switch-space、spaces-manage 均为部分验证。

## 使用与恢复

展开侧栏，点左上角的空间名。选择「新建私有空间」，输入名称并保存。点击要打开的空间，确认「切换空间」。当前桌面会退出，随后在新空间启动。首次打开新空间，Chief 会提示配置模型。可以先用只读 Hive Desk。原团队的 Pstack、成员、项目、审批和模型凭据留在原处。新空间需要自己配置模型。

![空间选择器](picker.png)

- 任务和待审批事项会阻止切换。处理后重试。未发送的附件需先保存。确认超过 30 秒需要重选。
- 预览和正式团队分别记住最近成功显示的空间。点铅笔可改名。切回初始空间可以归档其他空间，在「已归档」里恢复。初始和当前空间不可归档。
- 关闭程序后再备份整个安装数据目录，包括隐藏的 `.hive-spaces-preview`、`.hive-spaces-team`、`preview` 和 `team`。按原路径恢复。回退旧程序时只打开原来的团队，更新回支持空间的版本后再查看新增空间。切勿公开备份。
- 如果首启未完成，重开会使用上一次成功启动的空间。若索引损坏，先保留副本并从最近的私有备份恢复。恢复前请勿重装到空目录或手动拼接多个索引。

## 来源与边界

[Rakazo 空间列表](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/settings/SpacesSettingsPanel.tsx)和[跨空间打开](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/use-space-switch.ts)支持按组织、成员身份和目标会话切换。DS-Bot 提供原生窗口、团队数据、Chief、确认对话框、草稿和工作状态。Hivebot 在 Local 启动器和侧栏增加空间选择、独立 HOME、注册表及切换保护。团队目录选择器仍用于改变文件位置。

这是同一系统账号下的本地数据分离。不同空间不构成系统账号之间的安全边界，用户显式授权的外部目录可能共享。切换会重启进程，尚不支持跨组织直达会话。成员、邀请、加入策略、退出和永久删除待实现，详见[13 个上游接口](routes.tsv)。本轮只测试本机可逆归档。不将本机功能计为云端接口通过。

## 复验

使用 [PLAN](../PLAN.md) 的 Ubuntu 24.04.5 x64 / Z790 EAGLE AX、DS-Bot 0.4.15、DSH 0.3.0-rc.5、Node 24.24.0。外窗 Xvfb 1540 × 990，内部 Hive Desk 960 × 600。空 HOME 使用预览安装器和回环模型 litellm/ui-replay。Playwright 操作真实 Electron 页面。初始团队的本机模型配置和成员模型绑定为测试准备。未发送付费模型请求，未接触日用配置。

| 操作 | 观察到的结果 |
|---|---|
| 首次打开、创建同名、创建后改名 | 拒绝重复，名称不充当目录路径。[列表](picker.png) |
| 挂起回环回复，在真实 Host 任务进行中切换 | [提示任务未结束](busy.png)，未退出 |
| 回复后输入未发送文字，选择空间再取消 | [确认框](confirm.png)，仍在原空间 |
| 切换，终止测试实例并重新启动 | [新空间当前项](isolated.png)，独立 Chief ID，原空间文件、假凭据和未发送文字未进入新空间。重启保留新会话 |
| 切回原空间，归档再恢复 | 原会话、唯一回复和未发送文字恢复，未重新发送。另一个空间的 Hive Desk 文件仍在。[已归档](archived.png) |

[筛选后的检查输出](checks.txt)和[校验值](SHA256SUMS)可复核。两组构建测试通过 728 项、跳过 1 项。安装重试和回滚使用模拟 WSL，通知测试使用合成事件。Windows 交互、真实成员权限、异常断电与多次升级保留空间仍待验。首次联调暴露了旧窗口标题短暂沿用初始名称、旧 Local 3 被安装器复用的问题，已分别增加启动名称和活动入口检查。

从仓库根目录执行。需要 Python Playwright、Xvfb 和当前分支已构建的 Local 目录。输出目录用完可以删除。

```bash
app="$HOME/.local/share/hivebot-win/current"
out="$(mktemp -d)"
/usr/bin/python3 -B integrations/rakazo/spaces_test.py
node --test integrations/rakazo/spaces.test.mjs
node work/p10-product-polish/local-server/verify.mjs "$app"
python3 -B integrations/windows/navigation_test.py
python3 -B integrations/windows/navigation.py "$app"
python3 -Bu work/p10-product-polish/spaces/desktop.py "$app" "$out/spaces"
python3 -Bu work/p10-product-polish/windows-local/navigation_test.py "$app" "$out/navigation"
python3 -Bu work/p10-product-polish/usage-routes/desktop.py "$app" "$out/usage"
python3 -Bu work/p10-product-polish/local-3/desktop.py "$app" "$out/local-3"
xvfb-run -a python3 -B work/p10-product-polish/local-3/upgrade.py "$app"
python3 -B work/p10-product-polish/comparison/verify.py
(cd work/p10-product-polish/spaces && sha256sum -c SHA256SUMS)
```
