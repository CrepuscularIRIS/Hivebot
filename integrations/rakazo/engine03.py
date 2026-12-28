"""Opt-in Linux DSH 0.3 build. Only operates on build.py's disposable clone and stage."""
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
VERSION = '0.3.0-rc.5'
NODE = '24.24.0'
NODE_HASH = '33a44002e9325102d5c6b62ded489d780fa5de598991538bc3c83187718ce48f'
UPSTREAM = 'https://github.com/Fei-Craft/DS-Bot.git'
# DS-Bot #3955, before later dev-only Code Mode changes. Apply only its engine
# migration delta, never switch the base to dev. Also take the narrower UI seeds.
BASE = '57841196ebd23bda984a4716f7fec84157bb1db2'
ADAPTER = '7b471ddb951a2f57bc108e4a3afc779967fd5e37'
SEEDS = 'beb216a14711786f80885cd11604ab4cc7b51f5e'
APP_TESTS = ('host', 'profile', 'dsbot-engine', 'goal-patch', 'import',
             'search-patch', 'ui-plugin-seeds', 'third-party-plugin-ui', 'office-patch',
             'composer-classic-parity', 'composer-menus-and-tails', 'composer-parity-b3',
             'composer-slot-guard', 'composer-w6', 'quote-annotation')
TOOL_TESTS = ('code-mode', 'approval-review', 'readonly-tool-concurrency',
              'scoped-tools-creation', 'tool-schema')
# Existing Pstack v1 is an optional input, not a bundled account or project.
PSTACK = {
    'goals.js': 'e0e1c0701547b19631b0a499bde413fffb544f9b4c9dfa47624f7c2d9eabc633',
    'tasks.js': '6c95e0ff42693e3de08e00c6cd5d6e65e6efe7e72b332cddb90a5ff0ca4f3f22',
    'pstack-flow.mjs': 'b8efccb80797b25595d32ff373df382f8e7fba184cf8f2c62fe2051d32bdcb11',
}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def node_path():
    binary = Path(subprocess.check_output(['node', '-p', 'process.execPath'], text=True).strip())
    if digest(binary) != NODE_HASH:
        raise SystemExit(f'Use node-linux-x64@{NODE} on PATH for this engine build')
    return binary


def preserve_flow(source, desktop):
    original = desktop / 'resources/app/node_modules/ds-bot/src/host'
    host = source / 'ds-bot/src/host'
    flow = original / 'pstack-flow.mjs'
    if not flow.exists() and not flow.is_symlink() and not any(
            'pstack-flow.mjs' in (original/name).read_text() for name in ('goals.js', 'tasks.js')):
        return
    for name, expected in PSTACK.items():
        path = original / name
        if path.resolve() != path or not path.is_file() or digest(path) != expected:
            raise ValueError('Incomplete or unrecognized Pstack installation: ' + name)
    for name in PSTACK:
        shutil.copyfile(original/name, host/name)
    print('Pstack v1: preserved verified flow, goals and task bindings only')


def configure(source, desktop):
    node_path()
    def git(*args, patch=None):
        return subprocess.run(['git', *args], cwd=source, input=patch, check=True,
                              stdout=subprocess.PIPE).stdout
    git('fetch', '--no-tags', '--depth=1', UPSTREAM, BASE, ADAPTER, SEEDS)
    paths = ('app/engine', 'app/src', 'app/package.json', 'ds-bot/package.json',
             'ds-bot/src', 'ds-bot/code-mode.js', 'app/test', 'ds-bot/test/test-session.js',
             *(f'ds-bot/test/{name}.test.js' for name in TOOL_TESTS))
    for before, after, files in [(BASE, ADAPTER, paths), (ADAPTER, SEEDS, ['app/engine'])]:
        patch = git('diff', '--no-ext-diff', '--no-textconv', '--full-index',
                    before, after, '--', *files)
        git('apply', '--whitespace=error', '-', patch=patch)

    for folder in ('app', 'app/engine', 'ds-bot'):
        path = source / folder / 'package.json'
        pkg = json.loads(path.read_text())
        for section in ('dependencies', 'optionalDependencies', 'peerDependencies', 'overrides'):
            for name in pkg.get(section, {}):
                if name.startswith('@deepseek-ai/dsh'):
                    pkg[section][name] = VERSION
        if folder == 'app':
            pkg['overrides']['@deepseek-ai/cordis'] = '4.2.1'
            for plugin in ('group', 'include'):
                pkg['dependencies']['@deepseek-ai/cordis-plugin-' + plugin] = '1.2.1'
            pkg['dependencies']['@deepseek-ai/libreoffice-kit'] = '0.2.5'
            pkg['devDependencies']['@deepseek-ai/dsh-agent-loop-testkit'] = VERSION
        path.write_text(json.dumps(pkg, indent=2) + '\n')
    repair = source / 'ds-bot/src/shared/session-corruption.js'
    repair.write_text(repair.read_text().replace("'0.3.0-rc.2'", repr(VERSION))
                      .replace("'4.2.0'", "'4.2.1'"))
    shutil.copyfile(HERE / 'engine03/package-lock.json', source / 'app/package-lock.json')
    preserve_flow(source, desktop)


