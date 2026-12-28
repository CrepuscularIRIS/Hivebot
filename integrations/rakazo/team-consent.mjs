// A renderer can select a displayed row, never an arbitrary recipient or disclosure.
import {randomUUID} from 'node:crypto'
const paths=new Set(['/rpc/me',...['status','allow','decline','revoke'].map(op=>'/rpc/aiConsent/'+op)])
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b)
function policy(value){
  if(!value)return
  const url=new URL(value)
  if(['http:','https:'].includes(url.protocol) && !url.username && !url.password &&
    !url.search && !url.hash && value.length<=1024)return url.href
}
export async function consent(state,req,previous,rpcFor,check,text,navigation,kit){
  const open=req.mode==='open'
  if(!open)check(previous && previous.ticket===req.ticket,'sharingChanged')
  const {active,choices}=await navigation(state)
  const space=open?(req.spaceId??active):previous.space
  const label=choices.find(s=>s.value===space)?.label
  check(label && (open || label===previous.label),'sharingChanged')
  const rpc=rpcFor(state,{space},paths)
  const member=async()=>{
    const me=await rpc.me()
    check(me?.userId===state.user && me.spaceId===space && !state.abort.signal.aborted,'sharingChanged')
  }
  const read=async()=>{
    const parsed=kit.AiConsentStatusSchema.safeParse(await rpc.aiConsent.status({}))
    check(parsed.success,'sharingRead')
    const {scope,recipients,version}=parsed.data
    check(version===kit.AI_DISCLOSURE_VERSION && text(scope) && recipients.length<=200 &&
      new Set(recipients.map(r=>r.key)).size===recipients.length &&
      recipients.every(r=>text(r.key,2048) && text(r.name) && (r.detail==='' || text(r.detail,2048)) &&
        (!r.declined || (r.optional && !r.allowed))),'sharingRead')
    await member()
    return parsed.data
  }
  await member()
  let status=await read()
  let pending,notice
  if(!open){
    check(same(previous.status,status),'sharingChanged')
    if(req.mode==='review'){
      const {action,token}=req
      const index=previous.tokens.indexOf(token)
      const row=status.recipients[index]
      check(!previous.pending && (action==='reset' || (row && (
        action==='allow' && !row.allowed || action==='decline' && row.optional && !row.allowed && !row.declined ||
        action==='revoke' && (row.allowed || row.declined)))),'sharingChanged')
      pending={action,index:action==='reset'?-1:index}
    }else{
      check(req.mode==='apply' && previous.pending,'sharingChanged')
      const {action,index}=previous.pending
      const {scope,version,recipients}=status
      const key=recipients[index]?.key??null
      if(action==='allow' || action==='decline'){
        await rpc.aiConsent[action]({scope,version,keys:[key]})
      }else await rpc.aiConsent.revoke({key})
      status=await read()
      const row=status.recipients.find(r=>r.key===key)
      check(status.scope!==scope && (action==='reset'?status.recipients.every(r=>!r.allowed && !r.declined):
        row && row.allowed===(action==='allow') && !!row.declined===(action==='decline')),'sharingUnknown')
      notice=action
    }
  }
  const ticket=randomUUID()
  const tokens=status.recipients.map(()=>randomUUID())
  const recipients=status.recipients.map(({name,use,detail,allowed,optional,declined,privacyUrl},i)=>
    ({token:tokens[i],name,use,detail,allowed,optional,declined,policy:policy(privacyUrl)}))
  state.sharing={ticket,space,label,tokens,status,pending}
  return {ticket,sharing:{space,label,choices,version:status.version,privacy:policy(status.privacyUrl),recipients,notice,pending}}
}
