import {createElement as h,useState} from 'react'
import {call} from './api.js'
import {language} from './i18n.js'
import {SelectMenu} from './select-menu.js'
import {Access} from './tool-server.js'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const hint=(text,props)=>h('div',{className:'bt-set-hint',...props},text)
export function approvalId(block){
  if(block?.name!=='attach_capability'||block.isError||block.kind!=='tool-result'||!block.callId)return
  const text=block.content?.find?.(part=>part.type==='text')?.text
  return /^MCP request ([0-9a-f-]{36})\./.exec(text)?.[1]
}

export function ToolApproval({block,sessionId,useRoster,actions,readOnly}){
  const items=useRoster(r=>r.capabilities)
  const bots=useRoster(r=>r.bots)
  const id=approvalId(block)
  const item=items?.find(i=>i.hiveCards?.some(c=>c.id===id))
  const card=item?.hiveCards.find(c=>c.id===id&&c.session===sessionId&&c.call===block.callId)
  const bot=card&&bots?.find(b=>b.id===card.botId&&!b.hiveArchive)
  const [busy,wait]=useState(false)
  const [problem,report]=useState('')
  const [expanded,open]=useState(false)
  const [paused,pause]=useState(false)
  if(!bot)return hint(l('This connection request is no longer available.','这项连接请求已失效。'),{className:'hv-approval bt-set-hint'})
  const assigned=bot.capabilities?.includes(item.name)||bot.packs?.includes(item.name)||item.hiveLimits?.[bot.id]
  const dismissed=card.status==='dismissed'&&!assigned
  const connected=!!assigned
  const locked=readOnly||busy
  const ref={id,call:block.callId,session:sessionId}
  async function saveServerTools(body){
    wait(true);report('')
    try{
      const result=await (actions?.saveServerTools?actions.saveServerTools(body):call('hive-mcp',body))
      pause(result?.resumed===false)
    }catch{report(l('Access changed. Reopen the chat to check.','权限有变化，请重新打开对话核对。'))}
    finally{wait(false)}
  }
  let source=l('Local command','本地命令')
  if(item.transport==='streamable-http'){
    try{source=new URL(item.url).origin}catch{source='HTTP'}
  }
  return h('section',{className:'bt-set-card hv-approval',role:'group','aria-label':l('Tool request','工具请求')},
    h('div',{className:'hv-server-row'},
      h('strong',null,item.name),h('span',{className:'bt-tag'},'MCP')),
    hint(bot.name+' · '+source),
    connected&&paused&&hint(l('The chat did not resume automatically. Send a message to continue.','对话没有自动继续。发送消息即可继续。')),
    connected?hint(l('Connected','已连接')+(Array.isArray(assigned)?' · '+assigned.join(', '):''),{role:'status'}):
    dismissed?hint(l('Dismissed. Reconnect in Shared capabilities.','已忽略，可在共享能力中重新连接。'),{role:'status'}):
    h('div',{className:'hv-server-content'},
      hint(l('Choose which tools this Bot may use.','请选择允许这个 Bot 使用的工具。')),
      h('div',{className:'hv-server-row'},
        h('button',{type:'button',className:'bt-soft bt-soft-sm',disabled:locked,
          onClick:()=>saveServerTools({card:ref,op:'dismiss',mode:'off',revision:item.updatedAt,botId:bot.id,name:item.name})},l('Not now','暂不连接')),
        h('button',{type:'button',className:'bt-soft bt-soft-sm','aria-expanded':expanded,
          disabled:locked,onClick:()=>open(!expanded)},expanded?l('Collapse','收起'):l('Review tools','查看工具'))),
      expanded&&h(Access,{key:item.updatedAt,bot,item,disabled:locked,actions:{saveServerTools},roster:{capabilities:items},card:ref}),
      problem&&hint(problem,{role:'alert'})))
}

export function Assignments({roster,items}){
  const [id,pick]=useState('')
  const bots=roster.bots.filter(b=>!b.hiveArchive)
  const servers=items.filter(i=>i.kind==='mcp'&&!i.builtin)
  if(!servers.length)return null
  const rows=[]
  for(const bot of bots)for(const item of servers){
    if(id&&bot.id!==id)continue
    const via=(names=[])=>names.some(name=>name===item.name||items.some(p=>p.name===name&&p.kind==='pack'&&p.items?.includes(item.name)))
    const tools=item.hiveLimits?.[bot.id]
    const text=tools?tools.join(', '):via(bot.capabilities)?l('Always on','始终开启'):via(bot.packs)?l('In catalog','在目录中'):null
    if(text)rows.push(h('div',{key:bot.id+':'+item.name,className:'bt-set-row'},
      h('span',{className:'bt-set-copy'},h('span',{className:'bt-bs-label'},bot.name+' · '+item.name),hint(text))))
  }
  return h('details',{className:'bt-set-card hv-grants'},
    h('summary',null,l('Tool access by Bot','按 Bot 查看工具权限')),
    h('div',{className:'bt-set-row'},
      hint(l('Shared MCP servers','共享 MCP 服务')),
      h(SelectMenu,{className:'bt-task-bot','aria-label':l('Filter by Bot','筛选 Bot'),value:id,onChange:pick,
        options:[{value:'',label:l('All Bots','全部 Bot')},...bots.map(b=>({value:b.id,label:b.name}))]})),
    rows.length?rows:hint(l('No tools assigned','还未分配工具')))
}
