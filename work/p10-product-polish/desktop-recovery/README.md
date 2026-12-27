# 重复启动与 GPU 崩溃恢复

Local 3 集成分支 · 2026-12-27 · [打开](opened.png) · [自动恢复](recovered.png) · [图形诊断](graphics.png) · [再启动](reopened.png) · [实走日志](run.txt)

## 使用和恢复

1. 在 [Windows 试用包](../windows-local/START-HERE.md)安装同版应用。先退出旧应用，解压到新目录，双击 Install-Hivebot.cmd 完成更新。小窗口最小化后再用原入口，运行中的同一配置会恢复原窗口。Start 在已建团队时打开团队，单独的 Preview 打开预览。两种配置不会互相唤醒。
2. 如果同一配置正在退出，启动器最多等待约 15 秒，取得安装锁后启动。运行中更新、换密钥和回滚会被拒绝。请保存工作，在应用中完整退出，等待原启动窗口结束后重试。不必删除锁文件或配置。
3. GPU 反复异常时，点击左上角空间名。若显示「图形恢复」，当前空间已切换为软件渲染。软件渲染可能较慢。检查 WSLg 与显卡驱动，更新系统内核或安装新构建后会重新尝试硬件加速。仍然退出时运行 Doctor.cmd，按[回滚说明](../windows-local/START-HERE.md)恢复之前的应用，保留团队资料。诊断不会自动上传。

## 实验与结论

Ubuntu 24.04.5 x64，Z790 EAGLE AX、i9-14900K，DS-Bot 0.4.15、DSH 0.3.0-rc.5、Electron 44.7.0、Node 24.24.0，保留 Pstack。启动使用临时预览配置，测试脚本给唯一的 Chief 指定本地 litellm/ui-replay 和合成草稿。使用私有 Xvfb、Fluxbox、真实 Electron 与 Host。没有调用外部模型。

- [Rakazo fcdef28 的图形保护](https://github.com/elie222/rakazo/blob/fcdef2835cbf3aa2481590c3e8e07edf5df28f21/apps/desktop/src/main/system/gpu-fallback.ts)记录 15 秒内的三次异常，下一次启动禁用硬件加速。首次按这个条件实测，Chromium 第三次直接中止了主进程，只有两次 Electron 通知，未形成记录。见[失败日志摘录](before.txt)。
- Hivebot [图形保护](../../../integrations/rakazo/desktop-recovery.mjs)在正常事件路径记录三次异常。另由[启动器](../../../integrations/rakazo/wish/live.py)识别当前主进程报告的 GPU 致命诊断和 SIGTRAP 或 SIGABRT，同时满足才在一秒后自动重试一次。带文件、深链等操作参数的启动不重放。临时显示内按进程祖先、可执行路径、参数与 pidfd 限定，分别终止三个真实 GPU 子进程。恢复后检查草稿、软件渲染和第二次启动的 Chief ID。没有直接操作物理显卡。
- [启动协调](../../../integrations/windows/wake.py)仅通过本机私有目录中的 Unix 套接字请求显示窗口，不传命令、链接或凭据。DS-Bot 提供原生窗口恢复。实测最小化后重开，X11 窗口和 Electron 进程均未改变。拒绝了运行中的更新、回滚和换密钥。系统安装脚本保留单实例锁，与 [Rakazo 的桌面退出处理](https://github.com/elie222/rakazo/blob/fcdef2835cbf3aa2481590c3e8e07edf5df28f21/apps/desktop/src/main/windows/second-instance.ts)分别实现。
- [19 个测试](tests.txt)包含本轮新增 10 个。覆盖超时、构建和内核变化、错误进程、非 GPU 故障、非私有目录、锁交接等。[安装模拟](upgrade.txt)保留更新失败重试与回滚反例。[构建及安装源读数](checks.txt)列出测试和包哈希。

本次模拟 WSLg 目录条件，使用临时安装目录和已构建应用，显式启用仅测试使用的调试端口。未验证 Windows 11 原生显卡驱动、WSLg 最小化和任务栏、物理断电、未落盘附件或更新期间系统关机。异常日志格式变化时不会猜测并自动重试。私有套接字路径超过 106 字节时不会启用窗口唤回，完整退出后可重新启动。授权、Computer Use 和模型权限保持原配置。

## 复现

使用独立 Linux 测试机和可信的受管构建。遵循[隔离环境](../quiet-replay/README.md)和[依赖说明](../soak/README.md)，另需 xdotool、Fluxbox、bubblewrap 和可用的用户命名空间。只允许在守卫脚本创建的临时显示和 HOME 中执行故障注入。

```bash
set -eu
p=work/p10-product-polish
app="$HOME/.local/share/hivebot-win/current"
out=$(mktemp -d)
node --test integrations/rakazo/desktop-recovery.test.mjs integrations/rakazo/spaces.test.mjs
/usr/bin/python3 -B integrations/windows/wake_test.py -v
/usr/bin/python3 -B integrations/rakazo/spaces_test.py -v
bash "$p/quiet-replay/run.sh" python -uB "$p/local-3/upgrade.py" "$app"
bash "$p/quiet-replay/run.sh" python -uB "$p/desktop-recovery/desktop.py" "$app" "$out/ui"
(cd "$p/desktop-recovery" && sha256sum -c SHA256SUMS)
```
