# 连接器 · 本机 MCP 连接、重试和授权

2026-12-27 · [PR #164](https://github.com/CrepuscularIRIS/Hivebot/pull/164) · Linux 空 HOME，真实 Electron 和 DSH，测试服务为仓库内的[只读样例](fixture.py)。只读描述样例的功能。启动本机命令本身就会执行程序，授权给 Bot 前也应先确认程序可信。

## 如何试用

在 Ubuntu 或 WSL 的仓库根目录运行 `realpath work/p10-product-polish/connect-apps/fixture.py`。打开「设置 → 连接 → 自定义 → 命令」，名称填 Field Notes。命令填 `/usr/bin/python3 -IB "/实际路径/fixture.py"`，将引号内替换为前一步输出。不要把密钥写入命令行。

1. 添加后查看状态。只有连接就绪才计入已连接。程序不存在时会显示[待处理](pending.png)，修复路径或文件后点「重试」，成功后出现[已连接](ready.png)。
2. 在「设置 → 团队 → 全部 Bot」选择 Chief，找到 Field Notes。手动[打开](allowed.png)或[撤销](revoked.png)。新建和导入的自定义连接器以空白授权开始。后来加入的 Bot 也需单独授权。原来已经配置的连接器沿用原策略。目录内置服务与邮箱各有自己的授权逻辑。
3. 在「设置 → 连接」点击已连接数量，再点[删除](connected.png)。本机测试服务会断开并从列表移除。外部账号仍需单独核实服务商端撤权。

## 复盘与复验

[DS-Bot 原生表单](https://github.com/Fei-Craft/DS-Bot/blob/e818174f1d48b06150989ee21239c2ed5bf05e66/ds-bot/src/client/connectors.js)把带参数的命令整段作为文件名发送，实测启动返回 ENOENT。原版摘要也把错误状态计入已连接。Hivebot 复用原生连接器、重试、详情开关与工具过滤，将[命令和参数](../../../integrations/rakazo/connector-command.mjs)分开传入 stdio，支持带空格的引号路径，不展开环境变量，不调用 shell 解析。已存在的错误命令需先移除再添加。连接器列表把未就绪项单列，概览只计就绪的服务。

首次更改权限时，旧客户端的整组开关被拒绝，同名前缀的能力恢复用例失败。修复后对旧接口校验排除列表，另存当前已授权成员，支持后来加入的 Bot 默认关闭。原版冲突回归通过。新界面按 Bot 单独调整。测试中先缺少文件，补上含空格路径的脚本后重试成功。界面开关及 Host 成员列表一致。另用模拟加载器核对新加入成员的工具过滤。[检查输出](checks.txt) · [哈希](SHA256SUMS)。

[Rakazo 连接接口对照](routes.tsv)只记录本机对应行为，OAuth、组织、外部令牌撤销、多账号和真实模型调用仍待验证。另见[工具服务器](../tool-servers/README.md)、[逐项工具审批](../tool-approval/README.md)。本轮与[空间](../spaces/README.md)使用同一机器和基座，Windows 真机待验。

构建后用 Node 24 和安装了 Playwright 的 Python 在仓库根目录运行。

```bash
app="$HOME/.local/share/hivebot-win/current"
node --test integrations/rakazo/connector-command.test.mjs
python3 -Bu work/p10-product-polish/connect-apps/desktop.py "$app" "$(mktemp -d)"
python3 -B work/p10-product-polish/comparison/verify.py
(cd work/p10-product-polish/connect-apps && sha256sum -c SHA256SUMS)
```
