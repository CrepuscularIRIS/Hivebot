"""scripts/stored-key-walk.sh（p10 第 27 轮，K-049）：静态检查 + 拒绝路径。全部用临时目录；拒绝路径不启动 DS-Bot、不碰真实 home。"""
import os
import pathlib
import subprocess

REPO = pathlib.Path(__file__).resolve().parents[2]
WALK = REPO / "scripts" / "stored-key-walk.sh"


def code(path):
    return "\n".join(l for l in path.read_text(encoding="utf-8").splitlines() if not l.lstrip().startswith("#") and "   # " not in l)


def walk(*args, env=None, key="not-a-real-key"):
    e = dict(os.environ, DSH_LITELLM_API_KEY=key)
    # 环境变量为空时判据会去读默认的 key 文件（<仓库>/app/ui/.env——开发机的主工作区里真的有）。测试不能碰它：
    # 一律指到一个不存在的文件；要用 key 文件的用例自己再改 DSBOT_KEYFILE。
    e["DSBOT_KEYFILE"] = str(pathlib.Path(__file__).resolve().parent / "no-such-key-file")
    if env:
        e.update(env)
    return subprocess.run(["bash", str(WALK), *args], env=e, capture_output=True, text=True, timeout=60)


def assert_refused(r, code_):
    assert r.returncode == code_, (r.returncode, r.stdout[-400:], r.stderr[-400:])
    assert "RESULT: REFUSED" in r.stdout + r.stderr, r.stdout[-300:] + r.stderr[-300:]
    assert "RESULT: PASS" not in r.stdout + r.stderr


def test_walk_is_on_the_verdict_library():
    c = code(WALK)
    assert c.count('verdict_init "') == 1 and 'verdict_init "设置里粘 key"' in c
    assert c.count("verdict_cleanup ") == 1
    assert "trap " not in c
    assert c.rstrip().endswith("v_done")
    assert "verdict_finish" not in c


def test_the_key_never_enters_the_ds_bot_process_environment():
    s = WALK.read_text(encoding="utf-8")
    i = s.index("launch() {")
    body = s[i:s.index("}", s.index("wait_page \"$1\"", i))]
    assert "env -i " in body and "DSH_LITELLM_API_KEY" not in body.split("env -i")[1]
    assert "printf '%s\\n' \"$K\" > \"$T/sk-key\"" in s and 'umask 077' in s
    assert s.index('rm -f "$T/sk-key"') > s.index("v_abort \"重新接入失败\"")


def test_refuses_without_arguments_quickly(tmp_path):
    r = walk()
    assert_refused(r, 2)
    r = walk(str(tmp_path / "no-such-trial"), str(tmp_path / "home"))
    assert_refused(r, 2)
    assert not (tmp_path / "home").exists()


def test_refuses_a_relative_home_and_a_used_home(tmp_path):
    trial = tmp_path / "trial"; (trial / "squashfs-root/resources/app").mkdir(parents=True)
    (trial / "squashfs-root/resources/app/package.json").write_text('{"version": "9.9.9"}', encoding="utf-8")
    r = walk(str(trial), "relative/home")
    assert_refused(r, 2)
    used = tmp_path / "used"; (used / ".ds-bot").mkdir(parents=True)
    r = walk(str(trial), str(used))
    assert_refused(r, 2)


def test_refuses_a_trial_directory_without_the_extracted_appimage(tmp_path):
    (tmp_path / "trial").mkdir()
    r = walk(str(tmp_path / "trial"), str(tmp_path / "home"))
    assert_refused(r, 2)
    assert not (tmp_path / "home").exists()


def _trial_with_app(tmp_path):
    trial = tmp_path / "trial"; (trial / "squashfs-root/resources/app").mkdir(parents=True)
    (trial / "squashfs-root/resources/app/package.json").write_text('{"version": "9.9.9"}', encoding="utf-8")
    return trial


def test_refuses_without_a_key(tmp_path):
    trial = _trial_with_app(tmp_path)
    r = walk(str(trial), str(tmp_path / "home"), key="")
    assert_refused(r, 3)
    assert not (tmp_path / "home").exists()


def test_the_result_line_names_the_version_and_the_trial_directory(tmp_path):
    r = walk(str(tmp_path), str(tmp_path / "home"))
    text = r.stdout + r.stderr
    assert "RESULT: REFUSED on DS-Bot 读不到" in text and str(tmp_path) in text


def test_the_verdict_covers_the_whole_newcomer_path():
    s = WALK.read_text(encoding="utf-8")
    for step in ['"S1"', '"S4"', '"S5"', '"S6a"', '"S6g"', '"S7b"', '"S8b"', '"S9b"', '"S10b"', '"收尾"']:
        assert s.count("ok " + step) >= 1, step
    assert "env -u DSH_LITELLM_API_KEY DSBOT_HOME=" in s and "bash scripts/model-check.sh" in s
    assert "env -u DSH_LITELLM_API_KEY DSBOT_HOME=" in s and "bash scripts/health-check.sh" in s
    assert "PROBE set-key \"$T/sk-key\"" in s and "PROBE pick-model \"$MODEL\"" in s