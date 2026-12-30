import {createElement as h} from 'react'
import {language} from './i18n.js'
import {ArrowUpRightIcon} from './icons.js'
import {summarize} from './work-summary.mjs'

const label=(en,zh)=>language().startsWith('zh') ? zh : en
const labels={done:['done','完成'],active:['active','进行中'],attention:['to check','需关注'],stopped:['stopped','停止']}

export function WorkSummary({entries,roster,jump}) {
  const {counts,results}=summarize(entries)
  const groups=Object.entries(counts).filter(([,value])=>value)
  const latest=results[0]
  const owner=roster.byId[latest?.botId]?.name
  return h('div',{className:'hv-work-summary'},
    h('div',{className:'hv-work-heading'},
      h('strong',null,label('Recent delegations','近期派工')),
      h('span',null,label('Results','可查看结果'),' ',results.length)),
    h('div',{className:'hv-work-bar','aria-hidden':true},
      groups.map(([key,n])=>h('span',{key,'data-kind':key,style:{flexGrow:n}}))),
    h('div',{className:'hv-work-counts',role:'status','aria-atomic':true},
      groups.map(([key,n])=>h('span',{key,'data-kind':key},n,' ',label(...labels[key])))),
    latest && h('button',{type:'button',className:'hv-work-open',onClick:()=>jump(latest.resultSeq)},
      h('span',null,label('Latest result','最新结果'),owner?' · '+owner:''),
      h(ArrowUpRightIcon,{size:15})))
}
