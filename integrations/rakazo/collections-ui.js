import {createElement as h,useEffect,useRef,useState} from 'react'
import {RecordDetails,LinkFields,detailsLabel} from './record-details.js'
import {CalendarView,calendarLabel} from './calendar-ui.js'
import {Dialog} from './ui/dialog.js'
import {language} from './i18n.js'
import {CalendarIcon,ArchiveIcon,ChevronLeftIcon,CopyIcon,LayersIcon,ListCheckIcon,PencilIcon,PinIcon,PinMarkIcon,PlusIcon} from './icons.js'
const l=(en,zh)=>language().startsWith('zh')?zh:en
const launchers=new Set()
export const openCollections=id=>{for(const open of launchers)open(id)}
export const openCalendar=()=>openCollections('calendar')
export const collectionLabel=()=>l('Collections','集合')

export function CollectionDesk({actions,showPins,KitFrame}){
  const [path,navigate]=useState([])
  const [items,show]=useState([]),[mode,view]=useState(null),[current,pick]=useState(null)
  const [name,edit]=useState(''),[status,stages]=useState(true),[date,dates]=useState(true)
  const [archived,archive]=useState(false),[search,filter]=useState('')
  const [error,report]=useState(''),[busy,wait]=useState(false),[copied,confirm]=useState(false)
  const lock=useRef(false),seq=useRef(0)
  const call=(action,extra={})=>actions.pages({op:'collections',action,...extra})
  const active=items.find(i=>i.id===current)
  const change=to=>{navigate([]);view(to);report('');confirm(false)}
  const open=id=>{pick(id);change('detail')}
  const home=()=>{pick(null);change('home')}
  const close=()=>{if(!lock.current)change(null)}
  useEffect(()=>{
    if(!actions.pages)return
    const sync=async()=>{
      const tick=++seq.current
      try{
        const rows=await call('list')
        if(tick===seq.current)show(rows)
      }catch(e){if(tick===seq.current)report(e.message)}
    }
    const launch=id=>{
      if(lock.current)return
      filter('');archive(false)
      if(id==='calendar'){pick(null);change('calendar')}
      else if(id)open(id)
      else home()
      sync()
    }
    launchers.add(launch)
    sync()
    window.addEventListener('focus',sync)
    return ()=>{seq.current++;launchers.delete(launch);window.removeEventListener('focus',sync)}
  },[actions])
  const run=async(action,extra)=>{
    if(lock.current)return
    lock.current=true;wait(true);report('')
    try{
      const result=await call(action,{id:current,expected:active?.version,...extra})
      seq.current++
      show(result.items)
      if(action==='archive'||action==='create'){archive(false);filter('')}
      if(action==='archive')home()
      else open(result.id)
    }catch(e){report(e.message)}
    finally{lock.current=false;wait(false)}
  }
  const button=(title,onClick,Icon,primary=false,disabled=false)=>h('button',{
    type:'button',onClick,disabled:busy||disabled,className:'bt-soft bt-soft-sm'+(primary?' bt-sapp-primary':'')
  },Icon?h(Icon):null,title)
  const pins=showPins && items.filter(c=>c.pinned&&!c.archived)
  const creating=mode==='create'
  const cancel=button(l('Cancel','取消'),()=>change(current?'detail':'home'))
  const back=button(collectionLabel(),async()=>{
    const tick=++seq.current
    home()
    try{
      const rows=await call('list')
      if(tick===seq.current)show(rows)
    }catch(e){if(tick===seq.current)report(e.message)}
  },ChevronLeftIcon)
  let heading=collectionLabel(),body,footer
  if(mode==='calendar'){
    heading=path.length?detailsLabel():active?active.name+' · '+calendarLabel():calendarLabel()
    const onBusy=value=>{lock.current=value;wait(value)}
    body=h('div',null,h('div',{hidden:!!path.length},h(CalendarView,{actions,close,id:current,button,hidden:!!path.length,
      onBusy,select:entry=>navigate([entry])})),path.length?h(RecordDetails,{key:path.length+':'+path.at(-1).recordId,
        actions,path,navigate,button,onBusy,calendarBack:true}):null)
    footer=path.length?null:current?button(l('Back to list','返回集合'),()=>change('detail'),ChevronLeftIcon):back
  }else if(mode==='home'){
    const matches=items.filter(row=>!!row.archived===archived && row.name.toLowerCase().includes(search.trim().toLowerCase()))
    const placeholder=l('Search lists','搜索集合')
    body=h('div',null,
      h('input',{type:'search',value:search,onChange:e=>filter(e.target.value),placeholder,'aria-label':placeholder}),
      matches.length?matches.map(row=>h('button',{type:'button',key:row.id,className:'hv-page-entry',
        onClick:()=>row.archived?(pick(row.id),change('archive')):open(row.id)},
        h(row.pinned?PinMarkIcon:ListCheckIcon),h('span',null,row.name),h('small',null,row.size,l(' records',' 条记录')))):
        h('p',{className:'hv-empty'},search?l('No matching lists','未找到集合'):archived?l('No archived lists','没有已归档的集合'):
          l('Create a list to track tasks, dates and notes.','新建集合，记录任务、日期和备注。')))
    footer=[button(archived?l('Active lists','使用中的集合'):l('Archived','已归档'),()=>{archive(!archived);filter('')},ArchiveIcon),
      button(l('New list','新建集合'),()=>{edit('');stages(true);dates(true);change('create')},PlusIcon,true)]
  }else if(creating||mode==='rename'){
    heading=creating?l('New list','新建集合'):l('Rename list','重命名集合')
    const save=()=>run(creating?'create':'rename',{name,status,date,lang:language().startsWith('zh')?'zh':'en'})
    const title=l('List name','集合名称')
    const toggle=(label,value,set)=>h('label',{className:'hv-list-option'},h('input',{type:'checkbox',checked:value,onChange:e=>set(e.target.checked)}),label)
    body=h('div',null,h('input',{placeholder:title,'aria-label':title,value:name,maxLength:120,
      onChange:e=>edit(e.target.value),onKeyDown:e=>{if(e.key==='Enter'&&!e.nativeEvent.isComposing&&name.trim())save()}}),
      creating?toggle(l('Status and board view','状态与看板视图'),status,stages):null,
      creating?toggle(l('Date field','日期字段'),date,dates):null)
    footer=[cancel,button(creating?l('Create list','创建集合'):l('Save','保存'),save,null,true,!name.trim())]
  }else if(active && mode==='archive'){
    heading=active.archived?l('Restore list','恢复集合'):l('Archive list','归档集合')
    body=h('p',null,h('strong',null,active.name),active.archived?
      l(' will be available again.',' 将恢复使用。'):l(' will move to Archived. Connected pages lose access.',' 将移至已归档，关联页面将失去访问权限。'))
    footer=[button(l('Cancel','取消'),()=>active.archived?home():change('detail')),button(heading,()=>run('archive',{archived:!active.archived}),ArchiveIcon,true)]
  }else if(active&&!active.archived && mode==='links'){
    heading=l('Linked lists','关联集合')
    body=h(LinkFields,{list:active,items,run,button})
    footer=button(l('Back to list','返回集合'),()=>change('detail'),ChevronLeftIcon)
  }else if(active&&!active.archived){
    const copy=async()=>{
      const snippet='/* page-sources '+JSON.stringify({items:{collection:active.id}})+' */\n'+
        'export default function App(){ const list=useCollection("items"); return <Page><RecordTable list={list} /></Page> }'
      try{await navigator.clipboard.writeText(snippet);confirm(true)}
      catch{report(l('Could not copy the page.','无法复制页面。'))}
    }
    if(path.length)heading=detailsLabel()
    body=h('div',null,
      h('div',{hidden:!!path.length},
        h(KitFrame,{key:active.id+':'+active.version,page:{...active,title:active.name,selected:active.version,managed:true},
          actions,close,onDetails:recordId=>navigate([{collectionId:active.id,recordId}])})),
      path.length?h(RecordDetails,{key:path.length+':'+path.at(-1).recordId,actions,path,navigate,button,
        onBusy:value=>{lock.current=value;wait(value)}}):null)
    footer=path.length?null:[back,button(calendarLabel(),()=>change('calendar'),CalendarIcon),button(l('Linked lists','关联集合'),()=>change('links'),LayersIcon),button(copied?l('Copied','已复制'):l('Copy read-only page','复制只读页面'),copy,CopyIcon),
      button(active.pinned?l('Unpin','取消置顶'):l('Pin','置顶'),()=>run('pin',{pinned:!active.pinned}),PinIcon),
      button(l('Rename','重命名'),()=>{edit(active.name);change('rename')},PencilIcon),
      !active.calendar&&button(l('Archive','归档'),()=>change('archive'),ArchiveIcon)].filter(Boolean)
  }else{
    body=h('p',null,l('List unavailable.','集合不可用。'))
    footer=back
  }
  return h('div',{className:'hv-page-root'},
    pins?.length?h('div',{className:'hv-page-pins'},pins.map(row=>h('button',{key:row.id,type:'button',
      title:row.name,onClick:()=>openCollections(row.id)},h(ListCheckIcon),h('span',null,row.name)))):null,
    mode?h(Dialog,{variant:'modal',portal:true,focusTrap:true,label:heading,title:heading,onClose:close,
      width:path.length?'min(560px,100%)':(mode==='detail'||mode==='calendar')?'min(910px,100%)':'min(470px,100%)',className:'hv-pages hv-lists',busy,
      footer:Array.isArray(footer)?footer.map((item,i)=>h('span',{key:i},item)):footer},
      h('div',{className:'hv-page-body'},error?h('p',{role:'alert'},error):null,body)):null)
}
