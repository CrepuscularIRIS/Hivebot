"""mk24.py 的扩展（复核之后）：收先红后绿的 red-9 / green-17、22ec65fa 上的全量和变异、复核返修之后的第 07 步重跑、复核者的记录。
用法：python3 patch-mk24b.py"""
from pathlib import Path

p = Path("/tmp/r37-run/mk24.py"); s = p.read_text(encoding="utf-8")


def rep(s, old, new, n=1):
    assert s.count(old) == n, (s.count(old), old[:70])
    return s.replace(old, new)


s = rep(s, 'add(RUN / "green-2.txt", "tdd/green-2-first-batch.txt")\n',
        'add(RUN / "green-2.txt", "tdd/green-2-first-batch.txt")\n'
        '# 复核返修（22ec65fa）：对着没改的调用处跑，红的那一条就是 K-076 没改完\n'
        'add(RUN / "tdd-red-9.txt", "tdd/red-9-recheck.txt")\n'
        'add(RUN / "tdd-green-17.txt", "tdd/green-17-recheck.txt")\n')
s = rep(s, 'add(RUN / "model-check-g.out", "mutations/on-87661a7b-model-check-g.txt")\n',
        'add(RUN / "model-check-g.out", "mutations/on-87661a7b-model-check-g.txt")\n'
        'RV = RUN / "run-v"   # 复核返修提交 22ec65fa 的干净检出上跑的\n'
        'for f, rel in (("pytest.txt", "on-22ec65fa-pytest.txt"), ("model-check.txt", "on-22ec65fa-model-check.txt"),\n'
        '               ("mut-r37v.txt", "on-22ec65fa-mut-r37v.txt"), ("mut-r37v.log", "on-22ec65fa-mut-r37v.log.txt")):\n'
        '    add(RV / f, "mutations/" + rel)\n')
s = rep(s, '# 只读审查者的记录，原样入库（recheck.md 复核之后才有）\n',
        '# 复核返修之后的第 07 步重跑（被测 22ec65fa，同一个 home）\n'
        'RVF = ACC / "rerun-v"\n'
        'add(RVF / "rerun-07.driver", "rerun5/foot.driver")\n'
        'for n in (1, 2, 3):\n'
        '    add(RVF / ("rerun-07-%d" % n) / "07-ui-footprint.txt", "rerun5/foot-%d/07-ui-footprint.txt" % n)\n'
        '    for f in sorted(os.listdir(RVF / ("rerun-07-%d" % n) / "shots")):\n'
        '        if f.endswith(".png"):\n'
        '            add(RVF / ("rerun-07-%d" % n) / "shots" / f, "rerun5/foot-%d/shots/%s" % (n, f), "png")\n'
        '# 只读审查者的记录，原样入库（recheck.md 复核之后才有）\n')
s = rep(s, '        add(REV / name, "reviews/" + rel)\n'
           'for sub, rel in (("mutations", "reviewer-mutations"), ("author-mut", "reviewer-reran-author-scripts"), ("tests", "reviewer-tests")):\n'
           '    for f in sorted(os.listdir(REV / sub)):\n'
           '        if (REV / sub / f).is_file():\n'
           '            add(REV / sub / f, "reviews/" + rel + "/" + f)\n',
        '        add(REV / name, "reviews/" + rel)\n'
        'for name, rel in (("recheck.md", "recheck-1.md"), ("recheck-2.md", "recheck-2.md"), ("recheck-mutate.py", "recheck-mutate.py"),\n'
        '                  ("mutations2.log", "recheck-mutations.log.txt")):\n'
        '    if (REV / name).exists():\n'
        '        add(REV / name, "reviews/" + rel)\n'
        'for sub, rel in (("mutations", "reviewer-mutations"), ("author-mut", "reviewer-reran-author-scripts"), ("tests", "reviewer-tests"),\n'
        '                 ("mutations2", "recheck-mutations"), ("author-mut2", "recheck-reran-author-scripts"), ("tests2", "recheck-tests")):\n'
        '    if not (REV / sub).is_dir():\n'
        '        continue\n'
        '    for f in sorted(os.listdir(REV / sub)):\n'
        '        if (REV / sub / f).is_file() and not f.endswith(".log"):   # .log 被 .gitignore 挡着\n'
        '            add(REV / sub / f, "reviews/" + rel + "/" + f)\n')
s = rep(s, 'add(RUN / "review-prompt.md", "patches/review-prompt.md")\n',
        'for f in ("recheck-readings.py", "recheck-run-tests.sh", "recheck-author-mut.sh", "scan3.py"):\n'
        '    add(REV / f, "reviews/reviewer-tools/" + f)\n'
        'add(RUN / "review-prompt.md", "patches/review-prompt.md")\n'
        'add(RUN / "recheck-prompt.md", "patches/recheck-prompt.md")\n')
s = rep(s, '"rerun-f": sum(1 for root, _, files in os.walk(ACC / "rerun-f") for f in files if f.endswith(".png"))}',
        '"rerun-f": sum(1 for root, _, files in os.walk(ACC / "rerun-f") for f in files if f.endswith(".png")),\n'
        '           "rerun-v": sum(1 for root, _, files in os.walk(ACC / "rerun-v") for f in files if f.endswith(".png"))}')
p.write_text(s, encoding="utf-8")
import ast; ast.parse(s); print("mk24.py patched")
