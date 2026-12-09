# Hivebot

Hivebot 把桌面上的 AI 成员组织成一个团队。启动 DS-Bot，给 Chief 选模型，在群聊中交给成员一个任务，再到工作区核对它交回的文件。当前交付基线是 DS-Bot 0.4.7、内嵌 DSH 0.2.2-rc.5 和 SuperAgent 0.1.0。

## 试用

使用者从上游获取基座，同时准备**自己的网关地址、模型 ID 和 API key**。Windows 在安装向导隐藏输入 key；Linux 在本机 Bash 隐藏输入并导出 `DSH_LITELLM_API_KEY`。安装器合并模型与插件设置。运行健康检查可核对 SuperAgent 与 Chief 的绑定及默认审批。[上游 0.4.7 安装包](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.7)

- **Windows 11 x64**：解压 Hivebot 增强包，将上游 x64 exe 放在 setup.bat 旁并运行向导。[外组自动配置与群聊体验](https://github.com/CrepuscularIRIS/Hivebot/blob/81cd7d48/work/p10-product-polish/classroom/START-HERE.md)
- **Linux x64**：首启 AppImage 并退出，按教程用自己的网关配置运行 provision.sh，从同一终端启动。[Linux 安装与撤销](https://github.com/CrepuscularIRIS/Hivebot/tree/codex/mvp1-classroom-report/scripts/dsbot-provision)

## 产品与开发

DS-Bot 提供桌面、Chief、成员、群聊、TEAM_TOOLS 及本地 Agent 的 ACP 接口。Hivebot 的 SuperAgent 作为 DSH 插件跟随 Chief 会话记账，团队维护配置合并、Windows 增强包、健康检查和自动回归。[交付清单与实测记录](https://github.com/CrepuscularIRIS/Hivebot/blob/81cd7d48/work/p10-product-polish/DELIVERY.md)

团队早期研究过 GrokBot 并实现了自建原型；隔离试跑后选择了已有 Chief 和团队界面的 DS-Bot。现行开发流程采用 DSH 原生 PTC 与 Autopilot Dev：Wish 补充用户可能遗漏的需求，顾问跟进实现、提出验证建议，Worker 完成代码和测试，非平凡代码任务接受独立只读审查。开发者在自己的开发 profile 配置顾问；试用桌面产品时只需完成上面的安装。[项目迭代史](https://github.com/CrepuscularIRIS/Hivebot/blob/81cd7d48/work/p10-product-polish/classroom/README.md) · [Autopilot Dev](https://github.com/CrepuscularIRIS/autopilot-dev)

授权范围见随发布树提供的 LICENSE 和 LICENSE-SCOPE.md。
