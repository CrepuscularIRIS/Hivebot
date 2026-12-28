# 空间邮件 · 上游行为核对

2026-12-27 · D07、D19 仍待核。以下为上游服务端的对照实验，没有运行 Hivebot 邮件界面，也没有向外发送邮件。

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
