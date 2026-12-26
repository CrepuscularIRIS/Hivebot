// This panel lives outside the Page Kit sandbox. Even trusted list pages get
// no reverse edges, activity rows, native handler or DS credential.
import {createElement as h,useState,useEffect,useRef} from 'react'
import {TimeEditor,when} from './calendar-ui.js'
import {language} from './i18n.js'
import {SelectMenu} from './select-menu.js'
import {PencilIcon,TrashIcon,ChevronLeftIcon,ClockIcon,LayersIcon} from './icons.js'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const kinds=()=>({create:l('Created','创建'),update:l('Edited','编辑'),delete:l('Deleted','删除'),restore:l('Restored','恢复')})
const label=(field,value)=>field.options?.find(x=>x.id===value)?.label || value || '—'
const dates=()=>new Intl.DateTimeFormat(language(),{dateStyle:'medium',timeStyle:'short'})
export const detailsLabel=()=>l('Record details','记录详情')

export function RecordDetails({actions,path,navigate,button,onBusy,calendarBack}){
  const {collectionId:id,recordId}=path.at(-1)
  const [info,show]=useState(null),[mode,set]=useState('read'),[draft,edit]=useState({})
  const [error,report]=useState(''),[saving,wait]=useState(false)
  const lock=useRef(false)
  const request=(action,extra={})=>actions.pages({op:'collections',action,id,recordId,...extra})
  const back=()=>navigate(path.slice(0,-1))
  useEffect(()=>{
    let active=true,pending=false
    const refresh=async()=>{
      if(pending||document.hidden)return
      pending=true
      try{
        const next=await request('record')
        if(active && !lock.current){
          show(next);report('')
        }
      }catch(e){
        if(active && !lock.current){show(null);report(e.message)}
      }finally{pending=false}
    }
    if(mode!=='read')return
    refresh()
    const timer=setInterval(refresh,2000)
    return ()=>{active=false;clearInterval(timer)}
  },[mode,id,recordId,actions])
  const change=next=>{set(next);edit({});report('')}
  const submit=async()=>{
    if(lock.current||!info)return
    lock.current=true;wait(true);onBusy(true)
    const remove=mode==='delete'
    try{
      const result=await request(remove?'record-delete':'record-edit',{
        updatedAt:info.updatedAt,expected:info.version,values:draft,confirm:remove})
      if(remove)back()
      else {show(result);change('read')}
    }catch(e){report(e.message)}
    finally{lock.current=false;wait(false);onBusy(false)}
  }
  if(mode==='time'&&info){
    const save=async time=>{
      if(lock.current)return
      lock.current=true;wait(true);onBusy(true)
      try{
        await request('record-time',{time,updatedAt:info.updatedAt,expected:info.version})
        show(null);change('read')
      }catch(e){report(e.message)}
      finally{lock.current=false;wait(false);onBusy(false)}
    }
    return h(TimeEditor,{entry:{...info,...info.time},only:true,button,save,back:()=>change('read'),busy:saving,error,
      clear:info.time&&!info.calendar?()=>save(null):null})
  }
  const fieldInput=f=>{
    const value=Object.hasOwn(draft,f.id)?draft[f.id]:info.values[f.id]??''
    const update=v=>edit(prev=>({...prev,[f.id]:v}))
    if(f.type==='select')return h(SelectMenu,{value,'aria-label':f.name,onChange:update,
      options:[{value:'',label:'—'},...f.options.map(x=>({value:x.id,label:x.label}))]})
    const props={value,'aria-label':f.name,maxLength:20000,onChange:e=>update(e.target.value)}
    return f.id==='notes'?h('textarea',{...props,rows:3}):h('input',{...props,type:f.type==='date'?'date':'text'})
  }
  const actionsRow=mode==='read'?[
    button(path.length>1?l('Back','返回'):calendarBack?l('Back to calendar','返回日历'):l('Back to list','返回集合'),back,ChevronLeftIcon),
    info&&button(l('Set time','设置时间'),()=>change('time'),ClockIcon),
    info&&button(l('Edit','编辑'),()=>change('edit'),PencilIcon),
    info&&button(l('Delete record','删除记录'),()=>change('delete'),TrashIcon)
  ]:[button(l('Cancel','取消'),()=>change('read')),
    button(mode==='delete'?l('Confirm delete','确认删除'):l('Save changes','保存更改'),submit,null,true,
      saving || (mode==='edit' && !Object.keys(draft).length))]
  return h('section',{className:'hv-record'},
    h('div',{className:'hv-record-actions'},...actionsRow),
    error?h('p',{role:'alert'},error):null,
    !info?error?null:h('p',{role:'status'},l('Opening…','正在打开…')):
    h('div',null,
      h('small',null,info.collectionName),h('h3',null,info.title),
      info.time?h('p',null,when(info.time)):null,
      mode==='delete'?h('p',null,l('Delete this record? It will disappear from linked lists.','删除这条记录？关联集合也将不再显示这条记录。')):
      h('dl',null,info.fields.map(f=>h('div',{key:f.id},
        h('dt',null,f.name),h('dd',null,mode==='edit'?fieldInput(f):label(f,info.values[f.id]))))),
      mode==='read'&&info.relations.length?h('div',null,
        h('h4',null,h(LayersIcon),l('Linked records','关联记录')),
        h('div',{className:'hv-linked'},info.relations.map(r=>h('button',{type:'button',
          className:'bt-soft bt-soft-sm',key:[r.direction,r.fieldId,r.recordId].join('/'),
          onClick:()=>navigate([...path.slice(-31),r])},
          h('span',null,r.title),h('small',null,r.direction==='incoming'?l('From ','来自 '):l('To ','指向 '),r.collectionName))))):null,
      mode==='read'&&info.activities.length?h('div',null,
        h('h4',null,h(ClockIcon),l('Activity','活动')),
        h('ol',null,info.activities.slice(0,10).map(entry=>h('li',{key:entry.id},
          h('span',null,kinds()[entry.kind]||entry.kind),
          h('time',{dateTime:entry.occurredAt},dates().format(new Date(entry.occurredAt))))))):null))
}

