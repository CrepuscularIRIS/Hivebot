import {language} from './i18n.js'
import {DownloadIcon} from './icons.js'

const saving=new Set()
export function exportMenu(entry,group,actions){
  const zh=language().startsWith('zh')
  return [zh?'导出聊天记录':'Export chat',DownloadIcon,async()=>{
    if(saving.has(entry.id))return
    saving.add(entry.id)
    try{
      const file=await actions.exportConversation({id:entry.id,sessionId:entry.sessionId??entry.id,group,zh})
      if(file.error==='long')throw Error(zh?'对话过长，未导出文件。':'This chat is too long to export.')
      if(file.error==='changed')throw Error(zh?'对话有变化，请重新打开后再导出。':'The chat changed. Reopen it and try again.')
      if(!file.markdown||!file.fileName)throw Error(zh?'无法读取完整记录，请稍后重试。':'Could not read the full history. Try again later.')
      // Use the same download path as DS-Bot feedback. The desktop owns the
      // location picker, cancellation and overwrite handling.
      const url=URL.createObjectURL(new Blob([file.markdown],{type:'text/markdown;charset=utf-8'}))
      const anchor=document.createElement('a')
      anchor.href=url
      anchor.download=file.fileName
      anchor.click()
      setTimeout(()=>URL.revokeObjectURL(url),1000)
    }finally{saving.delete(entry.id)}
  }]
}
