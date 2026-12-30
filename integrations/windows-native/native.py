"""Windows x64 source installation. Patch a fresh checkout only."""
from pathlib import Path
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from renderer import REV, apply, change
import pstack
from getpass import getpass

UPSTREAM = 'https://github.com/Fei-Craft/DS-Bot.git'
EXE = 'node_modules/electron/dist/electron.exe'


def read(file):
    return json.loads(file.read_text(encoding='utf-8-sig'))


def save(file, value):
    file.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=file.parent, mode='w', encoding='utf8', delete=False) as tmp:
        json.dump(value, tmp)
    os.replace(tmp.name, file)


CU = {
    '@deepseek-ai/dsh-computer-use': '0.2.2-rc.5',
    '@deepseek-ai/dsh-experimental-computer-use-cua-driver-native': '0.2.2-rc.5',
    '@trycua/cua-driver': '0.28.0',
    '@trycua/cua-driver-win32-x64-msvc': '0.28.0',
}


def probe_env():
    keep = {'PATH','SYSTEMROOT','WINDIR','TEMP','TMP','LOCALAPPDATA','APPDATA','USERPROFILE','SYSTEMDRIVE','COMSPEC',
            'PROGRAMDATA','PROGRAMFILES','PROGRAMFILES(X86)','PROGRAMW6432',
            'COMMONPROGRAMFILES','PROCESSOR_ARCHITECTURE','NUMBER_OF_PROCESSORS','OS'}
    env = {k:v for k,v in os.environ.items() if k.upper() in keep}
    env.update(ELECTRON_RUN_AS_NODE='1', DSH_TELEMETRY_DISABLED='1')
    return env


def verify_desks(app):
    file=app/'node_modules/ds-bot/src/host/desk-probe.mjs'
    if not file.is_file():
        raise ValueError('This version does not have isolated desktops. Use I first.')
    node=app/'build/runtime/primary-runtime/dependencies/node/bin/node.exe'
    env=probe_env()
    env.pop('ELECTRON_RUN_AS_NODE',None)
    if distro:=os.environ.get('HIVEBOT_DESK_DISTRO'):
        env['HIVEBOT_DESK_DISTRO']=distro
    try:
        result=subprocess.run([node,file],cwd=app,env=env,capture_output=True,timeout=55)
    except subprocess.TimeoutExpired:
        raise ValueError('Desktop check timed out. Check WSL2 with wsl --list --verbose.') from None
    if result.returncode or b'PASS two offline desktops' not in result.stdout.splitlines():
        raise ValueError('Optional desktops unavailable. Check the selected WSL2 distribution (default Ubuntu-24.04), a non-root account and guest packages (START-HERE.txt). Native CU is separate.')
    if b'PASS independent desktop approvals' in result.stdout.splitlines():
        print('PASS independent desktop approvals. Synthetic requests only.')
    else:
        print('Legacy desktop check. Use I to include per-request approval tests.')
    print('PASS two offline desktops, separate clipboard and notes readback. No model or Windows input.')


def test_window(app):
    check_cu(app)
    print('Optional CUA driver test. A temporary test window will open.')
    print('Only that window will be captured and sent one background click. No Bot or model is used.')
    if input('Type TEST to continue, or Enter to cancel: ').strip()!='TEST':
        print('Cancelled.')
        return
    run_fixture(app,app/'build/runtime/primary-runtime/dependencies/node/bin/node.exe')


def practice_command():
    env = probe_env()
    env.pop('ELECTRON_RUN_AS_NODE', None)
    env['HIVE_TEST_ENVIRONMENT'] = 'interactive-fixture'
    return [sys.executable, '-IB', HERE/'window_fixture.py', '--practice'], env


def practice_prompt(pid, window):
    return (f'Use Computer Use only on "Hivebot Check {pid}" (PID {pid}, window_id {window}). '
            f'List windows for PID {pid} first. Check the exact title and window_id. '
            'Click Verify once in the background, then read the updated '
            'title of the same window and reply with its HIVE code. If unavailable, stop. '
            'Do not retry clicks, use foreground input, run commands or access other windows.')


