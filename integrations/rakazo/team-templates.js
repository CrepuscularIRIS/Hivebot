// Native team-service settings. Never render template Markdown as HTML or run it.
import {createElement as h,useState} from 'react'
import {SelectMenu} from './ui/controls.js'
import {language} from './i18n.js'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const labels=()=>({
  catalog:l('Templates','模板库'),mine:l('My bots','我的 Bot'),archived:l('Archived','已归档'),
  pending:l('Pending','待审核'),approved:l('Approved','已通过'),rejected:l('Rejected','已拒绝'),
  publish:l('Submit for review','提交审核'),withdraw:l('Stop sharing','停止分享'),
  approve:l('Approve','通过审核'),reject:l('Reject','拒绝'),install:l('Create bot','创建 Bot'),
})
export function templateError(code){
  return ({
    tplAccess:l('Check space access, ownership and server permissions.','请核对空间权限、Bot 归属和服务管理员身份。'),
    tplChanged:l('This template or its status changed. Reopen it before continuing.','模板内容或状态已变化，请重新打开核对。'),
    tplSensitive:l('Possible personal information or credentials. Remove them at the source before sharing.','可能包含个人信息或凭据。请先从来源中移除。'),
    tplMismatch:l('The preview does not match the server draft. Sharing is disabled until they match.','预览与服务端草稿不一致，暂不能分享。'),
    tplMissing:l('Add a name and instructions to this bot first.','请先在服务端填写 Bot 名称和指令。'),
    tplRejected:l('The server rejected these details. Check for personal data or missing fields.','服务端拒绝了这些内容，请检查隐私信息和必填项。'),
    tplInput:l('Check the length and contents of the fields.','请检查输入内容及长度。'),
    tplRead:l('Could not verify the template. Refresh to try again.','无法核实模板，请刷新重试。'),
    tplLimit:l('Too many requests. Try again later.','操作过于频繁，请稍后再试。'),
    tplUnknown:l('Result uncertain. Check this server before trying again.','操作结果未确认，请先回到服务端核对，再决定是否重试。'),
  })[code]
}
const controls=(...children)=>h('div',{className:'hv-team-controls'},...children)
const content=t=>h('div',{className:'hv-tpl-content'},
  h('h3',null,t.name),t.summary && h('p',null,t.summary),
  t.description && h('div',null,t.description),
  h('h3',null,l('Instructions','指令')),h('div',null,t.instructions),
  t.sample && h('details',null,h('summary',null,l('Example','示例')),t.sample),
  t.apps?.length>0 && h('p',null,l('Suggested apps · ','建议连接 · '),t.apps.join(', ')),
  h('h3',null,l('Skills','技能'),' · ',t.skills.length),
  t.skills.map((s,i)=>h('details',{key:i},h('summary',null,s.name),h('p',null,s.description),s.body)),
  h('h3',null,l('Paused routines','暂停的定时任务'),' · ',t.routines.length),
  t.routines.map((r,i)=>h('details',{key:i},h('summary',null,r.name),h('p',null,r.crons.join(' · ')),r.prompt)))
