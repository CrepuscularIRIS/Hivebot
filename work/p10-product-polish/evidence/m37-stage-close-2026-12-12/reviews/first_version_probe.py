# 复原第一版的查法（headings 不跳过围栏代码块），在 f86ad56a 的页上逐页和最终版比
import importlib.util, re, sys
from pathlib import Path
p = Path("/tmp/r45-review/t-ba8a/scripts/tests/evidence_readme_sources_test.py")
spec = importlib.util.spec_from_file_location("guard", p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def headings_v1(lines):
    for i, line in enumerate(lines):
        mm = m.HEADING.match(line)
        if mm: yield i, len(mm.group(1)), mm.group(2)
def reproduce_v1(txt):
    lines = txt.splitlines()
    found = [(i, level) for i, level, title in headings_v1(lines) if "复现" in title]
    if not found: return None
    start, level = found[0]
    end = next((i for i, lvl, _ in headings_v1(lines) if i > start and lvl <= level), len(lines))
    return "\n".join(lines[start:end]), start, end, lines
def gaps_v1(page):
    scripts = m.page_scripts(page)
    if not scripts: return {}
    rd = page / "README.md"
    where = rd.read_text(encoding="utf-8", errors="replace") if rd.is_file() else ""
    sec = reproduce_v1(where)
    if sec is not None: where = sec[0]
    dirs = m.tmp_dirs(scripts)
    return {top: sorted(names) for top, names in sorted(dirs.items()) if "/tmp/" + top not in where}
for tree in ("/tmp/r45-review/t-f86",):
    E = Path(tree) / "work/p10-product-polish/evidence"
    v1 = {pg.name: gaps_v1(pg) for pg in m.pages_with_scripts(E)}
    v1 = {k: v for k, v in v1.items() if v}
    v2 = m.gaps(E)
    print(tree, "v1 pages:", len(v1), sorted(k[:3] for k in v1), " v2 pages:", len(v2))
    false_pages = []
    for k in sorted(v1):
        a, b = set(v1[k]), set(v2.get(k, {}))
        extra = sorted(a - b)
        if extra:
            false_pages.append(k[:3])
            rd = E / k / "README.md"
            txt = rd.read_text(encoding="utf-8")
            sec = reproduce_v1(txt)
            print("  %-4s v1 dirs=%d v2 dirs=%d  false dirs=%s  v1 section lines %d..%d of %d" % (k[:3], len(a), len(b), extra, sec[1] + 1, sec[2], len(txt.splitlines())))
            # show where the false dirs are written in the README (line numbers)
            for d in extra:
                ln = [i + 1 for i, l in enumerate(txt.splitlines()) if "/tmp/" + d in l]
                print("       /tmp/%s written at README lines %s" % (d, ln[:8]))
    print("  pages with false dirs:", len(false_pages), false_pages)
    print("  pages flagged only by v1:", sorted(k[:3] for k in v1 if k not in v2))
