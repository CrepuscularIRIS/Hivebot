import {Children,cloneElement,createElement as h,isValidElement,useEffect,useLayoutEffect,useMemo,useRef,useState} from 'react'
import {ArrowDownIcon,ArrowUpIcon,ArrowUpRightIcon,ChevronDownIcon,ChevronUpIcon,CheckIcon,CloseIcon,CopyIcon,DownloadIcon} from '../../../ds-bot/src/client/icons.js'
import {language} from '../../../ds-bot/src/client/i18n.js'
import {Dialog} from '../../../ds-bot/src/client/ui/dialog.js'
import {desktopPins} from '../../../ds-bot/src/client/sidebar-groups.mjs'
import {columnSortLabel,defaultMarkdownCopy,extractTable,nextSort,sortRows,tableToCsv,tableToTsv} from '../../../ds-bot/src/client/upstream/table-utils.mjs'

const chinese={
  table:'表格', markdownTable:'Markdown 表格', noRows:'暂无数据', copyRows:'复制表格', copied:'已复制',
  downloadCsv:'下载 CSV', expandTable:'展开表格', closeTable:'关闭表格', sortCleared:'已恢复原顺序',
  sortBy:name=>'按'+name+'排序', sortedBy:(name,dir)=>'已按'+name+(dir==='asc'?'升序':'降序')+'排列',
  columnFallback:i=>'第'+i+'列', columnDuplicate:(name,i)=>name+'，第'+i+'列', columnCollision:name=>name+'，空列',
}
const tags=(children,tag)=>Children.toArray(children).filter(e=>isValidElement(e)&&e.type===tag)
const cells=(children,section,tag)=>tags(children,section).flatMap(block=>
  tags(block.props.children,'tr').map(row=>tags(row.props.children,tag)))

// Keep the renderer’s sanitized rich elements. Never turn cell text into HTML
// or reconstruct links from display labels when the rows are reordered.
export function ChatTable({node,children,writeClipboard,...props}){
  const model=useMemo(()=>desktopPins()?extractTable(node):null,[node])
  const [headers]=cells(children,'thead','th')
  const body=cells(children,'tbody','td')
  if(!model||headers?.length!==model.columns.length||body.length!==model.rows.length||
    body.some(row=>row.length!==headers.length)){
    return h('div',{className:'md-table-wrap',tabIndex:0},h('table',props,children))
  }
  return h(TableCard,{model,headers,body,writeClipboard,props})
}

function download(columns,rows){
  const blob=new Blob(['\uFEFF',tableToCsv(columns,rows)],{type:'text/csv;charset=utf-8'})
  const a=document.createElement('a')
  a.href=URL.createObjectURL(blob)
  a.download='table.csv'
  try{a.click()}finally{setTimeout(()=>URL.revokeObjectURL(a.href),1000)}
}

function tool(label,Icon,action,ref){
  return h('button',{type:'button',className:'bt-icon-btn',ref,onClick:action,
    title:label,'aria-label':label},h(Icon,{size:16}))
}

// DS-Bot can replace the pending bubble when a committed event arrives.
// Carry only view state across that commit, never clipboard or row data.
// A different conversation, turn, table, header or scroller starts fresh.
const transfers=new WeakMap()
function transferKey(card,schema){
  const row=card?.closest('[data-bt-message-role="response"]')
  const host=row?.closest('[data-bt-scroll]')
  if(!host||!row.dataset.btMessageSession||!row.dataset.btMessageTurn)return null
  const index=Array.from(row.querySelectorAll('.hv-table-card')).indexOf(card)
  if(index<0)return null
  const key=JSON.stringify([row.dataset.btMessageSession,row.dataset.btMessageTurn,
    row.dataset.botId,index,schema])
  if(!transfers.has(host))transfers.set(host,new Map())
  return {cache:transfers.get(host),key}
}

