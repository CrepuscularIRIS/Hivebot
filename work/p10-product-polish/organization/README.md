# 组织管理与组织邀请

Local 3 集成分支，第 14 轮，2026-12-27。DS-Bot 提供桌面、设置和控件，Hivebot 提供双语管理页、临时登录、复核与权限校验。组织、成员、邮件和服务策略由用户选择的 Rakazo 服务管理。单机模式无需登录。

## 两个账号复验

使用获准测试的独立服务、两个邮箱已验证的测试账号和可清理的组织。真实服务可能发送邮件、增加席位或改变全组织的权限。仅展示界面时在核对页取消即可。不要把口令、私密链接、收件人或服务响应贴进验收记录。

1. 进入 **设置 → 通用 → 打开团队待答**。确认服务地址和账号后登录，打开 **组织管理**。核对顶部账号和下拉框中的组织。组织名相同时另显示 ID。切换这里的组织不会切换本机工作目录。
2. 使用所有者账号新建测试组织。点 **域名** 添加测试邮箱的域名，核对后确认。子域名要单独添加。删除最后一个域名将允许任意域名。现有成员不受此操作移除。
3. 在 **邀请** 输入最多 50 个地址，用换行或逗号分开。先核对去重后的每一位收件人，取消一次，核实没有新邀请。再次提交后按回执分辨服务已发送、须私下分享、未能邀请。已发送仅指服务报告发送成功。仅在需要时点 **显示链接**，分享给指定收件人后隐藏。撤销会使该条未用链接失效。
4. 换收件账号，在同一服务的 **组织管理** 粘贴组织邀请，点 **预览**，核对组织和邀请人再加入。组织链接使用 `/join/`，可能自动加入共享空间。仅加入指定空间请改用[空间成员](../team-members/README.md)和 `/invite/` 链接。过期或已用链接需要重新邀请。
5. 切回所有者，在测试成员旁核对月预算。单位为美元，0 和留空分别表示禁止消费和移除限额。可先核对再取消。角色升降、移除和策略都要求确认。名单、域名、角色或额度发生变化时重新核对。超时请先刷新，避免重发。
6. 管理员在 **策略** 查看七项组织开关。变更作用于远端组织，不改本机 Chief、Pstack、五模型分工或审批。点 **读取统计**，仅显示已保存集成的类型、名称和数量。测试服务没有已连接的应用时显示空状态。空间暂停、归属不符或失去权限时拒绝读取。
7. 恢复测试前的角色、额度、策略与域名，撤销未用邀请，移除新增测试成员，两个账号都退出。若服务未确认注销，去原服务检查会话。新建组织请在原服务按其管理流程清理。回退客户端见[安装与回退](../windows-local/START-HERE.md)，本机卸载无法撤回已发邮件、已发生的消费或远端修改。

![中文深色组织管理](org-zh.png)

[窄窗](org-zh-narrow.png) · [取消前核对](org-zh-review.png) · [中文策略](org-zh-policy.png) · [策略和空清单](org-policies.png) · [邀请](org-review.png) · [待接受](org-pending.png) · [预览](org-preview.png) · [普通成员](org-member.png) · [角色与预算](org-admin.png) · [失效提示](org-expired.png)

## 证据与限制

| 检查 | 结果与边界 |
|---|---|
| [各接口台账](routes.tsv) | 24 个组织接口中 16 个有局部行为证据。组织删除和 7 个组织凭据接口待核，另缺完整审计、实际用量和跨端撤权。 |
| [构建与本机断言](checks.txt) | 沿用 [PLAN](../PLAN.md) 的 Ubuntu x64、Z790 EAGLE AX、DS-Bot 0.4.15、DSH 0.3.0-rc.5 与 Node 24.24.0。252 通过、1 项 Windows 专用探针跳过，另 605 通过。空 HOME 和重启通过，模型为测试传输。 |
| [原版路由和临时 PostgreSQL](postgres.txt) | 16.16 私有套接字，522 个 SQL 迁移。上游 25 项，加两项主进程联测和一项 Electron 联测，28/28。组织主进程三账号 169 次请求，桌面双账号 90 次，创建和兑换各一次，退出后无残留会话。只改访客开关并恢复。 |
| [英文桌面](desktop.txt) 与 [中文 Computer Use](computer-use.txt) | Linux 隔离桌面，回环模拟服务。英文覆盖非空集成统计、批量部分失败和确认前被降权。中文原生点击核对后取消，窄窗无横向溢出。文本由测试程序填入。 |
| [上游清单](upstream.txt) 与 [聚焦行为](focus.txt) | 13e476f 到 bdad62e 仍为 88 项、22 条路由差异、553 个接口名。上游 Computer 工具套件 22 项通过，包含画面不变时拦截第四次相同聚焦。DS-Bot 的 activate 和前台授权机制不同，尚未验证同等保护。 |

联测使用 [13e476f 组织路由](https://github.com/elie222/rakazo/blob/13e476fff1d6a5627660706e071ef76047dcf999/apps/api/src/routes/organizations.ts) 和真实数据库。登录、会话、计费和任务依赖为测试适配，未接邮件传输，数据库使用临时库所有者权限。未测真实收件、商用网关、生产身份、Windows 人工操作或第三方签收。安装包仍使用 ed5775f，不分发联测服务或密钥。

## 复跑

按[共享空间复跑](../team-members/README.md#复跑)准备 APP、隔离环境和一次性上游检出。该页的两条桌面命令和 postgres.sh 现在都会执行组织用例。另运行以下命令核对主进程及归档。CI 跑本机断言和模拟英文桌面，真实 PostgreSQL 与中文原生输入单列。

```bash
p=work/p10-product-polish
kit="$APP/resources/app/node_modules/ds-bot/src/host/upstream/page-kit"
node "$p/organization/verify.mjs" "$kit"
(cd "$p/organization" && sha256sum -c SHA256SUMS)
```

对照上游另取两份干净检出，设置 NODE_PATH 指向 TypeScript。以 13e476f 的一次性依赖树运行新版的两个 computer-tools 文件，临时改名 hive-upstream14，仅替换测试的相对导入。也可在 bdad62e 的独立依赖树直接运行原文件。

```bash
PREV=13e476fff1d6a5627660706e071ef76047dcf999 NEXT=bdad62efd3a1289a6d20329fdf68bf9f0c49ec85 \
  bash "$p/comparison/routes/check-dec27.sh" "$OLD_TREE" "$NEW_TREE"
(cd "$NEW_TREE" && node_modules/.bin/vitest run packages/adapters/src/computers/screens/computer-tools.test.ts --reporter=verbose)
```
