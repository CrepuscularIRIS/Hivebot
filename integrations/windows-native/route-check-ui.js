import {createElement as h,useEffect,useRef,useState} from 'react'
import {SelectMenu} from './ui/controls.js'
import {Dialog} from './ui/dialog.js'
import {Segmented} from './motion.js'
import {writeClipboard} from './dsh-primitives.js'
import {language} from './i18n.js'
import {routes,assigned,destination,runCheck,groupUsage,canMark,usageChange,receipt,usageReceipt} from './route-check.mjs'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const account=id=>({'team-ds':'OpenCode Go','opencode-go':'OpenCode Go','team-ds-scout':'OpenCode Go',
  'team-kimi':'Kimi Coding','team-glm':l('Zhipu','智谱'),'team-m4':'MiniMax'})[id]
const btn=(label,onClick,disabled=false,props={})=>h('button',{className:'bt-soft bt-soft-sm',type:'button',onClick,disabled,...props},label)
function advice({code,status}){
  if(status===429||code==='RATE_LIMIT')return l('Rate limited. Check this plan’s quota or wait.','请求受限。核对此订阅的可用额度或稍后重试。')
  if(status===402)return l('Check this provider’s billing.','核对该供应商的账户余额。')
  if([401,403].includes(status)||code==='AUTH')return l('Check the key and model access.','核对密钥和模型权限。')
  if([408,504].includes(status)||code==='TIMEOUT')return l('Timed out. Check the connection.','请求超时，请检查网络。')
  if(status===404||code==='UNKNOWN_MODEL')return l('Check the model and endpoint.','核对模型名和地址。')
  if(code==='TRANSPORT')return l('Check the connection and proxy.','检查网络和代理。')
  if(code==='CHANGED')return l('Could not confirm this route. Reopen to check.','无法确认原线路，请重新打开核对。')
  if(code==='SERVER'||status>=500)return l('Service unavailable. Try later.','服务异常，请稍后重试。')
  return l('Check model settings before retrying.','请先核对模型设置。')
}

export function ModelCheck({roster,actions}){
  const [open,setOpen]=useState(false)
  const matches=assigned(roster.bots)
  const lab=roster.rooms?.some(r=>r.name==='Hive Lab'&&!r.hiveArchive)
  if(roster.readOnly||!actions.testProvider||(!lab&&matches.length!==routes.length))return null
  return h('div',{className:'hv-check'},btn(l('Test five models','五模型测试'),()=>setOpen(true)),
    open&&h(Check,{actions,roster,matches,close:()=>setOpen(false)}))
}

function Usage({actions,roster,exit}){
  const groups=(roster.rooms??[]).filter(r=>!r.hiveArchive)
  const labs=groups.filter(r=>r.name==='Hive Lab')
  const [room,select]=useState(()=>labs.length===1?labs[0].id:'')
  const available=!room||groups.some(r=>r.id===room)
  return h('div',{className:'hv-group-usage'},
    h('div',{className:'hv-usage-scope'},
      h('strong',null,l('Today','今天')),
      h(SelectMenu,{'aria-label':l('Usage scope','用量范围'),value:room,onChange:select,
        options:[{value:'',label:l('All groups','所有群聊')},
          ...groups.map(g=>({value:g.id,label:g.name}))]})),
    h('p',null,l('Recorded calls on each preset. Excludes direct chats, memory reviews and connection tests.',
      '按成员预设统计群聊调用，排除私聊、记忆复核和连接测试。')),
    available?h(UsageRows,{key:room,room,actions,bots:roster.bots,exit}):
      h('p',{role:'alert'},l('Choose an available group.','请重新选择可用群聊。')))
}

