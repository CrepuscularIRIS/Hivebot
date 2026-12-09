"""安装器的安装记录（scripts/dsbot-provision/install-record.mjs）的读、写、删。

provision.sh 用它把「装插件时 DS-Bot 是哪个版本」写进 <profile>/.hivebot-install.json；health-check.sh 读回 dsBotVersion。
"""
import json
import pathlib
import subprocess

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
TOOL = REPO / "scripts" / "dsbot-provision" / "install-record.mjs"


def run(*args):
    return subprocess.run(["node", str(TOOL), *map(str, args)], capture_output=True, text=True)


def test_set_then_get(tmp_path):
    f = tmp_path / ".hivebot-install.json"
    r = run(f, "set", "dsBotVersion=0.4.7", "versionState=verified", "installedAt=2026-12-08T00:00:00Z")
    assert r.returncode == 0, r.stderr
    assert r.stdout == ""
    assert f.read_text() == (
        '{\n  "dsBotVersion": "0.4.7",\n  "versionState": "verified",\n  "installedAt": "2026-12-08T00:00:00Z"\n}\n'
    )
    assert run(f, "get", "dsBotVersion").stdout == "0.4.7\n"


def test_get_missing_key_or_file_prints_nothing_and_exits_1(tmp_path):
    f = tmp_path / ".hivebot-install.json"
    assert run(f, "set", "dsBotVersion=0.4.7").returncode == 0
    for target in (f, tmp_path / "absent.json"):
        r = run(target, "get", "nope")
        assert r.returncode == 1 and r.stdout == ""


@pytest.mark.parametrize("body", ["not json", "[1, 2]", '"a string"', ""])
def test_corrupt_record_counts_as_empty(tmp_path, body):
    f = tmp_path / ".hivebot-install.json"
    f.write_text(body)
    assert run(f, "get", "dsBotVersion").returncode == 1
    r = run(f, "set", "dsBotVersion=0.4.7")
    assert r.returncode == 0, r.stderr
    assert json.loads(f.read_text()) == {"dsBotVersion": "0.4.7"}


def test_set_merges_and_keeps_the_first_install_time(tmp_path):
    f = tmp_path / ".hivebot-install.json"
    run(f, "set", "dsBotVersion=0.4.7", "versionState=verified", "installedAt=2026-12-08T00:00:00Z", "updatedAt=2026-12-08T00:00:00Z")
    first = run(f, "get", "installedAt").stdout
    run(f, "set", "updatedAt=2026-12-09T00:00:00Z", "source=app-dir:/opt/x")
    m = json.loads(f.read_text())
    assert m["dsBotVersion"] == "0.4.7" and m["source"] == "app-dir:/opt/x"
    assert m["updatedAt"] == "2026-12-09T00:00:00Z"
    assert run(f, "get", "installedAt").stdout == first


def test_known_keys_come_first_in_fixed_order(tmp_path):
    f = tmp_path / ".hivebot-install.json"
    run(f, "set", "platform=linux", "dsBotVersion=0.4.7", "extra=1", "installedAt=2026-12-08T00:00:00Z", "versionState=verified")
    assert list(json.loads(f.read_text())) == ["dsBotVersion", "versionState", "installedAt", "platform", "extra"]


def test_value_may_contain_equals_and_spaces(tmp_path):
    f = tmp_path / ".hivebot-install.json"
    run(f, "set", "source=app-dir:/opt/DS Bot (x86)=1")
    assert run(f, "get", "source").stdout == "app-dir:/opt/DS Bot (x86)=1\n"


def test_set_leaves_no_temp_file(tmp_path):
    f = tmp_path / ".hivebot-install.json"
    run(f, "set", "dsBotVersion=0.4.7")
    assert sorted(p.name for p in tmp_path.iterdir()) == [".hivebot-install.json"]


@pytest.mark.parametrize("args", [[], ["=1"], ["bad key=1"], ["9k=1"], ["a"], ["="]])
def test_bad_arguments_exit_2_without_writing(tmp_path, args):
    f = tmp_path / ".hivebot-install.json"
    r = run(f, "set", *args)
    assert r.returncode == 2
    assert list(tmp_path.iterdir()) == []


def test_rm_removes_and_tolerates_absent(tmp_path):
    f = tmp_path / ".hivebot-install.json"
    assert run(f, "rm").returncode == 0
    run(f, "set", "dsBotVersion=0.4.7")
    assert run(f, "rm").returncode == 0 and not f.exists()


def test_callers_pass_the_file_before_the_command():
    """工具的用法是 <file> 在前。2026-12-08 安装器里写反过（单测全绿、端到端一跑就露），这里把调用方也管起来。"""
    provision = (REPO / "scripts" / "dsbot-provision" / "provision.sh").read_text(encoding="utf-8")
    calls = [l.strip() for l in provision.splitlines() if '"$RECORD_TOOL"' in l]
    assert len(calls) >= 2
    for call in calls:
        assert '"$RECORD_TOOL" "$RECORD" ' in call, call
