"""插件可见性判据（scripts/plugin-visibility-check.sh）的前提与拒绝路径（p10 第 28 轮，AC-3 / K-013）。"""
import os
import pathlib
import subprocess

REPO = pathlib.Path(__file__).resolve().parents[2]
WALK = REPO / "scripts/plugin-visibility-check.sh"


def run(*args, env=None, key="not-a-real-key"):
    e = dict(os.environ, DSH_LITELLM_API_KEY=key)
    e["DSBOT_KEYFILE"] = str(pathlib.Path(__file__).resolve().parent / "no-such-key-file")
    e["HIVEBOT_REPO"] = str(REPO)
    if env:
        e.update(env)
    return subprocess.run(["bash", str(WALK), *args], env=e, capture_output=True, text=True, timeout=60)


def assert_verdict(r, code, verdict):
    text = r.stdout + r.stderr
    assert r.returncode == code, (r.returncode, text[-600:])
    assert ("RESULT: " + verdict) in text, text[-600:]


def provisioned_home(tmp_path):
    home = tmp_path / "home"
    (home / ".ds-bot").mkdir(parents=True)
    return home


def trial_with_app(tmp_path, version="9.9.9"):
    trial = tmp_path / "trial"
    (trial / "squashfs-root/resources/app").mkdir(parents=True)
    (trial / "squashfs-root/resources/app/package.json").write_text('{"version": "' + version + '"}', encoding="utf-8")
    return trial


def test_refuses_without_arguments_quickly():
    assert_verdict(run(), 2, "REFUSED")
    assert_verdict(run("no-such-trial", "no-such-home"), 2, "REFUSED")


def test_refuses_a_home_without_ds_bot_and_a_trial_without_the_app(tmp_path):
    r = run(str(tmp_path / "no-trial"), str(tmp_path / "home"))
    assert_verdict(r, 2, "REFUSED")
    assert not (tmp_path / "home").exists()
    r = run(str(trial_with_app(tmp_path)), str(tmp_path / "home"))
    assert_verdict(r, 2, "REFUSED")   # home 里没有 .ds-bot：这份判据要一个已接入的 home，不替人建


def test_refuses_without_a_key(tmp_path):
    trial = trial_with_app(tmp_path)
    home = tmp_path / "home"; (home / ".ds-bot").mkdir(parents=True)
    r = run(str(trial), str(home), key="")
    assert_verdict(r, 3, "REFUSED")


def test_refuses_a_real_home(tmp_path):
    r = run(str(trial_with_app(tmp_path)), os.path.expanduser("~"))
    assert_verdict(r, 2, "REFUSED")
    assert "真实的 home" in r.stdout + r.stderr


def test_the_result_line_names_the_version_and_the_trial_directory(tmp_path):
    r = run(str(tmp_path), str(tmp_path / "home"))
    text = r.stdout + r.stderr
    assert "RESULT: REFUSED on DS-Bot 读不到" in text and str(tmp_path) in text


def test_refuses_another_base_version(tmp_path):
    trial = trial_with_app(tmp_path, version="0.0.1")
    r = run(str(trial), str(provisioned_home(tmp_path)))
    assert_verdict(r, 1, "REFUSED")
    assert "0.0.1" in r.stdout + r.stderr