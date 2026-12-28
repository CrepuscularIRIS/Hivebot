# 空间邮件 · Local 3 集成分支

在 **设置 → 通用 → 打开团队待答** 登录自己的 Rakazo 测试服务，点 **空间邮件**。需要服务为该账号启用邮件，空间里有可访问的 Bot 邮箱。个人主邮箱无需接入。纯本地版可跳过。

1. 核对服务器、账号、空间和邮箱。用文件夹、搜索或标签缩小范围，最多显示 100 条。[收件箱截图](inbox.png)。
2. 点击[会话](thread.png)。上游 Web 打开即写入已读，本版保留未读标记，点 **标为已读** 才更新。归档和移回以已显示的最后一封为界。修改标签需要再次确认。
3. **回复** 默认选中最近的来信。新邮件和各回复按邮箱、会话及回复对象分开保留。通过 **返回列表** 暂存，选 **继续编辑** 可取回。关闭团队窗口或退出登录会清空临时草稿。
4. 新邮件须有主题，回复可留空。支持纯邮箱及带显示名的地址，见[地址核对与限制](../mail-review/README.md)，收件人和抄送合计不超过 10 人。在[核对页](review.png)确认发件人、收件人、抄送、主题和正文。展示用 **返回编辑**，确认发送会向所选服务提交邮件。服务接受后回到会话核对[回复](reply.png)。发送状态未知时，先查已发送和服务端记录，不自动补发。
5. 若被拒绝，核对服务开关、邮箱权限和收件人许可。确认超过三分钟或切换了账号、空间、邮箱后，刷新并重新核对。正文按纯文本展示，附件只列名称。

## 本轮验收

- DS-Bot 提供设置、控件与窗口。Hivebot 提供面板、临时草稿、范围和确认检查。Rakazo 提供账号、权限、存储及邮件服务。[九项对照](routes.tsv)覆盖原表 D07 及 D19 对应的服务能力。移动端 D19 仍待验。
- [上游核对](drift.txt)截至 e67f959。隔离运行固定 13e476f，PostgreSQL 16，522 次迁移，仅用无超级用户权限且不能跳过行级安全的应用角色运行。先后发现临时 Bot 缺少会话导致空间列表 404、已填正文用精确标签定位失败。补建临时会话并断言两个列表均为 200，按文本框角色核对已有内容。
- [接口联测](api.txt)直接对上游应用发请求。首次预期发送成功却返回 400，保留该拒绝并验证发件箱无记录。仅为一次性账号开启回复已验证来信，随后发送到本地模拟器。九项均有成功响应。
- [桌面联测](desktop.txt)使用 Linux 空 HOME、隔离双桌面、31 次前台点击和 Playwright 填写及断言。创建标签、标为已读、切换两份草稿、修改后确认、回读、单独放弃另一份草稿、退出。核对数据库只产生一条已发回复、一条标签关联，服务收到一次已读请求。没有使用真实邮件地址、密钥或外部投递。
- [模拟故障及安装包检查](checks.txt)覆盖身份或目标变化、跨邮箱、旧确认、409、429、断线与响应丢失。[升级回退](upgrade.txt)包含模拟 WSL。真实 Windows、移动端、外部送达、复杂收件人格式、附件操作、跨设备并发和独立签收仍待验。

## 复跑

按下文准备临时 Rakazo 源码目录。APP 为已装配的本轮应用路径，OUT 为新的输出目录。测试脚本会临时在上游测试目录创建文件，不使用日用配置。

```bash
set -eu
p=work/p10-product-polish
mkdir -p "$OUT"
node "$p/team-mail/verify.mjs" "$APP"
bash "$p/team-mail/desktop.sh" "$src" "$APP" "$OUT/api" --api-only
bash "$p/team-mail/desktop.sh" "$src" "$APP" "$OUT/live"
bash "$p/demo-local/rehearse.sh" "$APP" "$OUT/demo"
bash "$p/team-mail/observe.sh" "$OUT/pressure.txt" bash "$p/soak/run.sh" "$APP" "$OUT/soak" 20
(cd "$p/team-mail" && sha256sum -c SHA256SUMS)
```

## 前一轮上游对照


## 应验的路径

- [服务开关](https://github.com/elie222/rakazo/blob/068c0ea6a893c9a682d3dc212be9bfd7d3ded772/apps/api/src/routes/context.ts#L753-L759)由部署或账号实验项控制。进入邮箱还要核对当前账号和空间。无权时告知用户，不能把拒绝读成空邮箱。
- [上游接口](https://github.com/elie222/rakazo/blob/068c0ea6a893c9a682d3dc212be9bfd7d3ded772/apps/api/src/routes/mail.ts)共有九项。先核对 mail.mailboxes、threads 和 thread 的展示，含收件、未读、已发、归档、搜索、附件和发件人。打开会话时，[Web 版](https://github.com/elie222/rakazo/blob/068c0ea6a893c9a682d3dc212be9bfd7d3ded772/apps/web/src/pages/space/Mail.tsx#L298-L322)另写已读回执。setThreadState 需限于用户看到的最后一封，防止并发来信被误标或归档。
- 单独核对 mail.labels 的 list、create、delete、setOnThread，含重名、不同邮箱标签混用与过期操作。mail.send 需在发送前确认发件人、收件人、抄送、主题、正文与回复目标。响应中断不得自动重发。授权、连接个人邮箱、移动端和真实交付分别验证。
- 本次核查 068c0ea 的服务端路由、邮件提供器和六项测试与临时运行的 13e476f 相同。固定版 ed5775f 的提供器将数量与长度限制写在原文件中，新版独立为 bot-mail-limits.ts。

## 数据隔离对照

[测试摘录](postgres.txt)来自四次独立 PostgreSQL 16 集群。第一次直接用建库账号运行，跨空间的标签隔离失败。重复一次仍为 5/6。该账号是超级用户，不能用来验证行级安全。改用上游迁移建立的 rakazo_app，连接前核对没有超级用户和绕过行级安全的权限。同一组上游测试连续两次通过 6/6，包含审批接收人、索引、跨空间标签、同空间所有者、回复归并和并发归档。

以往用临时建库账号的桌面联测只支持各用例中实际断言的结果，不提供数据库行级隔离证明。后续需要使用运行角色复验应用层权限与数据库隔离。

按[临时检出准备](../team-members/README.md#复跑)取 13e476f，设置 PostgreSQL 16、Node 24 的 PATH。仓库根目录执行以下命令。脚本在一次性私有 Unix 套接字运行，仅对临时数据库启用角色登录，不需要现有数据库或邮箱凭据。

```bash
bash work/p10-product-polish/team-mail/postgres.sh "$src"
```

## 同构建回归

[三遍演示](timing.txt)连续完成，分别 99、98、104 秒。[20 轮回归](soak.txt)耗时 148.99 秒。第十轮替换 Host，5.70 秒后核对历史。重启复查 20 个房间与文档、80 次工具调用，未重放。两项均为 Linux 隔离桌面与回环模型。演示覆盖 Chief、群派工、审批和桌面接管，邮件单独联测。[资源采样](pressure.txt)每十秒记录可用内存、共享内存及内核内存终止计数。本轮未见计数增加，不能排除[第 25 轮首次异常](../live-settings/README.md)。[对照表检查](ledger.txt)验证编号和来源映射，不能代替运行验收。

2040240ed 的 [GitHub 作业](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52196831805)全部通过。[摘录](ci.txt)包含指点提问与 20 轮交付，[匿名获取](public.txt)验证 ZIP 与两种 Git 检出。Windows 仍需真实桌面验收。
