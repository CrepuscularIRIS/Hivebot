import test from 'node:test'
import assert from 'node:assert/strict'
import {postLink,sourceLink,decorateSources} from './post-link.mjs'

const para = (href,label=href) => ({
  tagName:'p', children:[{tagName:'a',properties:{href},children:[{type:'text',value:label}]}]
})
test('keeps the complete URL and the 19-digit ID as strings', () => {
  const url = 'https://x.com/XDevelopers/status/1921234567891234567?s=20#reply'
  const card = postLink(para(url,'Link caption'))
  assert.equal(card.href,url)
  assert.equal(card.user,'XDevelopers')
  assert.equal(card.label,'Link caption')
  assert.equal(card.id,'1921234567891234567')
  assert.equal(postLink(para(url)).label,'')
})
test('legacy and generic paths preserve the real host, no @i attribution', () => {
  for(const host of ['twitter.com','www.x.com','mobile.twitter.com']){
    for(const path of ['i/status/123','i/web/status/123/']){
      const card = postLink(para('https://'+host+'/'+path))
      assert.equal(card.host,host)
      assert.equal(card.user,undefined)
    }
  }
})
test('does not decorate lookalikes, non-post URLs, or other protocols', () => {
  for(const url of ['https://x.com.test/a/status/123','http://x.com/u/status/45',
      'https://x.com@evil.test/u/status/45','https://evil.test@x.com/u/status/45',
      'https://x.com/u/status/12/photo/1','https://x.com/u/status/12/../34',
      'https://x.com/u/status/0','https://x.com/u/status/1a','https://x.com/u/status/1\n',
      'https://x.com/intent/tweet?in_reply_to=123','https://x.com/user',
      'https://x.com/user/status/12?foo=\\evil','javascript:alert(1)']){
    assert.equal(postLink(para(url)),undefined,url)
  }
})
test('preserves inline text, rich labels and image links', () => {
  const p = para('https://x.com/u/status/123')
  assert.equal(postLink({...p,tagName:'h1'}),undefined)
  assert.equal(postLink({...p,children:[...p.children,{type:'text',value:'more'}]}),undefined)
  for(const tagName of ['strong','img','code']){
    p.children[0].children = [{type:'element',tagName}]
    assert.equal(postLink(p),undefined)
  }
})

const source = url => sourceLink(para(url).children[0])
const base = 'https://github.com/team/repo/'
test('reads repository objects and exact file locations without inventing live metadata',()=>{
  for(const [path,kind,detail] of [
    ['pull/12','pull','#12'],['issues/7','issues','#7'],
    ['blob/main/src/run.ts#L20-L24','file','main/src/run.ts · L20–L24'],
    ['commit/abcdef123456','commit','abcdef1234'],['actions/runs/48','run','#48']
  ]){
    const card=source(base+path)
    assert.equal(card.kind,kind)
    assert.equal(card.detail,detail)
    assert.equal(card.name,'team/repo')
    assert.equal(card.href,base+path)
    assert.equal(card.status,undefined)
  }
})
test('recognizes document, design, paper and social targets, keeps original URLs',()=>{
  for(const [url,kind] of [
    ['https://work.feishu.cn/wiki/abc123','doc'],
    ['https://work.larksuite.com/sheets/abc123','doc'],
    ['https://www.figma.com/design/abc123/Notes?node-id=1-8','design'],
    ['https://arxiv.org/pdf/2106.09685v1.pdf','paper'],
    ['https://x.com/i/status/987','x']
  ]){
    const card=source(url)
    assert.equal(card.kind,kind)
    assert.equal(card.href,url)
  }
})
test('rejects lookalikes, malformed URLs, reversed spans and path tricks',()=>{
  for(const url of ['https://github.com@elsewhere.org/a/b/pull/1','https://user@github.com/a/b/pull/1',
    'https://github.com.test/a/b/pull/1','http://github.com/a/b/pull/1','https://x.feishu.cn.foo/wiki/abc',
    base+'blob/main/file#L8-L3',base+'pull/1/../42',base+'blob/main/../file',base+'pull/1\n',
    base+'blob/main/%2e%2e/file',base+'blob/main/\u202eexe',base+'pull/1?'+ 'x'.repeat(2048)])
    assert.equal(source(url),undefined,url)
})
test('keeps repeated destinations as ordinary links, never discards link text or anchors',()=>{
  const tree={children:[para(base+'issues/3'),para(base+'issues/3','also here'),para(base+'issues/4')]}
  decorateSources(tree)
  assert.deepEqual(tree.children.map(c=>c.tagName),['hive-post-link','p','hive-post-link'])
  assert.equal(tree.children[1].children[0].children[0].value,'also here')
  assert.equal(tree.children[0].data.post.href,base+'issues/3')
})

test('marks only direct inline source anchors and preserves every href',()=>{
  const ref=para(base+'blob/main/src/example.js#L8','source').children[0]
  const fake=para('https://github.com.example.org/a/b/issues/7').children[0]
  const nested=structuredClone(ref)
  const tree={children:[{tagName:'p',children:[ref,fake,{tagName:'code',children:[nested]}]}]}
  decorateSources(tree)
  assert.equal(ref.data.source.href,ref.properties.href)
  assert.equal(ref.data.source.detail,'main/src/example.js · L8')
  assert.equal(nested.data,undefined)
  assert.equal(fake.data,undefined)
})
test('keeps repository, video watch and share links local, avoids site menus and playlists',()=>{
  assert.equal(source(base).kind,'repo')
  assert.equal(source('https://github.com/orgs/team'),undefined)
  for(const url of ['https://www.youtube.com/watch?v=AbCdEF12345&t=22',
      'https://youtu.be/AbCdEF12345','https://youtube.com/shorts/AbCdEF12345']){
    assert.equal(source(url).detail,'AbCdEF12345')
  }
  assert.equal(source('https://www.bilibili.com/video/BV1xx411c7mD/?p=2').detail,'BV1xx411c7mD')
  assert.equal(source('https://youtube.com/playlist?list=AbCdEF12345'),undefined)
})

test('unfinished link remains a plain anchor until its block closes',()=>{
  const tree={children:[para(base+'issues/3'),{type:'text',value:'\n'},para(base+'pull/1')]}
  decorateSources(tree,true)
  assert.equal(tree.children[0].tagName,'hive-post-link')
  assert.equal(tree.children[2].tagName,'p')
  assert.equal(tree.children[2].children[0].data,undefined)
  const final={children:[para(base+'pull/168')]}
  decorateSources(final)
  assert.equal(final.children[0].data.post.detail,'#168')
})
