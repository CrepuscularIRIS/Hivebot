# 给所选 Rakazo 服务发送反馈

2026-12-27 · Local 3 集成分支第 24 轮 · D14

仅想试用本地聊天时无需登录。接收方是登录的 Rakazo 服务运营方。反馈不会提交到 Hivebot 仓库。**请勿填写密钥、密码、客户资料或私密聊天。**

1. 在 **设置 → 通用 → 打开团队待答** 核对服务地址，用自己的账号登录。在 **服务端账号 → 发送反馈** 查看服务是否支持此功能。
2. 先选空间，再选 **问题报告** 或 **使用建议**。输入[说明](compose.png)，最多 2,000 个 UTF-16 代码单元。清空正文可以重新选空间。仅发送类型和去除首尾空白的正文。服务通过登录会话和请求头确认账号及空间。不会附加聊天、诊断日志或截图。
3. 点 **核对反馈**，逐项检查[目标、类型和文字](review.png)。点 **返回编辑** 可修改，退出不会提交。确认在三分钟内有效。点一次 **确认发送**，看到[服务回执](sent.png)后再开始下一条。
4. 服务未启用、账号变化或权限收回时，先检查服务和空间。上游限每人每小时五次。遇到[限流](quota.png)时可复制只读正文，退出当前页或会话失效会清空。如果出现“未确认是否送达”，请向服务方核实，应用不会自动重发。已送达的内容没有客户端撤回接口。回退安装版本不会删除服务端记录。

## 验证范围

- DS-Bot 的设置和选择器承载界面。Hivebot 提供核对、登录隔离、一次性确认和故障提示。Rakazo 根据服务能力接收反馈，按账号限流。[版本核查](drift.txt)对应 [Exact 表单](https://github.com/elie222/rakazo/blob/2235b374a0d15f7ac5ab42ab02ea3a4acac7ce25/apps/exact/src/settings/account.contract#L384-L422)、[服务限制](https://github.com/elie222/rakazo/blob/2235b374a0d15f7ac5ab42ab02ea3a4acac7ce25/apps/api/src/routes/account.ts#L157-L167)与[存储](https://github.com/elie222/rakazo/blob/2235b374a0d15f7ac5ab42ab02ea3a4acac7ce25/apps/api/src/account/feedback.ts)。[操作表](routes.tsv)另列。
- [Linux 实走](postgres.txt)在临时 HOME 和独立 Xvfb 中运行 Electron。主按钮用原生点击驱动，选择、填写和断言用 Playwright。上游服务 13e476f、临时 PostgreSQL 和 BillingEmulator 在本机运行。核对空内容、编辑、确认、首次发送只有一条记录、数据库中的用户、空间非空、类型和中英文正文。随后插入四条配额测试数据，第二次发送收到 429，核对正文仍可复制、不能直接重发、离开后清空。另跑上游两个用例。无外发或付费。
- [打包回归](checks.txt)用模拟传输核对指定空间、编号不外露、类型、改名、换账号、过期、重复确认、403、429、500 和丢包。[升级回退](upgrade.txt)为模拟 WSL。未验真实托管、多端、Windows 桌面或独立用户操作。

## 复跑

参照[临时检出](../team-members/README.md#复跑)，准备 Rakazo 13e476f 及依赖、PostgreSQL 16、Node 24、Xvfb、Fluxbox、Playwright 和原生点击驱动。用普通用户运行，APP 指向独立组装的 Linux 应用，src 指向临时上游检出，out 指向临时目录，feedback 必须尚不存在。临时数据库只开放私有 Unix 套接字。

```bash
set -e
p=work/p10-product-polish
node "$p/team-feedback/verify.mjs" "$APP"
bash "$p/team-feedback/postgres.sh" "$src" "$APP" "$out/feedback"
RAKAZO_CHECK_REV=2235b374a0d15f7ac5ab42ab02ea3a4acac7ce25 python3 -B "$p/comparison/routes/dec27-exact.py" "$ED5775F" "$REF7803" "$REF2235" | diff -u "$p/team-feedback/drift.txt" -
(cd "$p/team-feedback" && sha256sum -c SHA256SUMS)
```

复核版本时按[增量清单](../comparison/routes/README.md)设置 NODE_PATH，并分别指定三个独立上游目录。

[三遍演示](timing.txt)用时 99、96、102 秒。[20 轮回环](soak.txt)用时 134.74 秒，重启核对 80 次工具调用。[匿名下载](public.txt)与 Git 快进、干净检出均在 Linux 上核查。[CI](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52191397870) 的 Windows 作业使用真实 cmd.exe 和模拟 WSL。
