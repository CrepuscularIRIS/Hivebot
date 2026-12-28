# 共享空间、邀请和成员权限

2026-12-27 · Local 3 集成分支 · [回到验收表](../comparison/FEATURES.md) · [本机团队目录](../spaces/README.md) · [空间接口逐项记录](../spaces/routes.tsv)

第 14 轮在同一测试入口追加[组织管理与邀请](../organization/README.md)。以下为第 13 轮记录，空间邀请与组织邀请请分开测试。

## 两个账号试用

准备一个可信的 Rakazo 测试服务、空间所有者和一个受邀账号。使用双方自己的邮箱与密码。本机聊天、群派工和 Computer Use 不需要开通此服务。请勿在演示共享屏幕时显示真实邀请链接。

1. 打开 **设置 → 通用 → 打开团队待答**。填写可信 HTTPS 根地址，核对域名后继续登录。HTTP 只允许本机回环地址。点击 **空间成员**。这里的名单来自该服务。本机团队文件夹不会上传。
2. 所有者选中测试空间，点 **创建链接 → 确认 → 显示链接**。在输入框中复制后隐藏，私下交给受邀人。每个链接限一次，显示的有效期由服务返回。离开页面前复制，页面不提供历史链接恢复。发错时可以撤销全部未使用的链接，这也会使同一空间的其他未用邀请失效。
3. 另一账号在同一服务打开 **空间成员**，粘贴链接并点 **预览**。先核对空间、邀请人和共享范围，再点 **加入空间**。空间内的聊天、Bot 和记忆对成员共享。重复打开显示 **进入空间**，不会再次兑换。外部访客只加入获邀空间。
4. 点 **空间规则** 查看模型限制、非所有者的建 Bot 权限、工具数量限制，以及模型、语音、确认规则和凭据各自跟随账号还是空间。此处只读，不展示凭据值，也不改变本地五模型路由、Pstack 或审批。
5. 所有者可以添加组织内候选成员、移除成员。服务允许时还可以启停自动加入。开启会影响现有和后续的组织成员，停止后保留已有成员。非所有者可退出，Bot、会话和例行任务留在原空间。移除与退出都需确认。
6. 验证撤权时刷新访客名单，核对旧链接无法重新加入。名单在回到窗口和可见时每 15 秒复查。关闭弹窗会注销此临时会话。若提示服务端注销未确认，请在原服务检查并撤销残留登录。

链接无效、已过期、已被别人兑换统一提示重新索取。地址与当前服务不同会在本机拒绝。遇到网络异常先重新加载并核对名单、未使用链接数，再决定是否重试。若已建链接但未拿到地址，可与其他管理员核对后撤销全部未用链接再建。程序不会自动重发写请求。

![中文深色成员列表](zh-owner.png)

[空间规则](zh-rules.png) · [390 px 窄窗](zh-narrow.png) · [只读规则的英文对照](rules.png) · [撤权反馈](revoked.png)

## 实测结果与边界

