// DS-Bot already tracks live turns, room dispatch, agents and approvals.
export function serverIdle(rt){
  try{
    if(rt.readOnly()!=null)return 'readonly'
    for(const fn of [rt.workView,rt.roomWorkView,rt.agentWorkView,rt.turnsView]){
      const work=fn.call(rt)
      if(!work||typeof work!=='object')return 'unknown'
      if(Object.keys(work).length)return 'busy'
    }
    if(Object.values(rt.state.rooms??{}).some(r=>rt.roomActive?.(r.id)))return 'busy'
    if(Object.keys(rt.waitingView?.()??{}).length)return 'busy'
    return 'idle'
  }catch{return 'unknown'}
}
