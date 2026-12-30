import test from 'node:test'
import assert from 'node:assert/strict'
import {postLink} from './post-link.mjs'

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
