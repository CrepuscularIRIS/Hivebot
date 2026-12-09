# 安装器的版本门槛与安装记录（已知缺陷 K-032，2026-12-08，基座 DS-Bot 0.4.7）

## 现象

安装器对任何版本的 DS-Bot 都照装，也不记「装的时候是哪个版本」。完成标准里「基座版本不符」这一种故障，用户手里没有任何线索能对上号。第 9 轮只实测过一次：0.4.7 上装好的目录换 0.3.8 的引擎启动，健康检查全绿，看不出换过版本。

## 改动

| 位置 | 做了什么 |
|---|---|
| `provision.sh` | 动任何文件之前先读 DS-Bot 的版本，打一行 `version: DS-Bot 0.4.7（验证过）`。版本不在 `verified-versions.txt` 里就 exit 2，数据目录原样，并给出两条路：加 `--allow-unverified` 重跑，或换用验证过的版本。读不到版本（没带 `--appimage` / `--app-dir`，也没有正在运行的引擎）时如实写「这次不核对」。 |
| `runtime.sh` | `dsbot_version`（读 `resources/app/package.json` 顶层的 version，只用 grep / sed）、`dsbot_verified` / `dsbot_verified_list`（查清单）；`--appimage` 时单独把 package.json 抽进临时目录（约 0.03 秒）。两处写死的「0.3.8」提示改成版本无关。 |
| `verified-versions.txt`（新） | 验证过的版本清单，现在两行：0.3.8、0.4.7。Windows 增强包带的是同一份文件。 |
| `install-record.mjs`（新） | 安装记录 `<profile>/.hivebot-install.json` 的读写：`get` / `set`（并入现有记录、先写临时文件再改名）/ `rm`。键：`dsBotVersion`、`versionState`（verified / unverified / unknown）、`installedAt`（第一次装，重装沿用）、`updatedAt`、`pluginDigest`、`source`、`platform`。 |
| `provision.sh` 结尾 | 写安装记录。写不成只警告，不让已经装好的安装变成失败。 |
| `uninstall.sh` | 删安装记录。 |
| `health-check.sh` | 多了第一行 `[0/5 版本]`：拿记录里的版本对「监听这个端口的引擎命令行里那份 package.json」的版本。不一致时 RESULT 后面带一句提醒，其余读数正常时退出码不变；没有记录时写明「没有安装记录」。只用 grep / sed / ss，不依赖 node。 |
| Windows 包 | `install.ps1`：`-AllowUnverified` 开关、同样的门槛和提示（退出码 2）、写同一个记录文件；`uninstall.ps1` 删它；`hivebot-common.ps1` 加 `Get-VerifiedList` / `Get-AppVersion` / `Assert-DsBotVersion` / `Write-InstallRecord`；`build-win-package.sh` 把清单打进 zip 并断言。 |

设计取舍：**默认拒绝，不是警告**。README 钉死了 0.4.7 加 sha256，照着做的人碰不到门槛；故意换版本的人多敲一个开关，并且被明确告知这个版本没验证过。记录只是排查用的元数据，所以写不成不让安装失败。

## 怎么测的

| 判据 | 查什么 |
|---|---|
| `fresh-boot.sh` A1.7 | 装完有安装记录，版本等于被装的那份 DS-Bot，状态 verified |
| `fresh-boot.sh` A1.8 | 假装一份 9.9.9 的 DS-Bot：不带开关必须被拦下、记录不变；`--allow-unverified` 照装并记成 unverified；装回正式版本后记录变回 verified、第一次安装时间不变 |
| `scripts/tests/dsbot_version_test.py`（15 条） | `runtime.sh` 的三个函数：格式不同的 package.json、缺文件时不触发 set -e、清单里的注释和空行、清单读不到、入库的清单等于基线 |
| `scripts/tests/install_record_test.py`（15 条） | 记录工具的 get / set / rm：键序、并入、损坏文件当空、坏参数退出 2 且不写文件、不留临时文件；以及「调用方传参的顺序必须是 file 在前」 |
| `scripts/version-gate-check.sh`（端到端，G0 到 G11） | 见下表 |
| `fresh-boot.sh` 基线守卫 | 试验目录里的 DS-Bot 不是当前基线（`verified-versions.txt` 的最后一个版本）就直接判失败；第一行 `base: DS-Bot …`、最后一行 `RESULT: … on DS-Bot …` 都写明版本。`DSBOT_EXPECT_BASE=<版本>` 可以显式换版本 |
| `verify-overlay-linux.sh` | W0 包里有同一份清单；W1 安装记录四个字段和来源；W4 撤销删记录；W6b 9.9.9 被拦下且 profile 目录都没建、`-AllowUnverified` 放行并如实记成 unverified、撤销后记录已删；W6c 只给 Node 时读不到版本、记 unknown |

