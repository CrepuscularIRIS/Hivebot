// Private loopback fixture. Real Better Auth, oRPC and pinned Rakazo ownership
// and waiting-message queries. Database, actor middleware and wakeups are doubles.
import { createServer } from 'node:http'
import { execFileSync } from 'node:child_process'
import { createRequire } from 'node:module'
import { pathToFileURL } from 'node:url'
import { resolve } from 'node:path'
import { randomBytes } from 'node:crypto'
import assert from 'node:assert/strict'

const [repo,deps]=process.argv.slice(2)
const require=createRequire(resolve(deps,'package.json'))
const load=name=>import(pathToFileURL(require.resolve(name)))
const {betterAuth}=await load('better-auth')
const {memoryAdapter}=await load('better-auth/adapters/memory')
const {toNodeHandler,fromNodeHeaders}=await load('better-auth/node')
const {os,ORPCError}=await load('@orpc/server')
const {RPCHandler}=await load('@orpc/server/node')
const git=(...args)=>execFileSync('git',['-C',repo,...args],{encoding:'utf8'}).trim()
assert.equal(git('rev-parse','HEAD'),'ed5775f18219387c9f31d97cae4e241a1c96ea2e')
function part(path,start,end) {
  const s=git('show','HEAD:'+path),a=s.indexOf(start),b=s.indexOf(end,a)
  assert(a>=0 && b>a,path)
  return s.slice(a,b)
}
const code=`
  export function routes(deps,os,IsolationError,answerCard) {
    const createExternalConversationRepos=prisma=>({
      ${part('packages/db/src/spaces/external-conversations.ts','async ownThread(', '    botChoices,')}
    })
    const BACKGROUND_HELPER_TRIGGER="helper"
    const storedMessageBlocks=row=>row.blocks
    const toThreadMessages=(_,rows)=>rows
    ${part('apps/api/src/threads/thread-message-pages.ts','async function loadWaitingAskMessages(', 'export async function* exportMessagePages(')}
    const authed={externalConversations:{asks:os,answer:os}}
    return {
      ${part('apps/api/src/routes/threads.ts','asks: authed.externalConversations.asks.handler', '    },\n  };')}
    }
  }
`
const js=require('esbuild').transformSync(code,{loader:'ts',format:'esm'}).code
const {routes}=await import('data:text/javascript;base64,'+Buffer.from(js).toString('base64'))
const server=createServer()
await new Promise(done=>server.listen(0,'127.0.0.1',done))
const origin='http://127.0.0.1:'+server.address().port
const db={user:[],account:[],session:[],verification:[]}
const auth=betterAuth({baseURL:origin,database:memoryAdapter(db),secret:randomBytes(40).toString('hex'),
  emailAndPassword:{enabled:true},logger:{disabled:true}})
const password=randomBytes(20).toString('hex')
const users=[]
for(const name of ['owner','visitor']){
  const {user}=await auth.api.signUpEmail({body:{name,email:name+'@example.test',password}})
  users.push(user)
}
db.session.length=0
const counts={asks:0,denied:0,answers:0,logout:0,login:0,expired:0}
const question=(id,block)=>({id,role:'bot',seq:1,runId:'run-'+id,threadId:'release',
  blocks:[{kind:'ask',status:'pending',...block}]})
const messages=[
  question('old',{text:'HISTORY-SHOULD-STAY-HIDDEN',status:'answered'}),
  question('multi',{text:'Which checks?',multiple:true,actions:[{id:'setup',label:'Install'},{id:'boot',label:'Restart'}]}),
  question('single',{text:'Which platform?',actions:[{id:'linux',label:'Linux'},{id:'win',label:'Windows'}]}),
  question('text',{text:'Who will review?'}),
  question('secret',{text:'PRIVATE-DO-NOT-ECHO',input:'secret'}),
]
const prisma={
  externalConversation:{async findFirst({where}){
    if(where.id!=='release' || where.spaceId!=='dev' || where.userId!==users[0].id) {
      counts.denied++
      return null
    }
    return {displayName:'Release team',thread:{id:'release'}}
  }},
  run:{async findMany({where}){
    assert.equal(where.status,'waiting_input')
    assert.equal(where.OR[0].threadId,'release')
    counts.asks++
    return messages.map(m=>({id:m.runId}))
  }},
  message:{async findMany({where}){
    return messages.filter(m=>m.threadId===where.threadId && m.role===where.role && where.runId.in.includes(m.runId))
  }},
}
class IsolationError extends ORPCError { constructor(){super('FORBIDDEN')} }
async function answerCard(actor,threadId,input){
  const message=messages.find(m=>m.id===input.messageId && m.runId===input.runId && m.threadId===threadId)
  if(!message || message.blocks[0].status==='answered')throw new ORPCError('CONFLICT')
  const expected={
    multi:{selectedIds:['setup','boot'],otherAnswer:'Rollback'},single:'linux',text:'QA',secret:'',
  }
  assert.deepEqual(input.answer,expected[message.id])
  assert.equal(!!input.dismiss,message.id==='secret')
  assert.equal(actor.userId,users[0].id)
  counts.answers++
  message.blocks[0].status='answered'
  return {ok:true}
}
const handler=new RPCHandler({externalConversations:routes({prisma},os,IsolationError,answerCard)})
server.on('request',async(req,res)=>{
  try{
    if(req.url.startsWith('/api/auth/')){
      if(req.url.endsWith('/sign-out'))counts.logout++
      if(req.url.endsWith('/email'))counts.login++
      return await toNodeHandler(auth)(req,res)
    }
    const current=await auth.api.getSession({headers:fromNodeHeaders(req.headers)})
    if(!current || current.user.id!==req.headers['x-rakazo-expected-user-id']){
      res.writeHead(401).end()
      return
    }
    const actor={userId:current.user.id,spaceId:req.headers['x-rakazo-space-id']}
    const {matched}=await handler.handle(req,res,{prefix:'/rpc',context:{actor}})
    if(!matched)res.writeHead(404).end()
  }catch{res.writeHead(500).end()}
})
// Parent reads the temporary fixture password over a private pipe only.
console.log(JSON.stringify({origin,password}))
process.stdin.on('data',chunk=>{
  const cmd=chunk.toString().trim()
  if(cmd==='replace'){
    messages[1].blocks[0].text='Revised checks?'
  }else if(cmd==='expire'){
    db.session.splice(0,db.session.length)
    counts.expired++
  }else if(cmd==='stop')process.exit(0)
  console.log(JSON.stringify({...counts,sessions:db.session.length}))
})
process.stdin.on('end',()=>process.exit(0))
