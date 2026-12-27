import { createElement as h, useEffect, useRef, useState } from 'react'
import { language } from './i18n.js'

const l = (en, zh) => language().startsWith('zh') ? zh : en
const request = data => globalThis.dsBotApp.rakazo(data).catch(() => ({error:'disconnected'}))
function problem(code) {
  switch (code) {
    case '401': case '403': case 'key': return l('Check your API key and bot access.', '请检查密钥和机器人访问权限。')
    case '429': return l('Rate limit reached. Try again later.', '请求过多，请稍后重试。')
    case 'origin': return l('Use an HTTPS origin or HTTP loopback without a path.', '请填 HTTPS 站点或本机 HTTP 地址，不含路径。')
    case 'unknown': return l('Delivery uncertain. Check Rakazo before resending.', '发送结果未知，重发前请先在 Rakazo 确认。')
    case 'disconnected': return l('Reconnect with your key.', '请使用自己的密钥重新连接。')
    default: return l('Check the service and retry', '检查服务后重试') + ' (' + code + ')'
  }
}
export function Rakazo({visible, readOnly}) {
  const [session, connect] = useState(null)
  const [bot, pick] = useState(null)
  const [task, update] = useState(null)
  const [busy, working] = useState(false)
  const [error, report] = useState('')
  const [recent, saveRecent] = useState([])
  const [draft, edit] = useState('')
  const lock = useRef(false)
  const key = useRef(null)
  const epoch = useRef(0)
  function disconnect() {
    epoch.current++
    lock.current = false
    saveRecent([]); working(false); connect(null); pick(null); update(null); edit(''); report('')
    void request({op:'disconnect'})
  }
  useEffect(() => () => {
    epoch.current++
    if (globalThis.dsBotApp?.rakazo) void request({op:'disconnect'})
  }, [])
  useEffect(() => {
    if (!visible && key.current) key.current.value = ''
  }, [visible])
  useEffect(() => {
    if (task?.status !== 'working' || error) return
    const token = epoch.current
    let stale = false
    request({op:'watch', id:task.id, output:task.output}).then(result => {
      if (stale || epoch.current !== token) return
      if (result.error) report(problem(result.error))
      else update(result.task)
    })
    return () => { stale = true }
  }, [task,error])
  async function submit(data) {
    if (lock.current || readOnly) return
    lock.current = true
    const token = ++epoch.current
    working(true)
    const result = await request(data)
    if (token !== epoch.current) return
    lock.current = false
    working(false)
    report(result.error ? problem(result.error) : '')
    if (result.bots) connect(result)
    if (result.task) {
      const next = result.task
      const owner = session.bots.find(b => b.id === next.bot_id) ?? bot
      if (!owner) return report(problem('id'))
      pick(owner)
      saveRecent(list => [{id:next.id,owner},...list.filter(t=>t.id !== next.id)].slice(0,12))
      update(next)
      if (data.input) edit('')
    }
  }
  const btn = (text,fn,props={}) => h('button',{type:'button', onClick:fn, ...props},text)
  const go = text => h('button',{className:'hv-go', disabled:busy || readOnly, type:'submit'},busy?'…':text)
  const states = { working:l('Working','执行中'), needs_input:l('Needs input','等你处理'),
    completed:l('Completed','已完成'), failed:l('Failed','失败'), cancelled:l('Cancelled','已取消') }
  return h('div',{className:'hv-cloud',hidden:!visible,onKeyDown:e=>e.stopPropagation()},
    !session ? h('form',{onSubmit:e=>{
      e.preventDefault()
      const fields = e.currentTarget.elements
      submit({op:'connect', origin:fields.origin.value.trim(), key:key.current.value.trim()})
      key.current.value=''
    }},
      h('strong',null,l('Connect to Rakazo','连接 Rakazo')),
      h('label',null,l('Server','服务地址'),h('input',{name:'origin',type:'url',required:true,defaultValue:'https://app.rakazo.com'})),
      h('label',null,l('Your API key','你的 API 密钥'),h('input',{ref:key,type:'password',autoComplete:'off',required:true,maxLength:4096})),
      h('small',null,l('Use a trusted server. Your key works across spaces and stays in this window session.', '密钥可访问多个空间，仅在本窗口会话使用。请核对服务地址。')),
      go(l('Connect','连接'))) : [
        h('small',{key:'server'},session.origin),
        btn(l('Open workspace ↗','打开工作空间 ↗'),()=>submit({op:'workspace'}),{key:'space',disabled:busy||readOnly}),
        bot ? h('form',{key:'composer',onSubmit:e=>{
          e.preventDefault()
          if (draft.trim()) submit(task ? {op:'reply',id:task.id,input:draft} : {op:'create',bot:bot.id,input:draft})
        }},
          h('strong',null,bot.name),h('small',null,bot.space),
          task && h('output',{'aria-live':'polite'},
            h('span',{className:'hv-status','data-status':task.status},states[task.status]),
            h('small',null,task.id),task.output,
            task.question && h('strong',null,task.question),task.error && h('span',{className:'bt-error'},task.error),
            task.status==='needs_input' && !task.question && h('small',null,l('Review approvals in Rakazo.', '请在 Rakazo 中处理审批。'))),
          task && btn(l('Refresh','刷新'),()=>submit({op:'read',id:task.id}),{disabled:busy}),
          h('textarea',{value:draft,required:true,disabled:busy || readOnly,maxLength:64000,
            placeholder:l('Send only this text to Rakazo','仅发送这里填写的内容'),onChange:e=>edit(e.target.value)}),
          go(task ? l('Follow up','追问') : l('Start task','派发任务')),
          btn(l('Back to bots','返回机器人列表'),()=>{epoch.current++;pick(null);update(null);edit('');report('')},{disabled:busy}))
        : h('div',{key:'bots',className:'hv-bots'},
            h('strong',null,l('Bots','机器人')),
            session.bots.length ? session.bots.map(b=>btn([b.name,h('small',{key:b.id},b.space)],()=>{pick(b);report('')},{key:b.id,disabled:busy})) : l('No bots','没有可用机器人'),
            recent.length>0 && h('strong',null,l('Recent tasks','最近任务')),
            recent.map(item=>btn([item.owner.name,h('small',{key:item.id},item.id)],()=>submit({op:'read',id:item.id}),{key:'task-'+item.id,disabled:busy})),
            h('form',{onSubmit:e=>{
              e.preventDefault()
              submit({op:'read',id:e.currentTarget.elements.taskId.value.trim()})
            }},h('input',{name:'taskId',required:true,placeholder:l('Task ID','任务 ID')}),
              go(l('Resume task','恢复任务')))),
        btn(l('Disconnect','断开连接'),disconnect,{key:'off'})
      ],
    error && h('div',{className:'bt-error',role:'alert'},error))
}
