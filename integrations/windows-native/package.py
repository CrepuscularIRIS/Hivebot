"""Native source kit only. No upstream binary, team data or local configuration."""
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT/'downloads/Hivebot-Windows-Native.zip'
inputs = ['LICENSE','Hivebot-Native.cmd','integrations/windows-native/START-HERE.txt']
inputs += ['integrations/windows-native/'+n for n in ('native.py','driver-smoke.mjs','window_fixture.py','point.mjs','point-ui.js','route-check-ui.js','route-check.mjs','board.py','work-summary.js','work-summary.mjs','board-values.mjs','native-board.js','cu-check.mjs','project.mjs','pstack.py','renderer.py','models.cjs','native-view.mjs','native-panel.js','local-speech.js','native-calls.js','call-state.mjs','native-panel.css')]
inputs += ['integrations/rakazo/'+n for n in (
    'plugin_market.py','plugin-market.js','plugin-market.css','plugin-market.mjs','skill-resources.mjs','kit/market.mjs',
    'local_delivery.py','notice-policy.mjs','notices.js','build.py','tickets.js','tickets.css','ticket-store.mjs','hover-gaze.mjs','hive.js','rakazo.js','progress.mjs','local.js',
    'shelf.mjs','desk-keys.mjs','marked-draft.mjs','hive.css','local.css','post-link.mjs','post-card.js','post-card.css')]
inputs += ['integrations/windows/wish/dsbot/'+n for n in (
    'catalog/pstack.json','catalog/poteto.json','team.mjs','models.json','methods.json','team.json',
    'enable-flow.mjs','pstack-flow.mjs','host.mjs')]
inputs += ['integrations/rakazo/wish/pstack-policy.mjs','integrations/windows/wish/examples/cordis.patch.example.yml']
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pages import FILES
inputs += ['integrations/rakazo/'+n for n in FILES]
inputs += ['integrations/windows-native/'+n for n in ('subagents.py','subagent-state.mjs','subagent-ui.js','native-market.mjs','plugins.py','plugin-patch-ui.js','plugin-patch.mjs','pages.py','pages-ui-native.js','minutes.mjs')]
inputs += ['integrations/rakazo/screen.py'] + ['integrations/windows-native/'+n for n in ('desks.py','desk-ui.js','desk-pool.mjs','desk-worker.mjs','desk-probe.mjs','desk_guest.py','desk_runner.py')]
files = {}
for name in inputs:
    source = ROOT/name
    if source.resolve()!=source:
        raise ValueError(name)
    data = source.read_bytes().replace(b'\r\n',b'\n')
    if source.suffix in ('.cmd','.txt'):
        data = data.replace(b'\n',b'\r\n')
    files['START-HERE.txt' if source.name=='START-HERE.txt' else name] = data

if '--check' not in sys.argv:
    with ZipFile(KIT,'w') as kit:
        for name,data in sorted(files.items()):
            kit.writestr(ZipInfo(name),data,compress_type=ZIP_DEFLATED,compresslevel=9)
with ZipFile(KIT) as kit:
    if sorted(files)!=sorted(kit.namelist()) or any(kit.read(k)!=v for k,v in files.items()):
        sys.exit('Native kit out of date')
print('PASS native kit',len(files),'files SHA256',sha256(KIT.read_bytes()).hexdigest())
