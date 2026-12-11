# AC-1 主路径段：建成员 → 建群 → 提及 Chief 派活 → 拿到结果（2026-12-09，第 19 轮）

## 结论

- **照文档走通了，三次 `RESULT: PASS on DS-Bot 0.4.7（repo d380723b）`。** 操作步骤照的是 `work/p10-product-polish/classroom/START-HERE.md` 第 2 节（PR #29，提交 f8f503b6，还没合并）：新建成员 Recorder-A、职责「记录验收结果」；建一个含 Chief 和它的群；在群里用成员选择器提及 Chief，发演示数据 A；到团队工作区核对文件、群内回报人和文件名。界面上的点击由 CDP 代替人手。
- **用时**：第二次、第三次（`runs/main-path-walk-run5.txt`、`run6.txt`，同一个新装 home 的干净快照各走一遍）建成员 8.9 / 5.1 秒，建群 3.4 / 3.4 秒，发出任务到文件落盘 21.2 / 23.2 秒，发出到群里安静（Chief 收尾完）41.4 / 45.4 秒，**从启动应用到拿到结果 67.6 / 67.9 秒**。第一次（`run4.txt`，在那个 home 上第一次派活）慢得多：文件 98 秒落盘，群 122 秒安静，共 141 秒。
- **加上安装段**（`../m1-clean-install-2026-12-09/`，clone 到 SuperAgent 就绪 142 到 143 秒）和下载 AppImage（178 秒），按快的三次算**全程约 6 分半钟**，按慢的一次算 7 分半；都在 30 分钟以内。这只是作者自测的读数，不是「新手 30 分钟」的证明（见下面「模拟的局限」）。
- **插件在这条主路径上没有出现**：八项会话证据里「插件投进来的消息 = 0」，Chief 主会话仍是原生的。这是 AC-2 的要求，也符合 SPEC 里「插件只监听」的设计。

## 界面怎么走（DS-Bot 0.4.7 实测）

| 步骤 | 界面上的路径 | 备注 |
|---|---|---|
| 建成员 | 侧栏底部 **New…** → **Create new Bot** → 名字框预填「New Bot」，改成 Recorder-A → **Create** | 点 Create 就建好了，并直接打开它的设置页。**这个表单里没有「职责」栏**，职责是建好之后在设置页 `Profile → Instructions` 里填的（填完要点到别处才保存，页面出「Profile updated」） |
| 建群 | **New…** → **Create group chat** → 在列表里点 Chief 和 Recorder-A（各成一个叉掉的小标签）→ **Create group chat** | 输入框留空；填了的话会当成这个群的第一条消息发出去 |
| 派活 | 在这个群的输入框里打 `@` → 成员选择器里点 **Chief** → 接着打任务全文 → 发送键（或回车） | 成员选择器只认真实的键盘输入事件；Chief 刚建好群会先打一句招呼，这时发送键暂时是「Stop generating」，等它说完 |
| 看结果 | 团队工作区 `~/DS Bot/`（Windows 是 `%USERPROFILE%\DS Bot`）里出现 `classroom-A.txt`，内容一行 `HIVEBOT-A-OK`；群里 Recorder-A 回复文件名，Chief 收尾 | |

## 判据（`scripts/main-path-walk.sh`；输出里 OK / FAIL / NOTE）

| 判据 | 内容 | 三次的结果 |
|---|---|---|
| P0 | 基线守卫：只认 DS-Bot 0.4.7；home 已接入、选过模型、现在没在运行、没有同名成员和文件 | 都过 |
| P1 | 启动 60 秒内出团队窗口页；首屏不是「Pick a model」；Chief 开场在页面上；更新框关掉后不在了 | 都过 |
| P2 | 建成员走完（菜单、表单、侧栏出现、设置页、职责保存提示）；**落盘核对**：`state.json` 里它的 instructions 就是「记录验收结果」 | 都过 |
| P3 | 建群走完（两个成员都在、草稿为空、侧栏出现群）；建群时**没有把草稿当消息发进群里** | 都过 |
| P4 | 成员选择器里点到 Chief；输入框是「@Chief + 任务全文」；发送后输入框清空 | 都过 |
| P5 | 5 分钟内文件落盘、内容对；群安静下来（连着 8 秒没人在干活）；页面上文件名不少于 3 次；页面上没有报错字样 | 都过 |
| P6 | 会话文件八项：`scripts/mp_evidence.py` | 都过 |
| 收尾 | 应用和引擎退干净，没有 `state.lock` | 都过 |

`scripts/mp_evidence.py` 的八项（读的是 DS-Bot 自己落盘的 `state.json` 和会话文件，不是页面文字）：

