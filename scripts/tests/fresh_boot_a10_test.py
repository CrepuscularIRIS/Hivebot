"""fresh-boot.sh 的 A10（插件声明了桌面入口）：把那段内联脚本抽出来，对临时目录断言退出码。不启动任何东西。"""
import pathlib, re, subprocess, json

REPO = pathlib.Path(__file__).resolve().parents[2]
SCRIPT = REPO / 'scripts' / 'fresh-boot.sh'


def a10_body():
    s = SCRIPT.read_text(encoding='utf-8')
    a = s.index("A10=\"$(node --input-type=module -e '" + chr(10))
    b = s.index(chr(10) + "' \"$FRESH/.ds-bot/superagent-src\" 2>&1)\"; RC10=$?", a)
    return s[a + len("A10=\"$(node --input-type=module -e '" + chr(10)):b]
    return m.group(1)


def run(tmp, pkg_extra=None, files=None):
    plugin = tmp / 'superagent-src'
    plugin.mkdir()
    pkg = {'name': 'dsh-superagent', 'version': '0.0.0'}
    pkg.update(pkg_extra or {})
    (plugin / 'package.json').write_text(json.dumps(pkg), encoding='utf-8')
    for rel, text in (files or {}).items():
        target = plugin / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding='utf-8')
    r = subprocess.run(['node', '--input-type=module', '-e', a10_body(), str(plugin)], capture_output=True, text=True, timeout=30)
    return r.returncode, (r.stdout + r.stderr).strip()


def test_a_declared_entry_that_exports_apply_passes(tmp_path):
    rc, out = run(tmp_path, {'dsBot': {'ui': {'name': 'x', 'entry': 'lib/ui.js'}}}, {'lib/ui.js': 'export function apply(ctx) { return ctx }'})
    assert rc == 0 and out.startswith('A10 OK'), (rc, out)


def test_a_plugin_without_the_declaration_fails(tmp_path):
    # 第 28 轮之前的样子：有 dsh.client、没有 dsBot.ui —— DS-Bot 的窗口里不会出现它
    rc, out = run(tmp_path, {'dsh': {'client': {'platform': 'web'}}}, {'lib/client.js': 'export function apply(ctx) { return ctx }'})
    assert rc == 3 and 'no dsBot.ui.entry' in out, (rc, out)


def test_an_entry_that_is_missing_or_silent_fails(tmp_path):
    rc, out = run(tmp_path, {'dsBot': {'ui': {'entry': 'lib/missing.js'}}})
    assert rc == 4 and 'missing file' in out, (rc, out)
    other = tmp_path / 'other'
    other.mkdir()
    rc, out = run(other, {'dsBot': {'ui': {'entry': 'lib/ui.js'}}}, {'lib/ui.js': 'export const nothing = 1'})
    assert rc == 5 and 'does not export apply' in out, (rc, out)


def test_a_missing_plugin_directory_fails(tmp_path):
    r = subprocess.run(['node', '--input-type=module', '-e', a10_body(), str(tmp_path / 'no-plugin')], capture_output=True, text=True, timeout=30)
    assert r.returncode == 6 and r.stdout.startswith('A10 FAIL'), (r.returncode, r.stdout)