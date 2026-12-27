// Referral attribution belongs to an organization. No checkout or funding RPC here.
import {randomUUID} from 'node:crypto'
const paths=new Set(['/rpc/me','/rpc/organizations/list','/rpc/billing/status','/rpc/billing/claimReferral'])
function parse(origin,url,check,code){
  const prefix=origin+'/sign-up?ref='
  check(typeof url==='string' && url.startsWith(prefix) && /^[A-Za-z0-9_-]{1,64}$/.test(url.slice(prefix.length)),code)
  return url.slice(prefix.length)
}
export async function referral(state,req,previous,rpcFor,check,text,navigation){
  const open=req.mode==='open'
  if(!open)check(previous && previous.ticket===req.ticket,'refChanged')
  const {choices,active}=await navigation(state)
  const space=open?(req.spaceId??active):previous.space
  const label=choices.find(s=>s.value===space)?.label
  check(label,'refChanged')
  const rpc=rpcFor(state,{space},paths)
  const read=async()=>{
    const me=await rpc.me()
    check(me?.userId===state.user && me.spaceId===space,'refChanged')
    if(me.billingEnabled!==true)return {space,label}
    const list=await rpc.organizations.list()
    const members=list?.organizations?.filter(o=>o.spaceIds?.includes(space))
    check(members?.length===1 && text(members[0].id) && text(members[0].name),'refRead')
    const {id,name,role,canManage}=members[0]
    if(!canManage || role!=='owner')return {space,label}
    // A read never carries a referralCode. That field also changes attribution.
    const status=await rpc.billing.status({})
    const offer=status?.referral
    if(!offer || status.canManage!==true)return {space,label}
    check(Number.isSafeInteger(offer.rewards) && offer.rewards>=0 && Number.isSafeInteger(status.trialDays) &&
      status.trialDays>=0 && typeof status.trialAvailable==='boolean','refRead')
    const own=parse(state.origin,offer.url,check,'refRead')
    return {space,label,id,name,own,url:offer.url,rewards:offer.rewards,days:status.trialDays,available:status.trialAvailable}
  }
  let current=await read()
  let code,copy,submitted=false
  if(!open){
    check(current.own && JSON.stringify(current)===JSON.stringify(previous.current),'refChanged')
    if(req.mode==='review'){
      check(!previous.code && current.available && text(req.link,2176),'refInput')
      code=parse(state.origin,req.link.trim(),check,'refInput')
      check(code!==current.own,'refInput')
    }else if(req.mode==='copy'){
      check(!previous.code,'refChanged')
      copy=current.url
    }else{
      check(req.mode==='apply' && previous.code && current.available && !state.abort.signal.aborted,'refChanged')
      const ack=await rpc.billing.claimReferral({code:previous.code})
      check(ack?.ok===true,'refUnknown')
      const fresh=await read()
      check(fresh.id===current.id && fresh.own===current.own,'refUnknown')
      current=fresh
      submitted=true
    }
  }
  const ticket=randomUUID()
  state.referral={ticket,space,current,code}
  const {name,rewards,days,available}=current
  return {ticket,referral:{space,choices,name,rewards,days,available,review:code?code.slice(-4):null,copy,submitted}}
}
