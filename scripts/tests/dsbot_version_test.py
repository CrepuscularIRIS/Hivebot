"""安装器的版本门槛用的三个函数（scripts/dsbot-provision/runtime.sh）：
dsbot_version（读 DS-Bot 的版本）、dsbot_verified（在不在验证过的清单里）、dsbot_verified_list（清单的可读形式）。
按调用方的姿势测：set -euo pipefail 下 source。
"""
import os
import pathlib
import subprocess

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
RUNTIME_SH = REPO / "scripts" / "dsbot-provision" / "runtime.sh"
VERIFIED_FILE = REPO / "scripts" / "dsbot-provision" / "verified-versions.txt"

PRELUDE = "set -euo pipefail\nsource '%s'\n" % RUNTIME_SH


def sh(code, env_extra=None):
    env = dict(os.environ)
    env.update(env_extra or {})
    return subprocess.run(["bash", "-c", PRELUDE + code], capture_output=True, text=True, env=env)


def app(base, package_json):
    d = base / "app"
    d.mkdir()
    (d / "package.json").write_text(package_json)
    return d


def test_reads_the_top_level_version_from_a_pretty_file(tmp_path):
    d = app(tmp_path, '{\n  "name": "dsbot",\n  "productName": "DS Bot",\n  "version": "0.4.7",\n  "private": true\n}\n')
    r = sh('v="$(dsbot_version %s)"; printf "[%%s]\\n" "$v"; echo rc-after=$?' % d)
    assert r.returncode == 0 and r.stdout == "[0.4.7]\nrc-after=0\n"


def test_reads_a_minified_file(tmp_path):
    d = app(tmp_path, '{"name":"dsbot","version":"9.9.9","private":true}')
    assert sh('printf "[%%s]" "$(dsbot_version %s)"' % d).stdout == "[9.9.9]"


def test_missing_or_versionless_file_gives_empty_and_does_not_trip_set_e(tmp_path):
    bare = tmp_path / "bare"
    bare.mkdir()
    other = tmp_path / "x"
    other.mkdir()
    for d in (bare, app(other, '{"name": "dsbot"}')):
        r = sh('v="$(dsbot_version %s)"; printf "[%%s]\\n" "$v"' % d)
        assert r.returncode == 0 and r.stdout == "[]\n"


@pytest.mark.parametrize("version, expected", [
    ("0.3.8", "yes"), ("0.4.7", "yes"), ("9.9.9", "no"), ("", "no"), ("0.4", "no"), (" 0.4.7", "no"),
])
def test_verified_list(version, expected):
    arg = "''" if version == "" else "'%s'" % version
    r = sh("if dsbot_verified %s; then echo yes; else echo no; fi" % arg)
    assert r.returncode == 0 and r.stdout.strip() == expected


def test_verified_list_ignores_comments_and_blank_lines(tmp_path):
    lst = tmp_path / "list.txt"
    lst.write_text("# comment\n\n  \n1.0\n\n# 0.4.7 is NOT listed, this is a comment\n")
    r = sh("VERIFIED_FILE='%s'\nif dsbot_verified 1.0; then echo a; fi; if dsbot_verified 0.4.7; then echo b; fi" % lst)
    assert r.returncode == 0 and r.stdout == "a\n"
    r = sh("VERIFIED_FILE='%s'\nprintf '%%s' \"$(dsbot_verified_list)\"" % lst)
    assert r.stdout == "1.0"


def test_missing_list_means_nothing_is_verified(tmp_path):
    prefix = "VERIFIED_FILE='%s'\n" % (tmp_path / "absent.txt")
    r = sh(prefix + "if dsbot_verified 0.4.7; then echo yes; else echo no; fi")
    assert r.returncode == 0 and r.stdout == "no\n"
    assert sh(prefix + 'printf "[%s]" "$(dsbot_verified_list)"').stdout == "[（读不到清单）]"


def test_shipped_list_matches_the_verified_baseline():
    text = VERIFIED_FILE.read_text(encoding="utf-8")
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("#")]
    assert lines == ["0.3.8", "0.4.7"]
    r = sh('printf "[%s]" "$(dsbot_verified_list)"', {"LC_ALL": "C"})
    assert r.returncode == 0 and r.stdout == "[0.3.8、0.4.7]"