// One in-memory mark per renderer. Leaving the dialog to send a group task
// keeps the mark; no profile writes, names, messages or credentials are stored.
let usageMark
function UsageRows({room,actions,bots,exit}){
  const [total,update]=useState(null)
  const [mark,markAs]=useState(()=>room===usageMark?.roomId?usageMark:null)
  const delta=mark&&total&&usageChange(mark,total)
  const view=delta||total
  const markNextRead=useRef(false)
  const rosterKey=JSON.stringify(bots.map(b=>[b.id,b.model,b.name,b.archived,b.hiveArchive]))
  const [revision,refresh]=useState(0)
  const [status,copied]=useState('')
  useEffect(()=>{
    let gone=false
    update(null)
    copied('')
    Promise.resolve().then(()=>room?actions.groupUsage(room):actions.usage()).then(data=>{
      if(gone)return
      const fresh=groupUsage(bots,data,room)
      if(markNextRead.current&&canMark(fresh)){
        usageMark=fresh
        markAs(fresh)
      }
      markNextRead.current=false
      update(fresh)
    }).catch(()=>{if(!gone){markNextRead.current=false;update(false)}})
    return ()=>{gone=true}
  },[revision,room,rosterKey])
  const toggleMark=()=>{
    copied('')
    if(mark){usageMark=undefined;markAs(null);return}
    markNextRead.current=true
    update(null)
    refresh(n=>n+1)
  }
  const copy=async()=>{
    try{copied(await writeClipboard(usageReceipt(view))?'ok':'failed')}catch{copied('failed')}
  }
  const route=key=>key==='OTHER'?l('Custom or unknown','自定义或未知'):key
  return h('div',{'data-usage-scope':room},
    !view?h('p',{role:'status'},view===null?l('Reading local usage…','读取本地用量…'):l('Could not read usage.','无法读取用量。')):
    h('div',null,
      mark&&h('p',{role:'status','data-usage-change':delta?'active':'unavailable'},delta?
        l('New calls since ','新增调用，自 ')+new Date(mark.readAt).toLocaleTimeString()+
          l('. Includes other tasks in this group. Not a delivery receipt.',' 起。包括本群同期其他任务，不能单独证明交付。'):
        l('Comparison unavailable. Showing daily totals. Clear the start and mark again after indexing.',
          '无法对比，当前显示整日用量。请在索引完成后清除并重新记录起点。')),
      room&&!view.scanning&&!canMark(view)&&h('p',{role:'status'},
        l('Comparison requires seven distinct members with recognized models.','对比需要七名独立成员且模型均可识别。')),
      view.rows.map(r=>h('div',{className:'hv-paper-row',key:r.name,'data-usage-role':r.name},
        h('strong',null,r.name,h('small',null,r.expected)),
        h('span',{'data-usage-count':r.calls},!r.id?l('Unassigned','未绑定'):r.calls?l(r.calls===1?'1 call':r.calls+' calls',r.calls+' 次'):
          r.other?l('0 on preset','预设 0 次'):l('No record','暂无记录')),
        r.id&&!r.configured&&h('small',{className:'hv-check-warning'},
          l('Current binding · ','当前绑定 · '),route(r.current)),
        ...Array.from(r.alternates,([key,n])=>h('small',{key,className:'hv-check-warning'},
          l('Other calls · ','其他调用 · '),route(key),' × ',n)))),
      h('p',null,view.day,' · ',view.scanning?l('Still indexing. Refresh shortly.','正在索引，请稍后刷新。'):
        l('Local ledger, including local models. Multiple calls can belong to one task. Check billing separately.',
          '本地账本包含本机模型。一次任务可调用多次，费用请核对服务商。'))),
    h('div',{className:'hv-paper-actions'},
      room&&btn(mark?l('Clear start','清除起点'):l('Mark start','记录起点'),toggleMark,
        !mark&&!canMark(view),
        {title:l('Compare calls before and after dispatch. A new mark replaces the previous group. Resets on reload.',
          '对比派工前后的新增调用。新起点会替换上一个群的起点，重新加载后清除。')}),
      btn(l('Refresh','刷新'),()=>{update(null);copied('');refresh(n=>n+1)},view===null),
      btn(l('Full usage','用量详情'),()=>{exit();actions.openSettings('usage')}),
      btn(status==='ok'?l('Copied','已复制'):status==='failed'?l('Copy failed','复制失败'):l('Copy usage','复制用量记录'),
        copy,!view||view.scanning||!!(mark&&!delta),{title:l('Excludes group names, member IDs, keys and messages.','不含群名、成员 ID、密钥和对话。')})))
}

