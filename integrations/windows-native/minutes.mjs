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

// Verbatim notes with no generated owners or inferred deadlines.
export function minutes(text) {
  const lines=[...new Set(text.split(/\r?\n|(?<=[。！？])/u).map(x=>x.trim()).filter(Boolean))]
  const decisions=lines.filter(x=>/决定|确认|决议|同意|结论|\b(decided|decision|agreed|approved)\b/iu.test(x))
  const tasks=lines.filter(x=>/负责|待办|截止|跟进|下次|\b(action|todo|owner|deadline|by friday|follow.up)\b/iu.test(x))
  return {highlights:lines.filter(x=>!decisions.includes(x)&&!tasks.includes(x)).slice(0,3),decisions,tasks}
}
