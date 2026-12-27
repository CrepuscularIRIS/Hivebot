import { createElement as h, useId, useState, useSyncExternalStore } from 'react'
import { CheckIcon, ChevronRightIcon, ClockIcon, CloseIcon, FileIcon } from './icons.js'
import { language } from './i18n.js'
import { SwitchRow } from './ui/controls.js'
import { previewAction } from './chat-files.js'
import { normalizeToolActivityEnabled } from './upstream/helper.mjs'
import * as kit from './upstream/tool-steps.mjs'
import { awaitingAnswer, insertSteps } from './tool-trace.mjs'

const copy = (en,zh) => language().startsWith('zh') ? zh : en
const key = 'rakazo.showToolActivity'
const listeners = new Set()
function subscribe(fn) {
  listeners.add(fn)
  window.addEventListener('storage',fn)
  return () => {
    listeners.delete(fn)
    window.removeEventListener('storage',fn)
  }
}
function enabled() {
  try { return normalizeToolActivityEnabled(localStorage.getItem(key)) }
  catch { return false }
}
export const useToolSteps = () => useSyncExternalStore(subscribe,enabled,() => false)
export function ToolStepSetting({actions,readOnly}) {
  return h(SwitchRow,{
    label:copy('Show tool steps','显示工具步骤'), settingId:'hive-tool-steps',
    hint:copy('Show tool names, timing and status in direct chats on this device.',
      '在本机单聊中显示工具名称、用时和执行状态。'),
    on:useToolSteps(), disabled:readOnly,
    onChange:on => {
      try { localStorage.setItem(key,on ? 'on' : 'off') }
      catch { actions.notice(copy('Could not save tool settings.','无法保存工具设置。')) }
      for (const fn of listeners) fn()
    },
  })
}
export const withToolSteps = (rows,openTurn,sessionId) => insertSteps(rows,openTurn,sessionId,kit)

const labels = {
  read:['Read file','读取文件'], write:['Write file','写入文件'], edit:['Edit file','编辑文件'],
  present:['Present files','交付文件'], list_bots:['List bots','查看成员'], list_bot_models:['List models','查看模型'],
  glob:['Find files','查找文件'], grep:['Search files','搜索文件内容'], bash:['Run command','运行命令'],
  list_capabilities:['List capabilities','查看能力'], job_list:['List jobs','查看作业'],
  schedule_list:['List schedules','查看定时任务'], ask_user:['Ask user','询问用户'],
  create_bot:['Create bot','新建成员'], run_code:['Run code','运行代码'],
}
function Step({item}) {
  const {name,status,ms,count,nested,code} = item
  const text = Object.hasOwn(labels,name) ? copy(...labels[name]) : kit.humanizeToolName(name)
  const state = status === 'error' ? copy('Failed','失败') : status === 'running' ? copy('Running','执行中')
    : status === 'success' ? copy('Succeeded','成功') : copy('Unconfirmed','未确认')
  const reason = code === 'FS_NOT_FOUND' ? copy('File not found','文件不存在')
    : code === 'FS_PERMISSION_DENIED' ? copy('Access denied','无访问权限')
    : code === 'INTERRUPTED' ? copy('Interrupted','已中断') : state
  const icon = status === 'success' ? CheckIcon : status === 'error' ? CloseIcon : ClockIcon
  return h('li',null,
    h('div',{className:'hv-tool-step', 'data-state':status},
      h('span',{role:'img','aria-label':state},h(icon)),
      h('span',{className:'hv-tool-step-name',title:name,dir:'auto'},text),
      count > 1 && h('span',null,'×'+count),
      status === 'error' && h('span',{title:code},reason),
      ms != null && h('time',null,kit.formatCompactDuration(ms))),
    nested?.length ? h('details',null,h('summary',null,copy('Code mode','代码模式'),' · ',nested.length),
      h('ol',null,nested.map((child,i) => h(Step,{key:i,item:child}))),
      h('small',null,copy('Source withheld for privacy.','为保护隐私，源代码不在此显示。'))) : null)
}

function Disclosure({row,sessionId,openSessionFile,waiting}) {
  const {status,live,count,steps,files,errors,duration} = row
  const [open,toggle] = useState(live)
  const id = useId()
  const hidden = live ? Math.max(0,steps.length - kit.LIVE_TOOL_STEP_WINDOW) : 0
  const caption = waiting ? copy('Waiting for your answer','等待你回答') : {
    running:copy('Working…','处理中…'), stopped:copy('Stopped','已停止'), done:copy('Done','已完成'),
    failed:copy('Failed','失败'), unknown:copy('History','历史记录'), limited:copy('Limit reached','达到上限'),
  }[status]
  return h('div',{className:'hv-tool-steps','data-phase':waiting?'waiting':status},
    h('button',{type:'button',className:'hv-tool-steps-toggle','aria-expanded':open,'aria-controls':id,
      onClick:() => toggle(v => !v)},
      h(ChevronRightIcon), h('span',null,caption),
      h('span',null,copy(count+(count===1?' tool':' tools'),count+' 次调用')),
      errors > 0 && h('span',{className:'hv-tool-step-errors'},copy(errors+' failed',errors+' 次失败')),
      duration != null && h('time',null,kit.formatCompactDuration(duration))),
    h('div',{id,hidden:!open,className:'hv-tool-steps-body'},open && [
      hidden > 0 && h('small',{key:'earlier'},copy('+'+hidden+' earlier '+(hidden===1?'step':'steps'),'另有 '+hidden+' 个较早步骤')),
      h('ol',{key:'steps'},steps.slice(hidden).map((item,i) => h(Step,{key:hidden+i,item}))),
      ...files.map(({name,path,seq,index}) => {
        const actionUrl = 'present://file?sessionId='+encodeURIComponent(sessionId)+'&seq='+seq+'&index='+index
        return h('div',{className:'hv-tool-step-file',key:seq+':'+index},
          h(FileIcon), h('button',{type:'button',disabled:!openSessionFile,title:name,
            onClick:() => openSessionFile(path)},name), previewAction({name,actionUrl})?.render())
      }),
    ]))
}

export function ToolSteps(props) {
  // Reset disclosure defaults only on phase change, not on every stream update.
  const waiting = props.useRoster(roster => awaitingAnswer(roster,props.sessionId,props.row.cardIds))
  return h(Disclosure,{...props,waiting,key:props.row.live?'live':'settled'})
}
