const pending = new Map()
const menu = 'share-to-hivebot'
chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({
    id: menu, title: chrome.i18n.getUILanguage().startsWith('zh') ? '分享到 Hivebot' : 'Share to Hivebot',
    contexts: ['page','selection','link'], documentUrlPatterns: ['https://*/*','http://*/*'],
  })
})
chrome.contextMenus.onClicked.addListener(async info => {
  if (info.menuItemId !== menu) return
  let url
  try { url = new URL(info.linkUrl || info.pageUrl) } catch { return }
  if (!['https:', 'http:'].includes(url.protocol)) return
  url.username = url.password = url.search = url.hash = ''
  const text = [info.selectionText, url.href].filter(Boolean).join('\n\n')
  const id = crypto.randomUUID()
  const page = chrome.runtime.getURL('preview.html#'+id)
  pending.set(page, text.length > 32000 ? {error:'long'} : {text})
  setTimeout(() => pending.delete(page), 20000)
  try { await chrome.tabs.create({url:page}) } catch { pending.delete(page) }
})
chrome.runtime.onMessage.addListener((action, sender, send) => {
  if (sender.id !== chrome.runtime.id || action !== 'preview' || !sender.url) return
  const data = pending.get(sender.url)
  pending.delete(sender.url)
  send(data ?? {error:'expired'})
})
