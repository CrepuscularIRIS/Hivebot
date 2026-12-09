"""package.json 逐字节还原（AC-6，2026-12-09 第 16 轮）。

背景：DS-Bot 首启写的 profile package.json 里有 "dependencies": {}（dsh-app-boot initProfile）。Linux 接入用 pnpm add
写入 dsh-superagent，撤销用 pnpm remove——pnpm 把 dependencies 键整个删掉，文件语义相同但字节不同。
manifest-restore.mjs 的做法：接入时把原文件备份成 package.json.pre-hivebot；撤销时若「现在的文件去掉我们加的两处」
与备份逐字节相同，就把备份放回，否则保留手工摘除的结果（使用者在接入后改过别的东西）。
"""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / 'scripts/dsbot-provision/manifest-restore.mjs'
ORIG = '{\n  "name": "dsh-profile-ds-bot",\n  "private": true,\n  "dependencies": {},\n  "dsh": {\n    "profile": {\n      "bundles": [\n        "@deepseek-ai/dsh-base",\n        "ds-bot"\n      ]\n    }\n  }\n}\n'


def run(*args, cwd):
    return subprocess.run(['node', str(TOOL), *args], cwd=cwd, capture_output=True, text=True)


def test_only_our_edits_restores_the_original_bytes(tmp_path):
    p = tmp_path / 'package.json'
    p.write_text(ORIG)
    backup = tmp_path / 'package.json.pre-hivebot'
    backup.write_text(ORIG)
    # pnpm add 之后的样子（dependencies 在 dsh 之前、多了我们这一项；bundles 多了我们）
    model = json.loads(ORIG)
    model['dependencies']['dsh-superagent'] = 'file:/home/x/.ds-bot/superagent-src'
    model['dsh']['profile']['bundles'].append('dsh-superagent')
    p.write_text(json.dumps(model, indent=2) + '\n')
    r = run('restore', str(p), str(backup), cwd=tmp_path)
    assert r.returncode == 0, r.stderr
    assert 'state=restored' in r.stdout
    assert p.read_text() == ORIG            # 逐字节
    assert not backup.exists()              # 备份用掉就删


def test_pnpm_dropped_the_empty_dependencies_key_still_restores(tmp_path):
    p = tmp_path / 'package.json'
    p.write_text(ORIG)
    backup = tmp_path / 'package.json.pre-hivebot'
    backup.write_text(ORIG)
    # pnpm remove 之后：dependencies 键没了，bundles 已去掉
    after = json.loads(ORIG)
    del after['dependencies']
    p.write_text(json.dumps(after, indent=2) + '\n')
    r = run('restore', str(p), str(backup), cwd=tmp_path)
    assert r.returncode == 0, r.stderr
    assert 'state=restored' in r.stdout
    assert p.read_text() == ORIG


def test_user_changed_something_else_keeps_current_file(tmp_path):
    p = tmp_path / 'package.json'
    p.write_text(ORIG)
    backup = tmp_path / 'package.json.pre-hivebot'
    backup.write_text(ORIG)
    changed = json.loads(ORIG)
    changed['dsh']['profile']['bundles'].append('some-other-plugin')   # 使用者后来自己装的
    p.write_text(json.dumps(changed, indent=2) + '\n')
    r = run('restore', str(p), str(backup), cwd=tmp_path)
    assert r.returncode == 0, r.stderr
    assert 'state=kept' in r.stdout
    assert 'some-other-plugin' in p.read_text()
    assert backup.exists()                 # 备份留着，提示使用者


def test_backup_without_dependencies_key_and_pnpm_left_an_empty_one(tmp_path):
    # 备份（接入前）里没有 dependencies 键；pnpm remove 之后留下一个空的 → 仍视为「只差我们加的东西」
    no_key = json.loads(ORIG)
    del no_key['dependencies']
    orig_text = json.dumps(no_key, indent=2) + '\n'
    p = tmp_path / 'package.json'
    p.write_text(ORIG)                             # 现在的文件：只剩空的 dependencies
    backup = tmp_path / 'package.json.pre-hivebot'
    backup.write_text(orig_text)
    r = run('restore', str(p), str(backup), cwd=tmp_path)
    assert r.returncode == 0, r.stderr
    assert 'state=restored' in r.stdout
    assert p.read_text() == orig_text


def test_different_key_order_is_compared_by_content(tmp_path):
    p = tmp_path / 'package.json'
    backup = tmp_path / 'package.json.pre-hivebot'
    backup.write_text(ORIG)
    reordered = {'dsh': json.loads(ORIG)['dsh'], 'private': True, 'dependencies': {}, 'name': 'dsh-profile-ds-bot'}
    p.write_text(json.dumps(reordered, indent=2) + '\n')
    assert p.read_text() != ORIG
    r = run('restore', str(p), str(backup), cwd=tmp_path)
    assert 'state=restored' in r.stdout
    assert p.read_text() == ORIG


def test_extra_dependency_we_did_not_add_keeps_the_file(tmp_path):
    p = tmp_path / 'package.json'
    p.write_text(ORIG)
    backup = tmp_path / 'package.json.pre-hivebot'
    backup.write_text(ORIG)
    changed = json.loads(ORIG)
    changed['dependencies']['someone-elses-plugin'] = '^1.0.0'
    p.write_text(json.dumps(changed, indent=2) + '\n')
    r = run('restore', str(p), str(backup), cwd=tmp_path)
    assert 'state=kept' in r.stdout
    assert 'someone-elses-plugin' in p.read_text()


def test_no_backup_reports_absent_and_touches_nothing(tmp_path):
    p = tmp_path / 'package.json'
    p.write_text(ORIG)
    r = run('restore', str(p), str(tmp_path / 'package.json.pre-hivebot'), cwd=tmp_path)
    assert r.returncode == 0, r.stderr
    assert 'state=absent' in r.stdout
    assert p.read_text() == ORIG


def test_unreadable_manifest_fails_without_writing(tmp_path):
    assert TOOL.exists(), '工具不存在时这条会假通过（node 自己非零退出）'
    p = tmp_path / 'package.json'
    p.write_text('{ not json')
    backup = tmp_path / 'package.json.pre-hivebot'
    backup.write_text(ORIG)
    r = run('restore', str(p), str(backup), cwd=tmp_path)
    assert r.returncode != 0
    assert 'package.json' in r.stderr           # 是工具报的错，不是「找不到模块」
    assert 'Cannot find module' not in r.stderr
    assert p.read_text() == '{ not json'
