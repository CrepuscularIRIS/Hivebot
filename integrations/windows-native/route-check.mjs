// Fixed Native Hive Lab bindings. Only DS Bot's saved provider can send a probe.
// Scout has a distinct provider but shares the Go account with Lead and Desktop.
const go='https://opencode.ai/zen/go/v1'
export const routes=[
  ['Plan','team-kimi','k3.1-pro','https://api.kimi.com/coding','TEAM_KIMI_API_KEY'],
  ['Lead','team-ds','deepseek-v4.1-flash',go,'TEAM_DS_API_KEY'],
  ['Build 1','team-glm','glm-5.4','https://open.bigmodel.cn/api/anthropic','TEAM_GLM_API_KEY'],
  ['Desktop','opencode-go','hy4-flash',go,'TEAM_DS_API_KEY'],
  ['Expert','team-m4','MiniMax-M4','https://api.minimax.cn/anthropic','TEAM_M4_API_KEY'],
]
export const roles=[...routes,['Scout','team-ds-scout',routes[1][2],go,'TEAM_DS_API_KEY_2'],
  ['Verify',...routes[1].slice(1)]]
function member(bots,name){
  const rows=bots.filter(b=>!b.archived&&!b.hiveArchive&&b.name===name)
  return rows.length===1?rows[0]:null
}
export const assigned=bots=>routes.filter(([name,provider,model])=>
  member(bots,name)?.model===provider+'/'+model)

export const protocol=base=>base===go?'openai-completions':'anthropic-messages'

export async function destination(actions,[,provider,model,base,ref]){
  const info=await actions.providerDetail(provider)
  if(info?.id!==provider||info.isNew||info.error)throw Error('Unavailable')
  if(info.key?.ref!==ref||!info.key.configured)throw Error('Credential')
  if(info.api?.value!==protocol(base)||
     !info.models?.served?.some(m=>m.ref===provider+'/'+model))throw Error('Profile')
  // Compare the full base path. A different plan on the same host can bill
  // a different subscription. Local replay endpoints must also be explicit.
  const value=(info.baseURL?.value||info.baseURL?.placeholder||'').replace(/\/$/,'')
  if(value===base)return base
  if(/^http:\/\/127\.0\.0\.1:[1-9]\d{0,4}\/v1$/.test(value))return new URL(value).href
  throw Error('Endpoint')
}

const codes=new Set(['AUTH','TIMEOUT','RATE_LIMIT','UNKNOWN_MODEL','TRANSPORT','INVALID_REQUEST',
  'SERVER','INVALID_RESPONSE','UNSUPPORTED'])
export async function runCheck(actions,route,approved,cancelled=()=>false){
  const [,provider,model]=route
  if(!approved||await destination(actions,route)!==approved)throw Error('Route changed')
  if(cancelled())throw Error('Cancelled')
  const answer=await actions.testProvider({provider,model})
  // A user may rebind the member or change the provider while the probe is
  // in flight. Re-read the non-secret settings before recording its result.
  if(cancelled()||await destination(actions,route)!==approved||cancelled())throw Error('Route changed')
  if(answer?.mode!=='model'||answer?.model!==model)return {ok:false,code:'INVALID_RESPONSE'}
  if(answer.ok===true)return {ok:true,ms:Number.isSafeInteger(answer.latencyMs)?answer.latencyMs:0}
  const status=[400,401,402,403,404,408,422,429,500,502,503,504].includes(answer.status)?answer.status:null
  // Some DSH streaming failures have only a structured code. Do not parse or
  // forward provider text: it can contain credentials, account or request data.
  return {ok:false,status,code:codes.has(answer.code)?answer.code:null}
}

// Only retain a bounded, fixed-field line for this dialog. Never serialize
// providerDetail, provider-test replies, error strings or any user data.
export function receipt(index,target,result,time=Date.now()){
  const [name,provider,model,base]=routes[index]
  const destination=target===base?base:'LOCAL'
  const outcome=result.ok&&Number.isSafeInteger(result.ms)?'OK '+result.ms+' ms':
    result.code==='CHANGED'?'UNCONFIRMED':
    Number.isInteger(result.status)&&result.status>=400&&result.status<600?'HTTP '+result.status:
    codes.has(result.code)?result.code:'FAILED'
  return [new Date(time).toISOString(),name,provider+'/'+model,destination,outcome].join(' | ')
}

// Only show known provider/model pairs. Arbitrary model IDs can include
// private deployment names and must not leak through the copied report.
const known=new Set(roles.map(([,provider,model])=>provider+'/'+model))
const safeKey=key=>known.has(key)?key:'OTHER'