function Check({actions,roster,matches,close}){
  const [targets,list]=useState(null)
  const [results,set]=useState({})
  const [log,append]=useState([])
  const [copyStatus,copied]=useState('')
  const [active,start]=useState(null)
  const [tab,select]=useState('connection')
  const guard=useRef(false)
  const closed=useRef(false)
  const latest=useRef(matches)
  latest.current=matches
  useEffect(()=>{
    let alive=true
    closed.current=false
    Promise.all(routes.map(row=>destination(actions,row)
      .then(url=>({url})).catch(error=>({problem:error.message==='Credential'?'key':'config'}))))
      .then(t=>{if(alive)list(t)})
    return ()=>{alive=false;closed.current=true}
  },[])
  const check=async indexes=>{
    if(guard.current||closed.current||!indexes.every(i=>targets?.[i]?.url&&latest.current.includes(routes[i])))return
    guard.current=true
    copied('')
    try{
      for(const i of indexes){
        if(closed.current)return
        start(i)
        const result=await runCheck(actions,routes[i],targets[i].url,
          ()=>closed.current||!latest.current.includes(routes[i])).catch(()=>({ok:false,code:'CHANGED'}))
        if(!closed.current){
          set(old=>({...old,[i]:result}))
          const line=receipt(i,targets[i].url,result)
          append(previous=>[...previous.slice(-49),line])
        }
      }
    }finally{
      guard.current=false
      if(!closed.current)start(null)
    }
  }
  const exit=()=>{closed.current=true;close()}
  const copy=async()=>{
    const text=['Hivebot Native | DS Bot 0.4.15 | DSH 0.2.2-rc.5 | provider-test | UTC',
      'Connection checks only. LOCAL = loopback, no external provider verified.',...log].join('\n')
    try{copied(await writeClipboard(text)?'ok':'failed')}catch{copied('failed')}
  }
  const busy=active!==null
  const ready=matches.length===routes.length&&targets?.every(t=>t.url)
  return h(Dialog,{title:l('Hive Lab · Model check','Hive Lab · 模型测试'),variant:'modal',portal:true,
    focusTrap:true,width:'min(600px,94vw)',onClose:exit},
    h('div',{className:'hv-paper hv-check-list'},
      h(Segmented,{value:tab,label:l('Model check','模型检查')},
        [['connection',l('Connection','连接测试')],['usage',l('Group usage','群聊用量')]].map(([id,label])=>
          h('button',{key:id,type:'button','aria-pressed':id===tab,disabled:busy,onClick:()=>select(id)},label))),
      tab==='usage'?h(Usage,{actions,roster,exit}):h('div',null,
      h('p',null,l('Each test sends “Hi” to that saved model and may incur charges. No chat history or computer access.',
        '每次测试会向所选模型发送一条“Hi”，可能产生费用。不会附带聊天记录或操作电脑。')),
      routes.map((route,i)=>{
        const [name,provider,id]=route
        const target=targets?.[i]
        const matched=matches.includes(route)
        const result=results[i]
        const pending=active===i
        const issue=!matched?l('Check member binding','核对成员绑定'):!target?null:
          target.problem==='key'?l('Check the preset key reference','核对预设凭据引用及密钥'):
          target.problem?l('Check protocol, URL and model','核对协议、地址和模型'):null
        const tested=result&&!pending&&!issue
        return h('div',{key:provider,className:'hv-paper-row','data-route':provider,
          'data-outcome':tested?(result.ok?'ok':'failed'):undefined},
          h('strong',null,name,' · ',id,h('small',null,
            target?.url?.startsWith('http://127.')?l('Local','本机'):account(provider),' · ',
            h('span',null,target?.url||provider))),
          h('span',{role:'status'},issue||(pending?l('Testing…','测试中…'):!result?'—':
            result.ok?l('OK','通过')+' · '+result.ms+' ms':result.status?'HTTP '+result.status:l('Failed','失败'))),
          btn(result&&!result.ok?l('Retry','重试'):l('Test','测试'),()=>check([i]),busy||!target?.url||!matched||result?.ok,
            {'aria-label':(result&&!result.ok?l('Retry ','重试 '):l('Test ','测试 '))+name}),
          tested&&!result.ok&&h('small',{className:'hv-check-warning'},advice(result)))
      }),
      h('p',null,l('Closing stops remaining tests. A sent request may finish. No provider fallback.',
        '关闭将停止后续测试，已发送的请求仍可能完成。不会切换供应商。')),
      h('div',{className:'hv-paper-actions'},
        btn(l('Close','关闭'),exit),
        log.length>0&&btn(copyStatus==='ok'?l('Copied','已复制'):copyStatus==='failed'?l('Copy failed','复制失败'):
          l('Copy test log','复制测试记录'),copy,busy,{title:l('Last 50 checks in this panel. No keys or chats.',
          '仅含本次面板最近 50 条检测，无密钥和对话。')}),
        btn(l('Model settings','模型设置'),()=>{exit();actions.openSettings('models')},busy),
        btn(l('Send five tests','确认发送五次测试'),()=>check(routes.map((_,i)=>i)),!ready||busy||Object.keys(results).length>0)))))
}
