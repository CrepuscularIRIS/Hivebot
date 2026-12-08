# M1 · 无界面起引擎适配 DS-Bot 0.4.x（2026-12-08，goal 第 1 轮）

基线：DS-Bot 0.4.7（AppImage sha256 9b6162a6e42b150586f9bb9537b7c0f0032bf5f5a753b024ce98cbf4f343cef0，解包在 /tmp/bot-demo-047/squashfs-root；内嵌 node v24.21.0、pnpm 11.7.0）；模型网关 127.0.0.1:4001，模型 glm-5.3-flash；Linux x64。

## 问题
DS-Bot 0.4.x 的 src/host.mjs 起来后只在 IPC 里报地址（{type:'ready', url}），不再往日志打印「dsh web: …」；固定端口是桌面壳写进 host-port.json 的。靠日志行取地址的三个脚本（fresh-boot.sh、verify-overlay-linux.sh、health-check.sh）在 0.4.7 上都拿不到端口。裸起 host.mjs 同样拿不到，还容易把数据写进别的目录（走查 F09、2026-12-08 事故）。

## 改动
- scripts/engine-host.mjs（新增）：按 DS-Bot 桌面壳的方式（src/main.mjs newHost、host-process.mjs）拉 host.mjs。DSH_HOME=<home>/.ds-bot、cwd=<DSH_HOME>/profiles/ds-bot、HOME=<home> 三样由它定，--home 必填。就绪时把带 token 的地址写进 --url-file（0600），stdout 只打端口。SIGTERM / SIGINT 等同用户退出应用。
- scripts/lib/headless-engine.sh（新增）：engine_start / engine_wait / engine_alive / engine_stop / engine_stop_all。stop 先 TERM，15 秒不退再杀进程组。
- scripts/fresh-boot.sh、scripts/win-package/verify-overlay-linux.sh 改用上面的库；不再 cd 到 app 目录；输出里不再出现带 token 的地址。
- scripts/health-check.sh 第一个端口候选从「engine.sh url」改为读 <试验目录>/engine.url。
- scripts/tests/headless-engine_test.sh（新增）：契约测试，设了 DSBOT_APP_DIR 会起一次真引擎。
- scripts/dsbot-provision/README.md：开发验收、环境地雷两处补上入口。

## 结果
| 命令（DSBOT_TRIAL=/tmp/bot-demo-047） | 结果 |
| --- | --- |
| bash scripts/fresh-boot.sh | exit 0，77 秒；A2、A2.5、A2.7 OK，evidence A3=PASS A4-worker=PASS A4-chief=PASS（fresh-boot-047.txt） |
| bash scripts/win-package/verify-overlay-linux.sh | exit 0，86 秒；W3 OK，masterId=Chief（verify-overlay-047.txt） |
| bash scripts/fresh-boot.sh --ui ×2 | 都 exit 0；第二次经 PIDFILE 停掉了第一次留下的引擎（ui-mode-047-run1.txt、ui-mode-047-run2.txt） |
| scripts/health-check.sh（--ui 起引擎后立刻查） | 四段都读到了，报「绑定漂移」，见下方新发现（health-check-after-ui-boot-047.txt） |
| DSBOT_APP_DIR=… bash scripts/tests/headless-engine_test.sh | pass=17 fail=0，15 秒（contract-test-047.txt）；不带 DSBOT_APP_DIR 时 pass=11 fail=0 |
| python3 -m pytest -q scripts/tests | 40 passed |
| scripts/dsbot-provision/tests/patch-merge-fixtures.sh | pass=105 fail=0 |

跑完后的现场：引擎进程 0、地址文件 0、state.lock 0。

## 测量
- 就绪：全新空 home 2 到 4 秒写出地址文件。
- 退出：给 launcher 发 TERM 后 11 秒退出，引擎退出码 0，state.lock 由引擎自己清掉。

## 诊断：为什么不是「发 shutdown 就退」
实测给引擎发 IPC {type:'shutdown'} 后 12 秒：web 端口已关、没有子进程和连接、state.lock 已清，但进程还活着（主线程停在事件循环里，有句柄没收）。直接给引擎进程发 SIGTERM：1 秒内退出，退出码 0。上游桌面壳自己的 stop() 也是「发 shutdown → 等 10 秒 → SIGTERM → 等 5 秒 → SIGKILL」，launcher 照这个做。

## 新发现（已记进 PLAN §6）
- 引擎起来后最长 60 秒插件没绑到 Chief：health-check 在 --ui 起引擎后立刻查，orchestrator.masterId 还是插件自己的 id，报 bind=DRIFTED；fresh-boot 的 A2.5 要轮询才等到 masterId=Chief。现有实现靠 60 秒巡检收敛。
