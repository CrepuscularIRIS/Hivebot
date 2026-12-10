#!/usr/bin/env python3
'''第 34 轮返修： newcomer_docs_test.py 的断言补全（重做版：两条新测试之外的五处）。'''
from pathlib import Path
P = Path('/tmp/bot-wt/r34/scripts/tests/newcomer_docs_test.py'); s = P.read_text(encoding='utf-8')
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:60]); s = s.replace(old, new)
rep('''    assert "（在本页后面的第 8 步）" in s and "多半还是 0 条" in s
''', '''    assert "（在本页后面的第 8 步）" in s and "多半还是 0 条" in s
    # 只读审查 R1：这句就在 5b 的末尾，不能再写「下面的第 5b 步」
    assert "走完上面这四步，那里多半还是 0 条" in s and "走完下面的第 5b 步" not in s
''')
rep('''    for must in ("从开始做算", "14 分 49 秒", "26 分 08 秒", "约 8 分钟"):
        assert must in rec[0], must
''', '''    for must in ("从开始做算", "14 分 49 秒", "26 分 08 秒", "约 8 分钟"):
        assert must in rec[0], must
    assert "（插件只监听 Chief 自己的对话）" in text("scripts/dsbot-provision/README.md")  # 「记账 0 条是预期」的依据
    # 只读审查 R4：直接运行 AppImage 这条路这一遍没走成；作者之外走过两次
    assert "唯一没走成的一步是一键块 ① 直接运行 AppImage" in rec[0]
    ac = text("docs/product/ACCEPTANCE.md")
    assert "作者之外只走过两次" in ac and "作者之外只走过这一次" not in ac
    plan = text("work/p10-product-polish/PLAN.md")
    assert "只有子代理走过两次" in plan and "只有子代理走过一次" not in plan
''')
rep('''    ac = text("docs/product/ACCEPTANCE.md").splitlines()
    row = [ln for ln in ac if ln.startswith("| AC-1 ") and "26 分 08 秒" in ln]
''', '''    ac = text("docs/product/ACCEPTANCE.md")
    row = [ln for ln in ac.splitlines() if ln.startswith("| AC-1 ") and "26 分 08 秒" in ln]
''')
rep('''    para = [ln for ln in ac if "子代理 newcomer-2" in ln]
''', '''    para = [ln for ln in ac.splitlines() if "子代理 newcomer-2" in ln]
''')
rep('''        assert "libfuse.so.2" in block and "排障表第一行" in block, rel  # 干净的 Ubuntu 24.04 直接运行必然失败，要就地指路
''', '''        assert "libfuse.so.2" in block and "排障表第一行" in block, rel  # 干净的 Ubuntu 24.04 直接运行必然失败，要就地指路
        assert "改用解包目录里的 AppRun 启动" in block and "解包后再跑" not in block, rel  # 再跑同一行还是同样的错，不能含糊
''')
P.write_text(s, encoding='utf-8'); print('tests patched')
