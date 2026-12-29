// CI bootstrap. The ephemeral entry defines fixture and root from the child
// PID and the installed kit. Never choose a different window on mismatch.
import { app, Menu } from 'electron'
import { readFileSync, watchFile, unwatchFile } from 'node:fs'
const {fixture, root} = JSON.parse(readFileSync(new URL('./picker.json', import.meta.url), 'utf8'))
if (process.platform !== 'win32' || process.env.GITHUB_ACTIONS !== 'true' ||
    !/^Hivebot preview [1-9]\d*$/.test(fixture)) throw Error('Hosted window fixture required')
app.setAppPath(root)
process.chdir(root)
// Only in a disposable test entry. Invoke the actual tray item's callback,
// never a screenshot API. Real source selection is still required.
let pointItem
const request=new URL('./point-request',import.meta.url)
watchFile(request,{persistent:false,interval:100},stat=>{
  if(!stat.size||!pointItem)return
  unwatchFile(request)
  pointItem.click()
})
const build = Menu.buildFromTemplate.bind(Menu)
Menu.buildFromTemplate = items => {
  const entry=items.find(item=>item.id==='hive-point-ask')
  if(entry)pointItem=entry
  if (items[0]?.label !== 'Preview one window locally · no sound' &&
      items[0]?.label !== '在本机预览一个窗口 · 无声音') return build(items)
  return { popup({callback}) {
    const matches = items.filter(row => row.label === fixture)
    if (matches.length === 1) matches[0].click()
    callback()
  } }
}
