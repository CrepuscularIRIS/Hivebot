# m3-a4-flake · 回归里 A4-worker 偶发判失败的排查（K-019）

2026-12-08，第 13、14 轮。基线：DS-Bot 0.4.7（AppImage sha256 9b6162a6…cef0），内嵌 DSH 0.2.2-rc.5，仓库 main 从 b9d13f2a 起（加上本轮未提交的改动）；无界面引擎；Ubuntu 24.04.5 x64。

## 结论

1. **没抓到，也没法说它好了。** 在 0.4.7 上连跑 12 次回归，12 次全过。此前两次失败都出现在 0.3.8 引擎的回归里，0.4.7 上一次都没见过。但如果真实失败率还是当初估计的十二分之一，12 次全过的概率约 35%——这 12 次只能说明「不是每次都犯」，不能说明「没有了」。
2. **这 12 次里 worker 的写法只有一种。** 结果文件都是用 `write` 工具写的；另外读过文件 7 次、用 `ls` 核对 2 次。Chief 没有一次自己动手写（12 个 home 里 Chief 的会话都没有提到结果文件的写入）。所以「判据漏认别的写入方式」这一次没有出现。
3. **判据确实有认不出的写法**（单测证实）：`cp`、`mv`、`python` / `node` 里打开文件写——这些都没有「重定向到结果文件」，现有规则认不出。模型这次没这么写，不代表以后不会。
4. **再出现时回归自己会说清原因。** `fresh-boot.sh` 在 A4-worker 不是 PASS 时，先把会话记录存到 `<试验目录>/a4-fail-scenes/<时间戳>-sessions`（下一次运行会重建 home），再逐个会话打印诊断，见下面。不用再靠人去猜。
5. K-019 不关闭：降为「低频、未复现、再出现能自动定位」。

## 逐会话诊断怎么说

`scripts/fresh_boot_evidence.py --a4-trace`（新增，只读，不参与判定）对每个有过工具调用的会话打一行，`reason` 是四种之一：

| reason | 含义 | 说明什么 |
|---|---|---|
| `counted` | 写了结果文件，且没调编排工具 | 判据就是靠它判 A4-worker 的 |
| `orchestration-in-session` | 提到了结果文件，但同一个会话里调过编排工具 | 出现在 Chief 的会话 = Chief 自己动了手（真问题）；出现在 worker 的会话 = worker 顺手调了团队工具（判据过严） |
| `not-recognized` | 提到了结果文件，但没有一次写入被认出 | 判据漏认了写入方式 |
| `no-marker-call` | 这个会话的工具调用都没提到结果文件 | — |

一次手工搭的演示（worker 用 `cp` 写）：`diagnosis-demo.txt`。

## 怎么跑的

```sh
cd /home/lingxufeng/bot
# 试验目录里要有 0.4.7 的 squashfs-root；基线不对时第一轮就被 fresh-boot.sh 拒绝
bash work/p10-product-polish/evidence/m3-a4-flake-2026-12-08/scripts/a4-flake-hunt.sh 12 /home/lingxufeng/bot <输出目录>
```

每次运行跑一遍 `fresh-boot.sh`（完整输出存 `run<N>.txt`），跑完立刻对同一个 home 做 `--a4-trace`（存 `run<N>-trace.jsonl`），汇总一行写进 `hunt.log`。遇到 A4-worker 不是 PASS 或整轮失败就停，现场由 `fresh-boot.sh` 保留。

## 实测结果（2026-12-08 23:24 到 23:45，12 次，退出码都是 0）

| 运行 | 秒 | A3 | A4-worker | A4-chief | worker 写结果文件的方式 |
|---|---|---|---|---|---|
| run1 | 92 | PASS | PASS | PASS | write（另 read 1 次、ls 1 次） |
| run2 | 96 | PASS | PASS | PASS | write（另 read 1 次、ls 1 次） |
| run3 | 95 | PASS | PASS | PASS | write（另 read 1 次） |
| run4 | 107 | PASS | PASS | PASS | write（另 read 1 次） |
| run5 | 91 | PASS | PASS | PASS | write（另 read 1 次） |
| run6 | 137 | PASS | PASS | PASS | write |
| run7 | 102 | PASS | PASS | PASS | write（另 read 1 次） |
| run8 | 108 | PASS | PASS | PASS | write |
| run9 | 97 | PASS | PASS | PASS | write |
| run10 | 96 | PASS | PASS | PASS | write（另 read 1 次） |
| run11 | 102 | PASS | PASS | PASS | write |
| run12 | 109 | PASS | PASS | PASS | write |

- 每次的最后一行都是 `RESULT: PASS on DS-Bot 0.4.7（repo b9d13f2a；试验目录 /tmp/dsbot-trial）`。
- 耗时：合计 1232 秒（20.5 分钟），最短 91 秒，最长 137 秒，中位数 99.5 秒。机器同时在跑 GPU 训练（load 约 7，30 核）。
- 汇总行在 `hunt.log`；每次的完整输出和逐会话诊断在 `runs/`。

## 改了什么

| 文件 | 改动 |
|---|---|
| `scripts/fresh_boot_evidence.py` | 新增 `a4_trace()`、`trace_lines()` 和 `--a4-trace`；判定逻辑 `judge_sessions` 没动 |
| `scripts/fresh-boot.sh` | A4-worker 不是 PASS 时：保留现场（会话记录目录和 state.json）、打印诊断、给一句怎么读 |
| `scripts/tests/fresh_boot_evidence_test.py` | 新增 `A4Trace` 6 条：正常委派、Chief 自己写、三种认不出的写法、worker 顺带调团队工具、无工具调用的会话不列、输出格式 |

单测先红后绿：先写 6 条（导入失败），再实现。pytest 从 82 条到 88 条，全过。

## 文件

| 文件 | 内容 |
|---|---|
| `hunt.log` | 12 次运行的汇总行 |
| `runs/run1.txt … run12.txt` | 每次 fresh-boot.sh 的完整输出 |
| `runs/run1-trace.jsonl … run12-trace.jsonl` | 每次跑完后对同一个 home 的逐会话诊断 |
| `diagnosis-demo.txt` | 手工搭的假会话：worker 用 cp 写，诊断指出 not-recognized |
| `scripts/a4-flake-hunt.sh` | 连跑脚本 |
| `fresh-boot-post-merge-047.txt` | PR #30 合并后在 main 上重跑回归的输出（回归脚本自己改过，所以要重跑） |
| `SHA256SUMS` | 本目录全部文件的校验和 |

## 没做的、要注意的

- 只有无界面引擎，不是图形界面；主路径在图形界面上的 A4 没有单独的判据。
- 模型是本机网关上的 glm-5.3-flash。换模型，worker 选别的写法的可能性会变。
- 12 次样本小；下次合并后如果再看到 A4-worker 不是 PASS，先看 `a4-fail-scenes/` 和诊断输出，不要直接重跑。
- 更早那一次失败（第 7 轮，0.3.8）的现场没有留下来，原因仍然未知。