function TableCard({model,headers,body,writeClipboard,props}){
  const locale=language(), zh=locale.startsWith('zh')
  const copy=zh?chinese:defaultMarkdownCopy
  const {columns,rows,schemaKey,dataSignature,rowKeys,direction,numericColumns,minWidths,aligns}=model
  const [sort,setSort]=useState(null)
  const [open,expand]=useState(false)
  const [status,report]=useState('')
  const [receipt,remember]=useState(null)
  const close=useRef(null), trigger=useRef(null), attempt=useRef(0)
  const order=useMemo(()=>sort?sortRows(rows,sort.column,sort.direction,locale):rows,[rows,sort,locale])
  const rendered=new Map(rows.map((row,i)=>[row,body[i]]))
  const card=useRef(null), previous=useRef(null)
  useLayoutEffect(()=>{
    const entry=transferKey(card.current,schemaKey)
    const saved=entry?.cache.get(entry.key)
    if(saved){
      entry.cache.delete(entry.key)
      setSort(saved.sort)
      expand(saved.open)
      report(saved.status)
    }else if(previous.current&&previous.current.schemaKey!==schemaKey){
      setSort(null)
      expand(false)
      report('')
    }
    return ()=>{
      const last=previous.current
      if(!entry||!last||(!last.open&&!last.sort))return
      const {cache,key}=entry
      cache.set(key,last)
      requestAnimationFrame(()=>{if(cache.get(key)===last)cache.delete(key)})
    }
  },[schemaKey])
  useLayoutEffect(()=>{
    if(previous.current?.open&&!open){
      // The native scrim dismisses on mousedown. Chromium's default focus
      // change may then undo the dialog trap's synchronous focus restore.
      const button=trigger.current
      requestAnimationFrame(()=>{
        if(button?.isConnected&&document.activeElement===document.body&&!button.closest('[inert]'))
          button.focus({preventScroll:true})
      })
    }
    previous.current={open,sort,status,schemaKey}
  },[open,sort,status,schemaKey])
  useEffect(()=>{
    remember(null)
    return ()=>{attempt.current++}
  },[dataSignature,sort])
  useEffect(()=>{
    if(!receipt?.ok)return
    const timer=setTimeout(()=>remember(null),1800)
    return ()=>clearTimeout(timer)
  },[receipt])

  const doCopy=async()=>{
    const token=++attempt.current, text=tableToTsv(columns,order)
    let ok=false
    try{ok=await writeClipboard(text)}catch{}
    if(token===attempt.current)remember({ok,text})
  }
  const toggle=i=>{
    const next=nextSort(sort,i)
    setSort(next)
    report(next?copy.sortedBy(columnSortLabel(columns,i,copy),next.direction):copy.sortCleared)
  }
  const align=i=>aligns[i]??(numericColumns.has(i)?'right':'start')
  function header(cell,i){
    const dir=sort?.column===i?sort.direction:null
    const name=copy.sortBy(columnSortLabel(columns,i,copy))
    const content=cell.props.children
    const rich=Children.toArray(content).some(isValidElement)
    // A header link or file chip is a separate action, never a button inside a button.
    const button=h('button',{type:'button',className:'hv-table-sort',onClick:()=>toggle(i),
      'data-short':!rich&&columns[i].length<=12?'':undefined,
      'aria-label':name,title:name},rich?null:content,
      dir?h(dir==='asc'?ArrowUpIcon:ArrowDownIcon,{size:13}):h('span',{'aria-hidden':true},h(ChevronUpIcon,{size:13}),h(ChevronDownIcon,{size:13})))
    return cloneElement(cell,{key:i,style:{textAlign:align(i)},'aria-sort':
      !dir?undefined:dir==='asc'?'ascending':'descending'},rich?content:null,button)
  }
  function view(full){
    const copied=receipt?.ok
    return h('div',{className:'hv-table',dir:direction},
      h('div',{className:'hv-table-tools'},
        h('span',{role:'status',dir:'auto'},copied?copy.copied:status),
        tool(copied?copy.copied:copy.copyRows,copied?CheckIcon:CopyIcon,doCopy),
        full?tool(copy.downloadCsv,DownloadIcon,()=>download(columns,order)):null,
        full?tool(copy.closeTable,CloseIcon,()=>expand(false),close):
          tool(copy.expandTable,ArrowUpRightIcon,()=>{trigger.current?.focus({preventScroll:true});expand(true)},trigger)),
      receipt&&!copied?h('label',{className:'hv-table-fallback'},
        zh?'无法自动复制，请手动复制':'Copy failed. Select and copy manually.',
        h('textarea',{readOnly:true,value:receipt.text,onFocus:e=>e.target.select()})):null,
      h('section',{className:'md-table-wrap',tabIndex:0,'aria-label':copy.table},
        h('table',{...props,dir:direction,'aria-label':copy.markdownTable},
          h('thead',null,h('tr',null,headers.map(header))),
          h('tbody',null,order.length?order.map(row=>
            h('tr',{key:rowKeys.get(row)},rendered.get(row).map((cell,i)=>
              cloneElement(cell,{key:i,style:{minWidth:minWidths[i],textAlign:align(i)}})))):
            h('tr',null,h('td',{colSpan:columns.length},copy.noRows))))))
  }
  return h('div',{className:'hv-table-card',ref:card,onMouseDownCapture:e=>{
    if(open&&e.button===0&&e.target.hasAttribute?.('data-bt-dialog-mask'))e.preventDefault()
  }},view(false),
    open?h(Dialog,{portal:true,variant:'modal',size:'lg',label:copy.table,className:'hv-table-dialog',
      width:'min(94vw, 1120px)',maxHeight:'88vh',focusTrap:true,initialFocusRef:close,onClose:()=>expand(false)},
      h('div',{className:'md_markdown'},view(true))):null)
}
