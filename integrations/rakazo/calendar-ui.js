import {createElement as h,useEffect,useMemo,useRef,useState} from 'react'
import {language} from './i18n.js'
import {SelectMenu} from './select-menu.js'
import {CalendarIcon,ClockIcon,ChevronLeftIcon,ChevronRightIcon,PlusIcon,TrashIcon,PencilIcon} from './icons.js'
import {localDateKey as day,entryLastDay,monthGridDays,entryDayKeys,addDaysLocal,startOfDayLocal} from './upstream/local-day.js'

const l=(en,zh)=>language().startsWith('zh')?zh:en
export const calendarLabel=()=>l('Calendar','日历')
const today=()=>startOfDayLocal(new Date())
const fmt=(date,options)=>new Date(date).toLocaleDateString(language(),options)
const short=d=>fmt(d,{month:'short',day:'numeric'})
const clock=d=>new Date(d).toLocaleTimeString(language(),{hour:'numeric',minute:'2-digit'})
const pad=n=>String(n).padStart(2,'0')
const local=d=>day(d)+'T'+pad(d.getHours())+':'+pad(d.getMinutes())
const states=()=>[
  {value:'planned',label:l('Planned','计划中')},{value:'done',label:l('Done','已完成')},
  {value:'cancelled',label:l('Cancelled','已取消')}]
const endDay=e=>entryLastDay(e.startsAt,e.endsAt)
export function when(e){
  const same=day(new Date(e.startsAt))===day(endDay(e))
  if(e.allDay)return short(e.startsAt)+(same?'':' – '+short(endDay(e)))+' · '+l('All day','全天')
  const from=short(e.startsAt)+' '+clock(e.startsAt)
  if(!e.endsAt)return from
  const end=day(new Date(e.startsAt))===day(new Date(e.endsAt))?'':short(e.endsAt)+' '
  return from+' – '+end+clock(e.endsAt)
}

// The user selects an inclusive last day. Increment a local date, not 24 hours.
function toTime(value,allDay,end){
  const d=new Date(value+(allDay?'T00:00:00':''))
  if(!value||!Number.isFinite(+d)||(allDay?day(d):local(d))!==value)
    throw Error(l('Choose a valid local time.','请选择有效的本地时间。'))
  return (end&&allDay?addDaysLocal(d,1):d).toISOString()
}
export function TimeEditor({entry,only=false,button,back,save,clear,busy,error}){
  const [all,toggle]=useState(!!entry?.allDay)
  const [start,begin]=useState(()=>entry?.startsAt?all?day(new Date(entry.startsAt)):local(new Date(entry.startsAt)):local(new Date()))
  const [end,finish]=useState(()=>entry?.endsAt?all?day(endDay(entry)):local(new Date(entry.endsAt)):'')
  const [title,rename]=useState(entry?.title??''),[notes,note]=useState(entry?.notes??'')
  const [status,choose]=useState(entry?.status??'planned'),[warning,warn]=useState('')
  const submit=()=>{
    try{
      const time={startsAt:toTime(start,all,false),endsAt:end?toTime(end,all,true):null,allDay:all}
      if(end && end<start)throw Error(l('End must not precede start.','结束时间不能早于开始时间。'))
      save(only?time:{...time,title:title.trim(),notes:notes.trim()||null,status})
    }catch(e){warn(e.message)}
  }
  const switchDay=()=>{
    const convert=(v,hh)=>v?all?v+'T'+hh:v.slice(0,10):''
    begin(convert(start,'09:00'));finish(convert(end,'10:00'));toggle(!all)
  }
  const field=(label,value,change,type='text')=>h('label',null,label,
    h('input',{type,value,'aria-label':label,maxLength:200,onChange:e=>change(e.target.value)}))
  return h('section',{className:'hv-time-form'},
    only?h('strong',null,entry.title):field(l('Title','标题'),title,rename),
    h('label',{className:'hv-list-option'},h('input',{type:'checkbox',checked:all,onChange:switchDay}),l('All day','全天')),
    h('div',{className:'hv-time-pair'},
      field(l('Starts','开始'),start,begin,all?'date':'datetime-local'),
      field(all?l('Last day','最后一天'):l('Ends','结束'),end,finish,all?'date':'datetime-local')),
    only?null:h('div',null,h(SelectMenu,{value:status,'aria-label':l('Status','状态'),options:states(),onChange:choose})),
    only?null:h('label',null,l('Notes','备注'),h('textarea',{value:notes,maxLength:4000,rows:3,onChange:e=>note(e.target.value)})),
    warning||error?h('p',{role:'alert'},warning||error):null,
    h('div',{className:'hv-record-actions'},
      button(l('Cancel','取消'),back),clear?button(l('Clear time','清除时间'),clear):null,
      button(entry?.recordId?l('Save changes','保存更改'):l('Create entry','创建日程'),()=>{warn('');submit()},null,true,
        busy||!start||(!only&&!title.trim()))))
}