export function LinkFields({list,items,run,button}){
  const [remove,confirm]=useState(null),[target,pick]=useState(''),[name,edit]=useState('')
  const fields=list.fields.filter(f=>f.type==='relation')
  const choices=items.filter(i=>!i.archived && !fields.some(f=>f.targetCollectionId===i.id))
  const selected=choices.find(i=>i.id===target)??choices[0]
  const title=l('Field name','字段名称')
  const chosen=name.trim()||selected?.name?.slice(0,80)
  if(remove)return h('section',{className:'hv-record'},
    h('p',null,l('Remove this field and all its links? The records stay in both lists.','移除此字段及其全部关联？两个集合中的记录都会保留。')),
    h('h3',null,remove.name),h('div',{className:'hv-record-actions'},
      button(l('Cancel','取消'),()=>confirm(null)),
      button(l('Remove links','移除关联'),()=>run('unlink-field',{field:remove.id,confirm:true}),TrashIcon)))
  return h('section',{className:'hv-record'},
    fields.length?h('dl',null,fields.map(f=>{
      const other=items.find(i=>i.id===f.targetCollectionId)
      return h('div',{key:f.id},h('dt',null,f.name),
        h('dd',null,other?.name,other?.archived?l(' · Archived',' · 已归档'):null,
          button(l('Remove','移除'),()=>confirm(f),TrashIcon)))
    })):null,
    !selected||fields.length>=7?h('p',null,l('No more available lists.','暂无其他可关联的集合。')):
    h('div',{className:'hv-new-link'},
      h('small',null,l('Choose a list. Its record titles will be available when editing this list.',
        '选择集合，在编辑当前集合时可选择对方的记录标题。')),
      h(SelectMenu,{value:selected.id,'aria-label':l('Target list','目标集合'),
        options:choices.map(c=>({value:c.id,label:c.name})),onChange:id=>{pick(id);edit('')}}),
      h('input',{'aria-label':title,placeholder:title,value:name,maxLength:80,onChange:e=>edit(e.target.value)}),
      button(l('Add link field','添加关联字段'),()=>run('link-field',{target:selected.id,name:chosen}),LayersIcon,true,!chosen)))
}
