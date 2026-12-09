# DSH 开发规范与交付凭据复核

开发规范对照 Autopilot Dev 的公开提交 `a1a36020b667ff6af759b0d19b834e6a2e0ba2b1`，包版本 `0.9.1-autopilot.4`。对照项包括 Wish 与用户原话的边界、异步提议、长期 Goal 触发、Worker 的验证责任，以及一次独立 Lite 审查。项目的开发 profile 与接收者实际运行 DS-Bot 的 profile 分开。[顾问契约](https://github.com/CrepuscularIRIS/autopilot-dev/blob/a1a36020b667ff6af759b0d19b834e6a2e0ba2b1/po06/ADVISOR.md) · [触发逻辑](https://github.com/CrepuscularIRIS/autopilot-dev/blob/a1a36020b667ff6af759b0d19b834e6a2e0ba2b1/po06/lib/meta-supervisor.js)

| 核对项 | 复跑方式及本轮观察 |
|---|---|
| 交付给没有团队账户的人 | 在仓库根运行 `python -m pytest -q -p no:cacheprovider scripts/tests`，91 项通过。新增用例在隔离目录放入合成的旧开发 key，确认空 home 真模型回归仍返回 3，且没有创建测试 home；显式测试凭据文件仅按数据解析；发布脚本跳过嵌套 .env 和用户凭据，同时正常复制普通文件。 |
| 模型连通性诊断 | `bash scripts/tests/model_check_test.sh`，本地模拟网关 10 项通过，覆盖缺 key、错误 key、模型不存在及正常回复。 |
| Windows 发布产物 | 在 downloads 目录运行 `sha256sum -c SHA256SUMS`。交付 ZIP 仍是 e6ed475f65dc9d35182a8c310f4183a566eb437c3845f963db728a0db9abc9f3。逐项检查 ZIP 条目、常见凭据文件名和模型密钥形式，未发现匹配项。Windows 实际安装、健康读数与群聊截图见[对应包的实跑记录](../m4-windows-2026-12-09/README.md)。 |
| 增强包的 Linux 等价回归 | 对隔离试验目录运行 `scripts/win-package/verify-overlay-linux.sh`，取消 DSH_LITELLM_API_KEY、DSBOT_KEYFILE 和 LITELLM_MASTER_KEY；102 项通过。此用例检查安装与撤销语义。 |
| 历史复跑脚本 | 更新了仍可执行的脚本的取 key 方式和对应校验清单。以前的日志、截图、模型结果可按其原提交复核。旧清单中的 soak.log 在干净 checkout 中未跟踪；核对原实验机的同名文件，与原清单 SHA-256 相符。 |

本轮只用合成凭据验证凭据处理。DSH 顾问实际调用、真实模型对话与独立外组签字须由各自环境产生记录。
