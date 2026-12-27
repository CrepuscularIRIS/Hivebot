import {createElement as h,useState} from 'react'
import {call} from './api.js'
import {language,t} from './i18n.js'
import {SelectMenu} from './select-menu.js'
import {mcpToolAccess} from './upstream/tool-access.mjs'

const l=(en,cn)=>language().startsWith('zh')?cn:en
const soft=(name,onClick,disabled=false,props={})=>h('button',{type:'button',className:'bt-soft bt-soft-sm',disabled,onClick,...props},name)
const hint=text=>h('span',{className:'bt-set-hint'},text)
const mode=(bot,item)=>item.hiveLimits?.[bot.id]?'selected':bot.capabilities?.includes(item.name)?'always':
  bot.packs?.includes(item.name)?'catalog':'off'
function state(bot,item){
  const raw=mode(bot,item)
  return raw==='selected'?l('Selected','已选择')+' · '+item.hiveLimits[bot.id].length:
    t(raw==='always'?'Always on':raw==='catalog'?'In catalog':'Off')
}
export function restricted(item,grants,status){
  return h('div',{key:item.name,className:'bt-set-row bt-bs-row bt-bs-stack'},
    h('span',{className:'bt-set-copy'},h('span',{className:'bt-bs-label'},item.name),
      hint([l('Selected tools','已选工具'),status,grants.join(', ')].filter(Boolean).join(' · ')),
      hint(l('Manage in Shared capabilities.','前往共享能力管理。'))))
}
export function ServerTools({item,roster,actions,trigger,disabled,expanded,open}){
  const bots=roster.bots.filter(bot=>!bot.hiveArchive)
  const [id,pick]=useState('')
  if(trigger)return soft(l('Tools & access','工具与权限'),()=>open(!expanded),disabled,{'aria-expanded':expanded})
  const bot=bots.find(b=>b.id===id)??bots[0]
  if(!bot)return null
  const choices=bots.map(b=>({value:b.id,label:b.name+' · '+state(b,item)}))
  return h('div',{className:'hv-server'},
    h('div',{className:'hv-server-row'},
      h('span',{className:'bt-bs-label'},l('Access by Bot','按 Bot 分配')),
      h(SelectMenu,{className:'bt-task-bot','aria-label':l('Bot access','Bot 权限'),value:bot.id,options:choices,onChange:pick})),
    h(Access,{key:bot.id+':'+mode(bot,item),bot,item,disabled,actions,roster}))
}
export function Access({bot,item,disabled,actions,roster,card}){
  const [result,setResult]=useState(null)
  const [busy,wait]=useState(false)
  const [draft,change]=useState()
  const [problem,report]=useState('')
  const [search,filter]=useState('')
  const base={card,name:item.name,revision:item.updatedAt,botId:bot.id,mode:mode(bot,item)}
  const existing=item.hiveLimits?.[bot.id]??[]
  const {choices,edit,toggle}=mcpToolAccess({slug:item.name,revision:item.updatedAt,organizationTools:existing},result?.tools??[],draft)
  const attach=base.mode==='always'||base.mode==='catalog'
  const packed=roster.capabilities.some(p=>p.kind==='pack'&&p.items?.includes(item.name))
  const errors={
    approval:l('Allow this command before testing.','请先允许此命令，再测试。'),
    address:l('Use HTTPS or local loopback HTTP.','请使用 HTTPS 或本机回环 HTTP。'),
    connect:l('Could not connect. Check the command, address and credentials.','连接失败，请检查命令、地址和凭据。'),
    list:l('Connected, but the tools could not be listed. Retry.','已连接，但未能列出工具，请重试。'),
    close:l('Could not confirm shutdown. Check the server before retrying.','无法确认服务已关闭，请检查后重试。'),
    busy:l('Another test is running.','正在进行另一项测试。'),
    config:l('Check server settings and this Bot’s secret access.','请检查服务配置和该 Bot 的密钥权限。')
  }
  async function run(probe){
    wait(true);report('')
    try{
      if(probe){
        const found=await call('hive-mcp',{...base,op:'probe'})
        change(undefined);filter('')
        setResult(found.ok?found:null)
        if(!found.ok)report(errors[found.stage]??errors.config)
      }else await actions.saveServerTools({...base,op:'select',token:result?.token,tools:edit.names})
    }catch{report(l('Check access and test again.','请检查权限并重新测试。'))}
    finally{wait(false)}
  }
  const unchanged=existing.length===edit.names.length&&existing.every(raw=>edit.names.includes(raw))
  const locked=disabled||busy
  const list=choices.filter(c=>(c.label+' '+c.name).toLowerCase().includes(search.trim().toLowerCase()))
  return h('div',{className:'hv-server-content'},
    h('div',{className:'hv-server-row'},
      hint(item.transport==='stdio'?l('Runs this command to list tools. It may start more than once.','将运行本地命令读取工具列表，可能启动多次。'):
        l('Tests the server using this Bot’s access.','使用该 Bot 的权限测试连接。')),
      soft(busy?t('Connecting…'):l('Test connection','测试连接'),()=>run(true),locked||!item.approved)),
    !item.approved&&hint(errors.approval),
    packed&&hint(l('Remove the server from packs before granting individual tools.','请先从能力包移除此服务，再按工具授权。')),
    item.hiveLimits&&hint(l('Revoke all selections before changing the connection.','更改连接配置前，请先撤销各 Bot 的工具选择。')),
    problem&&h('div',{className:'bt-error',role:'alert'},problem),
    result&&h('div',{role:'status',className:'bt-set-hint'},l('Connected','连接成功')+' · '+result.ms+' ms · '+
      result.tools.length+l(' tools',' 个工具')+(result.truncated?l(' · Partial list',' · 仅显示部分工具'):'')),
    choices.length>5&&h('input',{type:'search',className:'bt-input',value:search,placeholder:l('Find a tool','搜索工具'),
      'aria-label':l('Find a tool','搜索工具'),onChange:e=>filter(e.target.value)}),
    choices.length>0&&h('div',{className:'hv-server-tools'},list.map(c=>{
      const available=result?.tools.find(row=>row.name===c.name)
      return h('label',{key:c.name,className:'bt-set-row'},
        h('input',{type:'checkbox',checked:c.checked,'aria-label':c.name,disabled:locked||(!c.checked&&(packed||!available?.selectable)),
          onChange:()=>change(toggle(c.name))}),
        h('span',{className:'bt-set-copy'},h('span',{className:'bt-bs-label'},c.label),
          hint(c.name+(!available?l(' · Saved',' · 已保存'):!available.selectable?l(' · Name cannot be matched exactly',' · 名称无法精确匹配'):''))))
    })),
    (choices.length>0||attach)&&h('div',{className:'hv-server-row'},
      hint(card?l('Continue the chat if idle.','空闲时自动继续对话。'):l('Applies to ','仅应用于 ')+bot.name+' · '+state(bot,item)),
      soft(card?l('Connect selected tools','连接所选工具'):edit.names.length?l('Save selection','保存选择'):l('Remove access','撤销授权'),()=>run(false),
        locked||(unchanged&&!attach)||edit.names.length>500,{className:'bt-send bt-soft-sm'})))
}
