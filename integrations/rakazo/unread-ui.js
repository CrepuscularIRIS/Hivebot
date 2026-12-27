import {useEffect, useSyncExternalStore} from 'react'
import {desktopPins} from './sidebar-groups.mjs'
import {language} from './i18n.js'
import {origin} from './unread-from.mjs'
import {same} from '../shared/message-pins.mjs'

export const markTitle=()=>language().startsWith('zh')?'从这条消息标为未读':'Mark as unread from here'
export const clearTitle=()=>language().startsWith('zh')?'标为已读':'Mark as Read'
const none=()=>false
const noop=()=>()=>{}

export function useMarked(actions,id,pin) {
  const ui=desktopPins() && id && actions?.unreadUi
  return useSyncExternalStore(ui?.subscribe ?? noop, ui ? ()=>{
    const mark=origin(ui.getSnapshot().unread,id)
    return !!mark && same(mark,pin)
  } : none,none)
}

export function useReadVisit(actions,sessionId,visit,token) {
  useEffect(()=>{
    if (!token || !desktopPins()) return
    const read=()=>{
      if (!document.hidden) actions.readVisit?.(sessionId,visit,token)
    }
    read()
    document.addEventListener('visibilitychange',read)
    return ()=>document.removeEventListener('visibilitychange',read)
  },[actions,sessionId,visit,token])
}
