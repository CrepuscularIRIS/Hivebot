import {createElement as h,useEffect,useState,useRef,useId} from 'react'
import {call} from './api.js'
import {language,mdLabels,t} from './i18n.js'
import {MarkdownText} from './dsh-primitives.js'
import {ChevronRightIcon,ListCheckIcon,ChevronLeftIcon} from './icons.js'
import {SettingRow,SettingSection} from './ui/controls.js'
import {useSchedules} from './schedules.js'
import {Collapse} from './ui/popover.js'

const zh=()=>language().startsWith('zh')
const l=(en,cn)=>zh()?cn:en
const button=(name,onClick)=>h('button',{type:'button',className:'bt-soft bt-soft-sm',onClick},name)
const apps=list=>list.map(k=>({github:'GitHub',gmail:'Gmail',googlecalendar:l('Google Calendar','Google 日历')})[k]??k).join(' · ')
const skillText=row=>(row.reuse?l('Reuse skill','复用技能'):l('Add skill','添加技能'))+' · '+row.skill
const when=row=>({
  'morning-briefing':l('Weekdays at 07:30','工作日 07:30'),
  'inbox-triage':l('Weekdays at 08:00 and 15:00','工作日 08:00 和 15:00'),
  'pr-reviewer':l('Weekdays at 09:00','工作日 09:00'),
  'topic-watch':l('Mondays at 09:00','周一 09:00')
})[row.id]
function schedule(row){
  return h('div',{className:'bt-set-hint'},when(row)+' · '+l('Paused until you resume it','默认暂停，需手动开启'))
}
function preview(row,pick,back){
  const details=(name,content)=>h('details',null,h('summary',null,name),h('div',{className:'hv-t-text'},content))
  return h('div',{className:'hv-t-detail'},
    h('div',{className:'hv-t-top'},
      h('button',{type:'button',className:'bt-icon-btn','aria-label':l('All templates','全部模板'),onClick:back},h(ChevronLeftIcon)),
      h('strong',{role:'heading','aria-level':3},row.name),
      button(row.botId?t('Open'):l('Use template','使用模板'),()=>pick(row))),
    h('div',null,row.summary),
    schedule(row),
    row.apps.length?h('div',{className:'bt-set-hint'},l('Optional apps · ','可选应用 · ')+apps(row.apps)+l(' · Connect separately',' · 需另行连接')):null,
    details(t('Instructions'),row.preview),
    details(skillText(row),row.skillText),
    details(l('Scheduled prompt','定时任务内容'),row.routine.prompt+'\n'+row.routine.expression+' · '+Intl.DateTimeFormat().resolvedOptions().timeZone),
    h('div',{className:'bt-field-label'},l('Example output','输出示例')),
    h('div',{className:'hv-t-sample'},h(MarkdownText,{text:row.sample,labels:mdLabels(),variant:'compact'})))
}
export function TemplatePicker({template,browsing,browse,pick}){
  const [rows,list]=useState(null),[detail,show]=useState(null)
  const [retry,again]=useState(0)
  const prefix=useId(),livePick=useRef(0)
  useEffect(()=>()=>{++livePick.current},[browsing])
  async function choose(row){
    if(!row.botId){pick(row);return}
    const ticket=++livePick.current
    try{
      const refreshed=await call('bot-templates',{zh:zh()})
      if(ticket!==livePick.current)return
      const found=refreshed.find(entry=>entry.id===row.id)
      if(found?.botId===row.botId){pick(found);return}
      list(refreshed);show(found??null)
    }catch{
      if(ticket===livePick.current){show(null);list([])}
    }
  }
  useEffect(()=>{
    if(!browsing)return
    let live=true
    list(null);show(null)
    call('bot-templates',{zh:zh()}).then(items=>{if(live)list(items)},()=>{if(live)list([])})
    return ()=>{live=false}
  },[browsing,retry])
  const title=l('Bot templates','Bot 模板')
  return h('div',{className:'hv-templates'},
    h('div',{className:'hv-t-top'},
      h('button',{type:'button',className:'bt-soft bt-soft-sm bt-with-icon','aria-expanded':browsing,
        onClick:()=>browse(!browsing)},h(ListCheckIcon),title),
      template&&!browsing?button(l('Remove template','移除模板'),()=>pick(null)):null),
    h(Collapse,{open:browsing},h('div',{className:'hv-t-options bt-create-section'},
      !rows?h('div',{role:'status'},l('Loading…','正在加载…')):
      !rows.length?h('div',{role:'alert'},l('Could not load templates. ','无法加载模板。'),button(l('Retry','重试'),()=>again(retry+1))):
      detail?preview(detail,choose,()=>show(null)):
      [h('span',{key:'source',className:'bt-set-hint'},l('Built in · Rakazo','内置 · Rakazo')),
        ...rows.map(row=>h('button',{type:'button',className:'hv-t-option',key:row.id,'aria-label':row.name,'aria-describedby':prefix+row.id,onClick:()=>show(row)},
          h('span',null,h('strong',null,row.name),h('span',{id:prefix+row.id,className:'bt-set-hint'},row.summary),
            h('span',{className:'hv-t-example'},row.sample.split('\n').filter(s=>s.startsWith('**')).slice(1,4)
              .map(s=>s.split('**')[1]).join(' · '))),
          row.botId?h('span',{className:'bt-set-hint'},t('Open')):null,h(ChevronRightIcon)))])),
    template&&!browsing?h('div',{className:'hv-t-summary'},
      h('strong',null,template.name),h('div',{className:'bt-set-hint'},skillText(template)),schedule(template),
      h('div',{className:'bt-set-hint'},l('Edit the label and instructions after creation.','创建后可编辑标签和说明。'))):null)
}

export function TemplateSetup({bot,actions}){
  const {apps:links,skill,taskId}=bot.hiveTemplate
  const view=useSchedules(actions)
  const task=view?.tasks?.find(item=>item.id===taskId&&item.botId===bot.id)
  const info=!taskId?l('Task removed','任务已删除'):!task?l('Check the task list','请查看任务列表'):
    task.starting?l('Start interrupted. Check for an existing task.','开启中断，请检查已有任务。'):
    task.title+' · '+(task.status==='active'?l('Active','已开启'):task.status==='paused'?t('Paused'):t('Finished'))
  const ready=bot.capabilities?.includes(skill)
  return h(SettingSection,{title:l('Template setup','模板设置'),className:'hv-t-setup'},
    h(SettingRow,{label:skill,hint:ready?l('Skill attached','已添加技能'):l('Check skill assignment','请检查技能分配')},
      button(t('Tools'),()=>actions.openSettings('capabilities'))),
    links.length?h(SettingRow,{label:apps(links),hint:l('Optional. Review your connections.','可选，请检查应用连接。')},
      button(t('Connect'),()=>actions.openSettings('connectors'))):null,
    h(SettingRow,{label:t('Scheduled tasks'),hint:info},
      button(l('Review tasks','查看任务'),()=>actions.openSettings('schedules','bot:'+bot.id))))
}