## 实测结果

端到端 `version-gate-check.sh`（2026-12-08 21:16 到 21:19，试验目录 `/tmp/bot-demo-047/vg`，DS-Bot 0.4.7 的解包目录和 AppImage，另给了 0.3.8 的解包目录做跨版本对照）：**RESULT: PASS**。

| 步骤 | 结果 |
|---|---|
| G0 | fresh-boot exit 0，A1.7、A1.8 都过 |
| G1 | 0.4.7：装完记录 dsBotVersion=0.4.7、verified、platform=linux、source=app-dir:…、插件摘要等于安装器打印的那个 |
| G2 | 9.9.9 不带开关：exit 2；FAIL 那句和两条出路都在输出里；数据目录 852 个文件前后逐字节相同 |
| G3 | 9.9.9 加 `--allow-unverified`：exit 0；记录如实写成 9.9.9 / unverified；第一次安装时间不变 |
| G4 | 装回 0.4.7：记录变回 0.4.7 / verified；已装插件文件和 G1 相同 |
| G5 | `--appimage`：读出版本 0.4.7（验证过）；来源记成 appimage:…；/tmp/tmp.* 前后都是 7 个 |
| G6 | 什么都不给（PATH 上的 node v22.23.4 / pnpm 11.0.9，空骨架 home）：输出「没读到 DS-Bot 的版本」，记录 unknown / unknown |
| G7 | health-check：`[0/5 版本] 装插件时 DS-Bot 0.4.7，现在运行的也是 0.4.7`，RESULT 全链健康，rc=0 |
| G8 | 把记录改成 0.3.8 再查：`**不一致**：装插件时 DS-Bot 0.3.8，现在运行的是 0.4.7`，RESULT 全链健康（注意：…版本不一致…），rc 仍是 0 |
| G8b | 删掉记录再查：「没有安装记录（没装插件，或是旧安装器装的）；现在运行的 DS-Bot 0.4.7」 |
| G9 | 真跨版本：0.4.7 上装好的 home 拷一份，用 0.3.8 的引擎启动：`**不一致**：装插件时 DS-Bot 0.4.7，现在运行的是 0.3.8`；其余读数全绿（chief OK、编排面 ready、绑定一致、权限默认） |
| G10 / G10b | uninstall 输出 `record:  removed …`、文件已删；重装后记录回来 |
| G11 | 对照：改之前的安装器（git HEAD）遇到 9.9.9 不打招呼就装了（`plugin:  up to date`）——门槛是新加的行为 |
| 收尾 | 引擎 0、state.lock 不在、真实的 ~/.ds-bot 不存在 |

Windows 等价验证（Linux 上的 pwsh 7.4.6 跑包里的真脚本）：**pass=101 fail=0**。pytest 82 passed；`model_check_test.sh` 10/10；`headless-engine_test.sh` pass=11 fail=0。增强包重新构建成功（zip sha256 见 `win-package-build.txt`）。本轮没有改插件代码。

## 文件

| 文件 | 内容 |
|---|---|
| `version-gate-check.txt` | 端到端判据的完整输出（G9 附了那次 health-check 的全文） |
| `fresh-boot-047.txt` | G0 那次 fresh-boot 的输出 |
| `gate-refuse-9.9.9.txt` | G2 那次被拦下时安装器的原样输出 |
| `record-after-install.json` | 全部跑完之后 home 里的安装记录 |
| `health-check-g7.txt` / `-g8.txt` / `-g8b.txt` / `-g9.txt` | 四种版本读数的 health-check 原样输出 |
| `verify-overlay-linux.txt` | Windows 等价验证的完整输出 |
| `win-package-build.txt` | 增强包重新构建的输出 |
| `unit-tests.txt` | pytest、model_check_test、headless-engine_test |
| `scripts/version-gate-check.sh` | 端到端判据脚本 |
| `fresh-boot-post-merge-047.txt` | 合并后（main=e6fb0872）在基线 DS-Bot 0.4.7 上的 fresh-boot：RESULT: PASS（A1.6 到 A8 全过，Chief 的系统提示 19801 字、51 个工具） |
| `fresh-boot-wrong-base-not-refused.txt` | 加守卫之前，同一个 main 用默认试验目录跑：引擎是 DS-Bot 0.3.8，照样 exit 0 |
| `fresh-boot-wrong-base-refused.txt` | 加守卫之后，同一个目录：第一行写明 0.3.8，直接 FAIL、exit 1 |

## 复现

