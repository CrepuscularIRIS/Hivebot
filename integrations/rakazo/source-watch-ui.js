import {createElement as h,Fragment,useState} from 'react'
import {language} from './i18n.js'
import {Segmented} from './motion.js'
import {SelectMenu} from './select-menu.js'
const l=(en,zh)=>language().startsWith('zh')?zh:en
export const outputTitle=()=>l('Output watch','输出监听')
const commandLabel=()=>l('Command','命令')
const toolLabel=()=>l('Read-only tool','只读工具')
const parse=text=>{
  try{
    const v=JSON.parse(text)
    return v&&typeof v==='object'&&!Array.isArray(v)?v:null
  }catch{return null}
}
const menu=(label,value,options,onChange)=>h('div',{className:'hv-event-field'},h('span',null,label),
  h(SelectMenu,{variant:'compact','aria-label':label,value,onChange,options:[{value:'',label:l('Choose…','请选择…')},...options]}))
const area=(label,value,update,placeholder)=>h('label',{className:'hv-event-field'},label,
  h('textarea',{className:'bt-input',value,onChange:e=>update(e.target.value),spellCheck:false,dir:'ltr',placeholder}))

export function useOutput(run,fail){
  const [kind,mode]=useState('command'),[command,script]=useState('')
  const [servers,list]=useState(null),[serverId,server]=useState(''),[tools,catalog]=useState(null),[tool,pick]=useState('')
  const [args,params]=useState('{}'),[condition,setCondition]=useState('')
  const [zone,timezone]=useState(Intl.DateTimeFormat().resolvedOptions().timeZone||'UTC')
  const discover=()=>run('output-servers',{},r=>list(r.servers))
  const load=id=>run('output-list',{serverId:id},r=>catalog(r.tools))
  const select=id=>{
    server(id);pick('');params('{}');catalog(null)
    if(id)void load(id)
  }
  const edit=event=>{
    mode(event.kind);script(event.command??'');server(event.serverId??'')
    pick(event.tool??'');params(JSON.stringify(event.args??{}));setCondition(event.filter?JSON.stringify(event.filter):'')
    if(event.zone)timezone(event.zone)
    if(event.kind==='tool'){
      void run('output-servers',{},r=>list(r.servers)).then(()=>load(event.serverId))
    }
  }
  const row=tools?.find(item=>item.name===tool)
  const useTool=kind==='tool'
  const config=(track,everyMinutes)=>{
    const filter=condition.trim()?parse(condition):undefined
    if(filter===null||filter&&!track.length)return null
    if(useTool?(!row||!parse(args)||!zone):!command.trim())return null
    return {kind,everyMinutes,...(useTool?{serverId,tool,args:parse(args),zone}:{command}),
      ...(track.length?{track}:{}),...(filter?{filter}:{})}
  }
  const controls=({input,track,fields,minutes,interval,busy})=>h('fieldset',{disabled:busy},
    h(Segmented,{label:l('Source','来源'),value:kind},[['command',commandLabel()],['tool',toolLabel()]].map(([key,label])=>
      h('button',{key,type:'button','aria-pressed':key===kind,onClick:()=>{
        fail('');mode(key)
        if(key==='tool'&&!servers)void discover()
      }},label))),
    useTool?h(Fragment,null,
      menu(l('Plugin','插件'),serverId,(servers??[]).map(s=>({label:s.name,value:s.id})),select),
      servers?.length===0?h('small',null,l('Enable a trusted HTTP MCP plugin for this bot first.','请先为此 Bot 启用可信的 HTTP MCP 插件。')):null,
      serverId?menu(l('Tool','工具'),tool,(tools??[]).map(item=>({label:item.name,value:item.name})),pick):null,
      serverId&&tools?.length===0?h('small',null,l('No approved read-only tools. Check access.','没有可用的只读工具，请核对权限。')):null,
      row?area(l('Arguments (JSON)','参数 (JSON)'),args,params,'{}'):null,
      row?h('small',null,l('Fields: ','字段：'),row.fields.join(', ')||'—',l('. Dates support {{today}}.','。日期支持 {{today}}。')):null,
      row?input(l('Time zone','时区'),zone,timezone,{placeholder:'UTC'}):null):
      area(commandLabel(),command,script,'cat reports/status.json'),
    input(l('JSON fields','JSON 字段'),track,fields,{maxLength:510,placeholder:'id, status'}),
    track.trim()?area(l('Match (JSON)','匹配 (JSON)'),condition,setCondition,'{"where":{"status":["ready"]}}'):null,
    input(l('Check every (minutes)','检查间隔（分钟）'),minutes,interval,{type:'number',min:5,max:1440,step:1}),
    h('small',null,l('Leave fields blank for all output. Otherwise list the ID first, then up to four fields. Do not include secrets.',
      '字段留空比较全部输出。否则先填标识，再填最多四个字段。请勿输入密钥。')))
  return {edit,config,controls,clear:()=>setCondition('')}
}
export function outputSummary(event,label){
  return h('div',{className:'hv-watch-detail'},
    h('strong',null,event.kind==='command'?commandLabel():toolLabel(),' · ',label,' · ',l('Every ','每 '),event.everyMinutes,l(' min',' 分钟')),
    h('code',{dir:'ltr'},event.command??(event.tool+' '+JSON.stringify(event.args)+' · '+event.zone)),
    event.track?h('small',null,l('JSON fields: ','JSON 字段：'),event.track.join(', ')):null,
    event.filter?h('code',null,JSON.stringify(event.filter)):null)
}
export function disclosure(event){
  return h(Fragment,null,
    h('p',null,event.kind==='command'?l('Run this shell command now and at every check in the read-only bot folder, without network access.',
      '现在及每次检查时执行此 Shell 命令。Bot 工作目录只读，无法联网。'):
      l('Call this tool now and at each check. Only use trusted plugins.','现在及每次检查时调用此工具。请仅使用可信插件。')),
    h('small',null,l('The first result sets the baseline. Later changes send output or matching item names to the model. Pause to stop.',
      '首次只记录现状。后续发生变化时，输出或匹配项名称将发送给模型。暂停即可停止。')))
}
export const outputMessage=key=>({
  'output-input':l('Check the command, fields, arguments and condition.','请核对命令、字段、参数和条件。'),
  'output-time':l('The check timed out. Shorten the command.','检查超时，请简化命令。'),
  'output-size':l('Limit the output to 1 MiB.','请将输出限制在 1 MiB 以内。'),
  'output-command':l('Command failed. Check the path, exit status and read-only environment.','命令失败，请核对路径、退出状态和只读环境。'),
  'output-data':l('Check the JSON output or clear the tracked fields.','请核对 JSON 输出，或清空跟踪字段。'),
  'output-changed':l('The approved tool changed or is unavailable. Review it again.','已授权工具变更或不可用，请重新确认。'),
  'output-policy':l('Check the bot’s permissions and approval policy.','请核对 Bot 权限和审批策略。'),
  'output-retry':l('Tool unavailable. One retry at the next check.','工具暂不可用，下次检查会重试一次。'),
  'output-call':l('Tool failed. Review access and arguments.','工具调用失败，请核对权限和参数。'),
  'folder-changed':l('The working folder changed. Review it again.','工作目录有变更，请重新确认。'),
  'file-access':l('Check the bot folder and Linux sandbox.','请核对工作目录与 Linux 沙箱。'),
  permission:l('Check plugin access for this bot.','请核对当前 Bot 的插件权限。'),
  offline:l('Check the server connection.','请检查服务连接。')
})[key]
