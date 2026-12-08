# 证据：重跑安装器不更新已装插件文件（M1 · P1）

- 日期：2026-12-08。基线：DS-Bot 0.4.7（Linux x64 AppImage，自带 node v24.21.0、pnpm 11.7.0），Hivebot main b999026c + 本 PR 的改动。
- 现象：`git pull` 或重新构建之后重跑 `provision.sh`，输出打了 `installed`，但 profile 里的 `node_modules/dsh-superagent` 还是上一次的构建。
- 根因：锁文件里 `file:` 目录依赖的说明符没变，pnpm 11.7.0 重跑 `pnpm add` 认为「已满足」，不重新拷贝。pnpm 装出来的是逐文件硬链接，
  原地改源文件两边一起变——以前「追加一行再重装」的往返测试因此没发现问题；真正的重新构建产生新 inode，已装副本不会跟着变。
- 改动（`scripts/dsbot-provision/provision.sh`）：
  - `pnpm add` 只负责解析依赖、写锁文件；包文件由安装器从源码副本（STAGE）复制成一份完整的新目录，再整体换入已装目录。
  - 换入后核对摘要：已装目录里按 `files` 清单列出的文件必须与源码一致，不一致就失败退出，原 `cordis.patch.yml` 不动。
  - 「要不要重装」按同一份摘要判断：已装文件被删改过会重装。旧安装器写的 `.source-sha256` 不再使用。
  - 换目录时，包目录里 pnpm 嵌进来的依赖目录（`node_modules/`，版本冲突时才有）原样带过去。
  - 换目录的两步之间被打断时，EXIT trap 把旧目录放回去。
  - 结尾的 `next` 提示先讲 `DSH_LITELLM_API_KEY`；当前终端里没有这个变量时多一行提示（走查发现 N03）。
  - `scripts/fresh-boot.sh` 新增 A1.6：复制一份源码、在入口追加一行标记、重装，断言已装入口含标记；再装回正式构建，断言标记消失。
- Windows 的 `install.ps1` 不走 pnpm，是先删旧目录再整体拷贝并复检，不受这个问题影响。

## 文件与结论

| 文件 | 内容 | 结论 |
|---|---|---|
| `upgrade-check-047.txt` | 用 `installer-upgrade-check.sh` 在同一个 home 上连跑 A 到 I 九步 | 全部符合预期，见下 |
| `mutation-old-installer-a16-fail.txt` | 变异：旧安装器 + 带 A1.6 的 `fresh-boot.sh` | A1.6 变红（exit 1，24 秒） |
| `fresh-boot-047.txt` | 带 A1.6 的 `fresh-boot.sh`，空 home 全流程 | exit 0，82 秒，A1.6 与 A5 OK，A3=PASS、A4-worker=PASS、A4-chief=PASS |
| `trap-cleanup-harness.txt` | EXIT trap 里的 `installed_cleanup` 三种情况 | 旧的放回 / 留新的清 .old / 没赋值时空操作 |

`upgrade-check-047.txt` 各步（「marker」是已装入口里有没有那行标记）：

| 步 | 做了什么 | 看到 |
|---|---|---|
| A | 旧安装器 + 重建过的源码 | 打了 installed，marker=0——缺陷复现 |
| B | 新安装器在同一状态上重跑 | installed，marker=1；旧安装器留下的 `.source-sha256` 一并消失 |
| C | 源码没变再跑 | up to date |
| D | 删掉已装的 `prompts/admission.md` 再跑 | 重装，文件补回 |
| E、F | 先在包目录里放一个假的嵌套依赖目录（pnpm 只在版本冲突时才这样嵌），换回正式构建（触发重装），再跑 | installed，marker=0，嵌套目录原样保留；up to date；与仓库构建逐字节一致 |
| G | pnpm add 途中对整个进程组发 SIGINT | exit 1，旧包与 patch 原样，没有临时文件残留 |
| H、I | 中断后直接重跑，再装回正式构建 | 都收敛，无残留 |

每一步之后 `stray=[]`（没有 `.new`、`.old`、临时 patch 文件）、`patch_same=yes`。

## 复现

```bash
# 1) 跑一遍 fresh-boot（会得到一个装好正式构建的 home-fresh）
DSBOT_TRIAL=/tmp/bot-demo-047 bash scripts/fresh-boot.sh
# 2) 准备一份「重建过」的源码：复制 app/superagent，在入口末尾加一行含 stale-marker-1 的注释（新 inode）
# 3) 连跑九步
TRIAL=/tmp/bot-demo-047 OLD=<旧版 provision.sh> bash work/p10-product-polish/evidence/m1-installer-upgrade-2026-12-08/installer-upgrade-check.sh \
  /tmp/bot-demo-047/home-fresh <带标记的源码目录> "$PWD"
```

## 没做的

- 没有给 `provision.sh` 加不依赖 DS-Bot 的契约测试（A1.6 在 `fresh-boot.sh` 里，需要解包好的 DS-Bot）。
- 换目录两步之间被打断的真实注入没做（窗口是两次 `mv` 之间），只用 `trap-cleanup-harness.txt` 验证了 trap 里的恢复逻辑。
- 独立审查留到 M1 出口时一起做。
