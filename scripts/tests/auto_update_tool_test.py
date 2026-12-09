"""scripts/dsbot-provision/auto-update.sh 和安装器「--appimage 文件不存在」时的解释（p10 第 24 轮，2026-12-09）。

背景：DS-Bot 0.4.7 的自动更新在直接运行 AppImage 时会把 AppImage 换成没验证过的版本（实测 0.4.7 → 0.4.9，旧文件被删）。
auto-update.sh 只动 <home>/.config/DS Bot/update-prefs.json 这一个文件。这里全部用临时目录：不起 DS-Bot，不碰真实 home。
「引擎在跑」用一个改了 argv[0] 的 sleep 进程模拟（/proc 里的命令行和环境变量与真引擎一致）。
"""
import os
import pathlib
import subprocess
import time

REPO = pathlib.Path(__file__).resolve().parents[2]
TOOL = REPO / "scripts" / "dsbot-provision" / "auto-update.sh"
RUNTIME = REPO / "scripts" / "dsbot-provision" / "runtime.sh"
PREF = pathlib.Path(".config/DS Bot/update-prefs.json")
OFF = '{\n  "autoUpdate": false\n}\n'   # 与 DS-Bot 自己写的格式相同（update-prefs.mjs 的 writeAutoUpdate）
ON = '{\n  "autoUpdate": true\n}\n'
# 0.4.9 起这个文件里还可以有更新通道（channel）。下面两份是 DS-Bot 自己写出来的样子（update-prefs.mjs）。
CHANNEL_OFF = '{\n  "autoUpdate": false,\n  "channel": "alpha"\n}\n'
CHANNEL_ON = '{\n  "autoUpdate": true,\n  "channel": "alpha"\n}\n'


def tool(*args, home):
    env = dict(os.environ, HOME=str(home))
    return subprocess.run(["bash", str(TOOL), *args, str(home)], env=env,
                          capture_output=True, text=True, timeout=30)


def installer(path):
    r = subprocess.run(["bash", "-c", '. "$1"; shift; "$@"', "bash", str(RUNTIME), "runtime_set_appimage", str(path)],
                       capture_output=True, text=True, timeout=30)
    assert r.returncode == 2, r
    return r.stderr


