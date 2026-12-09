# m12 · 故障注入判据接到判定库（第 26 轮，2026-12-09）

**一句话结论。** 三种模型故障（网关停、key 错、断网）在 DS-Bot 0.4.7 图形界面上的反馈与恢复，现在由仓库里的 `scripts/fault-injection.sh` 判定，接在判定库上：前提不成立时退出码非零、不打出通过；空的隔离 home 也能直接跑。带断网的整遍 13 项全过。

平台与基线：Ubuntu 24.04.5 LTS、Xvfb 上的 DS-Bot 0.4.7（repo b985da9b + 本轮改动）、本机 LiteLLM 网关 127.0.0.1:4001 经转发 127.0.0.1:4031。

## 为什么做

上一版判据（`../m3-fault-injection-2026-12-08/scripts/fault-injection-check.sh`）是 K-046 里「还没接入判定库的七份」之一：参数不校验（`$1`、`$2` 在 `set -u` 下的 `$( )` 里展开，空值照样往下跑）、缺 key 时自己 exit 1 而没有统一的 RESULT 行、必须先手工用 `fresh-boot.sh` 造一个已接入的 home。第 25 轮我在 0.4.9 上评估时因为这个前提没备好，整份判据没跑成。

## 改了什么

- 新增 `scripts/fault-injection.sh`：用法 `<试验目录> <隔离 home 绝对路径> [调试端口]`。参数、工具、key 逐项校验，前提不成立走 `v_refuse`（退出码 2 / 3，最后一行 `RESULT: REFUSED on DS-Bot <版本>（repo …；试验目录 …）`）；中途做不下去走 `v_abort`（退出码 4）；收尾登记一次（`verdict_cleanup`），中止时界面、引擎、转发、Xvfb 都会清掉。
- 空的隔离 home：先让桌面壳自己首启一次（真实用户就是这样来的——它建出 profile 骨架和团队工作区），完全退出后装插件（`--base-url` 指向转发），再启动并用 `update-bot` 给 Chief 选模型。已经有安装记录的 home 直接用。
- 显示号从 :91 起找空位、调试端口找空闲的；转发固定 127.0.0.1:4031（可改的环境变量 `GATEWAY`、`F3` 与旧判据相同）。
- `close_app` 等应用和引擎都退净；没退净就中止（带着一个在跑的引擎去装插件，安装器的守卫会拒绝——那是对的）。
- 探针 `fault-probe.mjs` 加两条命令：`pick-model <模型名> <毫秒>`（等 Chief 出现并给它选模型）、`has-model`。调试信息走 stderr，stdout 只有会话 id。
- 旧判据原样留着当历史，头注释加一句指向新脚本。

## 读数（`runs/same-home-with-offline.txt`，16:27:16–16:34:44，整遍 448 秒）

| 判据 | 读数 |
|---|---|
| G0 对照 | Chief 空闲 1.0 秒；PONG 6 秒 |
| F1 网关停 | 转发端口连接被拒；17.1 秒出现「Could not reach the model service.」；Chief 停下没有假装回答；卡片上有 Retry；恢复后点 Retry 5 秒回 PONG |
| F2 key 错 | 0.0 秒出现「LiteLLM (local) refused this request (400). No connected db.」；换回正确的 key 重启后点 Retry 3 秒回 PONG |
| F3 断网 | 300.6 秒才出现「Retried (1/5)」；路由恢复后不点任何东西 4 秒自动回 PONG |
| 收尾 | 应用 0、引擎 0、转发已退出、state.lock 不在 |

`RESULT: PASS on DS-Bot 0.4.7（repo b985da9b；试验目录 /tmp/dsbot-trial）`，退出码 0，13 项通过、0 项失败。

同一个 home 不带 F3 再跑一遍（`runs/same-home-gateway-key.txt`）：11 项通过，退出码 0。

## 第一遍没过的原因（我的判据写错）

`runs/fresh-home-gateway-key.txt`：空的隔离 home 首启、装插件、选模型都走通了，但 G0 判了 FAIL——`wait-idle` 的正常输出有两种：`idle <秒>`（本来就空）和 `busy(…)->idle <秒>`（等了一会儿才空）；我的 `case` 只认第一种。改了匹配，加了一条单测（两种输出都要认、`timeout` 不认）。那一遍其余 10 项全过、收尾干净。

## 顺带查实的两件事

- **等团队窗口页不能用「调试口列表里出现 127.0.0.1」当条件**：列表里每一项的 `webSocketDebuggerUrl` 都是 `ws://127.0.0.1:…`，启动窗口（`file:///…start.html`）一出现就命中了。我第一版就是这样，接着探针连到了启动窗口上，一路 `ERR no page`。现在只认「类型是 page、地址以 `http://127.0.0.1` 开头」。旧判据和崩溃恢复判据的 `gui-up.sh` 用的是同一个宽条件，它们没出事是因为后面还多等了 3 秒，并且探针自己挑页（按 url 过滤 `^http://127\.0\.0\.1`）。
- **网关停时 Chief 先重试 5 次（约 8–9 秒）才出卡片**：截图里是「Retried (5/5) after 8s」+「Could not reach the model service.」。断网时是 5 分钟一次（K-031），截图 `fi-04-offline.png` 底部是「Working out a plan… 5m 0s」。

## 没做的

- 没有 second person 复核（K-014）。
- 没在真实显示器、真 FUSE 的机器上跑；没在 0.4.9 上跑（基线仍是 0.4.7）。

## 文件

| 文件 | 内容 |
|---|---|
| `runs/fresh-home-gateway-key.txt` | 空 home 的第一遍（G0 判据写错，FAIL (1)） |
| `runs/same-home-gateway-key.txt` | 同一个 home 第二遍（11 项通过） |
| `runs/same-home-with-offline.txt` | 同一个 home 带 F3（13 项通过） |
| `shots/fi-01-gateway-down.png` … `fi-04-offline.png` | 四张整屏截图（1320×860），逐张打开看过，画面里没有 key |
| `scripts/run-fault-injection.sh` | 这一遍的驱动脚本（取 key、调用 `scripts/fault-injection.sh`） |
| `SHA256SUMS` | 清单（在 本目录 `sha256sum -c`） |

## 复现

```sh
# key 只进进程环境：放进 DSH_LITELLM_API_KEY，或让 DSBOT_KEYFILE 指向含 LITELLM_MASTER_KEY 的文件
F3=1 DSH_LITELLM_API_KEY=… bash scripts/fault-injection.sh /tmp/dsbot-trial /tmp/某隔离home
```

`/tmp/dsbot-trial` 里要有 DS-Bot 0.4.7 的解包目录（`<AppImage> --appimage-extract` 后放成 `squashfs-root`）。不带 F3 约 3 分钟，带 F3 约 8 分钟。