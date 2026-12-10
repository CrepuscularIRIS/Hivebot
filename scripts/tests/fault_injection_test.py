"""scripts/fault-injection.sh（p10 第 26 轮）：前提不成立时不假通过；接到判定库上。只用临时目录，不起 DS-Bot。"""
import os
import pathlib
import re
import subprocess

REPO = pathlib.Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "fault-injection.sh"


def run(args, env=None):
    e = dict(os.environ, HIVEBOT_REPO=str(REPO))
    e.pop("DSH_LITELLM_API_KEY", None)
    if env:
        e.update(env)
    return subprocess.run(["bash", str(SCRIPT), *args], env=e, capture_output=True, text=True, timeout=60)


def verdict(r):
    m = re.search(r"^(?:[0-9]{2}:[0-9]{2}:[0-9]{2} )?RESULT: (PASS|FAIL \(\d+\)|INCOMPLETE|ABORTED|REFUSED) on DS-Bot ", r.stdout, re.M)
    return m.group(1) if m else None


def trial(tmp_path, version="0.0.0"):
    app = tmp_path / "trial/squashfs-root/resources/app"
    app.mkdir(parents=True)
    (app / "package.json").write_text('{"version": "%s"}\n' % version, encoding="utf-8")
    return tmp_path / "trial"


def code(s):
    """去掉注释后的代码。"""
    return "\n".join(l for l in s.splitlines() if not l.lstrip().startswith("#"))


def test_it_is_on_the_verdict_library():
    s = SCRIPT.read_text(encoding='utf-8')
    c = code(s)
    assert 'verdict_init "故障注入"' in c
    assert c.count("verdict_cleanup ") == 1
    assert re.search(r"^\s*trap ", c, re.M) is None   # 收尾只登记一次，由判定库挂 trap
    assert c.rstrip().endswith("v_done")
    assert "verdict_finish" not in c


def test_no_arguments_refuses_quickly(tmp_path):
    r = run([])
    assert verdict(r) == "REFUSED" and r.returncode == 2
    assert "参数个数不对" in r.stdout + r.stderr
    assert "Permission denied" not in r.stdout + r.stderr


def test_missing_trial_refuses_without_touching_anything(tmp_path):
    r = run([str(tmp_path / "nope"), str(tmp_path / "home")])
    assert verdict(r) == "REFUSED" and r.returncode == 2
    assert not (tmp_path / "home").exists()


def test_trial_without_squashfs_root_refuses(tmp_path):
    (tmp_path / "trial").mkdir()
    r = run([str(tmp_path / "trial"), str(tmp_path / "home")])
    assert verdict(r) == "REFUSED" and r.returncode == 2
    assert "squashfs-root" in r.stdout + r.stderr


def test_relative_home_refuses(tmp_path):
    r = run([str(trial(tmp_path)), "relative/home"])
    assert verdict(r) == "REFUSED" and r.returncode == 2
    assert "绝对路径" in r.stdout + r.stderr


def test_missing_key_refuses_before_starting_anything(tmp_path):
    r = run([str(trial(tmp_path)), str(tmp_path / "home")], env={"DSBOT_KEYFILE": str(tmp_path / "no.env")})
    assert verdict(r) == "REFUSED" and r.returncode == 3
    assert "没有网关 key" in r.stdout + r.stderr
    assert not (tmp_path / "home").exists()   # 没 key 就不该去建 home、起界面


def test_the_result_line_carries_the_version_and_the_trial_directory(tmp_path):
    r = run([str(trial(tmp_path, "1.2.3")), str(tmp_path / "home")], env={"DSBOT_KEYFILE": str(tmp_path / "no.env")})
    assert verdict(r) == "REFUSED"
    assert "on DS-Bot 1.2.3（" in r.stdout and str(tmp_path / "trial") in r.stdout


def test_the_wrong_key_used_for_the_fault_is_a_literal():
    c = code(SCRIPT.read_text(encoding="utf-8"))
    assert c.count("sk-wrong-key-for-fault-injection") == 2
    assert "$T/fi-bad.env" in c


def test_the_idle_check_accepts_both_of_the_probes_idle_forms():
    s = SCRIPT.read_text(encoding='utf-8')
    m = re.search(r'case "\$I" in (.*) ok "G0"', s)
    assert m, '找不到 G0 的 idle 判断'
    pat = m.group(1)
    # 探针的正常输出。第 32 轮（K-060）起对照那一步等的是 wait-quiet：quiet 3.1s 或 busy(TEAM_TOOLS:working)->quiet 9.3s；
    # 在这之前等的是 wait-idle（idle 3.1s 或 busy(thinking)->idle 9.3s——第一种老判据认得，第二种是第一版漏掉的）。分支的写法见 fault_probe_quiet_test.py。
    for out in ('quiet 3.1s', 'busy(TEAM_TOOLS:working)->quiet 9.3s'):
        r = subprocess.run(['bash', '-c', 'case "$1" in ' + pat + ' echo match;; *) echo no;; esac', 'bash', out],
                           capture_output=True, text=True, timeout=20)
        assert r.stdout.strip() == 'match', (out, pat, r.stdout)
    r = subprocess.run(['bash', '-c', 'case "$1" in ' + pat + ' echo match;; *) echo no;; esac', 'bash', 'timeout'],
                       capture_output=True, text=True, timeout=20)
    assert r.stdout.strip() == 'no'