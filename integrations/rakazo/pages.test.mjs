import test from 'node:test'
import assert from 'node:assert/strict'
import {mkdtempSync,rmSync,readFileSync,writeFileSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {pageLibrary} from './reply-pages.mjs'
import {snapshot,pageTitle,editable,maxBytes} from './page-content.mjs'

const plot='\x60\x60\x60chart\n'+JSON.stringify({spec:{title:'Revenue',marks:[{type:'barY',options:{x:'month',y:'amount'}}]},
  data:[{month:'Jan',amount:15,internal:'private token'},{month:'Feb',amount:24}]})+'\n\x60\x60\x60'
const body='Quarterly results\n'+plot+'\n</script><script>alert(1)</script>'
function fixture(t){
  const home=mkdtempSync(join(tmpdir(),'page-test-'))
  t.after(()=>rmSync(home,{recursive:true,force:true}))
  let active=true
  const start=()=>pageLibrary(home,async()=>body,()=>{if(!active)throw Error('Lease lost')})
  const lib=start()
  t.after(()=>lib.dispose())
  const request=(op,params={})=>lib.request({op,...params})
  return {home,start,lib,request,lose:()=>{active=false}}
}

test('chart titles, data minimization, page links, Markdown, size and round-trip',()=>{
  const page=snapshot(body)
  assert.equal(page.title,'Revenue')
  assert.deepEqual(page.blocks[1].values,[['Jan',15],['Feb',24]])
  assert.deepEqual(snapshot(editable(page.blocks)),page)
  assert.equal(snapshot('# Hello **team**\n[Plan](page:secret)').title,'Hello team')
  assert.equal(snapshot('Read [this](page:p) and [file](file:///tmp/dir)').blocks[0].text,'Read this and file')
  assert.equal(snapshot('鸟'.repeat(90)).title.length,80)
  assert.equal(pageTitle('🎨'.repeat(200)),'🎨'.repeat(200))
  assert.throws(()=>pageTitle('🎨'.repeat(201)))
  assert.equal(pageTitle(' A\nB\tC '),'A B C')
  for(const s of [' ','a'.repeat(201)])assert.throws(()=>pageTitle(s))
  for(const s of ['\n','a'.repeat(maxBytes+1)])assert.throws(()=>snapshot(s))
})

test('version conflict, separate sidebar pins, restore, reopening and deletion',async t=>{
  const {request,lib,start}=fixture(t)
  const a=await request('create',{text:'spoofed'})
  assert.equal(a.title,'Revenue')
  assert.equal(a.shareUrl,null)
  const b=await request('new',{title:'Other',text:'Other body'})
  const req={pageId:a.id,expected:1}
  await request('pin',{...req,pinned:true})
  assert.deepEqual((await request('list')).map(p=>p.id),[a.id,b.id])
  const saved=await Promise.allSettled(['Edit','Race'].map(title=>request('edit',{...req,title,text:'v2'})))
  assert.deepEqual(saved.map(s=>s.status),['fulfilled','rejected'])
  const restored=await request('restore',{...req,expected:2,version:1})
  assert.equal(restored.version,3)
  assert.equal(restored.text,a.text)
  await assert.rejects(request('remove',req))
  lib.dispose()
  const other=start()
  t.after(()=>other.dispose())
  assert.equal((await other.request({...req,op:'get',version:2})).text,'v2')
  await other.request({...req,op:'remove',expected:3})
  await assert.rejects(other.request({...req,op:'get'}))
  assert.equal((await other.request({op:'list'})).length,1)
})

test('local link only on consent, live view escaped, revoke, rotate, edit, delete and lease loss',async t=>{
  const {request,lose}=fixture(t)
  const page=await request('create')
  const req={pageId:page.id,expected:1}
  const url=async args=>(await request('share',args)).shareUrl
  const get=async (link,options={})=>{
    const r=await fetch(link,options)
    assert.equal(r.headers.get('cache-control'),'no-store')
    return r
  }
  const first=await url(req)
  assert.equal(await url(req),first)
  assert.equal((await request('get',req)).shareUrl,null)
  assert.equal((await request('get',{...req,link:true})).shareUrl,first)
  assert.match(first,/^http:\/\/127\.0\.0\.1:\d+\/p\/[\w-]{43}$/)
  const html=await (await get(first)).text()
  assert.match(html,/Revenue/)
  assert.match(html,/&lt;script&gt;/)
  assert.doesNotMatch(html,/private token|<script>/)
  assert.equal((await get(first,{method:'POST'})).status,404)
  assert.equal((await get(first,{headers:{origin:'https://example.org'}})).status,404)
  await request('private',req)
  assert.equal((await get(first)).status,404)
  const second=await url(req)
  assert.notEqual(first,second)
  await request('rename',{...req,title:'New title'})
  assert.equal((await get(second)).status,404)
  await assert.rejects(url(req))
  const third=await url({...req,expected:2})
  await request('remove',{...req,expected:2})
  assert.equal((await get(third)).status,404)
  const last=await url({pageId:(await request('create')).id,expected:1})
  lose()
  assert.equal((await get(last)).status,404)
  await assert.rejects(request('list'))
})

test('corrupt data is never replaced by an empty list',async t=>{
  const {request,home}=fixture(t)
  const file=join(home,'hive-pages.sqlite')
  writeFileSync(file,'not a database, preserve me')
  await assert.rejects(request('list'))
  assert.equal(readFileSync(file,'utf8'),'not a database, preserve me')
})

test('filtered palette search, pinned-first pagination, stale cursor and bounds',async t=>{
  const {request}=fixture(t)
  const a=await request('new',{title:'交付 A',text:'draft'})
  const b=await request('new',{title:'交付 B',text:'draft'})
  await request('new',{title:'Other',text:'交付'})
  await request('pin',{pageId:a.id,expected:1,pinned:true})
  const opts={query:'交付',limit:1}
  const first=await request('list',opts)
  assert.equal(first.items[0].id,a.id)
  const second=await request('list',{...opts,cursor:first.nextCursor})
  assert.equal(second.items[0].id,b.id)
  assert.equal(second.nextCursor,null)
  assert.equal((await request('list',{query:'A'})).items.length,1)
  await assert.rejects(request('list',{cursor:'old'}))
  await assert.rejects(request('list',{limit:61}))
})
