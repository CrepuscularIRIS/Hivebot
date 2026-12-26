import {createElement as h,useEffect,useMemo,useRef,useState} from 'react'
import {useSessionFollow} from '../../../app/ui/src/session-chat.js'
import {MarkdownImageSession} from '../../../app/ui/src/markdown-image.js'
import {MarkdownText} from './dsh-primitives.js'
import {ChevronRightIcon,PeopleIcon,StopIcon} from './icons.js'
import {language} from './i18n.js'
import {call} from './api.js'
import * as kit from './upstream/helper.mjs'
import {childSummary,directHelpers} from './helper-state.mjs'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const button=(label,onClick)=>h('button',{type:'button',className:'bt-soft bt-soft-sm',onClick},label)
const statusText=state=>({
  running:l('Working','进行中'),completed:l('Completed','已完成'),stopped:l('Stopped','已停止'),
  failed:l('Failed','失败'),unknown:l('Unconfirmed','待确认'),loading:l('Checking…','查询中…'),
  pending:l('Stopping…','正在停止…')
})[state]

function StopHelper({id,parent}){
  const request=useRef(null)
  const [pending,setPending]=useState(false)
  const [error,setError]=useState(false)
  useEffect(()=>()=>{request.current?.abort();request.current=null},[])
  const stop=async()=>{
    if(request.current)return
    const controller=request.current=new AbortController()
    setPending(true)
    setError(false)
    const uncertain=()=>{
      if(request.current!==controller)return
      request.current=null
      controller.abort()
      setPending(false)
      setError(true)
    }
    const timer=setTimeout(uncertain,10000)
    controller.signal.addEventListener('abort',()=>clearTimeout(timer),{once:true})
    try{
      // Acceptance is not confirmation. The turn/end frame unmounts this control.
      if(await call('stop-subagent',{sessionId:id,parentSessionId:parent},controller.signal)!==true)uncertain()
    }catch{uncertain()}
  }
  const label=l('Stop helper','停止助手')
  return h('div',{className:'hv-helper-stop'},
    error&&h('span',{role:'alert'},l('Stop unconfirmed. Check the session.','停止未确认，请检查子会话。')),
    pending&&h('span',{role:'status'},statusText('pending')),
    h('button',{type:'button',className:'bt-icon-btn',title:label,'aria-label':label,disabled:pending,onClick:stop},h(StopIcon)))
}

function Helper({child,parent,feed,disconnected,onOpenSubagent}){
  const {childSessionId:id,mode,label,name}=child
  const [open,setOpen]=useState(false)
  const follow=useSessionFollow({sessionId:id,parent,mode,enabled:true,feed})
  const summary=useMemo(()=>childSummary(follow.log,parent,id,kit),[follow.log,parent,id])
  const unavailable=disconnected||follow.failed||follow.terminalError
  const state=unavailable?'unknown':follow.loading?'loading':summary?.state??'unknown'
  const title=label||name||l('Helper','助手')
  const go=()=>onOpenSubagent({sessionId:id,parentSessionId:parent,mode,label:title,name})
  return h('section',{className:'hv-helper','data-state':state},
    h('div',{className:'hv-helper-line'},
      h('button',{type:'button',className:'hv-helper-toggle','aria-expanded':open,onClick:()=>setOpen(v=>!v)},
        h(PeopleIcon),h('span',{title},title),
        h('small',{'aria-live':'polite'},statusText(state)),h(ChevronRightIcon)),
      state==='running'&&mode==='continuable'&&h(StopHelper,{id,parent,key:summary.turn})),
    open&&h('div',{className:'hv-helper-detail'},
      name&&name!==title&&h('strong',null,name),
      !!summary?.tools.length&&h('div',{className:'hv-helper-tools'},
        summary.tools.map(([tool,count])=>h('span',{className:'dsb-tool-pill',key:tool},tool+(count>1?' × '+count:'')))),
      !!summary?.body&&h(MarkdownImageSession.Provider,{value:{previewOnly:true}},h(MarkdownText,{text:summary.body})),
      state==='failed'&&h('div',null,l('The helper could not finish. Check its session for details.','助手未能完成任务，请打开子会话查看。')),
      h('div',{className:'hv-helper-actions'},
        typeof onOpenSubagent==='function'&&button(l('Open session','打开子会话'),go),
        state==='unknown'&&!disconnected&&button(l('Retry','重试'),follow.retry))))
}

// Limit live subscriptions regardless of how many children the DM has accumulated.
export function HelperShelf({catalog,parent,...props}){
  const items=useMemo(()=>directHelpers(parent,catalog),[parent,catalog])
  const [page,setPage]=useState(0)
  const index=Math.min(page,Math.max(0,Math.ceil(items.length/3)-1))
  const end=items.length-index*3
  if(!items.length)return null
  return h('div',{className:'hv-helpers'},
    items.length>3&&h('div',{className:'hv-helper-actions'},
      end>3&&button(l('Earlier helpers','更早的助手'),()=>setPage(index+1)),
      index>0&&button(l('Newer helpers','更新的助手'),()=>setPage(index-1))),
    items.slice(Math.max(0,end-3),end).map(child=>h(Helper,{...props,parent,child,key:child.childSessionId})))
}
