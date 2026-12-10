# PR #59 验收报告（等窗口写法返修）

- 对象：CrepuscularIRIS/Hivebot，分支 `p10-r29-review-fixes`，提交 `73480a65`（基于 main `4041309d`，就这一个提交），检出 `/tmp/bot-wt/r29c`。
- 验收人：accept-r29（经理子代理）。时间 2026-12-09 23:43 到 2026-12-10 00:22（America/New_York）。平台 Ubuntu 24.04.5 LTS、Xvfb，被测 DS-Bot 0.4.7（`/tmp/bot-demo-047`）；机器在跑 GPU 训练，load average 约 9.5。
- 读法：没写前缀的路径都相对检出 `/tmp/bot-wt/r29c`；`E/` = `work/p10-product-polish/evidence/`，`m15/` = `E/m15-wait-window-2026-12-09/`。
- 网关 key 只进了环境；跑完后在 `/tmp/r29-accept` 全目录（含各试验 home、输出）按值搜过，0 个文件含 key，本报告里也没有。

## 结论：返修

1. **12 步重跑有 4 步不过（05、06、07、10）。** 05、06、07 用归因实验确认是验收脚本 `accept.sh` 自己的排法和参数造成的，不是这份 PR 的缺陷（见第一、三节）。**10 是判据脚本的毛病**：`E/m3-fault-injection-2026-12-08/scripts/fault-injection-check.sh:76` 把探针回答的「忙→闲，用了 25.1 秒」判成「240 秒内没有空下来」。这份脚本在本 PR 里改过，README 又写着「返修后七份判据从本分支实走全部通过」。
2. **第 12 条意见只解决了一部分。** `m15/README.md:3、4、66` 仍指向「work/LOG.md 第 29 轮」，提交里没有这一节（`work/LOG.md` 最后一节是第 28 轮，第 2208 行；全文「第 29 轮」0 处）。pytest 的读数在证据目录里没有记录，唯一出处就是这一节。
3. **重写后的读数表还有两格对不上记录**：演示「18 项 OK」，记录里是 19 行 OK；干净安装的起点「22:44:39」记录里没有。
4. **返修新带进来的问题**：采样脚本会把带 token 的团队窗口地址打出来、留在临时目录里，README 却说「输出里不带调试地址」；采样和退出码 4 实走跑过的 home，接着跑崩溃恢复、空闲观感必定中止（2 次里 2 次），README 的复现顺序正好是这样排的，没提。

12 条意见：1 到 11 已解决（第 11 条的最后一项是用改头注释处理的），第 12 条部分解决。返修项见第六节 R1 到 R6。

## 一、12 步重跑

### accept.sh 核对

- 跑的确实是检出里的脚本：`REPO=/tmp/bot-wt/r29c`（accept.sh:7）、`cd "$REPO"`（:18），判据取自检出的 `scripts/` 和 `E/*/scripts/`；被测产物是 `/tmp/bot-demo-047` 的 0.4.7（:9、:13–14）。汇总头一行：`repo: 73480a65 p10-r29-review-fixes`、`dirty: 0 个文件`、`DS-Bot: 0.4.7`。
- 没有替作者改判据：脚本一行没动。accept.sh 只加了输入：`DSBOT_TRIAL`；第 04 步单独给 `HIVEBOT_REPO="$REPO"` 和 `WAIT_WINDOW_CURL=stuck-curl`（一个只答启动窗口的假 curl，accept.sh:31），用来实走退出码 4。
- accept.sh 自己有三处毛病（不是 PR 的，给写清单的人）：
  - :43 `grep -c '一致'` 把「不一致」也数进去，末行印「通过的步骤：12」，实际是 8 过 4 不过。
  - 排法：03、04 先在同一个 home-fresh 上起了两次界面又关掉，05、06 接着用这个 home，前提就不成立了（归因见第三节）。
  - :35 把成员 Bot 的名字写死成「File & shell」。名字是 Chief 每个 home 自己起的：这次是「Ops」，我另起的两个 home 是「TEAM_TOOLS」「Worker」，所以 07 的 R3 前提不成立。

### 结果表（`/tmp/r29-accept/summary.txt`、`out/<步骤>.txt`）

