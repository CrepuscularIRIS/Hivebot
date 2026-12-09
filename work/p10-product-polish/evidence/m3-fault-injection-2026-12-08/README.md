# AC-5：四种故障的界面反馈与恢复（2026-12-08，第 9 轮）

基线：DS-Bot 0.4.7 AppImage（Linux x64，图形界面跑在 Xvfb 上）、插件 = main 348636d0 的构建、模型网关 = 本机 LiteLLM（127.0.0.1:4001，模型 glm-5.3-flash）。真正的网关全程没动：试验 home 的网关地址指向我们自己起的一个可开关转发（`scripts/gateway-proxy.mjs`），故障都做在转发上。

## 结论

| 故障 | 界面上看到什么 | 多久出现 | 怎么恢复 | 实测 |
|---|---|---|---|
| 网关停 | 红点卡片「Could not reach the model service.」，上面一条「Retried (5/5) after 8s」；Technical details：`TRANSPORT`、`connect ECONNREFUSED`。Chief 停下来等你，没有假装回答 | 发消息后约 16 秒 | 网关起来后点 **Retry**，不用重启 | 5 秒回话（手工一次 6 秒） |
| key 错 | 红点卡片「LiteLLM (local) refused this request (400).」，下一行「No connected db.」；Technical details：`INVALID_REQUEST`、HTTP 400、网关原话 | 1 秒 | 改对 key，**完全退出再打开 DS-Bot**，点 Retry | 3 秒回话（手工一次 5 秒） |
| 断网（请求没有回音） | 头像旁只有计时（「Sorting out the details… · 5m 1s」）和停止按钮；5 分钟后出现「Retried (1/5) after 1s」，接着再等，最多 5 次 | 第一行重试提示 300.6 秒 | 网络恢复后自动接上，不用点任何东西；不想等就点停止 | 6 秒自动回话（手工一次 4 秒） |
| DS-Bot 版本和装插件时不一样 | 无异常 | — | 不用处理；以 health-check 为准 | 0.4.7 装好的目录用 0.3.8 引擎启动，`RESULT: 全链健康`（无界面，一次） |

三点要说清：

- **「No connected db.」是误导。** 它是 LiteLLM 的原话：没配数据库时，对不认识的 key 就回这一句（HTTP 400）。DS-Bot 原样转述，新手看不出是 key 的问题。根子不在我们（要改得给网关配数据库或在前面加一层鉴权）；我们做的是 `scripts/model-check.sh`（一条命令说清原因）、教程第 8 步和排障表。记为 K-030。
- **断网要等 5 分钟才有第一行提示。** 上游默认模型这一路 300 秒没收到数据才判超时（`streamIdleTimeoutMs`），最多重试 5 次。把 litellm 那一项的 `streamIdleTimeoutMs` 改成 60000 后，手工实测 61.2 秒出现第一行重试提示。默认值没改：慢加载或长静默的回答会被这个时限打断重发，要不要改等你拍板（K-031）。
- **安装器不检查 DS-Bot 版本**（K-032）。实测 0.3.8 和 0.4.7 两个方向都没坏，所以不急，排在 AC-5 其余项之后。

## 新增的东西

- `scripts/model-check.sh`：直接问网关三句（连得上吗、认不认这个 key、有没有这个模型），最后真发一句话。只读；key 只从环境变量 `DSH_LITELLM_API_KEY` 读，经 curl 的标准输入配置传入，不进命令行参数、不打印。退出码 0 通、2 网关连不上、3 没有 key、4 key 不对、5 没有这个模型、6 试发失败。在真实网关上五种情况退出码依次是 0、2、3、4、5（`model-check-real-gateway.txt`）。
- `scripts/tests/model_check_test.sh`：10 条用例，用假网关（按 key 给不同回答），不碰真实网关和真实 home；`model-check-test.txt`。
- 判据脚本 `scripts/fault-injection-check.sh`（下）。
- 文档：安装器 README 第 8 步、排障表三行、组件表一行；根 README、docs-public/README 各一行；RELEASE-NOTES 一小节；KNOWN-ISSUES K-016、K-018 更新，新增 K-030 到 K-032。

## 判据脚本

`scripts/fault-injection-check.sh <试验目录> <隔离 home> <显示号> <CDP 端口> <代理端口> <截图目录>`，`F3=1` 时加做断网。前提：隔离 home 已装插件、`--base-url` 指向 `http://127.0.0.1:<代理端口>/v1`、Chief 已选模型。

| 项 | 判什么 |
|---|---|
| G0 | Chief 空下来；一切正常时回 PONG（不过就停） |
| F1a–F1f | 转发关掉后端口连接被拒；60 秒内出现新的「Could not reach the model service.」；Chief 停下来、没回答；卡片上有 Retry；恢复后点 Retry 60 秒内回 PONG |
| F2a–F2c | 带错误的 key 重启，30 秒内出现新的「refused this request」卡片，文字里认得出是 key 的问题；换回正确的 key 重启后点 Retry，60 秒内回 PONG |
| F3a–F3b（可选） | 换成不应答后，330 秒内出现「Retried (1/5)」；路由恢复后不点任何东西，2 分钟内自动回 PONG |
| 收尾 | 应用 0、转发已退出、state.lock 不在 |

界面文字按「出现次数比发消息前多」来认新反馈，所以同一个 home 可以反复跑。转发是一个 node 进程（`gateway-proxy.mjs`），状态写在控制文件里（up / down / hole / quit）——「网关停」时要把已有的长连接一起断掉，只停监听不够。