沿用 [PLAN](../PLAN.md) 的 Ubuntu x64、Z790 EAGLE AX、DS-Bot 0.4.15、内嵌 DSH 0.3.0-rc.5、Node 24.24.0。构建继续固定 Rakazo ed5775f。另用 [13e476f 原版路由](https://github.com/elie222/rakazo/blob/13e476fff1d6a5627660706e071ef76047dcf999/apps/api/src/routes/spaces.ts)和[数据库实现](https://github.com/elie222/rakazo/blob/13e476fff1d6a5627660706e071ef76047dcf999/packages/db/src/spaces/space-invites.ts)做兼容性测试。新旧两次核查的[功能和接口名称对照](upstream.txt)相同。接口名称相同不能证明行为一致。

| 验证 | 看到的结果 | 证据 |
|---|---|---|
| 构建和空 HOME | 两组测试分别通过 252 和 605 项，Linux 跳过一条 Windows kernel32 探针。冷启动、重启、导航、六条模拟模型路由通过 | [构建摘要](checks.txt) |
| 原版 PostgreSQL 套件和 Hivebot 主进程 | 在私有 Unix 套接字重放 522 个迁移。上游 25 例加两条跨项目用例均通过。主进程用例 4 个合成用户、111 次 RPC，账号与空间头零错配，含组织成员添加、自动加入启停、主动退出、过期、撤销、撤权后拒绝旧操作。另用测试夹具在服务端设置策略和语音覆盖，读回验证仅对应成员的指定空间生效 | [日志](postgres.txt) · [主进程测试](bridge.ts) |
| Linux Electron → 原版 oRPC → PostgreSQL | 两个账号共 36 次 RPC。预览、加入、重开、移除、再访。只提交一次 accept，最后预览返回 404，剩余登录会话为零 | [预览](live-preview.png) · [加入](live-joined.png) · [失效](live-denied.png) · [断言](live.ts) |
| Electron + 回环模拟服务 | 创建后按需显示、隐藏、全部撤销、切换、规则来源与撤权清空。重复打开只提交一次 | [日志](desktop.txt) · [脚本](desktop.py) |
| Linux 原生输入 | CuaDriver 在隔离 Xvfb 内完成中文入口、规则、移除与取消。Playwright 填表并检查深色窄窗和减少动效，滚动与内容宽度均为 340 px | [前台点击记录](computer-use.txt) |
| 请求防护 | 拒绝跨域、畸形、过期、过多邀请和变更的预览、名单。退出与权限重读并发时，修复前模拟服务收到第 3 次写尝试，修复后仅有预设的两次失败注入。无网络自动重发 | [负向回归](verify.mjs) · [结果](checks.txt) |

联测复用了上游[测试夹具](https://github.com/elie222/rakazo/blob/13e476fff1d6a5627660706e071ef76047dcf999/apps/api/src/spaces/space-members.postgres.test.ts)的路由与事件依赖。登录和会话适配、计费、后台任务与沙箱使用测试替身。PostgreSQL 使用临时库所有者连接，未单独验收低权限数据库角色。未接触真实账号、邮件或商用服务。Windows 人工交互、独立验收、邮件发送、策略及设置覆盖的写入、同源以外的部署、批量成员和长名单体验待核。

## 交付复查

- [公开下载与 Git 更新](public.txt)使用 7bf499e54 的试用包。旧检出从 d88b5f889 快进，另一次从 GitHub 全新检出。两份副本与匿名下载的 ZIP 逐字节一致，299 个条目。测试环境为 Linux，Git 设为 core.autocrlf=true。文件中的 93 是该提交的检查范围。后续扩展清单校验不改变安装包。
- [计时演示](timing.txt)在同一 Linux 构建上连续执行[演示脚本](../demo-local/mvp1-demo-script.md)，模型回复来自回环测试服务。核对[派工、恢复和审批记录](delivery.txt)。早期日志的 ZIP 指外观包 hivebot-sand.zip，此后明确打印文件名。Windows 试用包使用[单独的校验值](../windows-local/SHA256SUMS)。
- [文件校验](SHA256SUMS)覆盖本目录脚本、记录和截图。在本目录执行 `sha256sum -c SHA256SUMS`。开发中首次启动脚本缺少模式变量，修正后又遇到旧主题不可选，已按当前默认主题修复。增加跨空间用例后，旧断言对两次个人空间规则请求仍期待共享空间编号，改为按测试选择逐次比对。

## 复跑

从仓库根目录执行。APP 指向本轮集成版的 Linux 安装根目录。需要 Node 24、Python、Playwright、websocket-client、Xvfb、xauth 和 Fluxbox。每次使用新的输出目录。以下桌面测试不会接管日用桌面。

```bash
set -eu
p=work/p10-product-polish
out=$(mktemp -d)
kit="$APP/resources/app/node_modules/ds-bot/src/host/upstream/page-kit"
for name in team-asks team-board team-members; do node "$p/$name/verify.mjs" "$kit"; done
bash "$p/quiet-replay/run.sh" python -uB "$p/team-members/desktop.py" "$APP" "$out/desktop"
bash "$p/inbox/replay.sh" "$APP" "$out/chinese" team-members
```

用全新、一次性的上游源码目录和独立 HOME。需要 pnpm 12.18.0 和 PostgreSQL 16 的客户端与服务端命令。测试脚本使用随机私有目录，不启动 TCP 数据库，不使用日用数据库。复跑机上的 pnpm 即使指定 frozen 也在临时目录给锁文件增加了 25 行。上游对照用另一份无改动的检出，Hivebot 安装包未包含此测试副本。

```bash
rev=13e476fff1d6a5627660706e071ef76047dcf999
src="$out/rakazo"
git init -q "$src"
git -C "$src" fetch --depth=1 https://github.com/elie222/rakazo.git "$rev"
git -C "$src" checkout -q --detach FETCH_HEAD
mkdir "$out/home"
(cd "$src"
 env -i HOME="$out/home" PATH="$PATH" LANG=C.UTF-8 CI=true pnpm --filter '@rakazo/api...' install --frozen-lockfile --ignore-scripts
 cd packages/db
 env -i HOME="$out/home" PATH="$PATH" LANG=C.UTF-8 CI=true ./node_modules/.bin/prisma generate)
bash "$p/team-members/postgres.sh" "$src" "$APP" "$out/live"
```

另备上游 fcdef28 和 13e476f 两份干净检出，设置 NODE_PATH 指向安装 TypeScript 的 node_modules，执行下列清单对照。

```bash
PREV=fcdef2835cbf3aa2481590c3e8e07edf5df28f21 NEXT="$rev" \
  bash "$p/comparison/routes/check-dec27.sh" "$OLD_TREE" "$NEW_TREE"
```

回退集成包按 [Windows 说明](../windows-local/START-HERE.md) 操作。本机回退不会撤销服务上的成员变更。测试结束请由所有者核对名单、自动加入状态和未用链接，并退出两个测试账号。
