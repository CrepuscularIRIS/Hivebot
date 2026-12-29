// Meeting pages stay ordinary versioned text. Local wall-clock dates are
// compared as local dates, so midnight never shifts after UTC conversion.
const pattern = /^(\d{4}-\d\d-\d\dT\d\d:\d\d) · (.+)$/u
export function meetingOf(title) {
  const match=pattern.exec(title)
  return match ? {start:match[1],subject:match[2]} : null
}
export function localMinute(d) {
  return new Date(+d-d.getTimezoneOffset()*60000).toISOString().slice(0,16)
}
export function meetingTitle(subject,start) {
  const title=start+' · '+subject.trim()
  const d=new Date(start)
  if(!meetingOf(title)||!Number.isFinite(+d)||localMinute(d)!==start)throw Error('Invalid meeting date or title')
  return title
}

// Keep the original wording and UTF-16 offsets used by textarea selection.
// A speaker can question or withdraw a decision. A keyword is not approval.
const decision=/决定|确认|决议|同意|结论|通过了|敲定|\b(decided|decision|agreed|approved|confirmed)\b/iu
const task=/负责|待办|截止|跟进|下次|行动项|\b(actions?|todo|owner|deadline|by friday|follow[ -]?up)\b/iu
const uncertain=/[?？]|是否|尚待|有待|再议|拟定|建议|需.{0,6}确认|待.{0,4}(?:确认|决定|审批|讨论|定)|尚无|不(?:能|会|可)?(?:同意|确认|决定|批准)|不予|不通过|不赞成|不再|不负责|没(?:有)?|未(?!来)|取消|搁置|撤回|拒绝|暂缓|无需|无须|不用|\b(?:no|not|never|without|pending|unconfirmed|undecided|rejected|cancelled|canceled|deferred|proposed|tentative|needs? confirmation|tbd)\b|n['’]t\b/iu

export function excerpts(text) {
  const groups={highlights:[],decisions:[],tasks:[],review:[]}
  const seen=new Set()
  let start=0
  const add=end=>{
    const raw=text.slice(start,end)
    const line=raw.trim()
    if(!line||seen.has(line))return
    seen.add(line)
    const follow=task.test(line), agreed=decision.test(line)
    const group=uncertain.test(line)?groups.review:follow?groups.tasks:agreed?groups.decisions:groups.highlights
    if(group===groups.highlights&&group.length>=3)return
    const offset=start+raw.indexOf(line)
    group.push({line,start:offset,end:offset+line.length})
  }
  for(const m of text.matchAll(/\r?\n|(?<=[。！？])|(?<=[.!?])[ \t]+(?=[A-Z])/gu)){
    add(m.index)
    start=m.index+m[0].length
  }
  add(text.length)
  return groups
}

export function minutes(text) {
  const {highlights,decisions,tasks,review}=excerpts(text)
  const lines=rows=>rows.map(row=>row.line)
  return {highlights:lines(highlights),decisions:lines(decisions),tasks:lines(tasks),
    ...(review.length?{review:lines(review)}:{})}
}

// Use UTC only for Gregorian month arithmetic. Meeting keys are literal local
// dates, so midnight, DST and host timezone cannot move a meeting to another day.
export function monthGrid(month,rows) {
  if(!/^(?!0000)\d{4}-(0[1-9]|1[0-2])$/.test(month))return null
  const first=new Date(month+'-01T00:00Z')
  const shift=delta=>{
    const d=new Date(first)
    d.setUTCMonth(d.getUTCMonth()+delta)
    return d.getUTCFullYear()>0&&d.getUTCFullYear()<=9999?d.toISOString().slice(0,7):null
  }
  const end=new Date(first)
  end.setUTCMonth(first.getUTCMonth()+1,0)
  const days=Array.from({length:end.getUTCDate()},(_,n)=>({
    date:month+'-'+String(n+1).padStart(2,'0'),count:0,
  }))
  for(const row of rows){
    const key=meetingOf(row.title)?.start.slice(0,10)
    if(!key?.startsWith(month+'-'))continue
    const day=days[Number(key.slice(-2))-1]
    if(day)day.count++
  }
  return {days,offset:(first.getUTCDay()+6)%7,previous:shift(-1),next:shift(1)}
}
