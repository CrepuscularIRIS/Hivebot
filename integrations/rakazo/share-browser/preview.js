const zh = chrome.i18n.getUILanguage().startsWith('zh')
const t = (en,cn) => zh ? cn : en
const $ = s => document.querySelector(s)
const input=$('textarea'), save=$('#save'), note=$('[role=status]')
document.documentElement.lang = zh ? 'zh' : 'en'
$('h1').textContent=t('Share to a chat','分享到会话')
$('#instructions').textContent=t('Review the text and remove private details. URL queries and fragments have been omitted. Save a local file, then in Hivebot choose + → Share to a chat → Add files.','检查文字并移除隐私内容。已省略网址参数和片段。保存到本地后，在 Hivebot 选择 ＋ → 分享到会话 → 添加文件。')
input.setAttribute('aria-label',t('Share preview','分享预览'))
$('#cancel').textContent=t('Cancel','取消')
$('#cancel').onclick=()=>{input.value='';window.close()}
save.textContent=t('Save for Hivebot','保存到本地')
input.disabled=true
input.oninput=()=>{save.disabled=!input.value.trim() || input.value.length>32000 || input.value.includes('\0')}
chrome.runtime.sendMessage('preview').then(data=>{
  if (data?.error || !data?.text) {
    note.textContent=data?.error==='long'?t('Select less text and try again.','请选择更短的文字。'):t('Preview expired. Share again from the original page.','预览已过期，请从原页面重新分享。')
    return
  }
  input.disabled=false
  input.value=data.text
  input.oninput()
})
save.onclick=()=>{
  if(save.disabled)return
  const file=new Blob([JSON.stringify({format:'hivebot-text-1',text:input.value})],{type:'application/octet-stream'})
  const a=document.createElement('a')
  a.href=URL.createObjectURL(file)
  a.download='Hivebot.hiveshare'
  a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),1500)
  note.textContent=t('Check Downloads. To discard this share, delete the file. Nothing has been sent.','请查看下载目录。要丢弃分享，请删除该文件。尚未发送消息。')
}
