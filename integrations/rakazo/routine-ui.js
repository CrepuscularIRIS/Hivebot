// Extra controls live inside the stock DS-Bot TaskRow and use its TaskForm.
import {createElement as h,useEffect,useRef,useState} from 'react'
import {OutputButton,WebButton} from './web-watch-ui.js'
import {FileButton} from './file-watch-ui.js'
import {EventButton} from './routine-event-ui.js'
import {language} from './i18n.js'
import {ClockIcon,PencilIcon,RefreshIcon} from './icons.js'
import {desktopPins} from './sidebar-groups.mjs'

export const label=(en,zh)=>language().startsWith('zh')?zh:en
export const hasRoutines=actions=>desktopPins()&&typeof actions.routine==='function'
export function localAt(iso){
  const d=new Date(iso)
  return new Date(d.getTime()-d.getTimezoneOffset()*60000).toISOString().slice(0,16)
}
export function Zone({zone,set}){
  const id=useRef('zone-'+crypto.randomUUID())
  return h('label',{className:'bt-set-row bt-bs-row'},
    h('span',{className:'bt-set-copy'},h('span',{className:'bt-bs-label'},label('Time zone','时区'))),
    h('input',{type:'text',className:'bt-bs-input',value:zone,list:id.current,'aria-label':label('Time zone','时区'),
      placeholder:'Asia/Shanghai',onChange:e=>set(e.target.value)}),
    h('datalist',{id:id.current},['UTC',...Intl.supportedValuesOf('timeZone')].map(value=>h('option',{key:value,value}))))
}
const date=iso=>new Date(iso).toLocaleString(language())
const identity=t=>({id:t.id,sessionId:t.sessionId,updatedAt:t.updatedAt})
export function editRoutine(actions,entry,payload,retime){
  const request={...identity(entry),action:'edit'}
  if(entry.title!==payload.title)request.title=payload.title
  if(entry.prompt!==payload.prompt)request.prompt=payload.prompt
  if(retime)request.when=payload.when
  return actions.routine(request)
}

function runLabel(r){
  if(!r.current)return label('Earlier session','较早会话')
  return ({
    running:label('Running','运行中'),completed:label('Completed','已完成'),
    stopped:label('Stopped','已停止'),silent:label('No reply','没有回复'),
    failed:label('Failed','失败'),blocked:label('Blocked','已阻止'),
    shared:label('Shared turn','合并处理'),truncated:label('Output limit','达到输出上限'),
    yielded:label('Yielded','已让出'),interrupted:label('Interrupted','已中断')
  })[r.state]??label('Delivered','已投递')
}
function failureText(code){
  return ({
    auth:label('Check the model key and access.','请检查模型密钥与权限。'),
    limit:label('Rate limited. Try later.','请求过多，请稍后重试。'),
    connection:label('Check your connection and gateway.','请检查网络和网关。'),
    provider:label('Model provider unavailable. Try later.','模型服务不可用，请稍后重试。'),
    unknown:label('Open the chat to check the error.','请打开会话查看错误。')
  })[code]
}
function lateText({count,unit}){
  const suffix={minutes:label('m',' 分钟'),hours:label('h',' 小时'),days:label('d',' 天')}[unit]
  return label('Started '+count+suffix+' late','延迟 '+count+suffix+'开始')
}

