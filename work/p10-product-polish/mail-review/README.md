# 发送前核对地址与主题

新邮件须有主题，回复可留空。支持纯邮箱和带显示名的地址。带逗号的名字请加双引号，例如 `"Lee, May" <may@example.test>`。收件人和抄送合计最多 10 人。歧义地址或[重复收件人](duplicate.png)会保留草稿并提示修改。以核对页列出的实际邮箱为准。

第 28 轮、主线改版号前的 Linux [桌面记录](desktop.txt)共 33 次前台点击。[两位收件人和两位抄送人](recipients.png)仅核对后返回。另一个[回复](reply.png)只投递到临时模拟器一次。未对外发信。对照[上游地址解析](compare.mjs)和[客户端行为](checks.txt)，优先拒绝有歧义的输入。[构建记录](build.txt)保留首次超时，诊断只输出阶段、状态和耗时。后续 [Local 4](../local-4/README.md) 复验安装包及邮件桥接逻辑。

按[团队邮件](../team-mail/README.md)准备隔离环境。Node 24 下运行以下检查，APP 指向装配完成的桌面，另两个目录为对应上游检出。

```bash
node --test integrations/rakazo/mail-addresses.test.mjs
node work/p10-product-polish/mail-review/compare.mjs "$ED5775F" "$E1279B9"
node work/p10-product-polish/team-mail/verify.mjs "$APP"
```
