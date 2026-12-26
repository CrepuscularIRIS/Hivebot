import assert from 'node:assert/strict'
import {pathToFileURL} from 'node:url'
import {resolve} from 'node:path'
import {preferences, preferenceKey} from '../../../integrations/rakazo/link-policy.mjs'

const policy=await import(pathToFileURL(resolve(process.argv[2],'chat-links.mjs')))
const make=()=>{
  const data=new Map()
  const storage={getItem:key=>data.get(key)??null,setItem:(key,value)=>data.set(key,value)}
  return {store:preferences(()=>storage,policy),data}
}
const {store:a,data}=make()
const b=make().store
const url='https://docs.example.com:8443/doc?lang=en#top'
assert.equal(a.confirm(url),false)
a.setDirect(false)
assert.equal(a.confirm(url),true)
assert.equal(a.confirm('/d','https://docs.example.com'),false)
assert.equal(a.confirm('https://app.example.com/page','https://app.example.com'),false)
assert.equal(a.confirm('//docs.example.com','https://app.example.com'),true)
assert.deepEqual(policy.markdownLinkDisplayParts(url),
  {before:'https://',host:'docs.example.com:8443',after:'/doc?lang=en#top'})
assert.equal(policy.markdownLinkDisplayParts('https://docs.example.com@other.test/a').host,'other.test')
assert.deepEqual(a.trust(url),{site:'example.com'})
a.trust('https://www.example.com/')
a.trust('https://alice.github.io/x')
assert.deepEqual(a.list(),['alice.github.io','example.com'])
assert.equal(a.confirm('https://help.example.com/'),false)
assert.equal(a.confirm('https://help.example.com.net/'),true)
assert.equal(a.confirm('https://bob.github.io/'),true)
assert.equal(a.confirm('https://docs.alice.github.io/'),false)
assert.deepEqual(a.remove('no.test'),{ok:true})
a.setDirect(true)
assert.equal(a.confirm('https://bob.github.io'),false)
a.setDirect(false)
assert.equal(a.confirm('https://bob.github.io'),true)
assert.equal(a.confirm('https://alice.github.io/'),false)
assert.deepEqual(b.list(),[])
b.trust(url)
a.remove('example.com')
assert.deepEqual(b.list(),['example.com'])
assert.equal(a.confirm(url),true)
assert.deepEqual(a.list(),['alice.github.io'])
assert.doesNotMatch(data.get(preferenceKey),/lang|doc|:8443|#|https/)
console.log('PASS trustedLinkSites list, trust, remove, sorted, duplicate, shared suffix and profile isolation')
for (const invalid of ['javascript:alert(1)','mailto:user@example.com','/threads/1','file:///tmp/a','not a url']){
  assert.throws(()=>a.trust(invalid))
  assert.equal(policy.markdownLinkDisplayParts(invalid),undefined)
}
for (const [value,site] of [['https://Docs.Example.co.uk./','example.co.uk'],['http://[::1]/','[::1]'],['http://127.0.0.1:3010/','127.0.0.1'],['https://bücher.de','xn--bcher-kva.de']]){
  assert.equal(a.trust(value).site,site)
  assert.equal(a.confirm(value),false)
}
data.set(preferenceKey,'{invalid')
assert.equal(a.confirm(url),true)
const bad=preferences(()=>{throw Error('unavailable')},policy)
assert.equal(bad.confirm(url),true)
assert.throws(()=>bad.trust(url))
console.log('PASS exact destination, HTTP(S) sites only, IDN, IPv4/IPv6, corrupt and unavailable storage')
