import {createElement as h,useState,useRef} from 'react'
import {useSchedules} from './schedules.js'
import {SettingSection,SettingRow,SelectMenu} from './ui/controls.js'
import {call} from './api.js'
import {language,t} from './i18n.js'
import {ChevronLeftIcon} from './icons.js'

const l=(en,cn)=>language().startsWith('zh')?cn:en
const button=(title,onClick,disabled=false,primary=false)=>h('button',{type:'button',disabled,onClick,
  className:primary?'bt-send bt-create-go':'bt-soft bt-soft-sm'},title)
const hint=text=>h('div',{className:'bt-set-hint'},text)
const tick=(label,checked,onChange,disabled=false)=>h('input',{type:'checkbox','aria-label':label,checked,disabled,
  onChange:event=>onChange(event.target.checked)})
const source=()=>({grok:'Grok Bot',rakazo:'Rakazo',folder:'OpenClaw / Hermes',document:l('Other assistants','其他助手')})
async function readFiles(list,origin){
  if(!list.length||list.length>500||list.reduce((size,f)=>size+f.size,0)>4000000)throw Error()
  if(list.length===1&&/\.zip$/i.test(list[0].name)){
    const data=new Uint8Array(await list[0].arrayBuffer())
    let bytes=''
    for(let i=0;i<data.length;i+=8192)bytes+=String.fromCharCode(...data.subarray(i,i+8192))
    return {archive:btoa(bytes)}
  }
  const files=[]
  for(const file of list){
    const path=file.webkitRelativePath||file.name
    if(origin==='folder'?!/\.md$/i.test(path):!/\.(json|md|txt)$/i.test(path))continue
    files.push({path,content:await file.text()})
  }
  return {files}
}