| 步骤 | 期望 | 实得 | 结果 | 要点 |
|---|---|---|---|---|
| 01-pytest | 0 | 0 | 过 | 241 passed in 36.65s（其中 wait_window_test.py 39 条） |
| 02-fresh-boot | 0 | 0 | 过 | RESULT: PASS on DS-Bot 0.4.7（repo 73480a65） |
| 03-startup-timing | 0 | 0 | 过 | 第一个 page 0.55 秒，团队窗口页 3.79 秒，相差 3.24 秒；收尾 app=0 engines=0 |
| 04-exit-code-4 | 4 | 4 | 过 | 启动器 stderr：「60 秒内没等到团队窗口页（调试口 9446）」，并列出调试口上现有的页 `page \| Chief — DS Bot \| http://127.0.0.1:44743/`；之后 app=0 engines=0 |
| 05-crash-recovery | 0 | **4** | **不过** | RESULT: ABORTED：「C0 FAIL worker 现在不是空闲的（侧栏在干活=false，暂停的委派 1 条）」。归因：验收排法，见下 |
| 06-idle-look | 0 | **1** | **不过** | RESULT: FAIL (1)：「L0 FAIL worker 现在不是空闲的（…暂停的委派 1 条）」。同上 |
| 07-ui-footprint | 0 | **1** | **不过** | R1 OK、R2 OK；「R3 FAIL 设置窗的 Team 页上找不到名字是「File & shell」的成员 Bot」。归因：验收参数写错名字 |
| 08-fresh-boot-fi | 0 | 0 | 过 | RESULT: PASS on DS-Bot 0.4.7 |
| 09-provision-fi | 0 | 0 | 过 | version: DS-Bot 0.4.7（验证过） |
| 10-fault-injection | 0 | **1** | **不过** | 「FAIL G0 Chief 240 秒内没有空下来（busy(thinking)->idle 25.1s）」，其余 10 项 OK（F1a–F1f、F2a–F2c、收尾），RESULT: FAIL（1 项失败，10 项通过） |
| 11-clean-install-walk | 0 | 0 | 过 | RESULT: PASS on DS-Bot 0.4.7（repo 4041309）；clone 61.32 秒、安装 35.81 秒（含构建插件）、首启到团队窗口页 3.287 秒、点模型后 10.64 秒出开场、合计 157.5 秒 |
| 12-demo | 0 | 0 | 过 | RESULT: PASS on DS-Bot 0.4.7 × 1（repo 4041309）；主路径 69.89 秒；19 行 OK |

合计 8 步一致、4 步不一致。全程 23:43:25 到 00:00:54。

### 05、06、07 的归因实验（`/tmp/r29-accept/summary-b.txt`、`out-b/`）

- **B 组（对照）**：全新的 home，fresh-boot 之后**直接**跑崩溃恢复、空闲观感、界面核对（成员 Bot 名字从崩溃恢复的输出里取，这次是「TEAM_TOOLS」）。结果三份全过：B02 rc=0（C1–C8 全 OK）、B03 rc=0（L1–L5 OK）、B04 rc=0（R1–R3 OK，下拉 5 个内置预设）。
- **C 组（照 accept.sh 的排法复现）**：另一个全新的 home，fresh-boot → 启动时序采样 → 退出码 4 实走 → 崩溃恢复。结果崩溃恢复同样在 C0 中止（rc=4，「暂停的委派 1 条」）。两次启动的日志里都有 `ds-bot: stopped auto-resuming Chief … after repeated restart interruption on turn 4` 和 worker 的同款一行：界面起来又被关掉两次之后，DS-Bot 不再自动续跑，被打断的委派挂着等人点 Continue，而这两份判据的前提是 worker 空闲、没有暂停的委派。
- 所以：05、06 不过，是因为 accept.sh 把 03、04 排在前面又共用一个 home；07 不过，是因为名字参数不对。这三份判据的脚本本身从这份检出按文档顺序跑是过的。
- 没分开测的：03 和 04 各自的贡献（只测了两个连着）；只跑 03 不跑 04 再跑 05 会怎样，没测。

### 现场清理

