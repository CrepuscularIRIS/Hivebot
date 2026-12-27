import {createElement as h, useLayoutEffect, useRef, useState, useSyncExternalStore} from 'react'
import {language} from './i18n.js'
import {SideIcon, ChevronRightIcon} from './icons.js'
import {currentPart} from './text.js'
import {desktopPins} from './sidebar-groups.mjs'
import {valid,same} from '../shared/message-pins.mjs'
import {maskSecrets} from '../shared/secret-mask.js'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const empty=()=>null
const none=()=>()=>{}
const pending=new WeakMap()
const title=()=>l('Start side chat','新建侧边对话')

function useOrigin(actions,anchor) {
  const store=actions?.pinStore
  const enabled=store && desktopPins() && valid(anchor,false)
  const owner=useSyncExternalStore(enabled?store.subscribe:none,enabled?()=>{
    const state=store.getSnapshot()
    const bot=state.byId?.[anchor.sessionId]
    return state.readOnly || !bot || bot.hiveArchive || bot.hidden ||
      state.roomsById?.[anchor.sessionId] ? null : bot.id
  }:empty,empty)
  return owner
}

export function useStartSide(actions,sessionId,role,messageId){
  const anchor={sessionId,role,messageId}
  const owner=useOrigin(actions,anchor)
  const request=useRef(null)
  const [busy,setBusy]=useState(false)
  useLayoutEffect(()=>{
    setBusy(false)
    return ()=>{request.current=null}
  },[owner,sessionId,role,messageId])
  const store=actions?.pinStore
  const current=()=>{
    const state=store.getSnapshot()
    const bot=state.byId?.[sessionId]
    return !state.readOnly && bot && bot.id===owner && currentPart(bot)===sessionId
  }
  if(!owner || !actions.sideCall || !actions.openSideChat || !current())return null
  async function start(){
    if(request.current || !current())return
    const nonce=crypto.randomUUID()
    request.current=nonce
    pending.set(store,nonce)
    setBusy(true)
    const lost=()=>{if(pending.get(store)===nonce)pending.delete(store)}
    const signals=['pointerdown','keydown','pagehide']
    for(const name of signals)window.addEventListener(name,lost,true)
    try{
      const result=await actions.sideCall('side-new',{sessionId,origin:{...anchor,nonce}})
      if(pending.get(store)!==nonce || request.current!==nonce || !current())return
      const receipt=store.getSnapshot().sideChats?.[owner]?.find(chat=>chat.id===result?.chatId)
      if(!receipt?.hiveOrigin || !same(receipt.hiveOrigin,anchor))throw Error('Side chat not ready.')
      actions.openSideChat(sessionId,receipt.id)
    }catch(error){
      if(pending.get(store)===nonce && request.current===nonce)actions.reportError(error,'message')
    }finally{
      for(const name of signals)window.removeEventListener(name,lost,true)
      lost()
      if(request.current===nonce){request.current=null;setBusy(false)}
    }
  }
  return {busy,start,title:title()}
}

export function SideReceipts({actions,sessionId,role,messageId}){
  const anchor={sessionId,role,messageId}
  const owner=useOrigin(actions,anchor)
  const store=actions?.pinStore
  const rows=useSyncExternalStore(owner?store.subscribe:none,
    owner?()=>store.getSnapshot().sideChats?.[owner]??null:empty,empty)
  if(!owner || !rows)return null
  const matches=rows.filter(chat=>chat.hiveOrigin && same(chat.hiveOrigin,anchor))
  if(!matches.length)return null
  return h('div',{className:'hv-side-links'},matches.map(chat=>{
    const first=chat.entries?.[0]?.question
    const text=first?Array.from(maskSecrets(first).trim()).slice(0,90).join(''):l('New question','新问题')
    return h('button',{key:chat.id,type:'button',className:'bt-soft bt-soft-sm hv-side-link',
      onClick:event=>{
        event.stopPropagation()
        const state=store.getSnapshot()
        const bot=state.byId?.[sessionId]
        if(state.readOnly || !bot || bot.id!==owner || bot.hiveArchive ||
           !state.sideChats?.[owner]?.some(row=>row.id===chat.id && row.hiveOrigin && same(row.hiveOrigin,anchor)))return
        actions.openSideChat(currentPart(bot),chat.id)
      }},h(SideIcon),l('Side chat','侧边对话'),h('span',{dir:'auto'},text),h(ChevronRightIcon))
  }))
}
