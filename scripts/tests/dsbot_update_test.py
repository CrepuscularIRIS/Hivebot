"""scripts/lib/dsbot_update.sh 与调用它的两处（p10 第 23 轮，2026-12-09）。

背景：DS-Bot 0.4.7 的自动更新在直接运行 AppImage 时会把 AppImage 换成没验证过的版本（实测 0.4.7 → 0.4.9，原文件被删）。
安装器结尾和 scripts/health-check.sh 各出一行提醒；读数来自 DS-Bot 的两个地方（偏好文件、已下载的更新）。
这里只用临时目录：不起 DS-Bot、不碰真实 home、不联网。
"""
import os
import pathlib
import re
import subprocess

REPO = pathlib.Path(__file__).resolve().parents[2]
LIB = REPO / "scripts" / "lib" / "dsbot_update.sh"
CHECK = REPO / "scripts" / "health-check.sh"
PROVISION = REPO / "scripts" / "dsbot-provision" / "provision.sh"
PREF = pathlib.Path(".config/DS Bot/update-prefs.json")
PEND = pathlib.Path(".cache/dsbot-updater/pending")


def read(fn, home):
    """在干净的 bash 里加载库、调一个读数函数，返回 stdout。"""
    r = subprocess.run(["bash", "-c", '. "$1"; shift; "$@"', "bash", str(LIB), fn, str(home)],
                       capture_output=True, text=True, timeout=20)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def put(home, rel, text):
    p = home / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def health(home, trial):
    env = dict(os.environ, DSBOT_HOME=str(home), DSBOT_TRIAL=str(trial))
    env.pop("DSH_LITELLM_API_KEY", None)
    r = subprocess.run(["bash", str(CHECK)], env=env, capture_output=True, text=True, timeout=60)
    return [line for line in r.stdout.splitlines() if line.startswith("[更新]")]


def test_auto_is_on_when_the_preference_file_is_missing(tmp_path):
    assert read("dsbot_update_auto", tmp_path) == "on"


def test_auto_is_off_only_when_the_file_says_false(tmp_path):
    put(tmp_path, PREF, '{"autoUpdate": false}\n')
    assert read("dsbot_update_auto", tmp_path) == "off"
    put(tmp_path, PREF, '{\n  "autoUpdate": false,\n  "other": 1\n}\n')
    assert read("dsbot_update_auto", tmp_path) == "off"
    put(tmp_path, PREF, '{"autoUpdate": true}\n')
    assert read("dsbot_update_auto", tmp_path) == "on"
    put(tmp_path, PREF, '{not json')
    assert read("dsbot_update_auto", tmp_path) == "on"


def test_channel_is_reported_only_when_the_file_names_a_valid_one(tmp_path):
    assert read("dsbot_update_channel", tmp_path) == ""
    put(tmp_path, PREF, '{\n  "autoUpdate": false\n}\n')
    assert read("dsbot_update_channel", tmp_path) == ""
    put(tmp_path, PREF, '{\n  "autoUpdate": false,\n  "channel": "alpha"\n}\n')
    assert read("dsbot_update_channel", tmp_path) == "alpha"
    put(tmp_path, PREF, '{\n  "autoUpdate": true,\n  "channel": "beta"\n}\n')
    assert read("dsbot_update_channel", tmp_path) == ""

def test_pending_reports_only_a_downloaded_appimage_version(tmp_path):
    assert read("dsbot_update_pending", tmp_path) == ""
    put(tmp_path, PEND / "DS-Bot-0.4.9-linux-amd64.deb", "x")
    assert read("dsbot_update_pending", tmp_path) == ""
    put(tmp_path, PEND / "DS-Bot-0.4.9-linux-x86_64.AppImage", "x")
    assert read("dsbot_update_pending", tmp_path) == "0.4.9"


def test_health_check_has_one_update_line_per_state(tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    assert health(home, tmp_path) == [
        "[更新] Automatic updates 开着（直接运行 AppImage 时会自动下载新版本、退出时换上；解包启动只弹更新框）"]
    put(home, PREF, '{"autoUpdate": false}\n')
    assert health(home, tmp_path) == ["[更新] Automatic updates 已关"]
    put(home, PEND / "DS-Bot-0.4.9-linux-x86_64.AppImage", "x")
    assert health(home, tmp_path) == ["[更新] DS-Bot 已下载 DS-Bot 0.4.9；Automatic updates 已关，退出时不替换"]
    put(home, PREF, '{"autoUpdate": true}\n')
    lines = health(home, tmp_path)
    assert len(lines) == 1
    assert lines[0].startswith("[更新] **注意** DS-Bot 已下载 DS-Bot 0.4.9，下次退出 DS-Bot 时会自动换上")
    assert "装插件时是" not in lines[0]
    put(home, ".ds-bot/profiles/ds-bot/.hivebot-install.json", '{"dsBotVersion": "0.4.7"}\n')
    lines = health(home, tmp_path)
    assert len(lines) == 1 and "装插件时是 0.4.7" in lines[0]
    assert "关掉 Automatic updates" in lines[0]


def test_provision_warns_at_the_end_and_needs_the_library_present():
    s = PROVISION.read_text(encoding="utf-8")
    assert s.count('[ -r "$REPO_ROOT/scripts/lib/dsbot_update.sh" ] && . "$REPO_ROOT/scripts/lib/dsbot_update.sh"') == 1
    assert s.count('if declare -F dsbot_update_auto >/dev/null 2>&1; then') == 1
    assert '[ -n "$UPDATE_NOTE" ] && echo "$UPDATE_NOTE"' in s
    # 提醒块排在版本门槛之后：门槛拦下（exit 2）时不需要读更新状态
    assert s.index('UPDATE_NOTE=""\nif declare -F dsbot_update_auto') > s.index("还没验证过（验证过：")
    for must in ["**注意** DS-Bot 已下载", "Automatic updates 开着", "README.md「自动更新」",
                 "如果是被 DS-Bot 的自动更新换了版本", "Settings → Models → LiteLLM (local) → API key 里粘进去"]:
        assert must in s, must


def test_the_two_readings_are_print_only():
    code = "\n".join(line for line in LIB.read_text(encoding="utf-8").splitlines() if not line.startswith("#"))
    for forbidden in [" rm ", " mv ", " cp ", "tee ", "sed -i", "unlink", "mkdir", "eval", "curl"]:
        assert forbidden not in code, forbidden
    # 只许有丢掉 stderr 的「2> /dev/null」，不许有别的重定向（写文件）
    assert not re.search(r"(?<![0-9&])>", code), "库里有写文件的重定向"


def test_the_key_variable_is_spelled_the_same_way_everywhere():
    names = set()
    for rel in ["scripts/model-check.sh", "scripts/dsbot-provision/provision.sh", "scripts/health-check.sh",
                "scripts/lib/dsbot_update.sh", "scripts/tests/model_check_test.sh"]:
        names |= set(re.findall(r"DSH_LITEL[A-Z_]*API_KEY", (REPO / rel).read_text(encoding="utf-8")))
    assert names == {"DSH_LITELLM_API_KEY"}, names
