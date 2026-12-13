#!/usr/bin/env python3
import io
p = "/tmp/bot-wt/r46/scripts/tests/evidence_readme_sources_test.py"; s = io.open(p, encoding="utf-8").read()
def rep(o, n):
    global s
    assert s.count(o) == 1, (o[:60], s.count(o))
    s = s.replace(o, n)
rep('''    readme.write_text("# m99\\n\\n## 复现\\n\\npython3 patches/mk99.py .\\nbash patches/rerun-9.sh <检出>\\n", encoding="utf-8")
    assert undisclosed(page) == {"r99-run": ["mk99.py"], "r77-src": ["rerun-9.sh"]}''',
    '''    readme.write_text("# m99\\n\\n## 复现\\n\\npython3 patches/mk99.py .   # 要 /tmp/r99-run 在\\nbash patches/rerun-9.sh <检出>\\n", encoding="utf-8")
    assert undisclosed(page) == {"r77-src": ["rerun-9.sh"]}''')
rep('''    readme.write_text("# m99\\n\\n## 复现\\n\\npython3 patches/mk99.py .\\nbash scripts/eval-99.sh\\n", encoding="utf-8")
    assert undisclosed(page) == {"r99-run": ["mk99.py"], "bot-demo-099": ["eval-99.sh"]}''',
    '''    readme.write_text("# m99\\n\\n## 复现\\n\\npython3 patches/mk99.py .   # 要 /tmp/r99-run 在\\nbash scripts/eval-99.sh\\n", encoding="utf-8")
    assert undisclosed(page) == {"bot-demo-099": ["eval-99.sh"]}''')
io.open(p, "w", encoding="utf-8").write(s); print("ok")
