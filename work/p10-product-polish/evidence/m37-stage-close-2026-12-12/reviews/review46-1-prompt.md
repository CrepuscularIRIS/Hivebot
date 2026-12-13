你是 Hivebot 项目的只读审查者（CLAUDE.md 里的 reviewer 角色：只找真问题，每条附文件路径、行号和证据）。这一回是阶段收尾的整段审查。

## 环境和纪律
- 只读检出：/tmp/bot-wt/r46-review（提交 ba8a23b7，PR #80 的第一个提交；分支 p10-r45-stage，基于主线 f86ad56a）。不要改它里面的任何文件；不要 git checkout / commit / stash / reset。
- 你自己的草稿目录：/tmp/r45-review/（结论写到 /tmp/r45-review/review46-1.md）。
- 可以读的原件（只读，不要改、不要删）：/tmp/r44-run/postmerge79/、/tmp/r44-run/pr-merge-79.json、/tmp/r45-run/tdd/、/tmp/r45-run/docs-r45a.py、/tmp/r45-run/mk37.py。
- 不要动 /tmp/bot-wt 下别的目录，不要动 /home/lingxufeng/bot 主工作区。不要用 pkill / killall。机器上还有别的活在跑，别起全量 pytest（文档守卫和单条测试可以跑：python3 -B -m pytest -q -p no:cacheprovider <文件>）。
- 中文。结论先行。只报真问题（事实错、判据错、漏项、说法说满、指向失效）；风格意见不报。

## 范围
A. PR #80 的第一个提交（git diff f86ad56a ba8a23b7，57 个文件）：
  1. 新的文档守卫 scripts/tests/evidence_readme_sources_test.py（K-086）：规矩本身写得对不对、查法有没有漏洞（比如名字不在 SCRIPT 正则里、却又被 README 叫人重跑的脚本；「复现」一节的识别；没有 README 的页）；KNOWN_GAPS 表和树里实际缺的是不是逐项一样（自己用它的 gaps() 算一遍）；头注释里的说法（第一遍 13 页、误报 4 页、12 页 58 处、6 页 47 处）对不对。
  2. 六个旧页的改动（m20、m29、m30、m32、m33、m34）：README「复现」里新加的话是不是属实——对照各页 patches/mk*.py 里真正读到的 /tmp 路径逐个核（哪个目录是读的原件、哪个只是文字里提到）。
  3. 证据页 work/p10-product-polish/evidence/m37-stage-close-2026-12-12/：README 里的读数和原件逐项核（merge.txt 对 git、driver.out、pytest.txt、tdd/ 下的输出）；文件表和实际文件对不对；「复现」一节的说法和脚本对不对（verify-r43.sh、k086-regen.sh、old-gen-probe.sh 各自要什么）。
  4. 六个文档的改动（work/LOG.md 第 45 轮、PLAN、ACCEPTANCE、KNOWN-ISSUES、RELEASE-NOTES、AI-HALLUCINATION-LOG 的 H-286 到 H-288）：抽至少 12 组数或事实回到 git 和证据页核；表格形状；有没有说满的话（例如「都」「一定」「不再」）。
B. 阶段的文档集审计（goal 完成标准第 3 条：文档齐全且版本号一致；README、验收表、演示口径逐项标明来源）：
  - docs/product/ACCEPTANCE.md 的验收项（AC-1 到 AC-10 那张表）：每一行的证据指向是否有效、说法和证据页的结论是否一致（抽 5 行，回到证据页核）。
  - docs/product/KNOWN-ISSUES.md：第三节「已经修掉的」里抽 5 条，回到提交和测试核「真的修了」；第一节里的状态有没有过时的。
  - work/p10-product-polish/PLAN.md 第 6 节：勾掉的抽 10 行、没勾的抽 5 行，看有没有和 work/LOG.md、证据明显对不上的。
  - 版本号（DS-Bot 0.4.7、内嵌 DSH、插件 0.1.0）在 README、验收表、更新说明、演示脚本里是否一致；来源标注（Chief、TEAM_TOOLS、界面主体是 DS-Bot 的；插件、安装器、Windows 包、健康检查是我们的）有没有互相矛盾的地方。
C. 代码抽查：git log --since=2026-12-08 --format='%h %s' -- scripts app 里，挑 5 处改动大的判据脚本或安装器改动，看有没有明显问题（只报真问题）。

## 输出
写到 /tmp/r45-review/review46-1.md：
- 第 1 行：结论——「通过；阻塞 N 条、不阻塞 M 条」或「不通过；阻塞 N 条、不阻塞 M 条」。
- 然后逐条：编号（Z1、Z2…阻塞；B1、B2…不阻塞）、文件路径和行号、现象、证据（命令和输出摘录）、建议。
- 最后一节「核过的 / 没核的」：写清楚哪些是亲自跑命令核的，哪些只是读文件。
完成后在回复里给出结论那一行和条数。