def practice(app):
    check_cu(app)
    print('Bot practice on an isolated test desktop. The window closes after five minutes.')
    print('No automatic request, permission change, screen capture or click. Do not click Verify yourself.')
    command, env = practice_command()
    with subprocess.Popen(command, env=env, stdout=subprocess.PIPE, text=True) as child:
        try:
            match = re.fullmatch(r'FIXTURE_READY ([1-9][0-9]*) ([1-9][0-9]*)', child.stdout.readline().strip())
            if not match or int(match[1]) != child.pid:
                raise ValueError('Practice window unavailable. Do not send a task.')
            print('Send only the next line to Desktop. Your provider may receive the test image and charge for the request.')
            print('Check the Python app and member before approving This conversation only. Close other Python apps.')
            print(practice_prompt(child.pid, int(match[2])), flush=True)
            clicked = False
            for line in child.stdout:
                receipt = re.fullmatch(r'FIXTURE_CLICKED (HIVE-[0-9]{6})', line.strip())
                if clicked or not receipt:
                    raise ValueError('Repeated or unexpected event. Discard the result and clear temporary access.')
                clicked = True
                print('Window received a click. Compare', receipt[1], 'with the reply, then close the window.', flush=True)
            if child.wait() or not clicked:
                print('Closed without a verified result.')
            else:
                print('One click received. This does not identify the sender. Check the Bot reply and activity.')
        finally:
            if child.poll() is None:
                child.terminate()
            print('Stop the task and clear temporary access. Turn off Computer Use when done.')


def run_fixture(app,node):
    env=probe_env()
    env.pop('ELECTRON_RUN_AS_NODE',None)
    env['HIVE_TEST_ENVIRONMENT']='interactive-fixture'
    env['HIVE_TEST_PYTHON']=sys.executable
    env['HIVE_TEST_CHILD']=str(HERE/'window_fixture.py')
    try:
        result=subprocess.run([node,'--input-type=module','-'],cwd=app,env=env,
            input=(HERE/'driver-smoke.mjs').read_bytes(),capture_output=True,timeout=55)
    except subprocess.TimeoutExpired:
        raise ValueError('Test timed out. Close only the Hivebot driver fixture if it is still open.') from None
    if result.returncode or b'PASS native CUA background click confirmed by the target window' not in result.stdout.splitlines():
        progress=next((line.decode('ascii') for line in reversed(result.stdout.splitlines())
                       if line in (b'CU_STEP launch', b'CU_STEP ready', b'CU_STEP capture', b'CU_STEP delivery', b'CU_STEP receipt')), 'CU_STEP runtime')
        raise ValueError('Test window did not confirm a click. '+progress+'. Use an unlocked Windows desktop and the complete extracted kit. Do not lower security settings or retry clicks in another app.')
    print('PASS CU test window confirmed one background click. Bot consent and model use are separate.')


def check_cu(app):
    """Check the exact DS Bot host, independently of the chosen team and UI switch."""
    for name, version in CU.items():
        try:
            pkg = read(app/'node_modules'/name/'package.json')
            if pkg.get('name') != name or pkg.get('version') != version:
                raise ValueError()
        except (ValueError, OSError, AttributeError):
            raise ValueError(f'CU missing or mismatched: {name}@{version}. Run I to reinstall the pinned build.') from None
    # Match the host resolver and native ABI. Never inherit custom modules or an alternate DSH profile.
    env=probe_env()
    try:
        probe = subprocess.run([app/EXE,'--input-type=module','-'], cwd=app, env=env,
                               input=(HERE/'cu-check.mjs').read_bytes(),
                               capture_output=True, timeout=20)
    except (subprocess.TimeoutExpired, OSError):
        raise ValueError('CU host unavailable or timed out. Close Hivebot and retry D. Use I to repair.') from None
    lines = probe.stdout.splitlines()
    if probe.returncode or b'CU_OK' not in lines:
        detail = next((x.decode('ascii') for x in lines if re.fullmatch(rb'CU_FAIL [a-z-]+', x)), 'CU_FAIL host')
        raise ValueError(detail + '. Check Windows x64, then use I to repair. No global DSH install needed.')
    print('PASS CU | DSH experimental 0.2.2-rc.5 | CUA 0.28.0 | Windows x64 | tool catalog only', flush=True)