export function ImportPicker({actions,back,onCreated,lock}){
  const [origin,choose]=useState('grok'),[text,edit]=useState(''),[plan,show]=useState(null)
  const [status,note]=useState(''),[busy,wait]=useState(false),[receipt,finish]=useState(null)
  const file=useRef(),folder=useRef()
  const change=next=>{choose(next);edit('');note('');show(null);finish(null)}
  const guard=async(run,message)=>{
    if(busy)return
    lock(true);wait(true);note('')
    try{await run()}catch{note(message)}finally{wait(false);lock(false)}
  }
  const copy=()=>guard(async()=>{
    await navigator.clipboard.writeText(await call('agent-import',{action:'prompt',origin}))
    note(l('Copied. Ask the source assistant, then paste its reply here.','已复制。向原助手提问，再把回复粘贴到这里。'))
  },l('Could not copy. Check clipboard access.','复制失败，请检查剪贴板权限。'))
  const preview=list=>guard(async()=>{
    const input=list?await readFiles(list,origin):{files:[{path:'reply.txt',content:text}]}
    const next=await call('agent-import',{action:'preview',origin,...input})
    show({...next,rows:next.rows.map(row=>({...row,checked:row.items.length>0}))})
  },l('No usable items. Check the source, export format and size (4 MB).','找不到可导入的内容。请检查来源、导出格式和大小（4 MB）。'))
  const selected=plan?.rows.filter(r=>r.checked)??[]
  const clash=new Set(selected.map(r=>r.name.trim().toLowerCase())).size!==selected.length
  const possible=g=>g.ready&&g.members.every(id=>selected.some(r=>r.id===id))
  const commit=()=>guard(async()=>{
    const result=await actions.importMembers({action:'commit',token:plan.token,
      selection:selected.map(r=>({id:r.id,name:r.name,items:r.items.filter(i=>i.checked).map(i=>i.id)})),
      groups:plan.groups.filter(g=>g.checked&&possible(g)).map(g=>g.id)})
    finish(result)
    if(result.failed)note(l('Stopped at ','停止于 ')+result.failed+l('. Check names and write access. Retry to continue.','。请检查重名和写入权限，再重试。'))
  },l('Could not confirm. Check the roster and preview again.','未能确认，请检查成员列表并重新预览。'))
  const picker=(ref,isFolder=false)=>h('input',{type:'file',hidden:true,ref,multiple:true,
    ...(isFolder?{webkitdirectory:''}:{accept:'.md,.txt,.zip,.json'}),
    onChange:e=>{const list=Array.from(e.target.files);e.target.value='';if(list.length)preview(list)}})
  const start=()=>h('div',{className:'bt-create-section'},
    h('div',{className:'hv-t-top'},h('span',{className:'bt-field-label'},l('From','来源')),
      h(SelectMenu,{value:origin,disabled:busy,'aria-label':l('From','来源'),onChange:change,
        options:Object.entries(source()).map(([value,label])=>({value,label}))})),
    origin!=='folder'?h('textarea',{className:'bt-input bt-input-area',value:text,rows:6,maxLength:4000000,
      'aria-label':l('Paste the reply','粘贴回复'),disabled:busy,onChange:e=>edit(e.target.value),
      placeholder:origin==='document'?l('Paste the Markdown reply','粘贴 Markdown 回复'):l('Paste exported JSON','粘贴导出的 JSON')}):
      hint(l('Select the agent folder or a ZIP. Only Markdown documents are read from a folder.','选择助手目录或 ZIP。目录中仅读取 Markdown 文档。')),
    picker(file),picker(folder,true),
    h('div',{className:'hv-import-line'},
      button(l('Choose files','选择文件'),()=>file.current.click(),busy),
      origin==='folder'?button(l('Choose folder','选择目录'),()=>folder.current.click(),busy):null,
      ['grok','document'].includes(origin)?button(l('Copy export prompt','复制导出提示词'),copy,busy):null),
    hint(l('Local review · 4 MB · 500 files. Remove secrets first. Models, connections and permissions are excluded.','仅在本机预览 · 4 MB · 500 个文件。请先移除密钥。不会导入模型、连接或权限。')),
    origin!=='folder'?button(l('Preview','预览'),()=>preview(),busy||!text.trim(),true):null)
  const kinds={instructions:t('Instructions'),memory:l('Private memory','私有记忆'),file:l('File · new folder','文件 · 新建目录'),
    skill:l('Shared skill','共享技能'),task:l('Paused task','暂停的任务')}
  const update=(item,patch)=>{Object.assign(item,patch);show({...plan})}
  const card=r=>h('div',{className:'bt-create-section',key:r.id},
    h('div',{className:'hv-import-line'},tick(r.name,r.checked,checked=>update(r,{checked}),busy||!r.items.length),
      h('input',{className:'bt-input',value:r.name,'aria-label':t('Name'),maxLength:40,disabled:busy||!r.checked,
        onChange:e=>update(r,{name:e.target.value})})),
    r.role?hint(r.role):null,
    r.checked?r.items.map(i=>h('div',{key:i.id,className:'hv-import-line'},
      tick(i.title,i.checked,checked=>update(i,{checked}),busy),
      h('details',null,h('summary',null,i.title==='Instructions'?kinds[i.kind]:kinds[i.kind]+' · '+i.title),h('pre',null,i.text)))):null,
    r.manual.length?hint(l('Connect separately · ','需另行连接 · ')+r.manual.join(', ')):null,
    r.skipped?hint(l('Unsupported or sensitive items skipped · ','已跳过不支持或敏感的项目 · ')+r.skipped):null)
  const review=()=>h('div',{className:'hv-import-list'},
    hint(source()[origin]+l(' · Expand each item to review. Only trust instructions and skills you understand.',' · 展开逐项核对，只导入你信任的指令和技能。')),
    plan.rows.map(card),
    plan.groups.map(g=>h('label',{key:g.id,className:'hv-import-line'},
      tick(g.name,!!g.checked&&possible(g),checked=>update(g,{checked}),busy||!possible(g)),
      l('Group · ','群聊 · ')+g.name+' · '+g.members.map(id=>plan.rows[Number(id)].name).join(', '),
      possible(g)?null:hint(l('Requires all members','需要全部成员')))),
    clash?hint(l('Use a different name for each Bot.','请给每个 Bot 使用不同的名称。')):null,
    button(l('Import','导入')+' ('+selected.length+')',commit,busy||clash||!selected.length||
      selected.some(r=>!r.name.trim()||!r.items.some(i=>i.checked)),true))
  const done=receipt&&!receipt.failed
  const title=done?l('Imported','已导入'):l('Import Bots','导入 Bot')
  return h('div',{className:'bt-create-card hv-import'},
    h('div',{className:'hv-t-top'},
      h('button',{type:'button','aria-label':l('Back','返回'),disabled:busy,className:'bt-icon-btn',
        onClick:()=>{if(plan&&!done){note('');finish(null);show(null)}else back()}},h(ChevronLeftIcon)),
      h('strong',null,title),h('span',{className:'bt-create-gap'})),
    status||busy?h('div',{role:'status'},busy?t('Loading…'):status):null,
    receipt?h('div',{className:'bt-create-section'},
      receipt.bots.map(b=>h('div',{key:b.id,className:'hv-t-top'},b.name,button(t('Open'),()=>onCreated(b)))),
      receipt.rooms.map(g=>h('span',{key:g.id,className:'bt-set-hint'},l('Group · ','群聊 · ')+g.name)),
      done?hint(l('Check the model in chat. Review paused tasks before resuming.','请在聊天中确认模型，检查暂停的任务后再启用。')):null):null,
    done?null:plan?review():start())
}

export function ImportSetup({bot,actions}){
  const {source:kind,manual,skills}=bot.hiveImport
  const view=useSchedules(actions)
  const tasks=view?.tasks?.filter(item=>item.botId===bot.id&&item.status==='paused')
  const label=({grok_bot:'Grok Bot',rakazo:'Rakazo',openclaw:'OpenClaw',hermes:'Hermes'})[kind]??'Markdown'
  return h(SettingSection,{title:l('Imported from ','导入来源 · ')+label,className:'hv-import-setup'},
    skills.map(name=>h(SettingRow,{key:name,label:name,hint:bot.capabilities?.includes(name)?
      l('Skill attached','已添加技能'):l('Check skill assignment','请检查技能分配')},
      button(t('Tools'),()=>actions.openSettings('capabilities')))),
    manual.length?h(SettingRow,{label:manual.join(' · '),hint:l('Check your connections separately.','请另行检查连接。')},
      button(t('Connect'),()=>actions.openSettings('connectors'))):null,
    h(SettingRow,{label:t('Scheduled tasks'),hint:tasks?
      l('Paused · ','已暂停 · ')+tasks.length:l('Check the task list','请查看任务列表')},
      button(l('Review tasks','查看任务'),()=>actions.openSettings('schedules','bot:'+bot.id))))
}
