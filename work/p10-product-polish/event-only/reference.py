"""Run CreateRoutineInput from the pinned Rakazo checkout, without any server."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import shutil
import sys
import tarfile

kit=Path(__file__).resolve().parents[3]/"integrations/rakazo/kit"
pin="ed5775f18219387c9f31d97cae4e241a1c96ea2e"
with TemporaryDirectory() as work:
    root=Path(work)
    archive=root/"input.tar"
    subprocess.run(["git","-C",sys.argv[1],"archive","-o",str(archive),pin,
                    "packages/contracts/src","patches/zod@4.6.7.patch"],check=True)
    with tarfile.open(archive) as source:
        source.extractall(root,filter="data")
    for name in ("package.json","package-lock.json"):
        shutil.copy(kit/name,root)
    subprocess.run(["npm","ci","--ignore-scripts","--no-fund","--no-audit","--silent"],cwd=root,check=True)
    subprocess.run(["patch","-s","-p1","-i",str(root/"patches/zod@4.6.7.patch")],cwd=root/"node_modules/zod",check=True)
    print("Rakazo",pin,"CreateRoutineInput",flush=True)
    subprocess.run(["node","--input-type=module"],input="""
import {build} from 'esbuild'
import assert from 'node:assert/strict'
await build({entryPoints:['packages/contracts/src/routines/routine.ts'],bundle:true,
  format:'esm',platform:'node',outfile:'routine.mjs'})
const {CreateRoutineInput}=await import('./routine.mjs')
const base={botId:'lead',name:'Build review',prompt:'Summarize the observed build result.'}
const watch={kind:'mcp',mcpEvent:{serverId:'mcp:build-events',name:'build',arguments:{project:'hive'}}}
const crons=['0 9 * * *']
for(const [name,change,expected] of [
  ['timer',{crons},true],['event only',{watch},true],
  ['mixed',{crons,watch},false],['empty',{},false],['missing event',{watch:{kind:'mcp'}},false]
]){
  const result=CreateRoutineInput.safeParse({...base,...change})
  assert.equal(result.success,expected,JSON.stringify(result.error))
  console.log('PASS',name,result.success?'accepted':'rejected',result.error?.issues.map(i=>i.path.join('.')).join(',')??'-')
}
""",cwd=root,text=True,check=True)