export function RoutineTools({task,roster,actions,onView,Form}){
  const [edit,open]=useState(null),[confirm,ask]=useState(null),[busy,wait]=useState(false)
  const [page,show]=useState(null),[error,report]=useState(''),[notice,say]=useState('')
  const [stopping,select]=useState(null)
  const lock=useRef(false)
  const target=task.roomId?roster.roomsById[task.roomId]:roster.bots.find(b=>b.id===task.botId)
  const close=()=>{open(null);ask(null);select(null);report('');say('')}
  const button=(text,fn,Icon,primary=false)=>h('button',{type:'button',className:(primary?'bt-send':'bt-soft')+' bt-soft-sm bt-with-icon',
    disabled:busy,onClick:fn},Icon?h(Icon):null,text)
  const command=async fn=>{
    if(lock.current)return
    lock.current=true;wait(true);report('')
    try{await fn()}catch(e){report(e.message)}
    finally{lock.current=false;wait(false)}
  }
  const receipts=useRef(null)
  useEffect(()=>{if(page)receipts.current?.scrollIntoView({block:'nearest'})},[!!page])
  const request=before=>actions.routine({...identity(task),action:'history',before})
  const history=async before=>{
    const next=await request(before)
    const rows=next.records.map(r=>({...r,before}))
    show(prev=>{
      const old=before?prev.records:[]
      const seen=new Set(old.map(r=>r.messageId))
      return {...next,records:[...old,...rows.filter(r=>!seen.has(r.messageId))]}
    })
  }
  useEffect(()=>{
    if(!page||busy||confirm||edit||error)return
    const active=page.records.find(r=>r.state==='running'||(r.current&&(!r.state||r.state==='delivered')&&Date.now()-Date.parse(r.deliveredAt)<45000))
    if(!active)return
    let ignore=false
    const timer=setTimeout(async()=>{
      try{
        const latest=await request(active.before)
        if(ignore||lock.current)return
        const changed=new Map(latest.records.map(r=>[r.messageId,r]))
        show(prev=>prev&&({...prev,records:prev.records.map(r=>changed.has(r.messageId)?{...changed.get(r.messageId),before:r.before}:r)}))
      }catch(e){if(!ignore)report(e.message)}
    },1400)
    return ()=>{ignore=true;clearTimeout(timer)}
  },[page,busy,confirm,edit,error,task.id,task.sessionId])
  const stop=r=>command(async()=>{
    select(null)
    await actions.routine({...identity(task),action:'stop',messageId:r.messageId,turn:r.turn,before:r.before,confirm:true})
    say(label('Stop requested. The schedule is unchanged.','已请求停止本轮，后续计划不变。'))
    await history()
  })
  const reveal=r=>command(async()=>{
    const anchor=await actions.routine({...identity(task),action:'locate',messageId:r.messageId,before:r.before})
    actions.closeSettings?.()
    actions.openSession(target.sessionId??target.id,anchor)
  })
  const run=()=>command(async()=>{
    await actions.routine({...identity(confirm.task),action:'run',clientNonce:confirm.nonce,confirm:true})
    ask(null)
    say(label('Delivered to chat. Check the reply there.','已投递到会话，请在会话中查看回复。'))
    await history()
    onView(await actions.schedules())
  })
  const jump=()=>{
    actions.closeSettings?.()
    actions.openSession(target.sessionId??target.id)
  }
  const done=next=>{close();onView(next)}
  if(edit&&target)return h(Form,{roster,actions,entry:edit,start:target.id,onDone:done,onCancel:close})
  if(!target)return null
  const deliveries=label('Deliveries','投递记录')
  return h('section',{className:'hv-routine-tools'},
    confirm?h('div',null,
      h('strong',null,label('Send now to ','立即投递到 '),target.name,'?'),
      h('p',null,confirm.task.prompt),
      h('small',null,task.kind==='event'?label('Run once without event data.','单独运行一次，不带事件数据。'):label('This starts a real turn. The scheduled time will stay the same.','将发起真实会话，原定时间不变。')),
      h('div',{className:'hv-routine-buttons'},button(label('Cancel','取消'),close),button(label('Send now','立即投递'),run,null,true))):
      h('div',{className:'hv-routine-buttons'},
        task.status!=='ended'?button(label('Edit task','编辑任务'),()=>{close();open(task)},PencilIcon):null,
        task.status==='active'?button(label('Run now','立即运行'),()=>{close();ask({task,nonce:crypto.randomUUID()})},RefreshIcon):null,
        !task.roomId?h(task.trigger==='output'?OutputButton:task.trigger==='web'?WebButton:task.trigger==='files'?FileButton:EventButton,{task,actions,bot:target,onView}):null,
        button(deliveries,()=>{close();command(()=>history())},ClockIcon),
        button(label('Open chat','打开会话'),jump)),
    error?h('span',{className:'bt-danger',role:'alert'},error):null,
    notice&&!page?.records[0]?.failure?h('span',{role:'status'},notice):null,
    page&&!confirm?h('div',{className:'hv-receipts',ref:receipts},
      h('strong',null,deliveries),
      page.records.length?page.records.map(r=>h('div',{key:r.messageId,className:'hv-run','data-run-state':r.state},
        h('div',null,
          h('time',{dateTime:r.at||r.deliveredAt,title:label('Delivered ','投递时间 ')+date(r.deliveredAt)},date(r.at||r.deliveredAt)),
          h('span',{className:r.failure?'bt-danger':null},runLabel(r)),
          r.duration?h('small',null,r.duration):null,
          r.late?h('small',null,lateText(r.late)):null),
        r.failure?h('div',null,h('small',{role:'alert'},failureText(r.failure)),
          actions.openSettings&&['auth','connection','provider'].includes(r.failure)
            ? button(label('Model settings','模型设置'),()=>actions.openSettings('models')):null):null,
        r.current&&!task.roomId&&r.state==='completed'?button(label('Show reply','查看回复'),()=>reveal(r)):null,
        r.canStop&&stopping===r.messageId?h('div',null,
          h('span',null,label('Stop only this run?','仅停止本轮？')),
          button(label('Keep running','继续运行'),()=>select(null)),
          button(label('Confirm stop','确认停止'),()=>stop(r))):
          r.canStop?button(label('Stop run','停止本轮'),()=>select(r.messageId)):null)):
        h('p',null,label('No saved deliveries.','暂无已保存的投递记录。')),
      page.earlier?h('small',null,label('Older records are unavailable.','更早的记录不可用。')):null,
      page.nextBefore?button(label('Older','更早'),()=>command(()=>history(page.nextBefore))):null,
      button(label('Hide deliveries','收起记录'),()=>{close();show(null)})):null)
}
