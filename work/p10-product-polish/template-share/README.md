# 在同一 Rakazo 服务分享 Bot 模板

666f075a1 补充复验 · [匿名下载与两种检出](public.txt) · [三次计时演示](timing.txt) · [20 轮派工与重启](soak.txt) · [CI](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52176247229)。演示和派工使用回环模型与脚本审批。

Local 3 集成分支 · 第 17 轮 · 2026-12-27

DS-Bot 提供设置界面。Hivebot 新增服务端模板入口、草稿核对、写入确认和结果回读。Rakazo 服务负责账号、空间、审核、上架和创建。**批准后，该服务所有用户都能看到模板**，包括其他空间的用户。仅用测试账号和可公开的示例。只在本机使用 Hivebot 时，无需登录，可继续使用[本地内置模板](../bot-templates/README.md)。

## 三个角色怎么体验

1. 打开 **设置 → 通用 → 打开团队待答**，输入自己信任的 Rakazo 服务地址并登录，选 **服务端模板**。只从这里选择服务上的 Bot。不会上传本地 DS-Bot 资料，也不会将服务端副本装进本机群聊。
2. 创建者在 **我的 Bot** 选择自己拥有的 Bot，展开技能和定时任务，逐字检查[草稿](draft.png)。示例使用 Orchard editor、Weekly digest 技能、Friday digest 周期任务。确认文本没有客户资料、地址、口令或其他个人信息，填简介 Friday overview，点 **提交审核**。先取消验证没有提交，再次打开后确认。只有服务启用了审核才能提交。
3. 普通账号这时看不到新条目。服务管理员在 **待审核** 核对[全文与上架范围](review.png)，选择通过或填写拒绝原因再确认。创建者可看原因、修订后重新提交。组织管理权限本身不授予此权。
4. 另一账号先选目标空间，在[模板库](catalog.png)搜索 Friday overview，检查内容及版本，取名 Orchard copy 后[确认创建](create.png)。同空间再次打开应显示已创建。副本不会自动问候，定时任务初始暂停。运行前自行检查技能和连接权限。
5. **回退**时，创建者从 **我的 Bot** 或 **已归档** 选择原 Bot，点 **停止分享** 并确认。服务会清除该 Bot 的分享申请及上架记录，旧预览不能再创建。[既有副本](retained.png)由各接收方管理，若需清理，请分别在对应测试空间处理。管理员也能从 **已通过** 填原因下架。最后退出登录。

## 核对规则和限制

- 列表不包含完整指令。选中后从服务读取 Bot 详情、例行任务和引用的个人技能，按服务字段顺序重建草稿并比对指纹。上限为 5 个技能和 5 个周期任务。仅以纯文本预览。疑似凭据、邮箱和部分本机路径会阻止分享。检测可能误判或漏报，仍需人工检查。
- 分享写入仅发送 Bot ID、服务指纹及简介。创建使用已核对的模板 ID、版本和名称。操作凭据限当前窗口、账号、空间和预览。确认前重读。变更或过期时请刷新再核对。若结果不确定，先核对服务端状态，避免重复提交。
- [三版源码记录](upstream.txt)按冻结版 ed5775f、测试服务 13e476f、核查时 bdad62e 排列。后两版对应文件相同。服务筛选周期任务由逐项排除事件字段改为检查空 subscriptions。桌面保留冻结版解析器，若组织技能、私聊、同名或排序造成指纹差异，将阻止提交。服务端列表返回有上限，客户端仅在返回结果中筛选。
- [7 个接口](routes.tsv)仍需外部部署、跨端刷新、Windows 原生交互及独立复验。证据仅覆盖隔离 Linux 和本地临时服务。没有代开账号、接入付费模型或使用日用凭据。

## 复跑

先按[空间成员说明](../team-members/README.md#复跑)准备一次性 Rakazo 13e476f 检出、依赖与 Prisma 客户端。用普通用户运行，APP 指向本轮组装好的 Linux 桌面，src 指向临时检出，out 是已存在的临时目录。需要 Node 24、PostgreSQL 16、Python Playwright、Xvfb、Fluxbox 和可用的 Linux 原生点击驱动。运行期间不要在同一上游检出并发启动另一组复跑。

```bash
p=work/p10-product-polish
kit="$APP/resources/app/node_modules/ds-bot/src/host/upstream/page-kit"
node "$p/template-share/verify.mjs" "$kit"
bash "$p/template-share/postgres.sh" "$src" "$APP" "$out/template-run"
(cd "$p/template-share" && sha256sum -c SHA256SUMS)
```

[模拟升级与回退](upgrade.txt)使用临时环境。[检查记录](checks.txt)含空 HOME、安装自检和模拟冲突。[数据库与桌面记录](postgres.txt)先在独立库运行原版 11 例，再在另一库只运行新增的两例，第二次筛掉原版 11 例。第一例注入测试会话，实际调用上游 RPC。第二例通过临时回环 HTTP 入口将 Origin 映射到上游测试域，由上游处理邮箱密码、会话 Cookie 和登出。使用 Playwright 定位及填表，CuaDriver 在隔离 X11 桌面点击。数据库只监听私有 Unix socket，完成后删除。截图内均为随机测试账号。
