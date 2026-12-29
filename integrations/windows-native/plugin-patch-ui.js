import {createElement as h,useEffect,useRef,useState} from 'react'
import {language} from './i18n.js'
import {SwitchRow} from './ui/controls.js'
import {eligible} from './plugin-patch.mjs'

const l=(en,zh)=>language().startsWith('zh')?zh:en

function failure(error,version) {
  const message=error?.message??''
  if(message.includes('Previous version verified'))
    return l(`Update failed. v${version} is still installed and disabled. Try again when another patch is available.`,
      `更新失败。已核对 v${version} 仍在且已停用。有新补丁时可重试。`)
  if(message.includes('Cannot check plugin versions'))
    return l('Could not check versions. Check the registry and retry.','无法查询版本，请检查软件源后重试。')
  if(message.includes('state changed')||message.includes('version changed'))
    return l('Plugin changed. Reopen details before retrying.','插件状态已变化，请重新打开详情后再试。')
  return l('Could not confirm the update. Check the version and status in Engine plugins before enabling.',
    '无法确认更新结果。请先到引擎插件核对版本和状态，再决定是否启用。')
}

export function PatchSwitch({plugin,actions,refresh,exec,disabled}) {
  const [armed,arm]=useState(null)
  const [status,show]=useState('')
  const current=useRef(null)
  const allowed=eligible(plugin)
  const on=allowed&&armed===plugin.version
  // Use the parent page's mutation lock, including manual enable/remove.
  current.current={disabled,exec,actions,refresh}
  useEffect(()=>{
    if(!on)return
    let ended=false,timer
    const run=async()=>{
      if(ended)return
      const ui=current.current
      if(document.hidden||ui.disabled) {
        timer=setTimeout(run,60000)
        return
      }
      show(l('Checking for a compatible patch…','正在检查同系列补丁…'))
      try {
        const request=ui.actions.hivePatch(plugin.id,{version:plugin.version,packageName:plugin.packageName})
        const reply=await ui.exec(plugin.id,request,{onError:()=>!ended})
        if(reply?.unchanged) {
          if(!ended){
            show(l('No compatible patch. Checking again in an hour.','暂无兼容补丁，一小时后复查。'))
            timer=setTimeout(run,3600000)
          }
          return
        }
        arm(null)
        const update=reply?.result
        if(update?.result?.application==='applied') {
          show(l(`Updated v${plugin.version} → v${update.to}. Still disabled. Review permissions before enabling.`,
            `已从 v${plugin.version} 更新到 v${update.to}，仍保持停用。启用前请复核权限。`))
        }else{
          show(l('Restart Hivebot and verify the installed version before enabling.','请重启 Hivebot，核对已安装版本后再启用。'))
        }
      } catch(error) {
        arm(null)
        show(failure(error,plugin.version))
        await ui.refresh(false,{keepError:true}).catch(()=>{})
      }
    }
    timer=setTimeout(run,400)
    return ()=>{ended=true;clearTimeout(timer)}
  },[on,plugin.id,plugin.packageName,plugin.version])
  useEffect(()=>{if(!allowed){arm(null);show('')}},[allowed])
  if(!allowed)return null
  return h('div',{'data-hive-patch':''},
    h(SwitchRow,{label:l('Automatic patch updates','自动更新补丁'),on,disabled,
      hint:l('Check now and hourly while these details are open. Install one stable patch in this release series, then switch off. The plugin stays disabled.',
        '立即检查，详情打开时每小时复查。仅安装同系列稳定补丁，更新一次后关闭自动更新。插件保持停用。'),
      onChange:value=>{show('');arm(value?plugin.version:null)}}),
    status&&h('div',{className:'bt-set-row'},h('span',{className:'bt-set-copy',role:'status'},status)))
}
