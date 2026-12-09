# MVP1 交叉验收记录（待外组填写）

## 1. 人员与现场

演示组 ____　验收组 ____　记录人 ____　提问人 ____　日期 ____
系统及机器型号 ____　提交 ____　DS-Bot / 内嵌 DSH ____　插件版本 ____　模型与网关（去密钥） ____
起始状态 □ 干净系统　□ 预装演示　开始 ____　结束 ____　耗时 ____　人工提示或介入 ____

## 2. 本场流程

按[30 分钟脚本](mvp1-demo-script.md)走 S1 环境、S2 模型与开场、S3 建成员、S4 群聊派活、S5 查结果与权限、S6 核 PR、S7 复盘署名。现场只要缺截图或日志，该项就留作待证。

## 3. AC 逐项核对

“已有”是提交方证据；最后一列由验收方填写现场文件和判定。完整条件见[PLAN §1](../PLAN.md)。

| AC | source | 已有与待核 | 现场证据 / 结论 |
|---|---|---|---|
| 1 新手 30 分钟 | DS-Bot 首启与团队；Hivebot 安装 | 尚缺两个平台首次下载到群聊取回结果的独立计时 | ____ |
| 2 Chief 原生、零回灌 | DS-Bot Chief；Hivebot 插件 | 作者 A6/A7 通过，除数卡片外还需对照每条触发、重启前后实际请求。[实测](../evidence/m1-chief-native-2026-12-08/README.md) | ____ |
| 3 插件可见 | Hivebot | 健康读数可见；主界面实时记账待验。[界面走查](../evidence/m2-ui-footprint-2026-12-08/README.md) | ____ |
| 4 最小权限 | DS-Bot profile；Hivebot 插件 | 作者 A5 通过，恢复旧权限设置可使判据变红。[权限实测](../evidence/m1-permissions-2026-12-08/README.md) | ____ |
| 5 稳定与故障 | DS-Bot 运行与反馈；Hivebot 驱动和诊断 | [20/20 委派](../evidence/m3-soak-20-2026-12-08/README.md)、[三类网关故障](../evidence/m3-fault-injection-2026-12-08/README.md)、[版本门槛](../evidence/m1-version-gate-2026-12-08/README.md)；补桌面自动恢复、完整 20 轮、版本不符 GUI 与每次合并的回归记录 | ____ |
| 6 撤销与还原 | Hivebot | [升级与中断对照](../evidence/m1-installer-upgrade-2026-12-08/README.md)；另验完整文件清单与摘要、默认及清状态两种撤销 | ____ |
| 7 Windows | DS-Bot Windows 基座；Hivebot 增强包 | [Windows 11 干净虚拟机实走](../evidence/m4-windows-2026-12-09/README.md)；新手独立计时与现场签字待补 | ____ |
| 8 演示 | DS-Bot 团队界面；Hivebot 流程、脚本和数据 | 本目录有计时脚本；三遍无人演示待跑 | ____ |
| 9 文档 | Hivebot | 核规格、已知缺陷、验收记录、演示、幻觉日志与更新说明的版本、归属、链接和合入状态 | ____ |
| 10 独立复核 | 外组 | 核对复跑者与执行者身份，附现场命令、输出与签字 | ____ |

## 4. 测试命令与取证

在仓库根运行 `python -m pytest -q scripts/tests`、`bash scripts/tests/model_check_test.sh`。保存命令、退出码和原始输出。要复跑空 home，从[教程的回归小节](../../../scripts/dsbot-provision/README.md)准备专用试验目录（含 0.4.7 的 squashfs-root）和网关，设置 DSBOT_TRIAL 为该目录。回归会重建其中的 home-fresh。

```sh
env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR -u ELECTRON_RUN_AS_NODE \
  DSBOT_TRIAL="${DSBOT_TRIAL:?先指定本次专用试验目录}" bash scripts/fresh-boot.sh
```

检查最后的基座、A3/A4、A5、A6/A7 及退出码。补录本次结果 ____。作者原始[空 home 结果](../evidence/m1-version-gate-2026-12-08/fresh-boot-post-merge-047.txt)、[健康读数](../evidence/m1-version-gate-2026-12-08/health-check-g7.txt)与[界面截图](../evidence/m2-idle-look-2026-12-08/shots/03-chief-page.png)可供对照。

## 5. PR 闭环与复查

样例从 [PR #21](https://github.com/CrepuscularIRIS/Hivebot/pull/21) 追到[合并后回测 #22](https://github.com/CrepuscularIRIS/Hivebot/pull/22)。这对 PR 可查到实施和回测，抽查 #21 的正式 review 列表为空；人工裁决与外组复查待提供。
本次抽查 PR ____　Agent 评审原文 ____　人工裁决人及依据 ____　整改提交 ____　验收方复查证据 ____。缺项转[补丁表](mvp1-patch-list.md)。

## 6. 验收方结论与署名

□ 通过　□ 整改　□ 阻塞　　依据 / 未通过的 AC ____
最有价值的一条 Spec 坏点或 AI 幻觉 ____　关联补丁 ____
验收组及签字 ____　日期 ____　复查日期 ____　复查签字与结果 ____
