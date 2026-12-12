请复查 PR #77 的第五个提交（只读，不改仓库、不提交、不推送）。

你上一次的结论在 /tmp/r39-run/keep/review43-1.md（在 a695af73 上，通过；阻塞 0 条、不阻塞 7 条）。作者把 7 条处置成了一个新提交：
- 提交 a8f2b8ca（分支 p10-r43-log，已推送，PR #77 的头；13:47:41 -0500）。你的检出 /tmp/bot-wt/r43-review 停在 a695af73，自己动到 a8f2b8ca（git -C /tmp/bot-wt/r43-review checkout --detach a8f2b8ca）；实验只放在 /tmp/r42-review/r43b/ 下，不留在检出里。
- 提交说明：git -C /tmp/bot-wt/r43-review log -1 --format=%B a8f2b8ca；改动：git -C /tmp/bot-wt/r43-review show --stat a8f2b8ca。逐条的处置写在证据页 work/p10-product-polish/evidence/m34-k083-2026-12-12/README.md 的第 7 节，以及 work/LOG.md 第 43 轮「只读审查」「处置（第五个提交）」两段；幻觉日志新记 H-260 到 H-262。

请只核两件事：
1. 你的 7 条是不是都真的改掉了（逐条给「改掉了 / 没改掉 / 改得不对」和证据的行号）。特别是：(1) 判据脚本 gui-footprint-check.sh 的注释和 m34/patches/patch-k083.py 里的替换文本；(2) 新补的三条测试（scripts/tests/ui_footprint_goto_team_test.py：test_a_hidden_button_marked_as_the_current_page_does_not_count、test_only_the_first_team_button_in_the_left_nav_is_picked、test_on_a_bot_detail_page_the_left_nav_still_says_team）能不能拦住你当时的 mA、mB（入库的 mut-5.txt、mut-6.txt 说拦住了——请自己把脚本改坏、跑一遍核对，不要只看入库的输出），以及 mF 那一类是不是仍然只有静态断言拦（README 有没有如实写）；(3) README 第 3 节有没有把「认成功在 Bot 详情页上也成立、是必要的不是充分的」写准；(4)(5) 文件表、提交序号、文档数、build-44.sh 的头注释；(6) 幻觉日志 H-257、H-258 的叫法是不是统一了（同一遍实走不再有第二个叫法）、H-260 到 H-262 的内容对不对得上事实；(7) PLAN 那一行。
2. 这个提交有没有带进新的错：数字（13 → 16 条、6 → 9 条红、五个 → 七个变异、475 → 478 条、sha256 前 16 位 3ca822c691636ca0、结论文件 107 行和 sha256 前 16 位 2d8be5839fa431f8）对着文件和 git 核；入库的核对脚本 verify-r35.sh 在干净检出里跑一遍（bash work/p10-product-polish/evidence/m34-k083-2026-12-12/patches/verify-r35.sh . /tmp/r42-review/r43b/verify，跑完检出要还原干净）；两个测试文件跑一遍（期望 36 passed）。不用起界面，不用跑全量。

规矩和上一次一样：只找真问题，每条附文件、行号和你实际跑的命令与输出；没核的写明没核。结论写到 /tmp/r39-run/keep/review43-2.md，第一行写成「通过；阻塞 N 条、不阻塞 M 条。」，后面分「核过的」「没核的」「阻塞」「不阻塞」四段。写完把行数、sha256 前 16 位、修改时刻回给我。
