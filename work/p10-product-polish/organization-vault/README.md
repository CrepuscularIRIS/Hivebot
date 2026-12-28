# 组织共享登录、审计与删除

第 15 轮构建 dd0f1b6a3 的补充记录 · [模拟升级和回退](upgrade.txt) · [20 轮重启后核对](soak.txt) · [三遍演练](timing.txt) · [GitHub CI](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52170471423)。演练使用回环模型与脚本审批。

Local 3 · 2026-12-27 · 第 15 轮，集成分支。先读[组织与邀请](../organization/README.md)。DS-Bot 提供设置、控件和文件选择器，Hivebot 提供双语操作、授权核对与导出检查，Rakazo 服务保存共享会话、执行访问控制、删除和审计。单机使用无需开通服务。个人模型密钥和[本地凭据](../vault/README.md)不用填到这里。

## 先用测试组织体验

1. 打开 **设置 → 通用 → 打开团队待答**。只登录自己信任的 Rakazo 服务。点 **组织管理**，核对服务地址、账号和组织。演示请使用获准的独立测试组织，切勿操作日用组织。
2. 管理员或所有者进入 **共享登录 → 添加登录项**。输入便于识别的名称和网站 HTTPS 地址。只保存网站来源，端口限默认 443。先不选 Bot，点核对，确认授权列表为空。展示时可以在这里取消，服务不会创建登录项。
3. 如需实测，确认创建。用 **Bot 授权** 勾选获准的测试 Bot，重名时核对 ID，再确认。添加条目和授权都不会登录站点。列表变化或权限被收回时，重新打开组织核对，不自动重发。
4. **受保护登录** 会把网站用户名和密码发送给上方团队服务，再由它驱动浏览器。仅用独立测试账号。输入同源登录页和网页上实际的用户名标签、密码标签、按钮文字、成功页标题，最后点 **登录并共享**。看到“会话已保存”后返回并重新打开复核。不要截取已经填入的表单。服务未启用该能力时会显示[不可用提示](vault-disabled.png)。请管理员核实服务的加密配置、受保护浏览器镜像 `PROTECTED_BROWSER_IMAGE` 和安全配置 `PROTECTED_BROWSER_SECCOMP_PROFILE`，客户端不会自动改用普通浏览器。
5. 清理测试时先 **撤销会话**，再取消 Bot 授权、删除共享登录项。撤销保留授权，其他终端如需登出请到原网站操作。最后退出团队账号。客户端回退不能撤销服务器上的写入。

[中文列表](vault-zh.png) · [默认授权](vault-zh-add.png) · [中文撤销核对](vault-zh-revoke.png) · [授权变化](grant.png) · [提交前提示](consent.png) · [登录后](signed.png) · [撤销后](revoked.png)

## 查看与导出

在 **组织管理 → 审计记录** 按操作、操作人、空间、结果或时间筛选。时间按本地时间填写，结束时刻不含在内。管理员可查组织内事件，普通成员只能查自己的事件。每页最多 50 条。可用 `credential.changed` 找到测试会话变更。没有权限或没有匹配记录时，不要改用其他组织的数据。

**导出** 会请求所有匹配记录，服务会记录这次导出。文件包含标识、网络信息和元数据，勿进仓库或公开传递。选择仅自己可访问的文件夹和新的 `.jsonl` 文件名，已有文件不会覆盖。超过 32 MiB 时请缩小时间范围。提示不确定时先核对文件和审计记录。取消选择不会发起下载。[筛选](audit.png) · [保存后](exported.png)

## 仅在可销毁的环境验证删除

保留一个自己拥有的组织。对另一个空测试组织展开 **删除组织**，核对组织 ID、名称和访客影响，按原大小写输入名称。课堂演示到[确认页](delete-check.png)即取消。实际确认会永久删除该组织，访客失去访问权。其他正式成员仍在、组织名称变化或只剩最后一个自有组织时均应阻止。测试仅删除临时数据库中的合成组织，未操作真实账号。

## 本轮验收

| 核对项 | 实测结果 | 范围 |
|---|---|---|
| [兼容性](upstream.txt) | 固定 ed5775f，临时联测 13e476f，对照 bdad62e。组织、共享登录、导出和浏览器相关文件一致。account.ts 文件有差异，单独比对审计处理函数一致 | 未更新产品基座。见[九个操作](routes.tsv)和[组织接口总表](../organization/routes.tsv) |
| [原版路由和 PostgreSQL](postgres.txt) | 522 次迁移，29/29。管理员分两页得到 50 + 2 个不同事件，普通成员只见自己的 1 条。并发改名、旧授权和重放被拒绝 | 私有 Unix 套接字、临时身份和回环认证。测试数含原版测试，并非 29 个新功能 |
| 同一次 Linux Electron 测试 | 198 次组织 RPC，其中共享登录 36 次。另有空间 36 次、审计 5 次，取消后只下载 1 次，1 条与界面一致，文件仅本人可读写。登出后会话数为 0 | 真 Chrome 运行原版 runBrowser，表单拦截于 example.test，使用随机字段。未连接外网账号，未运行 Docker、出口代理、实际 Bot 使用或生产计费 |
| [英文桌面](desktop.txt)和[中文原生点击](computer-use.txt) | 回环模拟服务，覆盖停用提示、同名 Bot、默认不授权、取消、深色和减少动态效果 | 原生点击没有写入，不能据此推断远端登录成功 |
| [构建与拒绝用例](checks.txt) | 252 通过，1 个 Windows 专属用例跳过，另一组 605 通过。另测目录、越权、过期、文件覆盖、符号链接和错误输入 | CI 运行合约与模拟界面。Windows 实机、移动端 D15、独立签收均待验 |

## 复跑

沿用[空间复跑环境](../team-members/README.md#复跑)，先完成一次性上游检出、依赖安装和 Prisma 生成。使用全新输出目录、临时 HOME、普通用户和启用沙箱的 Google Chrome。本轮使用 PostgreSQL 16.16、Chrome 156.0.8078.79、Python Playwright 1.62.0、Node 24.24.0。不要把生产配置放入测试目录。以下命令在仓库根目录串行执行。

```bash
set -eu
p=work/p10-product-polish
out=$(mktemp -d)
kit="$APP/resources/app/node_modules/ds-bot/src/host/upstream/page-kit"
node "$p/organization-vault/verify-audit.mjs"
for name in organization-vault organization team-members team-board team-asks; do
  node "$p/$name/verify.mjs" "$kit"
done
python -IB "$p/organization/installation.py" "$APP"
bash "$p/team-members/postgres.sh" "$src" "$APP" "$out/live" --chrome
bash "$p/quiet-replay/run.sh" python -uB "$p/team-members/desktop.py" "$APP" "$out/desktop"
bash "$p/inbox/replay.sh" "$APP" "$out/chinese" team-members
(cd "$p/organization-vault" && sha256sum -c SHA256SUMS)
```

省略 `--chrome` 时浏览器由测试替身提供。日志仅记录操作计数，无登录值或原始导出。公开截图均使用临时组织和合成身份。
