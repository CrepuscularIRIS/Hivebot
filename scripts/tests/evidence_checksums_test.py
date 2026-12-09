r"""证据目录里的 SHA256SUMS 必须跟着仓库走、并且一直是准的（p10 第 24 轮补）。

背景：2026-12-09 查出两类错。m10 的 SHA256SUMS 是在 worktree 里用绝对路径生成的，合并后那个目录一删，
`sha256sum -c` 全是「No such file or directory」。另外 7 个早先的证据目录，在第 21 轮改过判据脚本、加过文件、
去掉过日志之后没有重新生成清单，在 main 上校验不过或漏登记文件——一直没有工具查。
这里对 work/p10-product-polish/evidence 下每一份 SHA256SUMS 查三件事：路径都是相对它自己目录的；
在本目录里校验通过；目录里入库的文件没有漏登记的（本地没入库的日志不算）。
清单里也不许列 git 忽略的东西（__pycache__、.pyc、没入库的文件）。

生成或更新清单，在证据目录里跑（临时文件不要放在本目录，否则 find 会把它也列进去）：
  find . \( -type f -o -type l \) ! -name 'SHA256SUMS*' -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > /tmp/某处/sum
  cp /tmp/某处/sum ./SHA256SUMS && sha256sum -c --quiet SHA256SUMS
"""
import pathlib
import subprocess

REPO = pathlib.Path(__file__).resolve().parents[2]
EVIDENCE = REPO / "work" / "p10-product-polish" / "evidence"
MANIFESTS = sorted(EVIDENCE.rglob("SHA256SUMS"))


def listed_paths(manifest):
    out = set()
    for line in manifest.read_text(encoding="utf-8").splitlines():
        digest, sep, path = line.rpartition("  ")
        assert sep and len(digest) == 64, (str(manifest), line)
        path = path.lstrip("*")
        out.add(path[2:] if path.startswith("./") else path)
    return out


def test_there_are_manifests_to_check():
    assert len(MANIFESTS) >= 4, MANIFESTS


def test_every_manifest_uses_paths_relative_to_its_own_directory():
    bad = []
    for m in MANIFESTS:
        for path in listed_paths(m):
            if path.startswith("/") or ".." in pathlib.PurePosixPath(path).parts or path == "":
                bad.append((str(m.relative_to(REPO)), path))
    assert bad == [], bad


def test_every_manifest_verifies_inside_its_own_directory():
    failed = []
    for m in MANIFESTS:
        r = subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=m.parent, capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            failed.append((str(m.relative_to(REPO)), r.returncode, (r.stdout + r.stderr).strip().splitlines()[:2]))
    assert failed == [], failed


def tracked_files(directory):
    """git 跟踪的文件。清单管的是入库的文件；本地没入库、被 .gitignore 挡着的日志不算（主工作区里就有）。"""
    r = subprocess.run(["git", "ls-files", "-z", "--", "."], cwd=directory, capture_output=True)
    assert r.returncode == 0, r.stderr
    return [p for p in r.stdout.decode("utf-8").split("\0") if p]


def test_no_manifest_lists_what_git_ignores():
    """清单只列入库的文件。跑 pytest 会在证据目录的 scripts/__pycache__ 里留下 .pyc（被 .gitignore 挡着），
    重新生成清单时会被 find 列进去——合并以后别的检出里没有它，校验就红（第 27 轮合并后出过）。"""
    bad = []
    tracked = {str(m.relative_to(REPO)): set(tracked_files(m.parent)) for m in MANIFESTS}
    for m in MANIFESTS:
        for rel in sorted(listed_paths(m)):
            if "__pycache__" in pathlib.PurePosixPath(rel).parts or rel.endswith((".pyc", ".log")):
                bad.append((str(m.relative_to(REPO)), rel))
            elif rel not in tracked[str(m.relative_to(REPO))]:
                bad.append((str(m.relative_to(REPO)), rel + "（没有入库）"))
    assert bad == [], bad

def test_no_tracked_evidence_file_is_left_out_of_its_manifest():
    left_out = []
    for m in MANIFESTS:
        listed = listed_paths(m)
        for rel in tracked_files(m.parent):
            if pathlib.PurePosixPath(rel).name.startswith("SHA256SUMS"):
                continue
            if rel not in listed:
                left_out.append((str(m.relative_to(REPO)), rel))
    assert left_out == [], left_out