// Compare to the pinned contract and message helpers. No Rakazo account or DB.
import {stripTypeScriptTypes,createRequire} from 'node:module'
import {resolve} from 'node:path'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import assert from 'node:assert/strict'
import {buttonPage,question} from '../../../integrations/rakazo/page-buttons.mjs'
import {answer,pageAsks} from '../../../integrations/rakazo/page-ask.mjs'
const root=resolve(process.argv[2])
const git=(...args)=>execFileSync('git',['-C',root,...args],{encoding:'utf8'}).trim()
assert.equal(git('rev-parse','HEAD'),'ed5775f18219387c9f31d97cae4e241a1c96ea2e')
assert.equal(git('status','--porcelain'),'')
const deps=createRequire(resolve(process.argv[3],'package.json'))
assert.equal(deps('zod/package.json').version,'4.6.7')
const read=file=>readFileSync(resolve(root,'packages/'+file+'.ts'),'utf8')
const fixture=read('testkit/src/product/pages.postgres.test')
const source=JSON.parse('"'+fixture.match(/'(const App = \(\) => <Page title="Plan"><Button label="Ask" onClick=\{\(\) => askBot\("Next\?"\)\} \/><\/Page>;\\nexport default App;\\n)'/)[1].replaceAll('"','\\"')+'"')
const page={id:'abc',version:1,botId:'nova',blocks:[{kind:'text',text:source}]}
assert.deepEqual(buttonPage(page),[{label:'Ask',text:'Next?',index:0}])
const code=text=>stripTypeScriptTypes(text).replaceAll('export ','')
const {pageReply,newestPageCards,pageCardSuperseded}=Function(code(read('core/src/messages/page-links'))+
  '\nreturn {pageReply,newestPageCards,pageCardSuperseded}')()
const raw=read('contracts/src/artifacts/page-abilities')
const {input,event}=Function('z',code(raw.slice(raw.indexOf('export const PAGE_ASK_MAX_LENGTH'),raw.indexOf('export const PAGE_ROUTINE_KEY')))+
  '\nreturn {input:PageAskInputSchema,event:PageAskEventSchema}')(deps('zod'))
const samples=['Next?','  abc  ','','\n',null,1,'x'.repeat(2000),'x'.repeat(2001),'🙂'.repeat(1000),'🙂'.repeat(1001)]
const kit=read('page-kit/src/kit/ask')
let listener
const askBot=Function('PAGE_ASK_MAX_LENGTH','document','window','hostMessage',
  code(kit.slice(kit.indexOf('const ASK_MESSAGE'),kit.indexOf('/** A system notification')))+';return askBot')(
    2000,{documentElement:{hasAttribute:()=>true}},
    {addEventListener(_,fn){listener=fn},removeEventListener(){listener=null},
      parent:{postMessage({id,text}){listener({id,type:'rakazo-page:answer',ok:true,text})}}},x=>x)
let differences=0
for(const text of samples){
  const parsed=input.safeParse({text,clientNonce:'abcdefgh'})
  const echo=await askBot(text).catch(()=>null)
  const accepted=echo!==null
  if(accepted){
    assert.equal(question(text),echo)
    assert.equal(echo,parsed.data.text)
  }
  else assert.throws(()=>question(text))
  if(parsed.success!==accepted){
    assert.equal(text,'🙂'.repeat(1001))
    differences++
  }
}
assert.equal(differences,1)
console.log('DIFF 1001 emoji: Zod accepts, upstream Page Kit and Hivebot reject >2000 UTF-16 units')
const result=answer([{seq:3,turn:1,kind:'bot',text:'x'.repeat(20001)}],{turn:1,seq:2},{},x=>x)
assert.equal(event.parse(result).text.length,20000)
console.log('PASS original Page Kit fixture,',samples.length,'schema cases and 20000 character answer limit')
const sent=[]
const ask=pageAsks({botOf:id=>({id,name:'Nova'}),chatOf:id=>id,teamWriteLease:()=>1,
  hivePageStore:()=>({request:async()=>page}),channelCall:async(_,req)=>{sent.push(req);return {ok:true}}})
for(const title of ['Plan','Plan [v2]','A \\ B','中文','🎨']){
  page.title=title
  const info=await ask({op:'ask-preview',pageId:page.id,expected:1,index:0,text:'Next?'})
  const {clientNonce,text}=input.parse({clientNonce:info.clientNonce,text:info.text})
  event.parse(await ask({op:'ask-send',consent:true,pageId:page.id,clientNonce}))
  assert.equal(sent.at(-1).text,pageReply(text,[],page).text)
  assert.equal(sent.at(-1).requestId,'page-ask:'+clientNonce)
}
console.log('PASS upstream pageReply and nonce prefix for',sent.length,'DM requests')
const block={kind:'page',pageId:page.id,version:2}
const first={id:'a',blocks:[block]}
assert.equal(pageCardSuperseded(newestPageCards([first]),'a',block),false)
for(const version of [2,3]){
  const newest=newestPageCards([first,{id:'b',blocks:[{...block,version}]}])
  assert.equal(pageCardSuperseded(newest,'a',block),true)
  assert.equal(pageCardSuperseded(newest,'b',{...block,version}),false)
}
console.log('REFERENCE later reply supersedes the earlier card even when version unchanged; compare desktop replay')