class FakeEngine:
    """一个命令行以 resources/app/src/host.mjs 结尾、环境里 DSH_HOME=<home>/.ds-bot 的进程。"""

    def __init__(self, home):
        self.proc = subprocess.Popen(
            ["bash", "-c", 'exec -a "$0" sleep 120', str(home / "x/resources/app/src/host.mjs")],
            env={"PATH": "/usr/bin:/bin", "DSH_HOME": str(home / ".ds-bot")},
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(100):
            try:
                if b"host.mjs" in pathlib.Path(f"/proc/{self.proc.pid}/cmdline").read_bytes():
                    return
            except OSError:
                break
            time.sleep(0.05)
        raise AssertionError("模拟的引擎没有起来")

    def close(self):
        self.proc.terminate()
        self.proc.wait(timeout=10)


def test_a_fresh_home_reports_on_and_no_download(tmp_path):
    r = tool("status", home=tmp_path)
    assert r.returncode == 0, r.stderr
    assert "Automatic updates: on" in r.stdout and "已下载的更新：没有" in r.stdout and "没有偏好文件" in r.stdout
    assert not (tmp_path / PREF).exists()


def test_status_reports_a_downloaded_update_and_the_two_settings(tmp_path):
    (tmp_path / ".cache/dsbot-updater/pending").mkdir(parents=True)
    (tmp_path / ".cache/dsbot-updater/pending/DS-Bot-0.4.9-linux-x86_64.AppImage").write_bytes(b"x")
    (tmp_path / ".config/DS Bot").mkdir(parents=True)
    (tmp_path / PREF).write_text(OFF, encoding="utf-8")
    r = tool("status", home=tmp_path)
    assert r.returncode == 0 and "Automatic updates: off" in r.stdout and "0.4.9" in r.stdout and "退出时不替换" in r.stdout


def test_off_then_on_write_what_ds_bot_itself_writes(tmp_path):
    r = tool("off", home=tmp_path)
    assert r.returncode == 0, r.stderr
    assert (tmp_path / PREF).read_text(encoding="utf-8") == OFF
    assert "auto-update.sh on" in r.stdout
    assert tool("status", home=tmp_path).stdout.count("Automatic updates: off") == 1
    assert tool("off", home=tmp_path).returncode == 0          # 重复关是无害的
    assert (tmp_path / PREF).read_text(encoding="utf-8") == OFF
    assert not list((tmp_path / ".config/DS Bot").glob("*.tmp*"))
    assert tool("on", home=tmp_path).returncode == 0
    assert (tmp_path / PREF).read_text(encoding="utf-8") == ON
    assert "Automatic updates: on" in tool("status", home=tmp_path).stdout


def test_off_and_on_refuse_while_an_engine_runs_on_that_home(tmp_path):
    engine = FakeEngine(tmp_path)
    try:
        for action in ("off", "on"):
            r = tool(action, home=tmp_path)
            assert r.returncode == 1, (action, r)
            assert "正在这个 home 上运行" in r.stderr and "先完全退出" in r.stderr
            assert not (tmp_path / PREF).exists()
        # 同一台机器上另一个 home 的引擎不相干
        other = tmp_path / "other"
        other.mkdir()
        assert tool("off", home=other).returncode == 0
        assert (other / PREF).read_text(encoding="utf-8") == OFF
    finally:
        engine.close()
    assert tool("off", home=tmp_path).returncode == 0
    assert (tmp_path / PREF).read_text(encoding="utf-8") == OFF


def test_off_leaves_a_file_that_holds_other_settings_alone(tmp_path):
    (tmp_path / ".config/DS Bot").mkdir(parents=True)
    for text in ['{\n  "autoUpdate": true,\n  "somethingElse": 1\n}\n', '{not json']:
        (tmp_path / PREF).write_text(text, encoding="utf-8")
        r = tool("off", home=tmp_path)
        assert r.returncode == 1 and "别的设置" in r.stderr, r
        assert (tmp_path / PREF).read_text(encoding="utf-8") == text
    (tmp_path / PREF).write_text('{"autoUpdate": true}\n', encoding="utf-8")   # 只有这一个键、写法不同：认
    assert tool("off", home=tmp_path).returncode == 0
    assert (tmp_path / PREF).read_text(encoding="utf-8") == OFF


def test_a_home_given_as_a_relative_path_and_bad_usage(tmp_path, monkeypatch):
    env = dict(os.environ, HOME=str(tmp_path / "elsewhere"))
    for args in ([], ["disable", str(tmp_path)], ["on", str(tmp_path), "extra"]):
        r = subprocess.run(["bash", str(TOOL), *args], capture_output=True, text=True, timeout=30, env=env)
        assert r.returncode == 2 and "用法" in r.stderr, args
    assert not (tmp_path / "elsewhere" / PREF).exists()
    # <home> 省略时用 $HOME（只读的 status）
    assert "home:   " + str(tmp_path / "elsewhere") in tool("status", home=tmp_path / "elsewhere").stdout
    monkeypatch.chdir(tmp_path)
    r = subprocess.run(["bash", str(TOOL), "off", "rel-home/"], capture_output=True, text=True, timeout=30,
                       env=dict(os.environ, HOME=str(tmp_path / "elsewhere")))
    assert r.returncode == 0, r.stderr
    assert (tmp_path / "rel-home" / PREF).read_text(encoding="utf-8") == OFF


def test_the_installer_explains_an_appimage_that_was_replaced(tmp_path):
    missing = tmp_path / "DS-Bot-0.4.7-linux-x86_64.AppImage"
    err = installer(missing)
    assert err.startswith("FAIL: --appimage 文件不存在: ") and "自动更新" not in err
    (tmp_path / "DS-Bot-0.4.9-linux-x86_64.AppImage").write_bytes(b"x")
    (tmp_path / "DS-Bot-1.0.0-linux-x86_64.AppImage").write_bytes(b"x")
    (tmp_path / "notes.txt").write_text("x", encoding="utf-8")
    err = installer(missing)
    assert err.startswith("FAIL: --appimage 文件不存在: ")
    assert "同一个目录里有一份 DS-Bot：DS-Bot-0.4.9-linux-x86_64.AppImage" in err
    assert "DS-Bot-1.0.0-linux-x86_64.AppImage" in err
    assert "auto-update.sh off" in err and "--allow-unverified" in err and "README.md「自动更新」" in err
    assert "notes.txt" not in err


def test_the_tool_only_touches_the_one_preferences_file():
    code = "\n".join(line for line in TOOL.read_text(encoding="utf-8").splitlines() if not line.startswith("#"))
    assert "rm -rf" not in code and "curl" not in code
    assert code.count('PREF_FILE="$HOME_DIR/.config/DS Bot/update-prefs.json"') == 1
    assert "runtime_engine_pids_on" in code

# 0.4.9 起的更新通道：改 autoUpdate 时保留，两个键的顺序和 DS-Bot 自己写的一样
def test_the_update_channel_is_kept_when_toggling(tmp_path):
    (tmp_path / ".config/DS Bot").mkdir(parents=True)
    (tmp_path / PREF).write_text(CHANNEL_ON, encoding="utf-8")
    r = tool("status", home=tmp_path)
    assert r.returncode == 0 and "更新通道：alpha" in r.stdout and "Automatic updates: on" in r.stdout
    r = tool("off", home=tmp_path)
    assert r.returncode == 0, r.stderr
    assert (tmp_path / PREF).read_text(encoding="utf-8") == CHANNEL_OFF
    assert '"channel": "alpha"' in r.stdout   # 提示里印的是文件里实际写下的内容
    r = tool("on", home=tmp_path)
    assert r.returncode == 0 and (tmp_path / PREF).read_text(encoding="utf-8") == CHANNEL_ON

def test_an_unknown_channel_or_other_keys_are_left_alone(tmp_path):
    (tmp_path / ".config/DS Bot").mkdir(parents=True)
    for text in ('{\n  "autoUpdate": true,\n  "channel": "beta"\n}\n', '{\n  "autoUpdate": true,\n  "channel": "stable",\n  "other": 1\n}\n'):
        (tmp_path / PREF).write_text(text, encoding="utf-8")
        r = tool("off", home=tmp_path)
        assert r.returncode == 1 and "我没动它" in r.stderr, (text, r)
        assert (tmp_path / PREF).read_text(encoding="utf-8") == text