最终一次（全新 home，`fault-injection-check.txt`）：`RESULT: PASS（13 项通过）`，19:06:04 到 19:13:32，退出码 0。截图 `shots/01` 到 `04`（03、04 亲眼核对过；01、02 与手工那轮的同一画面一致）。

## 合并后回测（main=e52b039a，PR #19 的合并提交）

- `fresh-boot.sh`：exit 0，58 秒，A1.6、A2.5（Chief 出现后 260 毫秒绑上）、A5、A8 全 OK，A3 / A4 PASS，A6 无回灌（`fresh-boot-post-merge-038.txt`）。残留引擎 0。
- pytest `scripts/tests`：52 passed；`scripts/tests/model_check_test.sh`：10 条全过。本轮没有改插件和安装器的代码，所以没有重打 Windows 包、没有重跑 `verify-overlay-linux.sh`。

## 复现

```sh
T=/tmp/bot-demo-047/fi; mkdir -p $T && ln -s <0.4.7 解包目录> $T/squashfs-root
DSBOT_TRIAL=$T bash scripts/fresh-boot.sh                                   # 建出干净 home（Chief + worker）
bash scripts/dsbot-provision/provision.sh $T/home-fresh --app-dir $T/squashfs-root/resources/app \
     --state-dir $T/sa-state-fresh --base-url http://127.0.0.1:4103/v1       # 把网关地址指到代理端口
F3=1 bash work/p10-product-polish/evidence/m3-fault-injection-2026-12-08/scripts/fault-injection-check.sh \
     $T $T/home-fresh :96 9446 4103 /tmp/shots                               # 不带 F3 约 2 分钟；带 F3 约 8 分钟
bash scripts/tests/model_check_test.sh
```

## 文件

| 文件 | 内容 |
|---|---|
| `fault-injection-check.txt` | 判据脚本最终一次的完整输出 |
| `manual-watch-readouts.txt` | 手工探索时的逐秒读数（网关停、key 错、断网、`streamIdleTimeoutMs: 60000` 那一次） |
| `base-mismatch-047-home-on-038-engine.txt` | 0.4.7 装好的目录用 0.3.8 引擎启动：bundle 列表的变化、health-check 读数 |
| `model-check-real-gateway.txt` | `model-check.sh` 直接问真实网关的五种情况 |
| `model-check-test.txt` | `model_check_test.sh` 的 10 条用例 |
| `shots/`、`shots-manual/` | 截图（判据脚本 4 张；手工 3 张） |
| `scripts/` | `fault-injection-check.sh`、`fault-probe.mjs`、`gateway-proxy.mjs`、`gui-up.sh` |

## 没做的

- 断网的默认时限没改（等你拍板）；改成 2 到 3 分钟后没有在正常的长回答上验证过不会误杀。
- 安装器的版本门槛（K-032）没做；基座不符只测了无界面引擎、一次，图形界面上没试。
- 「没有 key」时首屏的样子（K-016）这轮没有重测，沿用 0.4.7 走查 N03 的记录。
- 同一 home 连续多次崩溃、SIGTERM 对照、20 个主路径单元、无界面引擎上的崩溃判据（AC-5 其余）。
- 独立审查：本会话仍然派不了。

## 写脚本时踩的坑

- 用 socat 做转发，杀掉监听进程后已经建立的连接还活着（fork 出来的子进程不受影响）：请求照样成功，判据全红。换成自己写的 node 转发，换状态时把已有连接全部断掉。
- `cd "$T" && setsid nohup … & echo $! > pid`：`cd` 和后面的命令写在同一个 `&&` 列表里会多 fork 一层，记下的 pid 立刻退出；pid 文件还写到了当前目录（写进了仓库根目录，已删）。后台进程单独成一条简单命令，pid 文件写绝对路径。
- 外层 `timeout` 把要等 330 秒的探针在 75 秒掐掉，输出为空，判成「没出现重试提示」。
- 界面文字的末尾是侧栏，错误卡片在它前面：只看最后 400 字会漏掉卡片。
- 用过多次的 home 里留着上一轮的错误卡片，按「文字出现」判会把旧卡片当成新反馈；改成按出现次数判。
- fresh-boot 刚跑完的 home 上 Chief 往往还在答上一句，这时发的话会排队；先等它空下来。
- 正在跑的 bash 脚本不能改（bash 边读边执行）；这轮又犯了两次，都靠先停掉旧的一次运行、清干净再重跑收拾。

## 更正（2026-12-08 第 11 轮）：合并后回测的 fresh-boot 跑在 DS-Bot 0.3.8 上，不是 0.4.7

`fresh-boot-post-merge-038.txt`（原文件名 `fresh-boot-post-merge-047.txt`）跑的是 **DS-Bot 0.3.8** 的引擎：用的是默认试验目录 `/tmp/dsbot-trial`，那里的 `squashfs-root` 是 0.3.8，输出里又没写版本。辨认依据：`prompt_chars=17464 tools=53`（0.4.7 是 19801 / 51）。

本轮的四种故障判据不受影响：那是图形界面脚本，界面和引擎用的是 0.4.7 的 AppRun；被测的 home 是 fresh-boot 在 0.3.8 上建好再装的。本轮没有改插件和安装器代码。0.4.7 上完整的 fresh-boot 见第 10 轮（main=037bcece）和第 11 轮（main=e6fb0872）。`fresh-boot.sh` 现在遇到非基线版本直接判失败。
