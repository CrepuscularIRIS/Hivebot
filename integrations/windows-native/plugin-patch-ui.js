import {createElement as h,useState,useEffect} from 'react'
import {language} from './i18n.js'
import {eligible} from './plugin-patch.mjs'

export function PatchSwitch({plugin,actions,refresh}) {
  const [on,enable]=useState(false)
  const [status,show]=useState('')
  const l=(en,zh)=>language().startsWith('zh')?zh:en
  const allowed=eligible(plugin)
  useEffect(()=>{
    if(!on||!allowed)return
    let ended=false,timer
    const run=async()=>{
      if(ended)return
      if(!document.hidden) {
        show(l('Checking…','检查中…'))
        try {
          const result=await actions.hivePatch(plugin.id,{version:plugin.version,packageName:plugin.packageName})
          if(ended)return
          if(!result?.unchanged) {
            enable(false);show(l('Review before enabling.','启用前请重新核对权限。'))
            await refresh(false)
            return
          }
          show(l('No compatible patch.','暂无兼容补丁。'))
        } catch(e) {
          if(!ended) {
            enable(false);show(e?.message||l('Update failed. Check installed version.','更新失败，请核对已装版本。'))
            await refresh(false).catch(()=>{})
          }
          return
        }
      }
      if(!ended)timer=setTimeout(run,3600000)
    }
    timer=setTimeout(run,600)
    return ()=>{ended=true;clearTimeout(timer)}
  },[on,allowed,plugin.id,plugin.packageName,plugin.version])
  useEffect(()=>{if(!allowed)enable(false)},[allowed])
  return h('div',null,
    allowed&&h('label',null,h('input',{type:'checkbox',checked:on,onChange:e=>enable(e.target.checked)}),
      l(' Auto-install compatible patches now and hourly while this detail is open. Keep disabled.',
        ' 立即自动安装同系列补丁，详情打开时每小时检查。插件保持停用。')),
    status&&h('p',{role:'status'},status))
}