export function ServerTemplates({data,perform,busy,button}){
  const [query,search]=useState('')
  const a=data?.library
  const run=(mode,fields={})=>perform('templates',{mode,ticket:data?.ticket,...fields})
  const open=(tab=a?.tab,spaceId=a?.space)=>run('open',{spaceId,tab})
  const refresh=()=>button(l('Refresh','刷新'),()=>open(),busy)
  if(!a)return busy?null:controls(refresh())
  const {tab,items,review,detail:d,notice}=a
  const name=labels()
  const selected=a.choices.find(o=>o.value===a.space)
  const picker=h(SelectMenu,{className:'hv-space-picker',variant:'compact',value:a.space,options:a.choices,
    disabled:busy,'aria-label':l('Template space','模板空间'),onChange:id=>open('catalog',id)})
  const heading=h('h3',null,selected.label,' · ',name[tab])
  const back=()=>button(l('Back to list','返回列表'),()=>open(),busy)
  if(notice)return h('section',null,heading,h('div',{className:'hv-space-review',role:'status'},({
    publish:l('Sent for review','已提交审核'),withdraw:l('Sharing stopped','已停止分享'),
    approve:l('Listed on this server','已在此服务上架'),reject:l('Request rejected or listing removed','已拒绝申请或下架'),
    install:l('Bot created on this server. Routines are paused.','已在此服务创建 Bot。定时任务保持暂停。'),
    existing:l('Already created. No duplicate bot.','已存在，没有重复创建。'),
  })[notice]),controls(back()))
  if(items){
    const filtered=items.filter(item=>(!query || [item.name,item.summary].some(v=>v?.toLowerCase().includes(query.toLowerCase()))))
    return h('section',{className:'hv-template-library'},controls(picker,refresh()),
      h('div',{className:'hv-team-controls hv-org-tabs'},
        ['catalog','mine','archived',...(a.admin?['pending','approved','rejected']:[])].map(t=>
          h('button',{key:t,type:'button',disabled:busy,className:'bt-soft bt-soft-sm',
            'aria-pressed':tab===t,onClick:()=>open(t)},name[t]))),
      a.admin && ['pending','approved','rejected'].includes(tab) && h('p',null,l('Server-wide reviews','整个服务的审核记录')),
      h('input',{className:'bt-input',type:'search',value:query,onChange:e=>search(e.target.value),
        'aria-label':l('Filter templates','筛选模板'),placeholder:l('Filter by name or summary','按名称或简介筛选')}),
      !filtered.length && h('p',null,l('No matches','暂无匹配项')),
      filtered.map(item=>h('button',{key:item.token,disabled:busy,type:'button',className:'hv-tpl-row',onClick:()=>run('detail',{token:item.token})},
        h('strong',null,item.name||l('Name unavailable','名称不可显示')),
        h('span',null,item.summary),
        h('small',null,tab==='catalog'?[(item.community?l('Community','社区'):l('Built in','内置')),'v'+item.version,
          item.used && l('Created','已创建')].filter(Boolean).join(' · '):item.date?new Date(item.date).toLocaleString(language()):l('Review sharing','查看分享')))))
  }
  const field=(action,key,label,max,initial='')=>h('form',{className:'hv-space-review',autoComplete:'off',onSubmit:e=>{
    e.preventDefault()
    const value=new FormData(e.currentTarget).get(key).trim()
    if(!busy && value)void run('review',{action,[key]:value})
  }},h('label',{className:'hv-vault-field'},label,h('input',{className:'bt-input',name:key,disabled:busy,required:true,maxLength:max,defaultValue:initial})),
    controls(button(action==='reject' && tab==='approved'?l('Take down','下架'):name[action],null,busy,true)))
  const publish=tab==='mine'||tab==='archived'
  return h('section',null,heading,
    d.status && h('p',null,name[d.status],d.reason?' · '+d.reason:''),
    d.listed && h('p',null,l('An approved version is listed while the bot is active.','Bot 未归档时，已通过的版本会继续展示。')),
    d.problem && h('p',{role:'alert'},templateError(d.problem)),
    d.content?content(d.content):h('h3',null,d.name),
    review?h('div',{className:'hv-space-review'},
      h('h3',null,name[review.action]),
      h('p',null,review.summary||review.name||review.reason),
      h('p',null,({
        publish:l('Admins can read this configuration. After approval anyone on this server can copy it.','管理员可查看上述配置。通过后，服务上的所有用户都能复制。'),
        withdraw:l('Withdraw all versions and requests. Existing copies stay.','撤回申请并下架所有版本。已创建的副本保留。'),
        approve:l('List this version for everyone on this server, replacing any previous listing.','向服务上的所有人发布此版本，替换旧版。'),
        reject:l('The creator can see this reason. An approved version selected here will be removed.','创建者可查看原因。如所选版本已上架，将被下架。'),
        install:l('Create in the selected server space. No greeting runs. Routines start paused.','在当前服务空间内创建。不会执行问候，定时任务保持暂停。'),
      })[review.action]),
      controls(button(l('Cancel','取消'),()=>open(),busy),button(l('Confirm','确认'),()=>run('apply'),busy,true))):
    h('div',null,
      tab==='mine' && !a.sharing && h('p',null,l('There is no server administrator to review templates.','此服务没有可审核模板的管理员。')),
      publish && d.content && h('p',null,l('Inspect the full text, including skills. Chats, files, memory, credentials and connections are excluded. Remove personal details from text.','请展开技能核对全文。不会附带聊天、文件、记忆、凭据或连接。文字中的隐私信息请先清除。')),
      publish && d.content && field('publish','summary',l('Summary','简介'),120,d.summary),
      tab==='catalog' && (d.used?h('p',null,l('Already created in this space','已在此空间创建')):d.content && field('install','name',l('Bot name','Bot 名称'),80,d.content.name)),
      ['pending','approved'].includes(tab) && field('reject','reason',l('Reason','原因'),1000),
      controls(back(),publish && d.canWithdraw && button(name.withdraw,()=>run('review',{action:'withdraw'}),busy),
        tab==='pending' && d.content && button(name.approve,()=>run('review',{action:'approve'}),busy,true))))
}
