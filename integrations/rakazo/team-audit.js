import {createElement as h,useState} from 'react'
import {SelectMenu} from './ui/controls.js'
import {language} from './i18n.js'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const controls=(...items)=>h('div',{className:'hv-team-controls'},...items)
const outcome=key=>({success:l('Success','成功'),denied:l('Denied','拒绝'),failure:l('Failed','失败')})[key]
const fields=()=>({action:l('Action','操作'),actorId:l('Actor ID','操作人 ID'),actorLabel:l('Actor name','操作人名称'),
  spaceId:l('Space ID','空间 ID'),from:l('From','起始时间'),to:l('Before','结束时间之前')})
function local(iso){
  const d=new Date(iso)
  return new Date(d.getTime()-d.getTimezoneOffset()*60000).toISOString().slice(0,16)
}
export function Audit({data,busy,button,perform}){
  const {ticket,audit:a}=data
  const [draft,setDraft]=useState(false)
  const [saving,save]=useState(false)
  const [status,choose]=useState(a.filter.outcome||'all')
  const run=(op,extra)=>perform(op,{ticket,...extra})
  const filtered=Object.keys(a.filter).length>0
  const event=row=>h('div',{className:'hv-audit-event',key:row.id},
    h('strong',null,row.action),row.outcome!=='success' && h('small',null,outcome(row.outcome)),
    h('div',{className:'hv-space-email'},[row.actor,...row.details].filter(Boolean).join(' · ')),
    h('time',{dateTime:row.createdAt},new Date(row.createdAt).toLocaleString(language())))
  const form=h('form',{autoComplete:'off',className:'hv-space-review',onSubmit:e=>{
    e.preventDefault()
    const filter={}
    for(const [key,raw] of new FormData(e.currentTarget)){
      if(raw.trim())filter[key]=['from','to'].includes(key)?new Date(raw).toISOString():raw.trim()
    }
    if(status!=='all')filter.outcome=status
    if(!busy)void run('filterAudit',{filter})
  }},
    h('div',{className:'hv-vault-grid'},Object.entries(fields()).map(([key,label])=>{
      if(!a.manage && key==='actorId')return null
      const time=['from','to'].includes(key)
      const value=a.filter[key]||''
      return h('label',{className:'hv-vault-field',key},label,h('input',{className:'bt-input',name:key,
        type:time?'datetime-local':'text',disabled:busy,maxLength:key==='actorLabel'?200:128,
        defaultValue:time && value?local(value):value}))
    })),
    h(SelectMenu,{variant:'compact',value:status,onChange:choose,disabled:busy,'aria-label':l('Outcome','结果'),
      options:['all','success','failure','denied'].map(value=>({value,label:outcome(value)||l('All outcomes','全部结果')}))}),
    controls(button(l('Cancel','取消'),()=>{setDraft(false);choose(a.filter.outcome||'all')},busy),
      button(l('Apply filters','应用筛选'),null,busy,true)))
  return h('section',{className:'hv-audit'},
    h('h3',null,l('Audit log · ','审计记录 · '),h('bdi',null,a.name)),
    h('p',null,a.manage?l('Organization events, newest first','全组织记录，最新在前'):l('Your events only','仅本人记录')),
    filtered && h('p',null,Object.entries(a.filter).map(([k,v])=>(fields()[k]||l('Outcome','结果'))+' · '+v).join(' / ')),
    saving?h('div',{className:'hv-space-review'},
      h('p',null,l('Save every matching event as JSON Lines. Includes identifiers, network details and metadata. The service records the export. Choose a new private file.',
        '将全部匹配记录保存为 JSON Lines，包含标识、网络信息和元数据。服务将记录本次导出。请选择新的私密文件。')),
      controls(button(l('Cancel','取消'),()=>save(false),busy),button(l('Choose file','选择文件'),()=>run('exportAudit'),busy,true))):
    draft?form:h('div',null,
      controls(button(l('Back to organization','返回组织'),()=>perform('organizations',{organizationId:a.organizationId}),busy),
        button(filtered?l('Edit filters','编辑筛选'):l('Filters','筛选'),()=>setDraft(true),busy),
        filtered && button(l('Clear filters','清空筛选'),()=>run('filterAudit',{filter:{}}),busy),
        button(l('Refresh','刷新'),()=>run('openAudit'),busy),
        button(l('Export','导出'),()=>save(true),busy)),
      a.notice && h('p',{role:'status'},a.notice==='saved'?l('Export saved','导出已保存'):l('Export canceled','已取消导出')),
      a.events.length?a.events.map(event):h('p',null,l('No matching events','没有匹配记录')),
      a.more && controls(button(l('Load more','加载更多'),()=>run('moreAudit'),busy))))
}
