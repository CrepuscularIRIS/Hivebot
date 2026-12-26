// Run the actual fixed title schema and eligibility / block selection functions.
import {stripTypeScriptTypes,createRequire} from 'node:module'
import {resolve} from 'node:path'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import assert from 'node:assert/strict'
import {pageTitle,snapshot,maxBytes} from '../../../integrations/rakazo/page-content.mjs'
const root=resolve(process.argv[2])
const git=(...args)=>execFileSync('git',['-C',root,...args],{encoding:'utf8'}).trim()
assert.equal(git('rev-parse','HEAD'),'ed5775f18219387c9f31d97cae4e241a1c96ea2e')
assert.equal(git('status','--porcelain'),'')
const deps=createRequire(resolve(process.argv[3],'package.json'))
assert.equal(deps('zod/package.json').version,'4.6.7')
const z=deps('zod')
const read=file=>readFileSync(resolve(root,'packages/'+file+'.ts'),'utf8')
const vis=read('core/src/messages/message-visibility')
const contracts=read('contracts/src/artifacts/pages')
function snippet(src,name){
  const i=src.indexOf('export function '+name+'(')
  const j=src.indexOf('\n}',i)
  assert.ok(i>0 && j>i)
  return src.slice(i,j+2)
}
const code=[...['PAGE_TITLE_MAX_LENGTH','PAGE_SOURCE_MAX_BYTES','PageTitleSchema'].map(name=>{
  const i=contracts.indexOf('export const '+name+' =')
  assert.ok(i>0)
  return contracts.slice(i,contracts.indexOf(';',i)+1)
}),snippet(read('contracts/src/threads/thread-message'),'canReactToThreadMessage'),
...['replyPageBlocks','isDeliveryMessage','isPeerReceiptBlocks'].map(n=>snippet(vis,n))].join('\n')
const {PageTitleSchema,replyPageBlocks,PAGE_SOURCE_MAX_BYTES}=Function('z',
  stripTypeScriptTypes(code.replaceAll('export ',''))+'\nreturn {PageTitleSchema,replyPageBlocks,PAGE_SOURCE_MAX_BYTES}')(z)
assert.equal(PAGE_SOURCE_MAX_BYTES,maxBytes)
const titles=['A','  Our \n  Plan  ','新\t页面','\u0000 hi','a\u2029b','',42,' '.repeat(15),'星'.repeat(200),'a'.repeat(201),'🎨'.repeat(101),'🎨'.repeat(200),'🎨'.repeat(201)]
for(const value of titles){
  const ref=PageTitleSchema.safeParse(value)
  if(ref.success)assert.equal(pageTitle(value),ref.data)
  else assert.throws(()=>pageTitle(value))
}
console.log('PASS Rakazo title schema matched',titles.length,'cases, byte ceiling',maxBytes,'(different serialized formats)')
const text={kind:'text',text:'Quarterly results'}
const chart={kind:'chart',name:'sales',spec:{title:'Sales',marks:[{type:'barY',options:{x:'quarter',y:'sales'}}]},data:[{quarter:'Q1',sales:120}]}
const file={kind:'file',name:'private.csv'}
const script={kind:'text',text:'</script><script>alert("injected")</script>'}
const blocks=[text,chart,file,script]
const source=replyPageBlocks({id:'reply',role:'bot',blocks})
assert.deepEqual(source,[text,chart,script])
const local=snapshot(text.text+'\n\x60\x60\x60chart\n'+JSON.stringify(chart)+'\n\x60\x60\x60\n'+script.text)
assert.deepEqual(local.blocks.map(b=>b.kind),source.map(b=>b.kind))
assert.deepEqual(local.blocks[1].values,[['Q1',120]])
assert.equal(local.title,'Sales')
assert.equal(local.blocks[2].text,script.text)
console.log('PASS Rakazo reply-page fixture: text, sales chart, text; file excluded in upstream projection, DS chart encoded as fenced data')
for(const change of [{role:'user'},{id:'progress:3'},{id:'subagent:5'},...['channel_message','delivery','bot_message_sent','bot_message_received'].map(kind=>({blocks:[text,{kind}]}))]){
  assert.deepEqual(replyPageBlocks({id:'reply',role:'bot',blocks,...change}),[])
}
console.log('UPSTREAM ONLY 7 exclusions for user, progress, subagent, channel, delivery and peer events; DS projection tested separately')