def verify(app):
    packages = {
        '.': '0.4.15', 'node_modules/ds-bot': '0.4.15',
        'node_modules/@deepseek-ai/dsh': '0.2.2-rc.5',
        'node_modules/electron': '44.7.0',
    }
    for name, version in packages.items():
        if read(app/name/'package.json')['version'] != version:
            raise ValueError('Unexpected package: '+name)
    for file in (EXE, 'build/runtime/primary-runtime/runtime.json',
                 'build/runtime/primary-runtime/dependencies/node/bin/node.exe',
                 'build/runtime/office-skills/office/SKILL.md'):
        if not (app/file).is_file():
            raise ValueError('Native runtime incomplete. Run Install to repair.')
    dist = app/'ui/dist'
    entry, = re.findall(r'src="(?:\./|/)?(assets/index-[\w-]+\.js)"', (dist/'index.html').read_text('utf8'))
    bundle = (dist/entry).read_text('utf8')
    for marker in ['data-hive-native','data-hive-nav','hv-activity','hv-desk','data-hive-device','hv-computer']:
        if marker not in bundle:
            raise ValueError('Missing native UI marker: '+marker)
    print('PASS Hivebot Native | Chats / Activity / Computer | DS Bot 0.4.15 | DSH 0.2.2-rc.5')


def release(root, name):
    if not re.fullmatch('build-[a-z0-9_]+', name):
        raise ValueError('Invalid build name')
    app = root/name/'app'
    if app.resolve() != app.absolute():
        raise ValueError('Expected local application directory')
    verify(app)
    return app


def verify_new_ui(app):
    # Only gate the candidate. Previously installed builds must remain usable for rollback.
    missing = {'hv-market', 'hv-post-link', 'hv-cite-panel', 'hv-work-summary',
               'data-hive-writing', 'hv-revision', 'hv-job-live', 'hv-model-members'}
    for file in (app/'ui/dist/assets').glob('*.js'):
        source = file.read_text('utf8')
        missing = {marker for marker in missing if marker not in source}
        if not missing:
            return
    raise ValueError('Missing UI in candidate: ' + ', '.join(sorted(missing)))


def install(root):
    git, node, npm = (shutil.which(x) for x in ('git.exe','node.exe','npm.cmd'))
    if not (git and node and npm):
        raise ValueError('Install Git for Windows and Node.js 24 x64 with npm first.')
    if subprocess.check_output([node,'-p','process.arch+":"+process.versions.node.split(".")[0]'],text=True).strip()!='x64:24':
        raise ValueError('Use Node.js 24 x64.')
    root.mkdir(parents=True,exist_ok=True)
    candidate = Path(tempfile.mkdtemp(dir=root,prefix='build-'))
    app = candidate/'app'
    def run(*command, cwd=candidate):
        subprocess.run(command,cwd=cwd,check=True)
    try:
        print('[1/3] Fetching DS Bot v0.4.15 from upstream',flush=True)
        run(git,'init','-q')
        run(git,'-c','core.longpaths=true','fetch','--depth=1',UPSTREAM,'refs/tags/v0.4.15')
        commit = subprocess.check_output([git,'rev-parse','FETCH_HEAD^{commit}'],cwd=candidate,text=True)
        if commit.strip()!=REV:
            raise ValueError('Unexpected DS Bot revision')
        run(git,'-c','core.longpaths=true','-c','core.autocrlf=false','checkout','-q','--detach',REV)
        apply(candidate)
        print('[2/3] Installing pinned Windows dependencies',flush=True)
        run(npm,'ci','--ignore-scripts','--include=dev','--include=optional','--no-audit','--no-fund',cwd=app)
        run(node,'node_modules/electron/install.js',cwd=app)
        # Upstream scripts/start.mjs prepares only its new Electron distribution.
        # A Low label inherited at extraction can stop user32 / ffmpeg loading.
        icacls = Path(os.environ['SystemRoot'])/'System32/icacls.exe'
        if subprocess.run([icacls,app/EXE.rsplit('/',1)[0],'/setintegritylevel','Medium','/T','/Q'],
                          stdout=subprocess.DEVNULL).returncode:
            print('Warning: check inherited permissions on the new Electron distribution.')
        print('Checking bundled DSH experimental Computer Use and native driver',flush=True)
        check_cu(app)
        pstack.stage(app,node,change)
        import plugins
        print('Building Rakazo plugin marketplace (ed5775f)',flush=True)
        plugins.build_market(app,git,node)
        print('[3/3] Building native desktop UI',flush=True)
        run(npm,'run','build',cwd=app)
        # With an incomplete Office payload the upstream host would remove
        # the existing team's generated Office overlay on startup.
        run(npm,'run','runtime',cwd=app)
        release(root,candidate.name)
        verify_new_ui(app)
        run(node,'--input-type=module','-e',"await import('./node_modules/ds-bot/src/host/plugin-market.mjs')",cwd=app)
        manifest = root/'builds.json'
        previous = read(manifest)['current'] if manifest.exists() else None
        save(manifest,dict(current=candidate.name,previous=previous))
    except Exception:
        shutil.rmtree(candidate,ignore_errors=True)
        raise
    print('Ready. Use Hivebot-Native.cmd to start or select an existing team.')