export function CalendarView({actions,close,id,button,select,onBusy,hidden}){
  const [anchor,jump]=useState(today),[agenda,mode]=useState(false),[selected,pick]=useState(null)
  const [screen,view]=useState('grid'),[result,show]=useState(null),[error,report]=useState('')
  const [cancelled,include]=useState(false)
  const lock=useRef(false)
  const call=(action,args)=>actions.pages({op:'collections',action:'calendar.'+action,...args})
  const days=useMemo(()=>agenda?Array.from({length:14},(_,i)=>addDaysLocal(anchor,i)):monthGridDays(anchor),[anchor,agenda])
  useEffect(()=>{
    if(screen!=='grid'||hidden)return
    let active=true,pending=false
    const load=async()=>{
      if(document.hidden||pending)return
      pending=true
      try{
        const span={from:days[0].toISOString(),to:addDaysLocal(days.at(-1),1).toISOString()}
        const [data,extra]=await Promise.all([call('range',{id,...span,includeCancelled:cancelled}),
          !id&&actions.routine?actions.routine({action:'range',...span}).catch(()=>({failed:true})):null])
        if(extra?.entries?.length){
          data.entries=[...data.entries,...extra.entries.map(e=>({...e,collectionName:l('Scheduled task','定时任务')}))]
            .sort((a,b)=>a.startsAt.localeCompare(b.startsAt)||Number(b.allDay)-Number(a.allDay)||a.title.localeCompare(b.title))
        }
        data.limited||=extra?.limited
        data.missing=extra?.failed
        if(active){show(data);report('')}
      }catch(e){if(active){report(e.message);show(null)}}
      finally{pending=false}
    }
    show(null);load()
    const timer=setInterval(load,2500)
    return ()=>{active=false;clearInterval(timer)}
  },[id,days,screen,cancelled,hidden,actions])
  const change=next=>{report('');view(next)}
  const mutate=async(action,fields)=>{
    if(lock.current)return
    lock.current=true;onBusy(true)
    try{
      const data=await call(action,{...fields,recordId:selected?.recordId,updatedAt:selected?.updatedAt})
      if(data.startsAt)jump(startOfDayLocal(new Date(data.startsAt)))
      if(data.status==='cancelled')include(true)
      show(null);change('grid')
    }catch(e){report(e.message)}
    finally{lock.current=false;onBusy(false)}
  }
  if(screen==='form')return h(TimeEditor,{entry:selected,button,back:()=>change(selected?'detail':'grid'),
    save:fields=>mutate(selected?'updateEntry':'createEntry',fields),error,busy:lock.current})
  if(screen==='routine')return h('section',{className:'hv-calendar-info'},
    h('small',null,selected.collectionName),h('h3',null,selected.title),h('div',null,when(selected)),
    h('small',null,l('Planned time. See the task for deliveries.','这里显示计划时间，实际投递请查看任务记录。')),
    h('div',{className:'hv-record-actions'},
      button(l('Back to calendar','返回日历'),()=>change('grid'),ChevronLeftIcon),
      button(l('Manage tasks','管理任务'),()=>{
        close()
        actions.openSettings('schedules',selected.roomId?'room:'+selected.roomId:'bot:'+selected.botId)
      },CalendarIcon,true)))
  if(screen==='detail'||screen==='delete'){
    const remove=screen==='delete'
    return h('section',{className:'hv-calendar-info'},
      h('small',null,selected.collectionName),h('h3',null,selected.title),
      h('div',null,when(selected)),h('small',null,states().find(v=>v.value===selected.status)?.label),
      selected.notes?h('p',null,selected.notes):null,
      error?h('p',{role:'alert'},error):null,
      remove?h('strong',null,l('Delete this entry from the calendar?','确认从日历删除这条日程？')):null,
      h('div',{className:'hv-record-actions'},remove?
        button(l('Cancel','取消'),()=>change('detail')):button(l('Back to calendar','返回日历'),()=>change('grid'),ChevronLeftIcon),
        remove?null:button(l('Edit','编辑'),()=>change('form'),PencilIcon),
        remove?button(l('Confirm delete','确认删除'),()=>mutate('deleteEntry',{confirm:true}),TrashIcon,true):
          button(l('Delete entry','删除日程'),()=>change('delete'),TrashIcon)))
  }
  const map=new Map()
  for(const entry of result?.entries??[])for(const key of entryDayKeys(entry.startsAt,entry.endsAt,days)){
    if(!map.has(key))map.set(key,[])
    map.get(key).push(entry)
  }
  const move=n=>jump(agenda?addDaysLocal(anchor,n*7):new Date(anchor.getFullYear(),anchor.getMonth()+n,1))
  const row=entry=>h('button',{key:entry.id,type:'button',className:'hv-event','data-state':entry.status,'data-source':entry.source,
    title:when(entry)+' · '+entry.title,onClick:()=>{
      if(entry.source==='routine'){pick(entry);change('routine')}
      else if(!entry.editable||id)select(entry)
      else {pick(entry);change('detail')}
    }},entry.source==='routine'?h(ClockIcon):null,agenda?h('time',null,when(entry)):null,h('span',null,entry.title),agenda?h('small',null,entry.collectionName):null)
  const limit=id?3:4
  const keyToday=day(today())
  return h('section',{className:'hv-calendar'},
    h('div',{className:'hv-cal-tools'},
      h('strong',null,agenda?short(anchor)+' – '+short(days.at(-1)):fmt(anchor,{month:'long',year:'numeric'})),
      button(l('Today','今天'),()=>jump(today())),
      ...[-1,1].map(n=>h('button',{type:'button',key:n,className:'bt-soft bt-soft-sm',
        'aria-label':n<0?l('Previous','上一页'):l('Next','下一页'),onClick:()=>move(n)},h(n<0?ChevronLeftIcon:ChevronRightIcon))),
      h('div',{className:'hv-cal-switch'},[l('Month','月历'),l('Agenda','议程')].map((text,i)=>
        h('button',{type:'button',className:'bt-soft bt-soft-sm',key:text,'aria-pressed':agenda===!!i,onClick:()=>mode(!!i)},text))),
      !id?button(l('New entry','新建日程'),()=>{pick(null);change('form')},PlusIcon,true):null),
    error?h('p',{role:'alert'},error):null,
    result?.missing?h('p',{role:'alert'},l('Scheduled tasks could not be loaded. Retrying…','定时任务暂不可用，正在重试…')):null,
    !result?error?null:h('p',{role:'status'},l('Opening…','正在打开…')):
    agenda?map.size?days.map(d=>map.has(day(d))?h('section',{key:day(d),className:'hv-agenda'},
      h('strong',null,fmt(d,{month:'short',day:'numeric',weekday:'short'})),map.get(day(d)).map(row)):null):
      h('p',{className:'hv-empty'},l('No entries in these two weeks.','这两周暂无日程。')):
    h('div',{className:'hv-month'},
      days.slice(0,7).map(d=>h('small',{key:d.getDay()},fmt(d,{weekday:'short'}))),
      days.map(d=>{
        const key=day(d),entries=map.get(key)??[]
        return h('div',{key,'data-day':key,'data-outside':anchor.getMonth()!==d.getMonth()},
          h('time',{'aria-current':keyToday===key?'date':undefined},d.getDate()),entries.slice(0,limit).map(row),
          entries.length>limit?h('button',{type:'button',className:'bt-soft bt-soft-sm',onClick:()=>{jump(d);mode(true)}},'+'+(entries.length-limit)):null)
      })),
    h('div',{className:'hv-cal-note'},
      h('label',{className:'hv-list-option'},h('input',{type:'checkbox',checked:cancelled,onChange:()=>include(!cancelled)}),l('Show cancelled','显示已取消')),
      result?.limited?h('small',null,l('Too many entries. Choose a shorter range.','日程较多，请缩小时间范围。')):
      id?h('small',null,l('Set a time in Record details. Unscheduled items use their date.','在记录详情设置时段。未排期的记录沿用日期。')):null))
}
