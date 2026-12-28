import {createElement as h,useEffect,useState,useRef} from 'react'
import {activityTime} from '../shared/conversation-order.js'
import {subagentPath} from '../../../app/ui/src/classic-session-data.js'
import {call} from './api.js'
import {language} from './i18n.js'
import {SelectMenu} from './ui/controls.js'
import {ArrowUpRightIcon} from './icons.js'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const status={
  running:['Running','进行中'],done:['Completed','已完成'],failed:['Failed','失败'],
  stopped:['Stopped','已停止'],limit:['Token limit','达到输出上限'],interrupted:['Incomplete','未完成'],
  unavailable:['Unavailable','暂不可用'],external:['External','外部任务'],inactive:['Inactive','不活跃'],
}
const attention=new Set(['failed','limit','interrupted','unavailable'])
const rank=row=>attention.has(row.status)?0:row.status==='running'?1:2
function elapsed(ms) {
  const seconds=Math.floor(ms/1000)
  return seconds<60?seconds+'s':Math.floor(seconds/60)+'m '+(seconds%60)+'s'
}

function Children({root,actions,parentBusy,empty}) {
  const [data,update]=useState(null)
  const [retry,refresh]=useState(0)
  const [failed,showError]=useState(false)
  const [expanded,expand]=useState(false)
  const [linkError,showLinkError]=useState(false)
  const navigation=useRef(null)
  useEffect(()=>()=>navigation.current?.abort(),[])
  async function open(row){
    navigation.current?.abort()
    if (!row) return actions.hiveOpenChild(root,[])
    const controller=new AbortController()
    navigation.current=controller
    try {
      const listing=await call('session-subagents',{sessionId:root},controller.signal)
      if (controller.signal.aborted) return
      const path=subagentPath(listing.descendants,row.id)
      if (listing.sessionId!==root || path[0]?.parentSessionId!==root || path.at(-1)?.parentSessionId!==row.parentId ||
          path.at(-1)?.mode!==row.mode || path.length!==row.depth) throw Error('Unavailable')
      actions.hiveOpenChild(root,path)
    } catch {
      if (!controller.signal.aborted) showLinkError(true)
    }
  }
  useEffect(()=>{
    const request=new AbortController()
    const {signal}=request
    let timer,busy=false
    async function read(){
      if (signal.aborted||document.hidden||busy) return
      clearTimeout(timer)
      busy=true
      let delay=4000
      try {
        const result=await call('session-subagents',{sessionId:root,hiveProgress:true},signal)
        if (signal.aborted) return
        if (result?.sessionId!==root||!Array.isArray(result.rows)) throw Error()
        update(result.rows)
        showError(false)
        if (parentBusy||result.rows.some(row=>row.status==='running')) delay=1200
      } catch {
        if (!signal.aborted) showError(true)
        delay=10000
      } finally {
        busy=false
        if (!signal.aborted&&!document.hidden) timer=setTimeout(read,delay)
      }
    }
    document.addEventListener('visibilitychange',read)
    void read()
    return ()=>{request.abort();clearTimeout(timer);document.removeEventListener('visibilitychange',read)}
  },[root,retry,parentBusy])
  if (failed||linkError) return h('button',{type:'button',className:'bt-soft hv-child-retry',
    onClick:()=>{showLinkError(false);refresh(n=>n+1)}},l('Refresh subagent status','重新获取子任务状态'))
  if (!data) return null
  if (!data.length) return empty
  const rows=[...data].sort((a,b)=>rank(a)-rank(b))
  const names=new Map(rows.map(row=>[row.id,row.name||row.title]))
  const active=rows.filter(row=>row.status==='running').length
  return h('div',{className:'hv-children'},
    h('div',{className:'hv-child-summary'},
      h('span',{role:'status'},l('Subagents','子任务'),' · ',active,' / ',rows.length,' ',l('running','进行中')),
      h('button',{type:'button',className:'bt-soft bt-soft-sm',onClick:()=>open(null)},l('Parent','父会话'))),
    rows.slice(0,expanded?undefined:4).map(row=>h('button',{key:row.id,type:'button',disabled:!row.open,
      className:'hv-child','data-child-state':row.status,
      onClick:()=>open(row)},
      h('span',{className:'hv-child-title'},h('span',null,row.title),row.open&&h(ArrowUpRightIcon)),
      h('span',{className:'hv-child-note'},
        h('span',null,[names.get(row.parentId),row.name].filter(Boolean).join(' › ')),
        h('span',null,l(...status[row.status]),Number.isFinite(row.ms)?' · '+elapsed(row.ms):'')))),
    rows.length>4&&h('button',{type:'button',className:'bt-soft bt-soft-sm',onClick:()=>expand(!expanded)},
      expanded?l('Show less','收起'):l('Show all','查看全部')+' · '+rows.length))
}

export function AgentProgress({agents,useSessions,useSessionStatus,actions,empty}) {
  const ids=agents.flatMap(a=>a.sessions??[])
  const [choice,pick]=useState(null)
  const sessions=JSON.parse(useSessions(list=>JSON.stringify(ids.map(id=>{
    const s=list.byId[id]
    return {id,label:s?.displayTitle||s?.title||l('New session','新会话'),selected:s?.retainedBy?.mainView>0,at:s?.updatedAt}
  }))))
  const busy=JSON.parse(useSessionStatus(map=>JSON.stringify(ids.filter(id=>map.get(id)?.running))))
  if (!sessions.length) return empty
  sessions.sort((a,b)=>activityTime(b.at)-activityTime(a.at))
  const root=ids.includes(choice)?choice:sessions.find(s=>s.selected)?.id??busy[0]??sessions[0].id
  return h('div',{className:'hv-agent-progress'},
    sessions.length>1&&h(SelectMenu,{'aria-label':l('Parent session','父会话'),value:root,onChange:pick,
      options:sessions.map(({id,label})=>({value:id,label}))}),
    h(Children,{key:root,root,actions,parentBusy:busy.includes(root),empty}))
}
