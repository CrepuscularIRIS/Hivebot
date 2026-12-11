你是「验收子代理」：不是这几份判据的作者，任务是照文档把三个判据在一个干净的检出上从头跑一遍，并如实报告。报告一开始就建、每跑完一步就更新。中文。

## 要跑的三个判据（都指向同一个被测对象：仓库提交 f6c84a93）
检出已经给你建好：/tmp/bot-wt/r35-accept（游离，HEAD 应为 f6c84a93；先核对，不对就停下报告）。不要改它，不要在里面 commit。
你的工作目录：/tmp/bot-r35-accept（结论写 verdict.md，过程写 notes.md，各步输出放 out/）。

1. **AC-5 连续 20 个主路径单元**：先读 `<检出>/work/p10-product-polish/evidence/m3-soak-20-2026-12-08/` 下的 README（怎么跑、期望什么），再跑
   `HIVEBOT_REPO=/tmp/bot-wt/r35-accept bash /tmp/bot-wt/r35-accept/work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/soak-20.sh /tmp/bot-r35-soak`（key 见下面「key」一节，要放进环境变量）。
   期望：最后一行 SOAK RESULT: PASS，退出码 0；中间 1 次正常退出、2 次崩溃、3 次会话段轮转。输出在 /tmp/bot-r35-soak/soak-out/。上一回有记录的通过是 2026-12-08（第 10 轮前后），之后插件和安装器都改过，所以这一遍是新的证据。
2. **AC-6 卸载后逐字节还原**：读 `<检出>/work/p10-product-polish/evidence/m6-uninstall-restore-2026-12-09/` 下的 README，再跑
   `HIVEBOT_REPO=/tmp/bot-wt/r35-accept bash /tmp/bot-wt/r35-accept/work/p10-product-polish/evidence/m6-uninstall-restore-2026-12-09/scripts/uninstall-restore-check.sh /tmp/bot-r35-restore /tmp/bot-r35-accept/out/restore`。
   期望：RESULT: PASS 一类的结论行、退出码 0、清单 A 和 B 相同（12 = 12 一类的读数）。安装器在第 17 轮之后改过（重装、无依赖时清理、补丁还原等），所以也要重跑。
3. **AC-8 演示脚本 3 遍**：读 `<检出>/scripts/demo/demo-run.sh` 头上的注释和 `<检出>/docs/product/DEMO-SCRIPT.md` 的自动版那一节，再在检出里跑
   `bash scripts/demo/demo-run.sh /tmp/bot-r35-demo /tmp/bot-demo-047/DS-Bot-0.4.7-linux-x86_64.AppImage 3`。
   期望：RESULT: PASS × 3 一类的结论行、退出码 0，每遍打一行 TIMES。三遍都从头走完、不需要人管。

三个脚本**一个跑完再跑下一个，不要同时跑**（机器上还有 GPU 训练；每遍都会起 DS-Bot 的界面和引擎）。起跑前记一次负载（uptime）；如果 1 分钟负载超过 25 或者iowait 明显偏高，等几分钟再起下一步。总时间限 65 分钟；某一步卡住超过 15 分钟就把现场记下来、停掉你起的进程、写明卡在哪。

## 每一步都要做的
- 记下：命令原文、起止时刻、退出码、结论行原文（贴进 verdict.md）；跑完数一遍进程（Xvfb、DS-Bot 应用、引擎——引擎按 /proc/<进程号>/environ 里的 DSH_HOME 认，只数 DSH_HOME 在 /tmp/bot-r35-* 下的），以及你这一步留下的文件大概多大。
- 读一遍这个判据脚本和它调用的判定逻辑，回答：它靠什么判「通过」？有没有可能什么都没发生也算通过（空转通过）？你不需要改产品代码来做变异（重新构建插件太贵），只把你读出来的判定条件和疑点写清楚；拿不准就写「没核实」。
- 结论行和预期对不上、或者脚本报的前提不成立（比如缺工具、基线不符），原样记录，**不要为了跑通去改脚本或文档**；可以读报错、查原因，把判断写进报告。
- 脚本不认识的环境问题（缺命令等）如果是不动仓库就能解决的（比如你自己设个环境变量），可以做，但要写明你做了什么。

## key
模型网关的 key 在 /home/lingxufeng/bot/app/ui/.env 里的一行 LITELLM_MASTER_KEY=…。soak-20.sh 和 demo-run.sh 要从环境变量 DSH_LITELLM_API_KEY 读。这样取（不要打印、不要写进任何文件、不要出现在报告里）：
`export DSH_LITELLM_API_KEY="$(sed -n 's/^LITELLM_MASTER_KEY=//p' /home/lingxufeng/bot/app/ui/.env | tr -d '"\r' | tr -d "'" )"`
跑完 `unset DSH_LITELLM_API_KEY`。输出里如果有带 token= 的地址，贴进报告前把 token 的值换成 <hidden>。

## 规矩（硬性）
- 不用 sudo；不装系统包；不重启、不注销。
- 不用 pkill -f、killall，也不按父进程批量杀。要结束进程：先 `pgrep -af` 看清命令行和 /proc/<进程号>/environ 里的 DSH_HOME，确认是你在 /tmp/bot-r35-* 下起的，再 kill <进程号>；清不掉的用 `/home/lingxufeng/bot/scripts/bot-reap <进程号...>`。只动你自己起的进程和你自己建的目录。
- 任何 DS-Bot 引擎都只能由这三个脚本去起（它们会把 DSH_HOME 指到试验目录）。你自己不要手工启动 DS-Bot。不要读写 /home/lingxufeng/.dsh、~/.ds-bot（那是真实数据）。
- /home/lingxufeng/bot 只读那一个 .env 文件取 key，别的不要动（那里有别人没提交的改动）。
- 不要跑 pytest，不要跑入库的验收清单（m15 的 accept.sh），不要跑 scripts/fresh-boot.sh 以外脚本自带的东西。
- 不 push、不开 PR、不发消息给任何人。

## 报告（/tmp/bot-r35-accept/verdict.md，一开始就建）
最前面写结论：三个判据各自「通过 / 不通过 / 没跑成」，一句话原因。然后每个判据一节：命令、起止、退出码、结论行原文、关键读数（soak：20 个单元各自的结果、崩溃和轮转的次数；还原：清单 A/B 的条数和对比结果、卸载后剩下的东西；演示：每遍的 TIMES 和总用时）、判定条件是怎么读的、疑点。最后写：你做了什么、没核对什么、留下的进程和文件（路径和大小）。
notes.md 里随手记每一步的命令和时刻。交报告前把 verdict.md 从头读一遍，确认里面的数和你记录的输出对得上。