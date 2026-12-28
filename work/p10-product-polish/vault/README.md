# 工具密钥 · 从未授权开始

2026-12-27 · [全量对齐 PR #164](https://github.com/CrepuscularIRIS/Hivebot/pull/164) · Linux 局部验证。此处管理 Bot 使用工具时所需的密钥。五模型订阅仍由安装器和 DSH 凭据引用管理。

## 操作

1. 打开「设置 → 工具 → 密钥」。添加一条密钥，选择允许使用的成员。默认不分配。若选「所有 Bot」，以后新建的成员也可用。普通聊天中首次请求保存的卡片默认只给发起成员。
2. 展开保存的条目，勾选成员后点「保存权限」。替换密钥值保留原授权。创建时如遇同名，请用原条目替换。名称会按原版规则转换，如 `hive-test` 会保存为 `HIVE_TEST`。
3. 取消勾选并保存可收回后续调用的授权。点击删除还要二次确认。已经运行的进程可能仍持有值。发生泄露时需在原服务商处撤销或轮换。
4. DS-Bot 原生本地存储默认按系统用户限制读取，静态加密可在同页另行启用。请勿提交或转发配置目录。

![默认没有 Bot 获授权](default.png)

## 证据

[原版界面](https://github.com/Fei-Craft/DS-Bot/blob/e818174f1d48b06150989ee21239c2ed5bf05e66/ds-bot/src/client/secret-card.js)在新增后默认允许所有 Bot。Hivebot [适配](../../../integrations/rakazo/vault_scope.py)复用原生表单、成员头像、存储和脱敏。新建表单与 Host 同时阻止重复创建。没有迁移或重写用户已有权限。

Linux 空 HOME 操作真实 Electron 页面。用一次性随机值测试无授权保存、同名冲突、[只分配 Chief](assigned.png)、替换、[撤权和删除确认](revoke.png)。通过 Host 查询返回的范围，核对状态中不含测试值。测试数据随临时目录清理。原生请求卡的作用范围用组件测试验证，未使用真实提供商。

首次运行 113 项原版 Host 相关测试，10 项依赖原版隐式全员授权而失败。构建时单独生成测试副本，对需要授权的用例显式指定全员或测试 Bot，保留全部 Host 断言。3 处组件提交参数预期按新默认修改。额外检查缺省权限、跨 Bot 拒绝、重复创建与撤权。相关 119 项通过，已包含在构建总数内。见[检查记录](checks.txt)和[哈希](SHA256SUMS)。

[Rakazo 的 7 个接口](routes.tsv)仍有差距。批量导入、逐次脱敏审计、多空间权限和重新验证身份后的读取待补。当前没有开放已保存明文回读。

按[本轮基线](../PLAN.md)构建后，在仓库根目录用装有 Playwright 的 Python 运行。

```bash
app="$HOME/.local/share/hivebot-win/current"
python3 -Bu work/p10-product-polish/vault/desktop.py "$app" "$(mktemp -d)"
(cd work/p10-product-polish/vault && sha256sum -c SHA256SUMS)
```
