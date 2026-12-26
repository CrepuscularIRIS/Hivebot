# 2026-12-26 · Linux DSH rc.5 独立升级与回退

[总计划](../PLAN.md) · [npm 读数](npm.txt) · [锁文件变化](delta.txt) · [实际引擎](engine.json) · [运行包核对](packages.txt) · [测试摘要](build.txt)

DS-Bot 固定 0.4.15，Rakazo 固定 ed5775f，保留 Pstack、Node 24.24.0、Cordis 4.2.1 和 CU 0.28.0。仅更新 npm latest 的 @deepseek-ai/dsh 同版依赖。rc.5 是候选版本。未修改默认桌面或安装任何上游分发包。

## 使用与复跑

按[构建说明](../engine03/README.md)准备用户自备的原版程序与上游源代码。使用本次提交，在构建命令中将输出变量改为下方的 app，选择尚不存在的目录。本机已有验证副本，直接运行其中的 local-start.sh 即可。0.3 系列本机启动器共用用户目录。先退出其他窗口，跨版本实用前备份 `/.local/share/hivebot-local-03。若需独立测试，用下方脚本，脚本各自创建临时 HOME。

```bash
app="$HOME/.local/opt/hivebot-rc5"
# 打开测试版
"$app/hivebot/integrations/rakazo/local-start.sh"
# 退出后在仓库根目录复验
root=work/p10-product-polish
proof=$(mktemp -d)
python -B integrations/rakazo/engine03_test.py
bash "$root/rc5/cu.sh" "$app" "$proof/cu"
xvfb-run -a -s '-screen 0 1320x860x24 -nolisten tcp' python -uB "$root/recovery/recover.py" "$app" "$proof/recovery"
(cd "$root/rc5" && sha256sum -c SHA256SUMS)
```

环境见[命令面板](../palette/README.md)和[恢复测试](../recovery/README.md)。CU 脚本需英文 OCR。无需外部模型或开发者凭据。

## 结果

- 旧锁内的 testkit 和本地 ds-bot 可选 peer 仍引用 rc.4，直接升级报 ERESOLVE。同步三个本地包的 DSH 声明，移除旧 DSH 节点，由 npm 11.16.0 重新解析。未使用 force 或 legacy-peer-deps。383 个 DSH 包全部变更，其他 registry 包不变。仍有上游 mafs 的 React peer 警告。CI 校验 2020 条 DSH 依赖引用和 tarball URL。新增的全安装目录校验单独对本次构建运行，今后在 stage 中执行。
- 真实宿主首次及重启匿名拒绝、授权通过、CU 默认关闭。构建测试 167 通过，Windows 探针跳过 1，工具测试 226 通过。使用本机 litellm/ui-replay 在临时团队模拟回复，[宿主被终止后](recover.txt) 3.63 秒重新出现侧栏。[会话与草稿](returned.png)保留，[插件依旧待批](permission.png)，二次退出可手动重试。
- [真实 CU](actions.txt) 在独立显示器输入 hive desk，回车[打开桌面](opened.png)，[只读点击](locked.png)未创建任务。通过搜索进入[操控权限](control.png)和[终端](terminal.png)。回退测试中 type_text 偶发报告成功但[屏幕没有输入](early.png)，复测改用逐键 press_key，验证实际屏幕。
- 回退时退出新版，使用 eb614d90 对应的 hivebot-commands 目录。已用另一空 HOME 对 [rc.4 副本重放](rollback.txt)并[打开看板](rollback.png)。两版不覆盖彼此。此项只证明切换二进制，未验证带真实业务数据的降级。Windows 桌面、真模型和外部服务未验。
