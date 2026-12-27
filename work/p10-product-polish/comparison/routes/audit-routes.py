"""Check upstream inventory reports against both pinned trees. Read-only, no package install."""
from pathlib import Path
from subprocess import check_output
import re,sys,json
revs=['ed5775f18219387c9f31d97cae4e241a1c96ea2e','6e903f56568364c10c73b846440f2476b17683dc']
base=None
assert len(sys.argv)==3
for root,rev in zip(map(Path,sys.argv[1:]),revs):
    def cmd(*args):
        return check_output(args,cwd=root,text=True).strip()
    assert cmd('git','rev-parse','HEAD')==rev and not cmd('git','status','--porcelain','--untracked-files=no')
    report=json.loads(cmd('node','scripts/feature-map/parity.mjs','--json'))
    drift=report['drift']
    if base is None:
        base=drift
        assert len(base)==20
    else:
        assert len(drift)==22 and set(drift)-set(base)=={
            'Not in the feature map: web /app/dashboard','Not in the feature map: mobile dashboard/index'}
    web=root/'apps/web/src'
    shell=web/'pages/shell'
    mobile=root/'apps/mobile/app'
    app=(web/'App.tsx').read_text()
    def line(src,match):
        lines=src.read_text().splitlines()
        return next(i for i,s in enumerate(lines,1) if match in s)
    def proof(id,src,match):
        print(id,str(src.relative_to(root))+'#L'+str(line(src,match)))
    print(rev,'raw drift',len(drift))
    assert not (mobile/'board.tsx').exists() and not (mobile/'board/index.tsx').exists()
    proof('D01',mobile/'_layout.tsx','name="board"')
    proof('D01',web/'App.tsx','path="/app/board" element={<Navigate to="/app/collections"')
    schema=shell/'shell-overlay-url.ts'
    block=re.search(r'export type ShellOverlay =([\s\S]*?);\n',schema.read_text()).group(1)
    assert re.findall(r'kind: "(\w+)"',block)==['settings']
    for i,name in enumerate(['integrations','mcp','skills','templates','import'],2):
        key='D%02d'%i
        proof(key,schema,'kind: "'+name+'"')
        proof(key,shell/'shell-overlays.tsx','overlay?.kind === "'+name+'"')
    for i,name in enumerate(['mail','calendar','collections','collections/:collectionId'],7):
        proof('D%02d'%i,web/'App.tsx','path="/app/'+name+'"')
    proof('D11',web/'pages/settings/SettingsOverlay.tsx','section === "live"')
    proof('D12',shell/'side-panel.tsx','panel === "side-chat"')
    proof('D13',shell/'side-panel.tsx','panel === "helper"')
    for i,name in enumerate(['(settings)/feedback/index','(settings)/organization/activity','(settings)/organization/integrations','calendar/index','collections/index','mail/index','new-section'],14):
        proof('D%02d'%i,mobile/(name+'.tsx'),'export default function')
    if rev==revs[1]:
        proof('D21',web/'App.tsx','path="/app/dashboard"')
        proof('D22',mobile/'dashboard/index.tsx','export default function')