// A filtered view must be acknowledged by the host before any counts are
// displayed. Older hosts ignore unknown fields and return the whole team.
export function groupUsage(bots,view,roomId=''){
  if((view?.hiveRoomId??'')!==roomId)throw Error('Group unavailable')
  if(!/^\d{4}-\d{2}-\d{2} \d{2}$/.test(view?.now)||!['rows','kinds','owners','models'].every(k=>Array.isArray(view[k])))
    throw Error('Usage unavailable')
  const day=view.now.slice(0,10)
  const rows=roles.map(([name,provider,model])=>{
    const bot=member(bots,name)
    const expected=provider+'/'+model
    return {name,expected,id:bot?.id,configured:bot?.model===expected,calls:0,other:0,
      current:bot?safeKey(bot.model):null,alternates:new Map()}
  })
  const byId=new Map(rows.filter(r=>r.id).map(r=>[r.id,r]))
  for(const [hour,owner,model,kind,,,,,calls] of view.rows){
    if(!hour?.startsWith(day+' ')||view.kinds[kind]!=='group'||!Number.isSafeInteger(calls)||calls<1)continue
    const user=view.owners[owner]
    const row=user?.kind==='bot'&&!user.deleted&&byId.get(user.id)
    if(!row)continue
    const key=safeKey(view.models[model]?.key)
    if(key===row.expected)row.calls+=calls
    else{
      row.other+=calls
      row.alternates.set(key,(row.alternates.get(key)??0)+calls)
    }
  }
  return {day,roomId,scanning:view.scanning===true,rows,readAt:Date.now()}
}

// Unknown routes are deliberately redacted as OTHER. Two different unknown
// bindings look identical in this view, so they cannot establish a baseline.
export function canMark(view){
  if(!view?.roomId||view.scanning||!Number.isSafeInteger(view.readAt)||
     !Array.isArray(view.rows)||view.rows.length!==roles.length)return false
  const ids=new Set()
  for(const [i,[name,provider,model]] of roles.entries()){
    const row=view.rows[i]
    if(!row?.id||ids.has(row.id)||row.name!==name||row.expected!==provider+'/'+model||
       !known.has(row.current)||!Number.isSafeInteger(row.calls)||row.calls<0||
       !Number.isSafeInteger(row.other)||row.other<0||!(row.alternates instanceof Map))return false
    ids.add(row.id)
  }
  return true
}

// Only compare complete snapshots. Resetting a ledger, replacing a member or
// crossing midnight makes subtraction misleading. Keep the daily totals intact.
export function usageChange(first,last){
  if(!canMark(first)||!canMark(last)||first.roomId!==last.roomId||
     first.day!==last.day||first.readAt>last.readAt)return null
  const rows=[]
  for(const [i,row] of last.rows.entries()){
    const prior=first.rows[i]
    if(row.id!==prior.id||row.current!==prior.current||row.calls<prior.calls||row.other<prior.other)return null
    const alternates=new Map(row.alternates)
    for(const [key,n] of prior.alternates){
      const more=(alternates.get(key)??0)-n
      if(more<0)return null
      if(more)alternates.set(key,more)
      else alternates.delete(key)
    }
    rows.push({...row,calls:row.calls-prior.calls,other:row.other-prior.other,alternates})
  }
  return {...last,rows,since:first.readAt}
}

// A group ledger counts calls recorded by DS Bot. It does not identify the
// provider account, prove delivery, or distinguish tasks in the same group.
export function usageReceipt(view,time=Date.now()){
  if(view.scanning)throw Error('Still indexing')
  const lines=[
    'Hivebot Native | DS Bot 0.4.15 | DSH 0.2.2-rc.5 | group usage | '+new Date(time).toISOString(),
    view.day+' local day | '+(view.roomId?'SELECTED GROUP':'ALL GROUPS')+
      (view.since===undefined?'':' | SINCE '+new Date(view.since).toISOString()+' TO '+new Date(view.readAt).toISOString()),
    'Local ledger only. May include loopback. Not provider tests, billing or per-task evidence.',
    'Role | Current binding | Preset | Calls on preset | Other recorded calls',
  ]
  for(const row of view.rows){
    const other=Array.from(row.alternates,([key,n])=>key+' x '+n)
    lines.push([row.name,row.current??'UNASSIGNED',row.expected,row.calls,other.join(', ')||'0'].join(' | '))
  }
  return lines.join('\n')
}