跑完和我自己的实验结束后核对（00:22:26）：DS-Bot 应用 0、引擎 0、调试口 944x 监听 0、代理口 4105 监听 0、我起的假应用 / 转发 / 假网关 / Xvfb :97 :98 都是 0。机器上只剩一个 Xvfb :96（进程号 1105825），我开跑前就在，不是我的，没动。原检出：跟踪文件 0 个改动，HEAD 还是 73480a65，没有新分支、新提交、推送；pytest 那一步只刷新了被忽略的 `scripts/tests/__pycache__`（这几个缓存目录在我开跑前就有，建立时间 22:26–22:35）。

## 二、改动范围：没有越界

`git diff --stat 4041309d..73480a65`：41 个文件，+945 −287，一个提交。

| 类别 | 文件 |
|---|---|
| 等窗口的库 | `scripts/lib/wait-window.sh` |
| 启动器与判据脚本 | `E/m3-crash-recovery-2026-12-08/scripts/gui-up.sh`；`E/m3-fault-injection-2026-12-08/scripts/gui-up.sh`、`fault-injection-check.sh`；`E/m2-ui-footprint-2026-12-08/scripts/gui-up.sh`、`gui-footprint-check.sh`、`ui-probe.mjs`（探针，加时限）；`E/m2-idle-look-2026-12-08/scripts/idle-look-check.sh`；`E/m1-clean-install-2026-12-09/scripts/ac1-lib.sh`、`ac1-walk.sh`；新增 `m15/scripts/startup-timing.sh` 和库的副本 `m15/scripts/wait-window.sh`（与 `scripts/lib/` 那份逐字节相同） |
| 测试 | `scripts/tests/wait_window_test.py` |
| 证据目录 | `m15/` 下的 README、SHA256SUMS、runs 8 个、shots 6 张；另外五个证据目录只改了 SHA256SUMS（因为它们下面的脚本变了） |
| 演示脚本 | `scripts/demo/demo-run.sh` |
| 产品文档 | `docs/product/ACCEPTANCE.md`、`AI-HALLUCINATION-LOG.md`、`KNOWN-ISSUES.md`，`docs-public/RELEASE-NOTES.md`，`work/p10-product-polish/PLAN.md` |

- `app/` 改动 0 个文件；`scripts/dsbot-provision/` 改动 0 个文件（Chief 的提示词和权限设置都在产品代码这一侧，没有动）。`scripts/` 下只动了 demo-run.sh、lib/wait-window.sh、tests/wait_window_test.py。
- 六个证据目录的 SHA256SUMS 我逐个 `sha256sum -c` 过：22、21、33、26、34、18 条全部 OK。
- `work/LOG.md` 不在改动里（见第 12 条）。

## 三、12 条意见核实

小实验都在检出副本 `/tmp/r29-accept/copy` 上做（复制后去掉了指向原仓库的 .git 指针，原检出没动）。实验输出：库的 `/tmp/r29-accept/exp-lib/out-new.txt`、`out-old.txt`；启动器的 `/tmp/r29-accept/exp-launch-out.txt`；退出码 4 的 `/tmp/r29-accept/exp-e4/{i,ii,iii,iv}.out`。