| 判据 | 要求 | 防的是 |
|---|---|---|
| writer | 结果文件是 Recorder-A 在这个群里的那段会话写的，Chief 的任何会话都没写过它 | Chief 自己动手写、冒充成员干的 |
| delegated | Chief 在这个群里的会话调过 `delegate_work`，参数里点到了 Recorder-A | 没派活、或派给了别人 |
| reported | Recorder-A 在群会话里发过带文件名的回复（它自己的话，或 `post_to_group` 的内容；写文件那次调用不算） | 成员没在群里回文件名 |
| wrapup | 成员交活之后 Chief 在群里回过话（带不带文件名只记读数；2026-12-10 第 35 轮起，见下面的说明） | 成员交活之后 Chief 一声不吭 |
| plugin | 所有会话里插件投进来的消息 = 0 | 回灌卡片 |
| native | Chief 主会话最新一次请求是原生的（沿用 fresh-boot 的 A6/A7） | 插件接管 Chief |
| human | Chief 的群会话里，人发的、含文件名的转投恰好 1 条 | 重复消息；「结果转投」被当成人又发了一次 |
| toolerr | Chief 与 Recorder-A 的群会话、Chief 主会话里 `isError` 的工具结果 = 0 | 工具报错 |

单元测试 `scripts/tests/main_path_evidence_test.py`（在仓库的 `scripts/tests/` 下）：正例 3 条，反例 12 条（每个判据至少一条），另 2 条。四处变异各让 1 条变红：去掉「Chief 没写过」、把插件消息放宽到小于 2、把「恰好 1 条」放宽到不少于 1、把「回复」放宽成任何带文件名的工具调用（这一条是写测试时抓到的判据毛病）。

## 三次运行

| 文件 | home | 结果 | 读数 |
|---|---|---|---|
| `runs/main-path-walk-run4.txt` | 当天用 `ac1-walk.sh` 新装的 home | PASS | 建成员 7.1 秒、建群 3.4 秒、文件 98 秒落盘、群安静 122 秒（TIMES 行里「建成员 135.7 秒、建群 128.4 秒」不能当用时读，见下） |
| `runs/main-path-walk-run5.txt` | 同一个新装 home 的干净快照 | PASS | 建成员 8.9 秒、建群 3.4 秒、等发送键 2.9 秒、文件 21.2 秒、群安静 41.4 秒、共 67.6 秒 |
| `runs/main-path-walk-run6.txt` | 同一个快照，再走一遍 | PASS | 建成员 5.1 秒、建群 3.4 秒、等发送键 4.8 秒、文件 23.2 秒、群安静 45.4 秒、共 67.9 秒 |

run4 的 TIMES 行里「建成员 135.7 秒、建群 128.4 秒」不能当用时读：那两步的秒数是到脚本最后才结算的，把后面等结果的时间也算进去了（实际是 7.1 秒和 3.4 秒，见前面 OK 行）。run5、run6 是改过计时之后的读数。这一遍为什么慢，见下面「初稿写错、定稿前改掉的三处」的第一条。

## 顺带看到的现象（归 DS-Bot，记 K-044）

- **新成员开场会提一个问题。** 用 New… → Create new Bot 建的成员，开场那一轮是向用户提问（`shots/02-new-bot.png`：「明白，我的职责是记录验收结果。请告诉我：验收结果是针对哪个项目的？……」），侧栏标着「Waiting for your answer」和问号。**这次没人回答，它照样接了群里的活**——三次都是。
- **Chief 刚建好群会先打招呼**，这时发送键暂时是「Stop generating」，要等它说完（2.9 / 4.8 秒）。
- 成员回复里带着文件卡片（`classroom-A.txt · 1 file changed · +1`），点开能看内容。
- Chief 会自己把文件读回来核对，再收尾（会话文件里有一次 `read`）。

## 模拟的局限

- 同一台开发机（Ubuntu 24.04.5）、模拟的干净 HOME 和显示，没有托盘和窗口管理器。
- **走的人是作者本人**，路径是照着 DS-Bot 0.4.7 的界面摸出来的；文档（START-HERE）只写了「做什么」，没写「在哪点」——本页「界面怎么走」补上了这一段，新手照着能不能走通，没有验证。
- 没有独立复跑（AC-10）。

## 这份 README 初稿写错、定稿前改掉的三处