def test(source):
    # Exercise the pinned upstream tests with isolated homes and no developer secrets.
    app = source / 'app'
    (source / 'ds-bot/node_modules').symlink_to('../app/node_modules')
    try:
        for root, opts, files in (
            (app, ['--import', './test/reset-env.mjs'], [f'test/{t}.test.mjs' for t in APP_TESTS]),
            (source / 'ds-bot', [], [f'test/{t}.test.js' for t in (*TOOL_TESTS, 'hive-connectors', 'hive-vault-ui', 'hive-vault-host',
                 'secret-mask', 'secret-refs', 'secret-providers', 'at-menu', 'mentions',
                 'group-room-durability-stop', 'group-room-durability-cancel',
                 'text-annotation', 'voice', 'speech-playback', 'message-jump',
                 'notify', 'sections', 'team-core', 'shared-map', 'shortcuts-model', 'sidebar-approval-status')]),
        ):
            with TemporaryDirectory(prefix='hive-engine-') as home:
                subprocess.run(['node', *opts, '--test', '--test-concurrency=4', '--test-force-exit',
                                '--test-timeout=120000', *files], cwd=root,
                               env=dict(PATH=os.environ['PATH'], HOME=home, LANG='C.UTF-8'),
                               timeout=240, check=True)
    finally:
        (source / 'ds-bot/node_modules').unlink()


def verify_runtime(modules, lock):
    """Check every DSH package installed by npm ci --omit=dev on Linux x64."""
    packages = json.loads(lock.read_text(encoding='utf8'))['packages']
    scope = modules/'@deepseek-ai'
    expected = set()
    for key, entry in packages.items():
        if not key.startswith('node_modules/@deepseek-ai/dsh') or key.count('/') != 2:
            continue
        if entry.get('dev') or (entry.get('optional') and entry.get('os') == ['darwin']):
            print('DSH omitted from Linux production:', key)
            continue
        name = key.split('/')[-1]
        expected.add(name)
        package = scope/name/'package.json'
        data = json.loads(package.read_text(encoding='utf8'))
        if data['version'] != VERSION or data['name'] != '@deepseek-ai/' + name:
            raise ValueError(f'Wrong runtime package: {name}')
    if 'dsh' not in expected or {d.name for d in scope.glob('dsh*')} != expected:
        raise ValueError('Unexpected DSH package set')
    print('DSH verified:', len(expected), 'packages at', VERSION)


def stage(source, out):
    app = source / 'app'
    target = out / 'resources/app'
    runtime = out / 'resources/primary-runtime'
    node = runtime / 'dependencies/node/bin/node'
    for path in (target, target/'src', target/'package.json', target/'node_modules',
                 runtime, node, runtime/'runtime.json', runtime/'.pyc-precompiled'):
        if path.resolve() != path or not path.is_file() and not path.is_dir():
            raise ValueError(f'Unexpected desktop layout: {path.name}')
    # Do a clean production install. Never ship the compiler or the agent testkit.
    subprocess.run(['npm', 'ci', '--ignore-scripts', '--omit=dev', '--no-fund', '--no-audit'],
                   cwd=app, check=True)
    modules = target / 'node_modules'
    shutil.rmtree(modules)
    shutil.copytree(app/'node_modules', modules, symlinks=True)
    # npm links engine to ../engine inside the checkout. Materialize it for the app.
    engine = modules/'dsbot-engine'
    if engine.is_symlink():
        engine.unlink()
        shutil.copytree(app/'engine', engine)
    if not (engine/'index.js').is_file():
        raise ValueError('Missing DS-Bot engine bundle')
    for path in ('package.json', 'src/host.mjs', 'src/import.mjs', 'src/goal-patch.mjs'):
        if (target/path).is_symlink():
            raise ValueError('Unexpected desktop link')
        shutil.copyfile(app/path, target/path)
    binary = node_path()
    shutil.copy2(binary, node)
    with (runtime/'node-linux-x64.LICENSE').open('xb') as license_file:
        license_file.write((binary.parent.parent/'LICENSE').read_bytes())
    manifest = runtime/'runtime.json'
    data = json.loads(manifest.read_text())
    if (data['platform'], data['arch'], data['node']) != ('linux', 'x64', '24.21.0'):
        raise ValueError('Expected the Linux x64 0.4.15 runtime')
    data['node'] = NODE
    data['upstreamPayloadDigest'] = data.pop('payloadDigest')
    data['payloadDigest'] = sha256((data['upstreamPayloadDigest'] + ':' + NODE_HASH).encode()).hexdigest()
    manifest.write_text(json.dumps(data, indent=2) + '\n')
    compiled = runtime/'.pyc-precompiled'
    marker = json.loads(compiled.read_text())
    marker['payloadDigest'] = data['payloadDigest']
    compiled.write_text(json.dumps(marker) + '\n')
    verify_runtime(modules, app/'package-lock.json')
    pstack = (source/'ds-bot/src/host/pstack-flow.mjs').exists()
    if pstack:
        for name, expected in PSTACK.items():
            if digest(modules/'ds-bot/src/host'/name) != expected:
                raise ValueError('Pstack binding lost during packaging: ' + name)
    with (target/'hive-engine.json').open('x') as output:
        output.write(json.dumps(dict(
            dsh=VERSION, node=NODE, nodeSha256=digest(node), adapter=ADAPTER, pstack=pstack,
            patchesFrom=BASE, seedFix=SEEDS, lockSha256=digest(app/'package-lock.json')),
            indent=2) + '\n')


def smoke(out):
    subprocess.run([str(node_path()), str(HERE/'engine03/smoke.mjs'), str(out)],
                   check=True, timeout=120)
