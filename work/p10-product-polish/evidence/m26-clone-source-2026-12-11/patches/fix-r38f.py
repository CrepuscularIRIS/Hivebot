#!/usr/bin/env python3
"""第二次复核不阻塞第 6、8 条的代码改动：work_status 的连接也放进 try；fresh-boot.sh 的 A4.1 读不到（退出码 4）单独一行。
用法：python3 fix-r38f.py <分支工作树>"""
import sys
from pathlib import Path
R = Path(sys.argv[1]).resolve()


def patch(rel, pairs):
    p = R / rel
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (rel, s.count(old), old[:60])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8")


patch("scripts/fresh_boot_evidence.py", [
    ('    con = sqlite3.connect("file:{}?mode=ro".format(db), uri=True, timeout=5)\n'
     '    try:\n'
     '        rows = con.execute("select status from works where work_ref = ?", (ref,)).fetchall()\n'
     '    except sqlite3.Error as e:\n'
     '        return None, "coordination-db-error（{}）".format(str(e).strip())\n'
     '    finally:\n'
     '        con.close()\n',
     '    con = None\n'
     '    try:\n'
     '        con = sqlite3.connect("file:{}?mode=ro".format(db), uri=True, timeout=5)   # 连接本身出错也算读不到（退出码 4），不是 traceback\n'
     '        rows = con.execute("select status from works where work_ref = ?", (ref,)).fetchall()\n'
     '    except sqlite3.Error as e:\n'
     '        return None, "coordination-db-error（{}）".format(str(e).strip())\n'
     '    finally:\n'
     '        if con is not None:\n'
     '            con.close()\n'),
])
patch("scripts/fresh-boot.sh", [
    ('  0) echo "A4.1 OK: $OUT（等到 worker 把 W1 做完才停引擎）";;\n'
     '  *) echo "注意（A4.1）：$OUT——停引擎的时候 worker 接的第一件委派还没有做完；它要是留着没回答的提问，后面第 5 步 Chief 的 New part 会被拒（K-081）";;\n',
     '  0) echo "A4.1 OK: $OUT（等到 worker 把 W1 做完才停引擎）";;\n'
     '  4) echo "注意（A4.1）：读不到 worker 接的第一件委派的状态——$OUT；这一步照旧往下走，后面第 5 步要是不过先看这里";;\n'
     '  *) echo "注意（A4.1）：$OUT——停引擎的时候 worker 接的第一件委派还没有做完；它要是留着没回答的提问，后面第 5 步 Chief 的 New part 会被拒（K-081）";;\n'),
])
print("fixed")
