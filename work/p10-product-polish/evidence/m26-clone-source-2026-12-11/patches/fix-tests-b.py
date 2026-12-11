"""clone_source_test.py 和 engine_pids_test.py 里我自己写错的地方（按内容找行，改完回读）。"""
from pathlib import Path

R = Path("/tmp/bot-wt/r38")


def one(L, needle):
    hit = [i for i, l in enumerate(L) if needle in l]
    assert len(hit) == 1, (needle, hit)
    return hit[0]


p = R / "scripts/tests/clone_source_test.py"
L = p.read_text(encoding="utf-8").split("\n")
i = one(L, 'SUMMARY="$R/summary.txt"')
L[i] = L[i].replace('SUMMARY="$R/summary.txt"', 'SUMMARY="$R/summary.txt"; APPIMAGE=不是真的 AppImage')
i = one(L, "L = [l for l in text.splitlines() if l.startswith(first)]")
L[i] = L[i].replace("if l.startswith(first)]", "if first in l]      # PASS 那一行前面还有 if，不在行首")
i = one(L, 'args = rec.read_text(encoding="utf-8").splitlines()')
assert L[i + 1].strip().startswith("if args != ['ARG=<cd"), L[i + 1]
assert L[i + 2].strip().startswith('bad.append((url, "地址不是单独'), L[i + 2]
L[i:i + 3] = [
    "            calls = [tuple(l[5:] for l in c.splitlines() if l.startswith(\"ARG=<\"))    # 每一次调用一组：第一组是 clone 那条命令",
    "                     for c in rec.read_text(encoding=\"utf-8\").split(\"--\\n\") if c.strip()]",
    "            if not calls or calls[0] != ('cd \"$HOME\" && git clone \"$1\" Hivebot && cd Hivebot', \"_\", url):",
    "                bad.append((url, \"clone 的命令不是把地址当单独一个参数传进去的（带空格会被切碎），或者目录名不叫 Hivebot\", calls[:2]))",
]
i = one(L, "m = re.search(r'^AC1_CLONE_URL=\"")
L[i] = L[i].replace('"${AC1', '"\\$\\{AC1')
one(L, "printf -- '--")      # 记参数的 user 已经改成每次调用都记（上一步改的）
p.write_text("\n".join(L), encoding="utf-8")

p = R / "scripts/tests/engine_pids_test.py"
t = p.read_text(encoding="utf-8")
if "    def pids(self, *args):" in t:
    t = t.replace("    def pids(self, *args):", "    def listed(self, *args):   # 不叫 pids：和 self.pids（这个测试起的替身的进程号）撞名")
    n = t.count("self.pids(")
    assert n == 7, n
    t = t.replace("self.pids(", "self.listed(")
    p.write_text(t, encoding="utf-8")
print("patched")
