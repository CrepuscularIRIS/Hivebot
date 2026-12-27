import {isVisibleRoute} from './room-message.js'
import {valid, update, LIMIT} from '../shared/message-pins.mjs'

function owns(rt, item, room, sid) {
  const parts = room ? item.parts : item.segments
  return sid === (room ? rt.sessionOfRoom(item) : rt.chatOf(item.id))
    || parts?.some(part => part.sessionId === sid)
}

export async function verifyMessage(rt, room, req) {
  const seq = Number(req.messageId.split(':')[1])
  if (req.messageId.startsWith('line:')) {
    const line = room.log?.find(l=>l.seq===seq)
    return Boolean(line?.botId && line.kind === undefined && isVisibleRoute(line.route) && (line.text?.trim() || line.files?.length))
  }
  const read = await rt.readSessionEvidence(req.sessionId)
  if (read?.status !== 'ok') throw Error('Could not read this chat. Try again.')
  const event = read.events.find(e=>e.seq===seq)
  if (event?.type !== (req.role === 'prompt' ? 'user/message' : 'assistant/message')) return false
  const content = event.data?.message?.content ?? event.data?.content
  return typeof content === 'string' ? !!content.trim() : Array.isArray(content) && content.some(c=>
    c.type === 'text' && c.text?.trim() || ['image','file'].includes(c.type))
}

export async function setMessagePin(rt, req) {
  const room = rt.roomOf(req.id)
  const item = room ?? rt.botOf(req.id)
  if (!item || typeof req.pinned !== 'boolean' || !valid(req,!!room)) throw Error('Invalid message pin')
  const check = () => {
    if ((room ? rt.roomOf(req.id) : rt.botOf(req.id)) !== item ||
        req.pinned && !owns(rt,item,room,req.sessionId)) throw Error('This chat changed. Reopen it and try again.')
  }
  check()
  if (req.pinned && !await verifyMessage(rt,room,req)) throw Error('This message is no longer available.')
  let next, previous
  await rt.save({
    required:true, syncRename:true,
    stage:()=>{
      check()
      previous = item.hivePins
      const current = previous ?? []
      const pins = req.pinned && current.length >= LIMIT
        ? current.filter(pin=>owns(rt,item,room,pin.sessionId)) : current
      next = update(pins,req,Date.now())
      item.hivePins = next
      return () => { if (previous === undefined) delete item.hivePins
        else item.hivePins = previous }
    },
    beforeCommit:()=>{
      check()
      if (item.hivePins !== previous) throw Error('Pins changed. Please retry.')
    },
    commit:()=>{ item.hivePins = next },
  })
}
