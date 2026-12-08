# 事故记录：DS-Bot 的文件被写进了真实的 ~/.dsh（2026-12-08 11:12–11:17）

- 起因：实机走查的只读子代理要试「纯浏览器模式」，裸起 DS-Bot 0.3.8 的 headless 引擎（node host.mjs）时只改了 HOME。它的 shell 继承了 DSH 桌面端会话的 DSH_HOME=/home/lingxufeng/.dsh，DS-Bot 就把真实的 ~/.dsh 当成了自己的数据目录。
- 写了什么（全部是 DS-Bot 自己生成的文件，没有覆盖用户的原有文件）：profiles/ds-bot/（4 个骨架文件）、profiles/app-onboarding.patch.yml 与 profiles/goal.patch.yml（DS-Bot 0.3.8 的 src/app-patch.mjs、src/goal-patch.mjs 每次启动都自建）、bot/（state.json、workspace/）、sessions/ 下一个会话目录、storages/session_projcache 里那个会话的缓存文件、storages/workspace.json 里多一条工作区（path 是 ~/.dsh/bot/workspace，title 是 DS Bot）。
- 那个会话里没有任何对话（解压后 5 个事件，user、assistant、kickoff 都是 0），没有用用户的模型配置发过请求。
- 处置：子代理先把自己识别出的 4 处挪到 /tmp/dsbot-trial/audit/leak-moved；主会话对照 DS-Bot 源码确认两个 patch 文件也是它建的，一并挪走；workspace.json 只删那一条（和旧备份比对，其余 9 条工作区都是用户自己的）。所有挪走的东西归档在 ~/.cache/hivebot-demo/leak-2026-12-08/（内有 README.txt），真实 ~/.dsh 里已无 DS-Bot 的文件。
- 为什么 Electron 方式启动没出事：DS-Bot 的主进程会自己给引擎设 DSH_HOME（home 下的 .ds-bot），scripts/fresh-boot.sh 也显式 export 了 DSH_HOME。只有「裸起 host.mjs」这一条路会吃继承值。
- 防再犯：起引擎前显式设 DSH_HOME，已写进 PLAN 第 3 节、work/LEARNINGS.md 和安装教程的「环境地雷」。
