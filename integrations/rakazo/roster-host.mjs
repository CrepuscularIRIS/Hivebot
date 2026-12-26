import {chatPlan, publishOrder, sameJoin} from '../shared/hive-roster.mjs'
import {reorderIdList} from '../shared/conversation-order.js'

export async function orderChats(rt, list, req) {
  const plan = () => chatPlan(list(),req,reorderIdList)
  let staged
  const check = () => {
    const current = plan()
    if (current.length !== staged.length || current.some(({item},i)=>item !== staged[i].item)) {
      throw new Error('The chat list changed. Drag again.')
    }
  }
  await rt.save({
    required:true, syncRename:true,
    stage:()=>{
      staged = plan()
      return publishOrder(staged)
    },
    beforeCommit:check,
    commit:()=>publishOrder(staged),
  })
  return staged.map(({item})=>item)
}

// Only a single add from a desktop user can take this path. Keep DS-Bot's own
// live membership and private-Bot checks. Do not let a modal overwrite a newer
// group or grant its permissions after a folder or permission change.
export async function addFromSidebar(rt, room, patch, helpers) {
  const {liveRoom, liveBot, planRoomChange, autoRoomName, retitleRoom} = helpers
  if (Object.keys(patch).some(k=>k !== 'add' && k !== 'rosterJoin' && patch[k] !== undefined)
    || !Array.isArray(patch.add) || patch.add.length !== 1 || typeof patch.add[0] !== 'string') {
    throw new Error('Expected one new group member')
  }
  const id = patch.add[0]
  const check = () => {
    const bot = liveBot(id)
    if (liveRoom(room.id) !== room || !sameJoin(patch.rosterJoin,bot,room)) {
      throw new Error('Group or Bot changed. Refresh and try again.')
    }
    const {members} = planRoomChange(room,patch,undefined)
    if (members.length !== room.members.length + 1 || !members.includes(id)) {
      throw new Error('Group membership changed. Refresh and try again.')
    }
    return {members, name:room.named ? room.name : autoRoomName(members)}
  }
  let next
  const before = room.name
  await rt.save({
    required:true, syncRename:true,
    stage:()=>{
      next = check()
      const saved = {members:room.members, name:room.name}
      Object.assign(room,next)
      return () => Object.assign(room,saved)
    },
    beforeCommit:()=>{
      const live = check()
      if (live.name !== next.name || live.members.some((id,i)=>next.members[i] !== id)) {
        throw new Error('Group changed during save. Refresh and try again.')
      }
    },
    commit:()=>Object.assign(room,next),
  })
  if (room.name !== before) await retitleRoom(room)
  await rt.selectRoomSession?.(rt.sessionOfRoom(room),room)
  return {room,changes:['added '+patch.rosterJoin.name]}
}
