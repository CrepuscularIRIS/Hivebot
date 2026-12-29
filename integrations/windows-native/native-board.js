// The Windows client uses DS Bot's group ledger. No remote issue tracker.
import {useState} from 'react'

export function board(call, nameOf) {
  const update = (id, fields) => call(null,'tickets/update',{id,...fields})
  return {
    card: task => ({...task,owner:nameOf(task.assigneeBotId)}),
    createTicket: ([title,description,assigneeBotId,priority]) =>
      call(null,'tickets/create',{title,description,assigneeBotId,priority}),
    changeTicket: ([id, field, value]) => field==='status'
      ? call(null,'tickets/move',{id,status:value})
      : update(id,{[field==='owner'?'assigneeBotId':field]:value}),
    saveTicketText: ([id,title,description]) => update(id,{title,description}),
    commentTicket: ([ticketId,body]) => call(null,'tickets/comment',{ticketId,body}),
    archiveTicket: ([id,archived]) => update(id,{archived})
  }
}

export function useColumnDrag({dragType, disabled, getItemColumn, onMove}) {
  const [draggedId,drag] = useState(null)
  const [target,over] = useState(null)
  const clear = () => { drag(null); over(null) }
  const accepts = (event,column) => !disabled && draggedId !== null &&
    event.dataTransfer.types.includes(dragType) && getItemColumn(draggedId) && getItemColumn(draggedId)!==column
  return {
    draggedId, isDropTarget: column => target===column,
    cardProps: id => ({
      draggable: !disabled && !!getItemColumn(id),
      onDragStart: e => {
        if (disabled || !getItemColumn(id)) return e.preventDefault()
        e.dataTransfer.setData(dragType,id)
        e.dataTransfer.effectAllowed='move'
        drag(id)
      },
      onDragEnd: clear
    }),
    columnProps: column => ({
      onDragOver: event => {
        if (!accepts(event,column)) return
        event.preventDefault()
        over(column)
      },
      onDragLeave: event => { if (!event.currentTarget.contains(event.relatedTarget)) over(null) },
      onDrop: event => {
        if (accepts(event,column) && event.dataTransfer.getData(dragType)===draggedId) {
          event.preventDefault()
          onMove(draggedId,column)
        }
        clear()
      }
    })
  }
}