```sh
T=/tmp/bot-demo-047/vg; mkdir -p "$T" && ln -sfn /path/to/squashfs-root "$T/squashfs-root"   # DS-Bot 0.4.7 的解包目录
APP038=/path/to/0.3.8/squashfs-root/resources/app APPIMAGE=/path/to/DS-Bot-0.4.7-linux-x86_64.AppImage \
  bash work/p10-product-polish/evidence/m1-version-gate-2026-12-08/scripts/version-gate-check.sh "$T" "$PWD"
python3 -m pytest -q scripts/tests
PWSH=/path/to/pwsh bash scripts/win-package/verify-overlay-linux.sh
```

两个可选环境变量不给就跳过对应的步骤（G5、G9）。脚本会自己用 fresh-boot.sh 建一个干净 home，要能访问网关和 npm registry。

## 写的时候踩的坑（判据和单测抓到的）

- **真 bug，单测抓到**：`paste -d '、'` 把多字节的「、」只取第一个字节当分隔符，清单的可读形式不是合法 UTF-8。换成 awk。
- **真 bug，端到端抓到**：`provision.sh` 调 `install-record.mjs` 时把 `file` 和子命令的顺序写反了。工具自己的 15 条单测全绿，安装器一跑就在最后一步 exit 2（东西已经装好，只是记录没写）。现在安装器即使写不成记录也只警告；单测加了一条「调用方传参顺序」守卫。
- 我的笔误：抽 package.json 那一行没进临时目录，解到了仓库根下（多出一个 `squashfs-root/`，已删，提交前核对过 `git status`）；health-check 从引擎命令行截出来的是 resources 的上一级，版本文件要再往下找一层。
- 判据脚本自己的错：给 health-check 传环境变量时把 `DSBOT_HOME` 写成了 `DSH_HOME`（白跑一趟）；`ps1_at` 辅助函数先漏了转发参数、又漏了 `shift`（把 Windows 上「放行后成功」误报成失败）；profile 文件清单的排序要加 `LC_ALL=C`。
- 「什么都不给」那条路径（G6）不能在接入过的 home 上测：并入现有 patch 要 DS-Bot 自带的 yaml 库，这是原有行为、和门槛无关。改在一个只启动过一次的空骨架 home 上测。

## 顺带发现并更正：第 7 到 10 轮的合并后回测跑在 DS-Bot 0.3.8 上

给回归加 A1.7（打印安装记录里的版本）之后，合并后回测的第一行打出「DS-Bot 0.3.8」——fresh-boot 默认的试验目录 `/tmp/dsbot-trial` 里，`squashfs-root` 是实机走查在 12 月 8 日 10:45 重建的 **0.3.8**；而第 7 轮起我的合并后回测都是不带 `DSBOT_TRIAL` 直接跑的。输出里原来没有任何一行写版本，证据就按惯例标成了 0.4.7。

- 受影响的证据（已改名为 `-038.txt`，各目录 README 加了更正）：`m2-ui-footprint` 的 `fresh-boot-038.txt`、`fresh-boot-post-merge-038.txt`、`fresh-boot-a4-worker-fail-038.txt`；`m3-crash-recovery`、`m3-fault-injection`、`m3-soak-20` 各自的 `fresh-boot-post-merge-038.txt`。辨认依据：0.3.8 的 Chief 是 `prompt_chars=17464 tools=53`，0.4.7 是 `19801 / 51`；`provisioned: /tmp/dsbot-trial/…`。
- 不受影响的：第 1 到 6 轮和第 11 轮的全部开发证据（试验目录都是 /tmp/bot-demo-047，0.4.7）；第 7 到 9 轮的图形界面判据（0.4.7 的 AppRun）；第 10 轮的 20 单元判据（自己的试验目录，0.4.7）。
- 也就是说，第 7、8、9、10 轮各自合并后的那次 fresh-boot 回测，在 0.4.7 上等于没跑。补上的证据：main=037bcece（第 10 轮，soak-20.sh 内含的 fresh-boot）和 main=e6fb0872（本轮，`fresh-boot-post-merge-047.txt`）在 0.4.7 上各完整通过一次。
- 修法：`fresh-boot.sh` 加基线守卫（见上表）。本机默认试验目录里的 0.3.8 解包目录已挪到 `/tmp/bot-demo-047/squashfs-root-038`，`/tmp/dsbot-trial/squashfs-root` 现在是指向 0.4.7 的软链。

## 没做的

- Windows 上没有健康检查脚本：记录写了，但目前没人读它。
- 没验证过的版本没有真的去跑：0.4.8 跟不跟仍待用户定（见 PLAN §6）。
- 图形界面上装 0.4.8 时门槛长什么样：没有 0.4.8 的解包目录，G2 / G6b 用的是改了版本号的假目录。
- 独立审查：本会话的审查通道仍不可用（K-014）。