| # | 意见 | 结论 | 我怎么核的 | 依据 |
|---|---|---|---|---|
| 1（中） | source 库失败不停 | **已解决** | 副本里把库藏起来：三份 gui-up.sh 和空闲观感那份软链都是 rc=2、约 6 毫秒、stderr 写明「取不到 …wait-window.sh…什么都没起（退出码 2）」，home 目录没建、没有 gui.log、没有 Xvfb、没有应用。环境里有 key 时照样先查库（rc=2）。ac1-walk.sh 同样 rc=2、模拟机 home 没建；demo-run.sh 退出 4 并打 RESULT: ABORTED（见下面第 8 条备注） | gui-up.sh:18；ac1-lib.sh:41；ac1-walk.sh:47 改成 `wait_any_page … 8`，不再「一秒没等就报没有窗口页」 |
| 2（中） | REPO 写死开发机主工作区 | **已解决** | 不传 HIVEBOT_REPO 时，报错里的路径是副本自己的 `/tmp/r29-accept/copy/scripts/lib/wait-window.sh` 和 `…/copy/app/ui/.env`；传 `HIVEBOT_REPO=<另一份仓库>` 时两处都跟着走 | gui-up.sh:17；idle-look-check.sh:19；ac1-lib.sh:14；startup-timing.sh:9 |
| 3（中） | 新退出码 4 没人接 | **已解决** | 不起真应用（假的 AppRun 只挂着）：直接调启动器 rc=4、stderr 列出调试口现状；空闲观感 rc=2，「L0 FAIL: 图形界面没起来：」后面带出启动器那几行，收尾照跑（after-close app=0 engines=0），RESULT: ABORTED；界面核对 rc=1，R0 FAIL 带出同样的行，并存进 gui-up.err；故障注入 rc=4，「FAIL: 图形界面没起来（退出码 4）」，转发随之关掉（4181 监听 0、转发进程 0）。真应用那一次（第 04 步）之后 app=0 engines=0 | gui-up.sh:7–8（头注释写了 0/2/3/4）、:55–63；idle-look-check.sh:54–55；gui-footprint-check.sh:18；fault-injection-check.sh:59 |
| 4（低） | 时限只数 sleep | **已解决** | 假 curl 每次应答拖 0.4 秒、最多等 1 秒：新库 1097 毫秒返回（旧库 3699 毫秒）；最多等 2 秒：新 2400（旧 6949）。读数来自落盘的 `exp-lib/out-new.txt`、`out-old.txt` | wait-window.sh:67–71 |
| 5（低） | limit/step 不校验 | **已解决** | `1 0`、`abc`、`-1`、`1 x`、`1e3`、间隔 0.0004、端口 abc：新库都是几毫秒内 rc=2 并说明；旧库这几种都是永不超时（8 秒超时掐掉，rc=124） | wait-window.sh:59–66 |
| 6（低） | 非清单应答打 Traceback；前缀放行仿冒主机 | **已解决** | dict、`["x"]`、HTML、空应答：rc=2，没有 Traceback（旧库 rc=1 加 Traceback）；`127.0.0.1.evil.example`、`127.0.0.10:80`、`127.0.0.1@evil.example`、不带斜杠的 `127.0.0.1:34567`、localhost、webview 类型：都是 rc=1（旧库前三个是 0）；启动窗口加团队窗口页的真形状 rc=0 | wait-window.sh:36–49 |
| 7（低） | WAIT_WINDOW_CURL 与「数组写法」 | **已解决** | `WAIT_WINDOW_CURL="curl -s"`、不存在的路径、没有执行位的文件：rc=2 并说明；文档和 H-75 都改成「必须是可执行文件的路径」「改成直接调用 curl」 | wait-window.sh:18、:21–26；README.md:40；AI-HALLUCINATION-LOG.md:103 |
| 8（低） | 头注释与夹具写 data:/about:blank | **已解决** | 头注释和夹具都改成 `file:///…/squashfs-root/…`。小出入：夹具写的是 `resources/app/dist/index.html`，产物里没有 dist 目录，实测地址开头是 `resources/app/sr…`；不影响判断 | wait-window.sh:4–5；wait_window_test.py:31–33 |
| 9（低） | 测试盲区 | **已解决** | 假 curl 记下请求的地址并被断言；真实 curl 那一支起了进程内 HTTP 服务；有「先启动窗口、后团队窗口页」和「调试口晚开」的转换用例；临时文件走 tmp_path；三份启动器和 ac1-walk 有缺库的实跑用例；静态检查要求真的调用、结果有人看、不许 `\|\| true`、不许再写宽条件，demo-run.sh 每次 launch 之后两行内必须等窗口。demo-run.sh 的两处 `grep -q '"page"'` 和 `sleep 6` 都换掉了。全仓 *.sh/*.py/*.mjs 里旧的宽条件只剩注释 | wait_window_test.py:40–50、:85、:133–141、:207–231、:258–311；demo-run.sh:137–151 |
| 10（低） | R3 死赋值、goto_team 失败还往下找 | **已解决** | 文件里已经没有 `ROW=`；goto_team 失败就走「R3 FAIL: 设置窗里没有打开 Team 页」并跳过后面 | gui-footprint-check.sh:48–73 |
| 11（低） | R3 另外四处 | **已解决**（最后一项是改注释） | 三处求值先看探针退出码，页面出错报「读 … 时页面出错」；名字经 JSON 字面量带入（`const want = $WANT`）；头注释写明 1320×860、横向 300–720、「名字（Team 页那一行的第一行）」。**通过条件没变**（有「Creator mode」且没有 dsh-superagent），仍然不数 5 项；作者把头注释从「选项只有 5 个」改成「选项里没有插件的预设（…逐项打在输出里）」，让说法和判据一致。要不要真数 5 项，由你定 | gui-footprint-check.sh:5、:7–8、:54–69 |
| 12（低） | 文档与证据不符 | **部分解决** | 已改：「首启加安装 30.15 秒」改成安装 30.01 秒；起止时刻整表重写；K-053 不再说 ac1 那段不连探针；README:96 说清哪些探针按地址挑页、ui-probe.mjs 的规则没改（我对照了 mp-hands.mjs:18、crash-probe.mjs:26、fault-probe.mjs:20、ui-probe.mjs:14、cdp.mjs:27，说法属实）；故障注入的错 key 改经环境变量传，第 10 步的 F2a–F2c 在环境里有真 key 的情况下照常通过。**没改**：「work/LOG.md 第 29 轮」在提交里仍然不存在，README.md:3、4、66 和 AI-HALLUCINATION-LOG.md:102–112（H-74 到 H-84 的出处栏）都还指着它；读数表新错两格（见第四节） | README.md:64–66；fault-injection-check.sh:55–59、:104–106 |

## 四、读数核对（m15/README.md:56–66 对 runs/*.txt）

| README 这一格 | 记录 | 结果 |
|---|---|---|
| 启动时序：0.29 / 2.56 / 相差 2.27 秒，rc=0；23:17:22 到 23:17:30 | startup-timing.txt | 对上 |
| 退出码 4：rc=4，stderr 列出 `page \| Chief — DS Bot \| http://127.0.0.1:43463/`，app-after=0 engines-after=0 lock=0；22:38:29 到 22:39:32 | exit-code-4.txt | 对上 |
| 故障注入：11 项 OK，PASS，rc=0；16.1 秒、Retry 9 秒、错 key 1.0 秒、换回 3 秒；22:59:55 到 23:01:51 | fault-injection.txt | 对上（OK 行 11 条） |
| 空闲观感：L1 到 L5 OK，PASS，rc=0；23:14:56 到 23:16:26 | idle-look.txt | 对上（L4 是观察项，本来就不打 OK） |
| 界面三处：R1、R2、R3 OK，PASS，rc=0；23:18:48 到 23:19:40 | ui-footprint.txt | 对上 |
| 崩溃恢复：C1 到 C8 全 OK，PASS，rc=0；22:42:08 到 22:44:37 | crash-recovery.txt | 对上（12 行 OK，0 行 FAIL） |
| 干净安装：PASS，rc=0；clone 66.71、安装 30.01、首启到团队窗口页 3.260、出开场 10.20、合计 151.9；22:44:39 到 22:47:12 | clean-install-walk.txt | 秒数和终点对上；**起点 22:44:39 记录里没有**（记录没有 start 行；由第一行 22:45:47、T+66.72 反推约 22:44:40，差 1 秒多） |
| 演示：**18 项 OK**，PASS × 1，rc=0；主路径 57.29 秒；22:47:12 到 22:50:45 | demo.txt | **OK 行是 19 条，不是 18**（第 19 条是汇总行「这一遍通过」）；主路径和终点对上；起点 22:47:12 记录里没有字面，由 22:48:15、T+63.05 反推一致。我重跑的 demo.txt 也是 19 行 OK |
| pytest：「见 work/LOG.md 第 29 轮」；时刻和记录都是「—」 | 没有 | **证据目录里没有这次 pytest 的记录**；指的那一节在提交里不存在。我重跑：241 passed |

「为什么要改」那张小表（0.29 / 0.59 / 2.56 / 3.79 秒）和 startup-timing.txt 一致。

## 五、截图核对（都用 read_image 打开看过）

| 文件 | 画面 | 相符 |
|---|---|---|
| 检出 `m15/shots/03-bot-preset-dropdown.png` | 设置窗 Team 页「File & shell」详情，Agent preset 下拉展开，5 项：DS Bot default (Standard)、Standard mode、PTC mode、Minimal mode、Creator mode | 相符 |
| 检出 `m15/shots/fi-01-gateway-down.png` | Chief 会话：「Retried (5/5) after 8s」，红点「Could not reach the model service.」，Retry 和 Technical details | 相符 |
| 检出 `m15/shots/fi-03-wrong-key.png` | 「LiteLLM (local) refused this request (400). No connected db.」，Retry | 相符 |
| 我重跑 `/tmp/r29-accept/shots/fi/01-gateway-down.png`、`03-wrong-key.png` | 同上两种画面（Retried (5/5) after 9s） | 相符 |
| `/tmp/r29-accept/shots/foot/03-bot-preset-dropdown.png`、`shots/crash/04-recovered.png` | **accept.sh 这一趟没有产出**：07 在 R3 前提上就停了，05 在 C0 中止，没走到截图那一步 | 不适用 |
| 我归因实验 B 组 `shots-b/foot/03-bot-preset-dropdown.png` | 同样的下拉，Bot 名字是 TEAM_TOOLS | 相符 |
| 我归因实验 B 组 `shots-b/crash/04-recovered.png` | Chief 会话里委派 #W2，worker 回报「sleep 45 跑完、crash-….txt 已创建，内容是 done」，即恢复后的画面 | 相符 |

## 六、问题清单

### 返修项

- **R1（中，第 10 步不过的原因）** `E/m3-fault-injection-2026-12-08/scripts/fault-injection-check.sh:76`：`case "$I" in idle*)` 只认探针三种回答里的一种。探针 `fault-probe.mjs:9、:60` 的 wait-idle 会答 `idle <秒>`、`busy(…)->idle <秒>`、`timeout`；Chief 一开始还在答上一句时落到第二种，就被判「240 秒内没有空下来」。我这一趟：25.1 秒后空下来，随后的对照 3 秒回 PONG，其余 10 项都过，却报 FAIL。这一行不是本 PR 改的，但脚本改过、README 说它通过。改法：把 `busy*->idle*` 也当「空下来了」，或让探针只回 idle。
- **R2（第 12 条没改完）** `m15/README.md:3、:4、:66`、`docs/product/AI-HALLUCINATION-LOG.md:102–112`：「work/LOG.md 第 29 轮」在提交 73480a65 里不存在（`work/LOG.md` 到第 28 轮，最后一个标题在第 2208 行）。要么把这一节放进本 PR，要么改指实际存在的东西；pytest 的读数在 `runs/` 里留一份原样输出。
- **R3（读数表）** `m15/README.md:65`「18 项 OK」→ 记录是 19 行；`:64` 起点「22:44:39」→ `runs/clean-install-walk.txt` 里没有这一行（记录补一行 start，或改成能对上的数）。
- **R4（返修带进来的）** `m15/scripts/startup-timing.sh:29`（打印每页的 url）、`:52`（截到 60 字，正好留下完整的 token）：团队窗口页的地址带 `?token=…`，脚本的输出里有它。README.md:52 却写「输出里不带调试地址（带 token 的地址不进证据）」。入库的 `runs/startup-timing.txt` 是手工涂成 `<redacted>` 的；脚本自己不涂。`:17` 的 `mktemp -d` 也不清，每次留一个带 token 的 samples 文件在 /tmp（我两次运行留下的两个已删）。改法：脚本里把查询串去掉再打印，收尾删临时目录，README 那句改成实话。提醒：`/tmp/r29-accept/out/03-startup-timing.txt`、`out-b/C02-startup-timing.txt` 里各有一行带 token 的地址，不要原样入库。
- **R5（返修带进来的，用法）** `m15/README.md:112–116` 的复现顺序是「采样 → 启动器 → 崩溃恢复 → 空闲观感 → 界面核对」共用同一个 home。实测：采样加退出码 4 实走之后，同一个 home 上崩溃恢复必在 C0 中止（accept.sh 的 05 和我的 C 组，2 次里 2 次）；fresh-boot 之后直接跑则通过（B 组）。至少要在 README 的「复现」「前提」和 `startup-timing.sh` 的头注释里写明：这两样跑过的 home 要重跑 fresh-boot 才能再跑别的判据。（只跑采样、不跑退出码 4 会不会也这样，我没测。）
- **R6（文档和代码不一致）** `docs-public/RELEASE-NOTES.md:7`、`docs/product/KNOWN-ISSUES.md:24`（K-053）还写「地址以 `http://127.0.0.1` 开头」；代码现在要求主机就是 127.0.0.1（`scripts/lib/wait-window.sh:36`），`docs/product/ACCEPTANCE.md` 和库的头注释已经改成「主机是 127.0.0.1」。

### 低优先级和顺带看到的（可并进这次，也可另记）

- `m15/README.md:8`「找不到它就退出 2」对演示脚本不准：`scripts/demo/demo-run.sh:77` 经 ac1-lib.sh 退出后，被 verdict.sh 的 EXIT trap 变成「RESULT: ABORTED」、退出码 4（我实跑；什么都没起，不会当通过，但不是 2）。demo-run.sh:7 的头注释把「前提不成立」记成 2。
- 调用方的头注释还是没列退出码：`idle-look-check.sh`（中止时是 2）、`gui-footprint-check.sh`、`startup-timing.sh`。新加的 `fault-injection-check.sh:59` 退出 4 时没有 RESULT 行，和 `:25`「最后一行 RESULT…退出码同」不符。
- `E/m1-clean-install-2026-12-09/scripts/ac1-walk.sh:13` 不带 key 时实际退出 1（`${VAR:?}` 的默认行为），头注释 `:8` 写的是 3。不是本 PR 改的行。
- `fault-injection-check.sh:27` home 目录不存在时 `H` 变成空串还接着往下跑（我做退出码 4 实验时目录没先建，撞到的）。不是本 PR 改的行。
- 测试夹具的启动窗口路径 `resources/app/dist/index.html` 在产物里不存在（实际开头 `resources/app/sr…`）。不影响判断。
- 范围之外：仓库里还有 19 处脚本把 `/home/lingxufeng/bot` 写死（`scripts/demo-launch.mjs:12`、`E/m2-ui-footprint-2026-12-08/scripts/health-check-two-engines.sh:4`、m3-startup-convergence / m8 / m10 / m11 下的若干）。不在这次的 12 条里。

### 给写验收清单的人（不是 PR 的返修项）

- accept.sh:43 的计数把「不一致」算成「一致」。
- 03、04 不该排在 05、06 前面共用一个 home；07 的成员 Bot 名字不能写死。

## 七、没核对的部分

- 作者那次实走本身（22:38 到 23:19）没法重放，只核对了它的记录、清单和截图；`shots/fi-02-gateway-back-retry.png`、`demo-result-1.png`、`demo-after-uninstall-1.png`、两张 old-plugin 截图我没打开。
- 带断网（F3）的故障注入没跑（accept.sh 不带 F3，README 也说这次没重跑）。
- Windows 真机、0.4.9、真 FUSE 机器：都没跑。这台机器没有 FUSE，ac1-walk 和 demo 走的都是解包那一条；「直接运行 AppImage」那条路（ac1-walk.sh:47–50、:72 的说法）只是读了代码，没有实走。
- 第 11 条里「名字带引号、反斜杠」「页面出错」两条分支只读了代码，没有在真界面上造出来试。
- 第 9 条新测试的质量只看了代码和 241 条全过，没有做变异（故意改坏库看测试红不红）。
- awk 在非 C 区域设置下输出小数点的行为没试（这台机器只有 C.UTF-8）。
- 原始审查报告全文我没看到，12 条的原文以任务里给的要点为准。

## 八、留下的东西（都在 /tmp/r29-accept，共 4.1G）

- 验收：`summary.txt`、`out/`、`run.out`、`shots/`；归因实验：`summary-b.txt`、`out-b/`、`shots-b/`、`shots-c/`。
- 小实验：`exp-lib/`（lib-exp.sh、out-new.txt、out-old.txt）、`exp-launch.sh` 与 `exp-launch-out.txt`、`exp-e4.sh` 与 `exp-e4/`；检出副本 `copy/`。
- 试验目录 `trial/`、`trial-fi/`、`trial-b/`、`trial-c/`、`ac1-run/`、`demo-run/`（各带解包的 squashfs-root 副本，占大头）。
