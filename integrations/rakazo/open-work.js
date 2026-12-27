import {createElement as h,useEffect,useRef,useState} from 'react'
import {call} from './api.js'
import {language} from './i18n.js'
import {SettingSection,SwitchRow,Choice} from './ui/controls.js'
import {Collapse} from './ui/popover.js'
import {CheckIcon,ChevronDownIcon,PlusIcon,RefreshIcon,PencilIcon,TrashIcon} from './icons.js'
import {shownOpenWork} from './upstream/open-work-list.mjs'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const foldedKey='hive.openWork.folded'
const cache=new WeakMap()
function initialFold(){try{return localStorage.getItem(foldedKey)==='yes'}catch{return false}}
function icon(label,Icon,onClick,disabled){
  return h('button',{type:'button',className:'bt-icon-btn',title:label,'aria-label':label,disabled,onClick},h(Icon))
}
function button(label,onClick,disabled,primary=false){
  return h('button',{type:'button',className:primary?'bt-send':'bt-soft bt-soft-sm',onClick,disabled},label)
}
function statuses(){
  return [['open',l('Open','待办')],['parked',l('Parked','暂存')],['done',l('Done','已完成')]]
}

export function OpenWork({bot,readOnly}){
  const [data,set]=useState(()=>cache.get(bot))
  const [folded,fold]=useState(initialFold),[more,expand]=useState(false),[done,history]=useState(false)
  const [draft,edit]=useState(null),[removing,remove]=useState(null)
  const [busy,wait]=useState(false),[error,report]=useState(false)
  const current=useRef(0),writing=useRef(false)
  async function request(op,input,revision=data?.revision){
    if(writing.current)return
    const write=op!=='list',ticket=++current.current
    writing.current=write
    wait(write);report(false)
    try{
      const result=await call('open-work',{op,input,botId:bot.id,mode:data?.mode,revision})
      if(ticket!==current.current)return
      if(result.mode!==(bot.private?'private':'shared'))throw Error('Bot privacy changed')
      cache.set(bot,result)
      set(result)
      if(write){
        remove(null)
        // A delayed create must not clear text entered for the next item.
        edit(next=>op==='add'&&next&&next!==draft?{...next,revision:result.revision}:null)
        if(input.status==='parked')expand(true)
        if(input.status==='done'&&(op==='add'||draft))history(true)
        if(input.status==='open'||input.status==='parked')history(false)
      }
    }catch{
      if(ticket===current.current){report(true);remove(null)}
    }finally{
      if(ticket===current.current){writing.current=false;wait(false)}
    }
  }
  const refresh=()=>request('list',{includeDone:true})
  useEffect(()=>{
    refresh()
    window.addEventListener('focus',refresh)
    return ()=>{++current.current;window.removeEventListener('focus',refresh)}
  },[])
  function collapse(next){
    fold(next)
    try{localStorage.setItem(foldedKey,next?'yes':'no')}catch{}
  }
  function start(row){
    collapse(false)
    edit({revision:data.revision,itemId:row?.id,title:row?.title??'',notes:row?.notes??'',status:row?.status??'open'})
  }
  function save(){
    const {revision,...input}=draft
    request(input.itemId?'update':'add',input,revision)
  }
  const items=data?.items??[]
  const active=items.filter(item=>item.status!=='done')
  const completed=items.filter(item=>item.status==='done')
  const count=active.filter(item=>item.status==='open').length
  const shown=done?completed:shownOpenWork(active,more)
  const locked=busy||readOnly||!data
  const blocked=locked||!!draft||!!removing
  const conflict=draft&&draft.revision!==data?.revision
  const add=l('Add open work','添加待办')
  const refreshLabel=l('Refresh open work','刷新待办')
  const name=l('Open work','待办事项')
  const cancel=l('Cancel','取消')
  const saveBlocked=locked||conflict||!draft?.title.trim()
  function entry(item){
    const isDone=item.status==='done',parked=item.status==='parked'
    const itemId=item.id
    const change=status=>request('update',{itemId,status})
    const complete=isDone?l('Reopen','重新打开'):l('Complete','完成')
    return h('div',{key:itemId,className:'hv-work-line','data-status':item.status},
      h('button',{role:'checkbox',type:'button',className:'hv-work-check',disabled:blocked,
        'aria-label':complete+' · '+item.title,title:complete,'aria-checked':isDone,
        onClick:()=>change(isDone?'open':'done')},isDone&&h(CheckIcon)),
      h('div',{className:'hv-work-copy'},
        item.notes?h('details',null,h('summary',{dir:'auto'},item.title),h('div',{dir:'auto'},item.notes)):
          h('span',{dir:'auto'},item.title),
        parked&&button(l('Reopen','重新打开'),()=>change('open'),blocked)),
      icon(l('Edit','编辑')+' · '+item.title,PencilIcon,()=>start(item),blocked),
      icon(l('Delete','删除')+' · '+item.title,TrashIcon,()=>remove({...item,revision:data.revision}),blocked))
  }
  const head=h('button',{className:'hv-work-toggle',type:'button','aria-expanded':!folded,onClick:()=>collapse(!folded)},
    name,count>0&&h('span',null,count),h(ChevronDownIcon))
  return h(SettingSection,{title:head,className:'hv-work',action:h('div',{className:'hv-work-actions'},
    icon(refreshLabel,RefreshIcon,refresh,busy),icon(add,PlusIcon,()=>start(),blocked))},
    error&&h('div',{role:'alert'},l('Could not load or save. Refresh and check for changes.','加载或保存失败，请刷新并检查变化。')),
    h(Collapse,{open:!folded},h('div',null,
      h(SwitchRow,{label:l('Share with this Bot','允许此 Bot 读取'),
        hint:l('Share open items with the model in direct chat. It may request parked and done items. Edits require approval. Turning off keeps chat history.',
          '私聊时模型可读取待办，也可查询暂存和已完成项。修改需审批。关闭后保留已发送的聊天历史。'),
        on:data?.enabled===true,disabled:blocked,onChange:enabled=>request('access',{enabled})}),
      h('div',{className:'hv-work-inner'},
        draft&&h('div',{className:'hv-work-editor'},
          h('input',{className:'bt-input','aria-label':l('Work title','待办标题'),value:draft.title,autoFocus:true,
            disabled:busy&&!!draft.itemId,maxLength:200,placeholder:l('What needs doing?','需要做什么？'),
            onKeyDown:e=>{if(e.key==='Enter'&&!e.nativeEvent.isComposing&&!saveBlocked){e.preventDefault();save()}},
            onChange:e=>edit({...draft,title:e.target.value})}),
          h('textarea',{className:'bt-input','aria-label':l('Work notes','待办备注'),value:draft.notes,disabled:busy&&!!draft.itemId,
            rows:3,maxLength:4000,placeholder:l('Notes (optional)','备注（可选）'),onChange:e=>edit({...draft,notes:e.target.value})}),
          h(Choice,{label:l('Status','状态'),value:draft.status,translate:false,options:statuses(),
            pick:status=>{if(!busy)edit({...draft,status})}}),
          conflict&&h('div',{role:'alert'},l('The list changed. Copy your draft, cancel, then reopen the item.',
            '列表已变化，请复制草稿后取消，再重新编辑。')),
          h('div',{className:'hv-work-actions'},button(cancel,()=>edit(null),busy),
            button(l('Save','保存'),save,saveBlocked,true))),
        removing&&h('div',{className:'hv-work-confirm'},
          h('div',null,l('Delete permanently? ','永久删除？ '),removing.title),
          h('div',{className:'hv-work-actions'},button(cancel,()=>remove(null),busy),
            button(l('Delete','删除'),()=>request('remove',{itemId:removing.id},removing.revision),locked))),
        data&&!items.length&&!draft&&h('div',{className:'bt-set-hint'},l('Use + to add a task. Items do not run automatically.','点 + 添加待办，不会自动执行。')),
        shown.map(entry),
        h('div',{className:'hv-work-actions'},
          !done&&(shown.length<active.length||more)&&button(more?l('Show less','收起'):l('Show more','显示更多'),()=>expand(!more),busy),
          (completed.length>0||done)&&button(done?l('Back to open work','返回待办'):l('Completed','已完成')+' ('+completed.length+')',
            ()=>history(!done),busy))))))
}
