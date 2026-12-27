import assert from 'node:assert/strict'
import {test} from 'node:test'
import {mkdir,mkdtemp,rename,rm,symlink,writeFile} from 'node:fs/promises'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {workspace,watchConfig} from './file-watch.mjs'

const linux={skip:process.platform!=='linux'}
const owner={botId:'lead',clean:s=>s.replaceAll('PRIVATE','***')}
const kit={MAX_TRACKED_ENTRIES:2000,sha256:s=>s,stableStringify:JSON.stringify}
async function fixture(t){
  const home=await mkdtemp(join(tmpdir(),'watch-'))
  t.after(()=>rm(home,{force:true,recursive:true}))
  const root=join(home,'workspace')
  await mkdir(root)
  const rt={workDirOf:({botId})=>botId==='lead'?root:null,guarded:async()=>false}
  return {home,root,rt,folder:await workspace(rt,owner,()=>{})}
}
test('reject unsafe selections before schema parsing',()=>{
  for(const paths of [['/etc'],['../x'],['a/./b'],['x//y'],['x\nb'],['x\\y'],['PRIVATE'],
    ['a\u202ex'],[' x'],['x '],['a'.repeat(501)],Array(21).fill('x')]){
    assert.throws(()=>watchConfig(null,paths,5,owner.clean),{eventCode:'file-path'})
  }
})
test('saved and open selections cannot transfer to a replacement workspace',linux,async t=>{
  const {home,root,rt,folder}=await fixture(t)
  await rename(root,join(home,'old'))
  await mkdir(root)
  await assert.rejects(folder.browse('.'),{eventCode:'folder-changed'})
  await assert.rejects(workspace(rt,owner,()=>{},folder.revision),{eventCode:'folder-changed'})
  rt.guarded=async()=>true
  await assert.rejects(workspace(rt,owner,()=>{}),{eventCode:'file-access'})
})
test('links cannot be opened or selected, overlaps read once, signatures omit contents',linux,async t=>{
  const {home,root,folder}=await fixture(t)
  await writeFile(join(home,'external'),'outside')
  await symlink(home,join(root,'link'))
  await symlink(join(home,'external'),join(root,'file-link'))
  await mkdir(join(root,'reports'))
  await writeFile(join(root,'reports','a'),'inside')
  for(const path of ['link','link/external','file-link']){
    await assert.rejects(folder.reading(kit,[path]),{eventCode:'file-access'})
  }
  await assert.rejects(folder.browse('../'),{eventCode:'file-path'})
  assert.equal((await folder.browse('.')).total,1)
  const data=await folder.reading(kit,['.','reports','reports/a'])
  assert.equal(data.count,1)
  assert.match(data.entries['reports/a'],/^6:\d+$/)
  assert.doesNotMatch(JSON.stringify(data),/inside|outside|external/)
})
test('folder picker paginates after excluding masked names',linux,async t=>{
  const {root,folder}=await fixture(t)
  await mkdir(join(root,'reports'))
  for(let i=0;i<81;i++)await writeFile(join(root,'x'+i),'')
  await writeFile(join(root,'PRIVATE'),'')
  const one=await folder.browse('.'),two=await folder.browse('.',80)
  assert.equal(one.entries[0].name,'reports')
  assert.equal(one.total,82)
  assert.equal(one.entries.length,80)
  assert.equal(two.entries.length,2)
  assert.equal(new Set([...one.entries,...two.entries].map(row=>row.name)).size,82)
  await assert.rejects(folder.browse('.',-1),{eventCode:'file-path'})
})
