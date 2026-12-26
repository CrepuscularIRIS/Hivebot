// Compare the pinned Linux reference scanner and the installed scanner on identical files.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {mkdirSync,mkdtempSync,renameSync,rmSync,symlinkSync,writeFileSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join,resolve} from 'node:path'
import {createRequire} from 'node:module'
import {pathToFileURL} from 'node:url'

const sha='ed5775f18219387c9f31d97cae4e241a1c96ea2e'
const [checkout,host]=process.argv.slice(2)
const kit=createRequire(import.meta.url)(resolve(host,'upstream/page-kit/compiler.cjs'))
const {workspace}=await import(pathToFileURL(resolve(host,'file-watch.mjs')))
const source=execFileSync('git',['-C',checkout,'show',sha+':packages/adapters/src/routines/routine-watch.ts'],{encoding:'utf8'})
const script=source.split('export const FILES_SCRIPT = `')[1].split('`;')[0].replaceAll('\\\\','\\')
assert.ok(script.startsWith('root="$1"')&&script.endsWith('exit "$status"'))
const root=mkdtempSync(join(tmpdir(),'reference-'))
const paths=['reports','note.txt']
function original(){
  const stdout=execFileSync('sh',['-c',script,'watch','.',...paths.map(p=>'./'+p)],{cwd:root,encoding:'utf8'})
  const entries={}
  for(const line of stdout.trimEnd().split('\n')){
    const [name,size,time]=line.split('\t')
    if(name==='MISSING')throw Error('missing')
    entries[name.slice(2)]=size+':'+time
  }
  return {entries,fingerprint:kit.sha256(kit.stableStringify(entries)),detail:null}
}
try{
  const folder=await workspace({workDirOf:()=>root,guarded:async()=>false},{botId:'lead',clean:s=>s},()=>{})
  const file=path=>join(root,'reports',path)
  mkdirSync(file(''))
  symlinkSync(root,file('skip'))
  writeFileSync(join(root,'note.txt'),'A')
  writeFileSync(file('plan.txt'),'A')
  writeFileSync(file('old.txt'),'A')
  let before=null,after=null
  for(const stage of ['baseline','unchanged','changed','unchanged']){
    if(stage==='changed'){
      writeFileSync(file('plan.txt'),'AAA')
      writeFileSync(file('today.txt'),'B')
      rmSync(file('old.txt'))
    }
    const a=original(),b=await folder.reading(kit,paths)
    assert.deepEqual(Object.keys(a.entries).sort(),Object.keys(b.entries).sort())
    before=kit.compareReading(before,a,new Date()).state
    after=kit.compareReading(after,b,new Date()).state
    assert.equal(before.outcome,stage)
    assert.equal(after.outcome,stage)
    assert.equal(after.detail,before.detail)
    console.log('PASS pinned FILES_SCRIPT vs installed scanner:',stage,JSON.stringify(after.detail))
  }
  renameSync(file(''),join(root,'moved'))
  assert.throws(original,/missing/)
  await assert.rejects(folder.reading(kit,paths),{eventCode:'file-missing'})
  console.log('PASS both scanners distinguish a missing selection from an empty directory')
}finally{rmSync(root,{recursive:true,force:true})}
