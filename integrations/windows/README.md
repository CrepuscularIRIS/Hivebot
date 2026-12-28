# Hivebot Windows Local 4 开发说明

仓库根目录的两个 CMD 通过 `checkout.sh` 把同一提交的 ZIP 解到 WSL 临时目录。入口脚本固定 LF，避免检出时换行转换破坏构建。`install` 检查当前 index.html 实际引用的 JS 和桌面桥接，运行时清单和打包源码标识，旧版自动重建，`start` 只启动。强制重建用 `update`。CI 要求 9 个入口各跑 2 种退出码。

使用者请看[安装与演示](../../work/p10-product-polish/windows-local/START-HERE.md)。本目录实现 Windows 11 x64 → WSL2 / Ubuntu-24.04 → WSLg / Electron 的本机启动流程。

## 构建来源

- `build.sh` 在用户机器从 [DS-Bot v0.4.15](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15) 获取官方 deb。只解包到临时目录。`../rakazo/build.py` 使用上游源码 `e818174f1d48b06150989ee21239c2ed5bf05e66`。`engine03.py` 固定引擎移植提交、运行时与锁文件，`page_kit.py` 固定 [Rakazo](https://github.com/elie222/rakazo) 的 `ed5775f18219387c9f31d97cae4e241a1c96ea2e`。ZIP 不含 DS-Bot 二进制、生成的桌面、Rakazo 源码检出或用户资料。
- `wish/` 取自 [Poteto Wish Coding](https://github.com/CrepuscularIRIS/poteto-wish-coding) 的本地修订 `c230a27f3505abf58652b5007e407fdeb2914feb`。按 [BSD 3-Clause](wish/LICENSE) 保留所用文件及版权声明。该修订曾仅在本地存在，安装时无需克隆该分支。`../rakazo/wish/prepare.py --fresh` 只从模板取路由，项目自动加入授权为空。旧迁移入口保留原哈希检查。
- `seed.py` 只初始化不存在的团队目录。`team.mjs` 调本地 Host API，保存七个角色、技能包、项目群，再核对模型、工作区和审批。`HIVE_PROVISION` 仅用于初始化，主 Bot 开场延至交互启动。`preview` 只准备 UI 和工作区。`run.sh` 以独立 HOME 和清理后的环境启动。团队目录是明文私有数据，不能作为安装包转交。

## 重建启动包

仓库根目录执行，先暂存新增源文件。`package.py` 根据 Git 文件清单读取工作区，排除远程演示和测试。不要在集成目录新增私有配置。发布前审查 ZIP 清单和差异。

```bash
python3 integrations/windows/package.py
python3 integrations/windows/package.py --check
/usr/bin/python3 -B integrations/windows/keys_test.py
for script in integrations/windows/*.sh; do bash -n "$script" || exit 1; done
node --test integrations/rakazo/{team-routing,pstack-policy,hive-local}.test.mjs
sha256sum downloads/Hivebot-Windows-Local.zip
```

提交更新后的 ZIP 并同步[校验值](../../work/p10-product-polish/windows-local/SHA256SUMS)。Windows CI 的 `windows-test.ps1` 在临时目录中仅替换对 wsl.exe 的调用，真机验收按[表格](../../work/p10-product-polish/windows-local/TEST.md)执行。

安装源由 package.py 从 Git 跟踪文件生成。ZIP 的 integrations/windows/SOURCE.sha256 汇总规范化后的输入名和内容摘要，排除 START-HERE.txt。setup.sh 在切换前将标识写入 releases/build.<ID>.sha256。该值用于识别是否需要更新。校验整个下载请对照 windows-local/SHA256SUMS。回退按原发布目录切换，启动不会触发重建。
