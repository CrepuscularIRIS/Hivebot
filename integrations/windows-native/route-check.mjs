// Use DS Bot's existing saved-model probe. Never pass credentials or chat content.
// Check membership first, then let the user review the destinations.
export const routes=[
  ['Plan','team-kimi','k3.1-pro','api.kimi.com'],
  ['Lead','team-ds','deepseek-v4.1-flash','opencode.ai'],
  ['Build 1','team-glm','glm-5.4','open.bigmodel.cn'],
  ['Desktop','opencode-go','hy4-flash','opencode.ai'],
  ['Expert','team-m4','MiniMax-M4','api.minimax.cn'],
]
export const assigned=bots=>routes.filter(([name,provider,model])=>
  bots.some(b=>!b.archived&&b.name===name&&b.model===provider+'/'+model))

export async function destination(actions,[,provider,,expected]){
  const info=await actions.providerDetail(provider)
  if(info?.id!==provider||info.isNew)throw Error('Unavailable')
  const url=new URL(info.baseURL?.value||info.baseURL?.placeholder)
  if(url.username||url.password||url.search||url.hash)throw Error('Custom endpoint')
  if(url.protocol==='https:'&&url.host===expected)return url.origin
  if(url.hostname==='127.0.0.1'&&url.protocol==='http:')return url.origin
  throw Error('Check the configured provider')
}

export async function runCheck(actions,route,approved,cancelled=()=>false){
  const [,provider,model]=route
  if(!approved||await destination(actions,route)!==approved)throw Error('Route changed')
  if(cancelled())throw Error('Cancelled')
  const answer=await actions.testProvider({provider,model})
  const status=[400,401,402,403,404,408,429,500,502,503,504].includes(answer?.status)?answer.status:null
  return answer?.mode==='model'&&answer?.model===model&&answer?.ok===true
    ? {ok:true,ms:Number.isSafeInteger(answer.latencyMs)?answer.latencyMs:0}
    : {ok:false,status}
}
