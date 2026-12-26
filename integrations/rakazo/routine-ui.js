// Extra controls live inside the stock DS-Bot TaskRow and use its TaskForm.
import {createElement as h,useEffect,useRef,useState} from 'react'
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

export function RoutineTools({task,roster,actions,onView,Form}){
  const [edit,open]=useState(null),[confirm,ask]=useState(null),[busy,wait]=useState(false)
  const [page,show]=useState(null),[error,report]=useState(''),[notice,say]=useState('')
  const lock=useRef(false)
  const target=task.roomId?roster.roomsById[task.roomId]:roster.bots.find(b=>b.id===task.botId)
  const close=()=>{open(null);ask(null);report('');say('')}
  const button=(text,fn,Icon,primary=false)=>h('button',{type:'button',className:(primary?'bt-send':'bt-soft')+' bt-soft-sm bt-with-icon',
    disabled:busy,onClick:fn},Icon?h(Icon):null,text)
  const command=async fn=>{
    if(lock.current)return
    lock.current=true;wait(true);report('')
    try{await fn()}catch(e){report(e.message)}
    finally{lock.current=false;wait(false)}
  }
  const receipts=useRef(null)
  useEffect(()=>{if(page)receipts.current?.scrollIntoView({block:'nearest'})},[page])
  const history=async before=>show({...await actions.routine({...identity(task),action:'history',before}),before})
  const reveal=r=>command(async()=>{
    const anchor=await actions.routine({...identity(task),action:'locate',messageId:r.messageId,before:page.before})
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
      h('small',null,label('This starts a real turn. The scheduled time will stay the same.','将发起真实会话，原定时间不变。')),
      h('div',{className:'hv-routine-buttons'},button(label('Cancel','取消'),close),button(label('Send now','立即投递'),run,null,true))):
      h('div',{className:'hv-routine-buttons'},
        task.status!=='ended'?button(label('Edit task','编辑任务'),()=>{close();open(task)},PencilIcon):null,
        task.status==='active'?button(label('Run now','立即运行'),()=>{close();ask({task,nonce:crypto.randomUUID()})},RefreshIcon):null,
        button(deliveries,()=>{close();command(()=>history())},ClockIcon),
        button(label('Open chat','打开会话'),jump)),
    error?h('span',{className:'bt-danger',role:'alert'},error):null,
    notice?h('span',{role:'status'},notice):null,
    page&&!confirm?h('div',{className:'hv-receipts',ref:receipts},
      h('strong',null,deliveries),
      page.records.length?page.records.map(r=>h('div',{key:r.messageId},
        h('time',{dateTime:r.deliveredAt},date(r.deliveredAt)),
        r.current&&!task.roomId?button(label('Show reply','查看回复'),()=>reveal(r)):null,
        h('span',null,r.current?label('Delivered','已投递'):label('Earlier session','较早会话')))):
        h('p',null,label('No saved deliveries.','暂无已保存的投递记录。')),
      page.earlier?h('small',null,label('Older records are unavailable.','更早的记录不可用。')):null,
      page.nextBefore?button(label('Older','更早'),()=>command(()=>history(page.nextBefore))):null,
      button(label('Hide deliveries','收起记录'),()=>show(null))):null)
}
