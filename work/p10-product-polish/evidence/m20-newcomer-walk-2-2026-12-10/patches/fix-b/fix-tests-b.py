#!/usr/bin/env python3
'''第 34 轮返修：给 newcomer_docs_test.py 追加两条测试（只读审查 N4：新写法守得窄）。¤ 代表反引号。'''
import sys
from pathlib import Path
P = Path('/tmp/bot-wt/r34/scripts/tests/newcomer_docs_test.py')
s = P.read_text(encoding='utf-8')
assert 'def block_after(' not in s
add = '''

def block_after(s, marker):
    i = s.index(marker)
    return code_blocks_any(s[i:])[0]


def test_the_key_examples_stay_on_one_line_so_a_pasted_block_cannot_leak_the_key():
    """第二个新人提的第 1 条，加上只读审查的粘贴实验（m20 的 reviews/paste/）：两行的示例
    （read 一行、脚本一行）整块粘进来时，key 会留在命令行上、被当成命令执行；单行写法在试过的
    几种粘法下都正常。所以两处给 key 的示例都只许一行。"""
    s = text("scripts/dsbot-provision/README.md")
    step8 = block_after(s, "### 8. ")
    method_b = block_after(s, "方法 B —— ")
    for block, head in (
        (step8, "read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY; scripts/model-check.sh"),
        (method_b, "read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY"),
    ):
        lines = [ln for ln in block.splitlines() if ln.strip()]
        assert len(lines) == 1, lines  # 只有一行：整块粘进来也只执行到 read 为止
        assert lines[0].startswith(head), lines[0][:80]
        assert not re.search(r"read -r(?!s)", block), block  # 去掉 -s 会回显
        assert not re.search(r"DSH_LITELLM_API_KEY=\\S", block), block  # 别的把 key 写进命令行的写法
    assert "key 不进 shell 历史" in step8


def test_the_second_walk_is_pinned_by_its_numbers_and_its_unverified_steps():
    """第二个「新人」那一遍（证据 m20）新写的数和没验证到的事，别处转述时不能走样。"""
    rec = [ln for ln in text("scripts/dsbot-provision/README.md").splitlines() if "2026-12-10（第四次" in ln]
    assert len(rec) == 1
    for must in ("从开始做算", "14 分 49 秒", "26 分 08 秒", "约 8 分钟"):
        assert must in rec[0], must
    ac = text("docs/product/ACCEPTANCE.md").splitlines()
    row = [ln for ln in ac if ln.startswith("| AC-1 ") and "26 分 08 秒" in ln]
    assert len(row) == 1
    for must in ("14 分 49 秒", "26 分 08 秒", "没有验证到「在设置里粘 key」"):
        assert must in row[0], must
    para = [ln for ln in ac if "子代理 newcomer-2" in ln]
    assert len(para) == 1
    for must in ("26 分 08 秒", "没有验证到「在设置里粘 key」"):
        assert must in para[0], must
    rn = text("docs-public/RELEASE-NOTES.md").split("## 2026-12-10 · 第二个")[1]
    assert "14 分 49 秒" in rn.split("\\n## ")[0] and "26 分 08 秒" in rn.split("\\n## ")[0]
'''.replace('¤', chr(96))
if '--write' in sys.argv:
    P.write_text(s.rstrip('\n') + '\n' + add, encoding='utf-8'); print('appended')