def team_paths(data,workspace):
    paths = [Path(v.strip().strip('"')) for v in [data, workspace]]
    if not all(p.is_absolute() and p.is_dir() for p in paths):
        raise ValueError('Select existing absolute data and workspace folders.')
    home, work = (p.resolve() for p in paths)
    if home==work or work in home.parents:
        raise ValueError('The workspace must not contain the private data directory.')
    if not (home/'bot/state.json').is_file() or not (home/'profiles/ds-bot').is_dir():
        raise ValueError('Expected the DS Bot data directory containing bot/state.json and profiles/ds-bot.')
    if (home/'bot/state.lock').exists():
        raise ValueError('Quit DS Bot and Hivebot from the tray first. Do not delete the lock.')
    return dict(dataDir=str(home),workspace=str(work))


def select_team(root):
    file = Path(os.environ['APPDATA'])/'DS Bot/locations.json'
    saved = read(file) if file.is_file() else {}
    data, work = saved.get('dataDir',''), saved.get('workspace','')
    print('Use your existing DS Bot 0.4.15 team in place. Back it up first. Enter accepts the paths shown.')
    data = input(f'Data directory [{data}]: ').strip() or data
    work = input(f'Workspace [{work}]: ').strip() or work
    chosen = team_paths(data,work)
    print('DS Bot will read and write this team, including its existing permissions and local configuration.')
    if input('Type USE to confirm: ').strip()!='USE':
        return
    save(root/'team.json',chosen)
    print('Saved paths only. Choose Start to open your team.')


def desktop_env(data,work,shell):
    env = {k:v for k,v in os.environ.items() if not k.upper().startswith(
        ('DS_BOT_', 'DSH_', 'HIVE_', 'ELECTRON_', 'TEAM_', 'NODE_'))
        and not k.upper().endswith(('_API_KEY','_API_TOKEN'))}
    env.update(DS_BOT_HOME=str(data), DS_BOT_WORKSPACE=str(work), DS_BOT_SHELL_DATA=str(shell),
               DS_BOT_TELEMETRY_DISABLED='1', DSH_TELEMETRY_DISABLED='1')
    return env


def collect_keys(prompt=getpass):
    refs = {}
    for slot, provider in [('DS','OpenCode Go (DeepSeek + HY)'),('KIMI','Kimi Coding'),
                           ('GLM','Zhipu GLM'), ('M4','MiniMax M4')]:
        value = prompt(provider+' key (hidden): ').strip()
        if not value or not value.isascii() or not value.isprintable() or ' ' in value or value=='-':
            raise ValueError('Invalid '+provider+' key. Nothing saved.')
        if value in refs.values():
            raise ValueError('Use distinct keys for different providers. Nothing saved.')
        refs['TEAM_'+slot+'_API_KEY'] = value
    refs['TEAM_DS_API_KEY_2'] = refs['TEAM_DS_API_KEY']
    return dict(version=1,refs=refs)