- 初稿说 run4「Chief 实际 1 分 18 秒就收了尾，慢的是脚本的读数」。错：页面上的「1m 18s」是 Chief 那一轮**用了 78 秒**，不是「发出后 78 秒收尾」。实际是 05:51:30 发出、05:53:04 文件落盘（98 秒）、05:53:28 群安静。**没有证据说脚本的读数慢**；98 秒和 122 秒就是这一遍的真实用时。它为什么比后两遍慢 45 秒左右，没有查清（可能是第一次在这个 home 上派活、网关那会儿慢、或多说了一段话）；只跑了三次，不下结论。
- 初稿的「界面怎么走」把新成员的开场提问写成一句固定的问话；实测每次不一样（ Recorder-A 两次问的是不同的问题），已改成不引原话。
- 初稿的 K-044 说明里写「Chief 收尾完侧栏还标着 Working」；回读 run4、run5 的页面文字，Chief 收尾之后侧栏那一行并没有 Working，只有新成员挂着「Waiting for your answer」。这句是推断，已删。K-044 只记实测到的两件事：新成员开场会提问、没人回答也照样接活。

## 文件

| 文件 | 内容 |
|---|---|
| `scripts/main-path-walk.sh` | 判据脚本（用法见文件头） |
| `scripts/mp-hands.mjs` | 测试员的手：经 CDP 照上面的路径点界面（ready / dismiss / newbot / newgroup / send / page / settle / close） |
| `scripts/mp_evidence.py` | 会话文件八项判据（被 `scripts/tests/main_path_evidence_test.py` 测） |
| `runs/main-path-walk-run4.txt`、`run5.txt`、`run6.txt` | 三次输出（mp rc 是脚本退出码）。里面的 `/tmp/ac1-run4/…` 是这台机器上的一次性目录，不在仓库里 |
| `out-run5/` | run5 的 `mp-evidence.txt`、`page-after.txt`、`page-after-newgroup.txt` |
| `shots/` | run5 的四张截图：01 Chief 开场、02 新成员设置页（开场提问）、03 群、04 结果 |

## 复现

```sh
# 前提：这个 home 照教程走完了第 1 到 5 步（ac1-walk.sh 的产物）；key 放进环境变量，不落文件
DSH_LITELLM_API_KEY=<你自己的 key> bash work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/main-path-walk.sh \
    <试验目录（里面有 squashfs-root）> <那个 home> :95 9335 /tmp/main-path-out
```

每次要用**全新的 home**（脚本会拒绝已有同名成员或结果文件的 home）；要重跑就从走完安装段的干净 home 复制一份。

## 第 36 轮补记：建群后读群名只读一次（K-068）

`mp-hands.mjs` 的 `newgroup` 原来在侧栏里群那一行一出现就读一次 `document.title` 当群名。窗口切得慢时读到的是上一个会话的标题，`main-path-walk.sh` 把它传给 `mp_evidence.py`，会话证据全按这个错群名找，整遍判不过（第 35 轮第二次重跑 3 遍里 2 遍）。产品本身是好的。

现在：等到窗口标题就是新群为止（`mp-title.mjs`）；等不到时走查脚本记一条不过（它后面还留着基线的默认群名，所以 `mp_evidence.py`「自己认群」那一步在走查里走不到，K-072）；`mp_evidence.py` 拿到的名字不以「You, 」开头时也不当群名用。测试 `scripts/tests/mp_group_title_test.py` 6 条、`main_path_evidence_test.py` 加 1 条。

修后作者重跑演示 3 遍（2026-12-10 21:55:15–22:03:55，`b73afb84`）：3 遍全过（189.5、157.5、155.5 秒，从开始到结束 516.8 秒），三遍建群后读到的群名分别是「You, Chief, Recorder-A」「You, Chief, Recorder-A」「You, Chief, Recorder-A」。记录在 `m22-criteria-race-fix-2026-12-10/`。

> 第 36 轮只读审查（合并前）指出：和这一处有关的测试还有三处没钉住（读标题的第一下没等异步函数、没用剩余时间、没记原因；K-071）。留到下一轮处理。
> 第 37 轮补记：K-071 那 10 项（含这三处）都补了测试——审查者那 45 项变异在 `6a1b916f` 上复跑全红（只读审查者自己复跑的，见 ``m24-criteria-residue-2026-12-11`/reviews/`）。主路径走查另修了收尾（K-074）、删了默认群名（K-072）。

## 没做的

- 真新装的系统、带托盘和窗口管理器的真实桌面；真新手照文档走（AC-10）。
- Windows 上的同一条路径（PR #29 的 `m4-windows-2026-12-09` 有一份人工实测）。
- `Chief 收尾完侧栏还标着 Working` 这件事没有单独查；它只影响我脚本的读数，不影响判据。
