import {createElement as h,useEffect,useRef,useState} from 'react'
import {dateLocale,language,t} from './i18n.js'
import {call} from './api.js'
import {ESCAPE_PRIORITY,useEscape} from './overlay-hooks.js'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const button=(title,onClick,disabled,primary=false)=>h('button',{
  type:'button',className:'bt-soft bt-soft-sm',onClick,disabled,'data-primary':primary||undefined
},title)

export function ReviewList({owner,limit,reload}){
  const [rows,show]=useState([])
  const [editing,edit]=useState(null)
  const [draft,write]=useState('')
  const [busy,wait]=useState(false)
  const [error,report]=useState('')
  const [receipt,notify]=useState('')
  const generation=useRef(0)
  const request=body=>call('hive-suggestions',{botId:owner.id,...body})
  async function refresh(){
    const ticket=++generation.current
    try{
      const result=await request({op:'list'})
      if(ticket===generation.current){
        show(result.suggestions)
        report('')
        if(!result.suggestions.some(s=>s.id===editing))edit(null)
      }
    }catch{
      if(ticket===generation.current)report(l('Could not load suggestions.','无法读取记忆建议。'))
    }
  }
  useEffect(()=>{
    void refresh()
    return ()=>{generation.current++}
  },[owner.id])
  const cancel=()=>{if(!busy){edit(null);report('')}}
  useEscape(cancel,editing!==null,{priority:ESCAPE_PRIORITY.MENU})
  async function review(row,decision){
    if(busy)return
    wait(true);report('');notify('')
    const approve=decision==='approve'
    try{
      await request({op:'review',decision,suggestionId:row.id,...(approve&&editing?{content:draft.trim()}:{})})
      show(items=>items.filter(item=>item.id!==row.id))
      edit(null)
      notify(approve?l('Saved in '+owner.name+'’s memory.','已存入 '+owner.name+' 的记忆。')
        :l('Rejected. Nothing saved.','已拒绝，未写入记忆。'))
      if(approve)void reload()
    }catch{
      report(l('Could not finish. Check the text or refresh to see the latest decision.',
        '未能完成，请检查内容或刷新查看最新状态。'))
    }finally{wait(false)}
  }
  if(!rows.length&&!error&&!receipt)return null
  return h('section',{className:'bt-mem-section hv-review-list'},
    rows.length?h('div',{className:'bt-mem-section-head'},
      h('h3',null,l('Suggestions','记忆建议')+' · '+rows.length),
      h('span',null,l('Only approved notes go into '+owner.name+'’s memory.','批准后才会写入 '+owner.name+' 的记忆。'))):null,
    error?h('div',{role:'alert',className:'bt-error'},error,button(l('Refresh','刷新'),refresh,busy)):null,
    receipt?h('div',{role:'status',className:'bt-mem-entry-meta'},receipt):null,
    h('ul',{className:'bt-mem-list'},rows.map(row=>{
      const active=editing===row.id
      const text=active?draft:row.content
      const invalid=!text.trim()||text.trim().length>limit||/[\r\n]/.test(text)
      const disabled=busy||!!editing&&!active
      return h('li',{className:'bt-mem-entry',key:row.id},
        active?h('textarea',{autoFocus:true,className:'bt-input',rows:3,value:draft,disabled:busy,
          'aria-label':l('Edit suggestion','编辑建议'),onChange:e=>{write(e.target.value);report('')}}):
          h('span',{className:'bt-mem-entry-text'},text||l('Protected content hidden','受保护的内容已隐藏')),
        h('div',{className:'hv-note-actions'},
          h('span',{className:'bt-mem-entry-meta','data-over':invalid||undefined},
            active||invalid?l('One sentence','请写成一句话')+' · '+text.trim().length+' / '+limit:
              new Date(row.createdAt).toLocaleDateString(dateLocale())),
          active?button(t('Cancel'),cancel,busy):
            button(l('Reject','拒绝'),()=>review(row,'reject'),disabled),
          !active&&row.content?button(l('Edit','编辑'),()=>{
            write(text);edit(row.id);report('');notify('')
          },disabled):null,
          button(l('Approve','批准'),()=>review(row,'approve'),disabled||invalid,true)))
    })))
}