def project(root,app):
    if not (app/'hive/project.mjs').is_file():
        raise ValueError('This build predates Pstack setup. Run I first.')
    ref = root/'pstack.json'
    if ref.exists():
        name = read(ref)['folder']
        if not re.fullmatch('lab-[a-z0-9_]+',name):
            raise ValueError('Unexpected team path.')
        home = root/name/'profile'
        if home.resolve()!=home:
            raise ValueError('Unexpected team path.')
        paths = team_paths(str(home/'data'),str(home/'workspace'))
    else:
        if not sys.stdin.isatty():
            raise ValueError('Use an interactive console for your own credentials.')
        print('New private Hive Lab team. Four keys stored locally in plain text under the current Windows account.')
        print('No model calls during setup. Starting the team can incur charges. Ctrl+C cancels.')
        creds = collect_keys()
        folder = Path(tempfile.mkdtemp(dir=root,prefix='lab-'))
        home = folder/'profile'
        try:
            runtime=app/'build/runtime'
            env={k:v for k,v in os.environ.items() if k.upper() in {
                'PATH','SYSTEMROOT','COMSPEC','TEMP','TMP','WINDIR','PATHEXT','LOCALAPPDATA','APPDATA',
                'PROGRAMFILES','PROGRAMFILES(X86)','PROGRAMDATA','SYSTEMDRIVE','USERNAME'}}
            pstack.provision(app,home,runtime/'primary-runtime/dependencies/node/bin/node.exe',runtime,env)
            paths = team_paths(str(home/'data'),str(home/'workspace'))
            save(home/'data/.credentials.yaml',creds)
            save(ref,dict(folder=folder.name))
        except BaseException:
            if not ref.exists():
                shutil.rmtree(folder,ignore_errors=True)
            raise
    save(root/'team.json',dict(paths,lab=True))
    print('Selected Hive Lab. D checks routing offline. S starts the team. T selects your existing DS Bot again.')


def launch(root, app, preview=False):
    profile = root/'team.json'
    if preview or not profile.exists():
        base = root/'preview'
        data, work = base/'data', base/'workspace'
        for path in [data,work]:
            path.mkdir(parents=True,exist_ok=True)
        print('Preview profile. Choose Use team to connect your original data.')
    else:
        cfg = read(profile)
        chosen = team_paths(cfg['dataDir'],cfg['workspace'])
        data, work = chosen['dataDir'],chosen['workspace']
        base = root/('lab-shell' if cfg.get('lab') else 'team')
    shell = base/'shell'
    shell.mkdir(parents=True,exist_ok=True)
    env = desktop_env(data,work,shell)
    subprocess.Popen([app/EXE,'.'],cwd=app,env=env,stdin=subprocess.DEVNULL,
                     stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action',choices=('install','start','preview','team','doctor','rollback','project','test-window','practice','verify-desks'))
    action = parser.parse_args().action
    if sys.platform!='win32':
        raise ValueError('This installer requires Windows x64. Run from Windows, outside WSL.')
    root = (Path(os.environ['LOCALAPPDATA'])/'HivebotNative').resolve()
    if action=='install':
        return install(root)
    file = root/'builds.json'
    if not file.is_file():
        raise ValueError('Run Install first.')
    builds = read(file)
    if action=='rollback':
        if not builds.get('previous'):
            raise ValueError('No previous native build. The original DS Bot application is unchanged.')
        release(root,builds['previous'])
        save(file,dict(current=builds['previous'],previous=builds['current']))
        print('Rolled back the application only. Team data retained.')
        return
    app = release(root,builds['current'])
    if action=='verify-desks':
        return verify_desks(app)
    if action=='project':
        return project(root,app)
    if action=='team':
        return select_team(root)
    if action=='test-window':
        return test_window(app)
    if action=='practice':
        return practice(app)
    if action=='doctor':
        check_cu(app)
        if not (root/'team.json').exists():
            print('Preview only. Choose Use team to check existing model routes.')
            return
        cfg = read(root/'team.json')
        paths = team_paths(cfg['dataDir'],cfg['workspace'])
        profile = Path(paths['dataDir'])/'profiles/ds-bot/cordis.patch.yml'
        result = subprocess.run([app/'build/runtime/primary-runtime/dependencies/node/bin/node.exe',
                                 HERE/'models.cjs',profile],cwd=app)
        if result.returncode:
            sys.exit('Review the profile. CHECK may also mean a custom provider or credential name.')
        return
    launch(root,app,action=='preview')


if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,KeyError,subprocess.CalledProcessError) as exc:
        sys.exit('Hivebot Native: '+str(exc))
