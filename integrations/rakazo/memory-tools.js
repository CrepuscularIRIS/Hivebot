import {createElement as h,useEffect,useRef,useState} from 'react'
import {language,hostText,t} from './i18n.js'
import {DownloadIcon,PencilIcon,PlusIcon,SearchIcon} from './icons.js'
import {call} from './api.js'
import {save} from './hive-save-blob.js'
import {ESCAPE_PRIORITY,useEscape} from './overlay-hooks.js'

const l=(en,zh)=>language().startsWith('zh')?zh:en
function icon(Icon,title,props){
  return h('button',{type:'button',className:'bt-icon-btn',title,'aria-label':title,...props},h(Icon))
}
export function useNotes(owner,show,page){
  const [draft,edit]=useState(null)
  const [query,search]=useState('')
  const [error,report]=useState('')
  const [busy,wait]=useState(false)
  const anchor=useRef(null)
  useEffect(()=>{edit(null);search('');report('')},[page,owner.id])
  const q=query.trim().toLowerCase()
  const run=(op,{scope,id,text,topic},next)=>call('hive-notes',{
    ...owner.group?{roomId:owner.id}:{botId:owner.id},op,scope,id,text,topic,next})
  function cancel(){
    if(busy)return
    edit(null)
    requestAnimationFrame(()=>anchor.current?.focus({preventScroll:true}))
  }
  useEscape(cancel,!!draft,{priority:ESCAPE_PRIORITY.MENU})
  return {draft,query,search,error,busy,cancel,run,
    match:entry=>!q||[entry.text,entry.topic].some(s=>s?.toLowerCase().includes(q)),
    empty:()=>q?l('No matching entries','没有匹配的条目'):t('Nothing saved yet'),
    start(entry,button){report('');anchor.current=button;edit(entry)},
    async download(scope){
      wait(true);report('')
      try{
        const {markdown}=await run('export',{scope})
        save('memory-'+scope+'.md',markdown)
      }catch(e){report(hostText(e.message))}
      finally{wait(false)}
    },
    async submit(text){
      wait(true)
      try{
        const view=await(draft.id?run('edit',draft,text):run('add',{scope:draft.scope,text}))
        show(view);search('');edit(null)
      }finally{wait(false)}
    }}
}

export function NoteSearch({notes}){
  const label=l('Search entries','搜索记忆条目')
  return h('div',null,
    h('label',{className:'hv-note-search bt-input'},h(SearchIcon),
      h('input',{type:'search',className:'bt-mem-input',placeholder:label,'aria-label':label,
        value:notes.query,onChange:e=>notes.search(e.target.value)})),
    notes.error?h('div',{className:'bt-error',role:'alert'},notes.error):null)
}

export function NoteTools({notes,section,view}){
  const {scope,title}=section
  const any=view.entries.some(e=>e.scope===scope&&!e.expired)
  const busy=notes.busy||!!notes.draft
  return h('div',{className:'hv-note-tools'},
    icon(DownloadIcon,l('Download Markdown · ','下载 Markdown · ')+title,
      {onClick:()=>notes.download(scope),disabled:busy||!any}),
    icon(PlusIcon,l('Add entry · ','新增条目 · ')+title,{className:'bt-icon-btn hv-note-add',
      disabled:busy,onClick:e=>notes.start({scope},e.currentTarget)}))
}
export function EditNote({entry,notes}){
  return icon(PencilIcon,l('Edit entry','编辑条目'),{className:'bt-mem-remove hv-note-edit',
    disabled:notes.busy||!!notes.draft,onClick:e=>notes.start(entry,e.currentTarget)})
}
export function NoteEditor({notes,section,view}){
  const [value,set]=useState(notes.draft.text??'')
  const [error,report]=useState('')
  const input=useRef(null)
  useEffect(()=>{input.current.focus();input.current.scrollIntoView({block:'nearest'})},[])
  const limit=view.limits.entry
  const disabled=notes.busy||!value.trim()||value.trim()===notes.draft.text||value.length>limit
  async function submit(event){
    event.preventDefault()
    if(!disabled)try{await notes.submit(value.trim())}catch(e){report(hostText(e.message))}
  }
  const hint=section.scope==='own'?l('Only this Bot','仅当前成员可见'):section.hint
  return h('form',{className:'hv-note-form',onSubmit:submit},
    h('input',{className:'bt-input',value,ref:input,disabled:notes.busy,
      placeholder:l('One fact per entry','每条记录一件事'),'aria-label':section.title,
      onChange:e=>{set(e.target.value);report('')}}),
    error?h('div',{className:'bt-error',role:'alert'},error):null,
    h('div',{className:'hv-note-actions'},
      h('span',{className:'bt-mem-entry-meta'},hint),
      h('span',{'data-over':value.length>limit||undefined},value.length+' / '+limit),
      h('button',{type:'button',className:'bt-soft bt-soft-sm',disabled:notes.busy,onClick:notes.cancel},t('Cancel')),
      h('button',{type:'submit',className:'bt-soft bt-soft-sm',disabled},l('Save','保存'))))
}
