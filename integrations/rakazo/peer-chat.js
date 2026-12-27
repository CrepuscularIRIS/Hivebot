import {createElement as h, createContext, useContext, useEffect, useState} from 'react'
import {FileIcon} from './icons.js'
import {BotMark} from './mark.js'
import {language} from './i18n.js'
import {call} from './api.js'
import {chartPreview} from './chat-charts.js'
import {loadPeerHistory} from './upstream/peer-history.mjs'

const tr=(en,zh)=>language().startsWith('zh')?zh:en
const request=(req,signal)=>call('peer-history',req,signal)

// Shared native exchange sheet. Re-open with a clean pair. A failed poll
// preserves the last complete transcript and never implies an empty history.
export function watchPair(a,b,update,fail){
  const ctrl=new AbortController()
  let timer,version
  async function poll(){
    let next=version,unchanged=false
    try{
      const rows=await loadPeerHistory({signal:ctrl.signal,loadPage:async(before,signal)=>{
        const page=await request({a,b,op:'page',before,version:next},signal)
        next=page.version
        if(page.unchanged){
          unchanged=true
          return {messages:[],olderCursor:null}
        }
        return page
      }})
      if(ctrl.signal.aborted)return
      version=next
      if(!unchanged)update(rows)
      timer=setTimeout(poll,document.hidden?8000:2000)
    }catch{
      if(!ctrl.signal.aborted)fail()
    }
  }
  void poll()
  return ()=>{ctrl.abort();clearTimeout(timer)}
}

export function Failure({retry}){
  return h('div',{className:'hv-peer-error',role:'alert'},
    tr('Could not refresh conversations.','无法刷新 Bot 间会话。'),
    h('button',{className:'bt-soft bt-soft-sm',type:'button',onClick:retry},tr('Retry','重试')))
}

export function PeerList({bot,roster,actions}){
  const [peers,set]=useState(null),[failed,fail]=useState(false),[attempt,retry]=useState(0)
  useEffect(()=>{
    const ctrl=new AbortController()
    let timer
    async function refresh(){
      try{
        const data=await loadPeerHistory({signal:ctrl.signal,loadPage:async(_,signal)=>({
          messages:await request({op:'list',a:bot.id},signal),olderCursor:null
        })})
        if(ctrl.signal.aborted)return
        set(data)
        fail(false)
        timer=setTimeout(refresh,document.hidden?30000:6000)
      }catch{
        if(!ctrl.signal.aborted)fail(true)
      }
    }
    void refresh()
    return ()=>{ctrl.abort();clearTimeout(timer)}
  },[bot.id,attempt])
  if(!failed&&!peers?.length)return null
  return h('div',{className:'bt-drawer-model hv-peers'},
    h('div',{className:'bt-section-title'},tr('Bot conversations','Bot 间会话')),
    failed&&h(Failure,{retry:()=>{fail(false);retry(attempt+1)}}),
    peers?.map(peer=>{
      const other=roster.byId[peer.id]
      if(!other)return null
      const date=new Date(peer.at)
      return h('button',{type:'button',key:peer.id,className:'bt-row',title:date.toLocaleString(language()),
        onClick:()=>actions.openExchange(bot.id,peer.id)},
        h(BotMark,{bot:other,size:28}),
        h('span',{className:'bt-row-body'},
          h('span',{className:'bt-row-title'},other.name),
          peer.text&&h('span',{className:'bt-row-preview'},chartPreview(peer.text))),
        h('span',{className:'bt-tag'},peer.count))
    }))
}

export const fullExchange=(a,b,id,signal)=>request({a,b,id,op:'whole'},signal)

export function PeerDocument({pair,id}){
  const [busy,set]=useState(false),[notice,show]=useState(null)
  const [ctrl]=useState(()=>new AbortController())
  useEffect(()=>()=>ctrl.abort(),[ctrl])
  const save=async()=>{
    if(busy)return
    set(true)
    show(null)
    try{
      const result=await fullExchange(pair[0],pair[1],id,ctrl.signal)
      if(ctrl.signal.aborted)return
      if(!result.whole){
        show(tr('Full document unavailable. No file saved.','无法读取完整文档，未保存文件。'))
        return
      }
      const href=URL.createObjectURL(new Blob([result.text],{type:'text/plain;charset=utf-8'}))
      const link=Object.assign(document.createElement('a'),{href,download:'Conversation.txt'})
      document.body.append(link)
      try{link.click()}finally{link.remove();setTimeout(()=>URL.revokeObjectURL(href),10000)}
      if(result.redacted)show(tr('Sensitive values hidden in the copy.','副本中已隐藏敏感信息。'))
    }catch{
      if(!ctrl.signal.aborted)show(tr('Could not read this document. Try again.','文档读取失败，请重试。'))
    }finally{if(!ctrl.signal.aborted)set(false)}
  }
  return h('div',{className:'hv-peer-doc'},
    h('button',{type:'button',className:'bt-soft bt-soft-sm',disabled:busy,onClick:save},
      h(FileIcon),busy?tr('Reading…','读取中…'):tr('Save text copy','保存文本副本')),
    notice&&h('span',{role:'status'},notice))
}
export const PeerCards=createContext(null)
export function usePeerCards(){return useContext(PeerCards)}
export function PeerProducts({cards,code,children}){
  const items=cards.find(c=>c.raw===code.trim())?.items
  if(!items)return children
  return h('div',{className:'hv-peer-products'},items.map((item,i)=>
    h('article',{key:i,className:'hv-shop-item'},
      h('div',{className:'hv-shop-info'},
        item.store&&h('span',{className:'hv-shop-meta'},item.store),
        h('strong',null,item.title),
        h('span',null,[item.variant,item.price,item.badge].filter(Boolean).join(' · '))))))
}
