import {createElement as h,useEffect,useLayoutEffect,useMemo,useRef,useState} from 'react'
import {createPortal} from 'react-dom'
import {registerSideApp} from './side-apps.js'
import {writingBlocks} from './session-log.js'
import {useSessionFollow} from '../../../app/ui/src/session-chat.js'
import {MarkdownImageSession} from '../../../app/ui/src/markdown-image.js'
import {MarkdownText} from './dsh-primitives.js'
import {ChevronRightIcon,PeopleIcon,StopIcon,CloseIcon,SpinnerIcon} from './icons.js'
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

const view='hive-helper'
const activityKey='hivebot.showHelperActivity'
function activityEnabled(){
  try{return kit.normalizeToolActivityEnabled(localStorage.getItem(activityKey))}catch{return false}
}

function Helper({child,parent,feed,disconnected,onOpenSubagent,select,panel,close,activity,toggleActivity}){
  const {childSessionId:id,mode,label,name}=child
  const [inline,setInline]=useState(false)
  const follow=useSessionFollow({sessionId:id,parent,mode,enabled:true,feed})
  const summary=useMemo(()=>childSummary(follow.log,parent,id,kit),[follow.log,parent,id])
  const unavailable=disconnected||follow.failed||follow.terminalError
  const state=unavailable?'unknown':follow.loading?'loading':summary?.state??'unknown'
  const title=label||name||l('Helper','助手')
  const stream=state==='running'&&follow.log?.writing?writingBlocks(follow.log)
    .filter(block=>block?.type==='text'&&typeof block.text==='string')
    .map(block=>block.text).join('\n').trim().slice(0,12000):''
  const body=stream||summary?.body
  const delivery=summary&&follow.log.events.findLast(event=>event.type==='deliverables/presented'
    &&event.data?.turn===summary.turn&&Number.isSafeInteger(event.seq)
    &&Array.isArray(event.data.files)&&event.data.files.some(file=>typeof file?.path==='string'&&file.path.trim()))
  const go=(fileSeq)=>{
    if(panel)close()
    onOpenSubagent({sessionId:id,parentSessionId:parent,mode,label:title,name,helperFileSeq:fileSeq})
  }
  const count=summary?.tools.reduce((total,[,n])=>total+n,0)??0
  const status=h('small',{'aria-live':'polite'},statusText(state))
  const closeLabel=l('Close helper panel','关闭助手面板')
  const details=h('div',{className:'hv-helper-detail'},
    panel?h('div',{className:'hv-helper-task bt-ububble',dir:'auto'},title)
      :name&&name!==title&&h('strong',null,name),
    count>0&&h('div',{className:'hv-helper-tools'},
      h('button',{type:'button',className:'bt-soft bt-soft-sm','aria-expanded':activity,onClick:toggleActivity},
        l('Tool activity','工具活动')+' · '+count,h(ChevronRightIcon)),
      activity&&summary.tools.map(([tool,n])=>h('span',{className:'dsb-tool-pill',key:tool},tool+(n>1?' × '+n:'')))),
    !!body&&h('div',{className:panel?'bt-bubble':undefined},
      h(MarkdownImageSession.Provider,{value:{previewOnly:true}},h(MarkdownText,{text:body,streaming:!!stream}))),
    state==='failed'&&h('div',null,l('The helper could not finish. Check its session for details.','助手未能完成任务，请打开子会话查看。')),
    h('div',{className:'hv-helper-actions'},
      typeof onOpenSubagent==='function'&&button(l('Open session','打开子会话'),()=>go()),
      delivery&&typeof onOpenSubagent==='function'&&button(l('View files in chat','在聊天中查看文件'),()=>go(delivery.seq)),
      state==='unknown'&&!disconnected&&button(l('Retry','重试'),follow.retry)))
  const inlineLabel=l('Show inline','在聊天中展开')
  return h('section',{className:'hv-helper','data-state':state},
    h('div',{className:'hv-helper-line'},
      h('button',{type:'button',className:'hv-helper-select','aria-expanded':!!panel,
        'aria-controls':panel?'helper-panel':undefined,onClick:()=>{
          if(panel)return close()
          if(select){setInline(false);select(id)}
          else setInline(v=>!v)
        }},
        h(PeopleIcon),h('span',{title,dir:'auto'},name||title),
        state==='running'&&h('i',{className:'hv-helper-busy','aria-hidden':true},h(SpinnerIcon)),status),
      state==='running'&&mode==='continuable'&&h(StopHelper,{id,parent,key:summary.turn}),
      h('button',{type:'button',className:'bt-icon-btn hv-helper-toggle','aria-expanded':inline&&!panel,
        'aria-label':inlineLabel,title:inlineLabel,onClick:()=>{
          if(panel)close()
          setInline(v=>panel||!v)
        }},h(ChevronRightIcon))),
    panel?createPortal(h('section',{id:'helper-panel',className:'hv-helper-panel','data-state':state},
      h('div',{className:'hv-helper-heading'},h(PeopleIcon),h('strong',{dir:'auto'},name||title),status,
        h('button',{type:'button',className:'bt-icon-btn','aria-label':closeLabel,title:closeLabel,onClick:close},h(CloseIcon))),
      details),panel):inline&&details)
}

// The DS-Bot Side App owns the tab, drag handle, overlay and transition. A portal
// lets the panel and inline view share a single scoped child stream, even on resize.
export function HelperShelf({catalog,parent,actions,...props}){
  const items=useMemo(()=>directHelpers(parent,catalog),[parent,catalog])
  const [page,setPage]=useState(0)
  const [selected,setSelected]=useState(null)
  const [mount,setMount]=useState(null)
  const [activity,setActivity]=useState(activityEnabled)
  const toggleActivity=()=>{
    setActivity(!activity)
    try{localStorage.setItem(activityKey,activity?'off':'on')}catch{}
  }
  const position=mount&&selected?items.findIndex(item=>item.childSessionId===selected):-1
  const index=position>=0?Math.floor((items.length-1-position)/3):Math.min(page,Math.max(0,Math.ceil(items.length/3)-1))
  const end=items.length-index*3
  const rows=items.slice(Math.max(0,end-3),end)
  const supported=!!(items.length&&actions?.showDetails&&actions.setPanelView&&actions.closePanel)
  useLayoutEffect(()=>{
    if(!supported)return
    return registerSideApp({id:view,teamOnly:true,label:()=>l('Helpers','助手'),icon:PeopleIcon,
      width:{min:300,initial:390,max:680},
      render:({subject,visible})=>subject===parent&&visible?h('div',{ref:setMount,className:'hv-helper-mount'}):null})
  },[parent,supported])
  if(!items.length)return null
  const select=id=>{
    setSelected(id)
    if(!mount){
      actions.showDetails(parent)
      actions.setPanelView(view)
    }
  }
  const focus=rows.some(item=>item.childSessionId===selected)?selected:rows.at(-1).childSessionId
  const close=()=>{setPage(index);actions.closePanel()}
  return h('div',{className:'hv-helpers'},
    items.length>3&&h('div',{className:'hv-helper-actions'},
      end>3&&button(l('Earlier helpers','更早的助手'),()=>{setSelected(null);setPage(index+1)}),
      index>0&&button(l('Newer helpers','更新的助手'),()=>{setSelected(null);setPage(index-1)})),
    rows.map(child=>h(Helper,{...props,parent,child,key:child.childSessionId,activity,toggleActivity,
      select:supported?select:null,close,panel:child.childSessionId===focus?mount:null})))
}
