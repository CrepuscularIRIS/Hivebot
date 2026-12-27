import { createElement as h, useRef, useState } from 'react'
import { language } from './i18n.js'
import { SettingRow, SelectMenu } from './ui/controls.js'
import { isLocalRoute } from './agent-routes.js'
import { createTeam, planTeam, managedRoster } from './team-routing.mjs'

export function TeamRouting({ roster, actions }) {
  const [choices, select] = useState({})
  const [status, setStatus] = useState('')
  const lock = useRef(false)
  const zh = language().startsWith('zh')
  const l = (en,cn) => zh ? cn : en
  const managed = managedRoster(roster)
  if (managed.length) {
    return h('details', { className:'hv-team-routing' },
      h('summary', { className:'bt-set-row', style:{ cursor:'pointer',display:'list-item' } },
        l('Pstack · Current project roles','Pstack · 当前项目分工')),
      ...managed.map(bot => h(SettingRow, { key:bot.id, label:bot.name, hint:bot.role },
        h('span', { style:{ overflowWrap:'anywhere' } }, bot.model || bot.appliedModel || '—'))))
  }
  const roles = { plan:'Plan & delegate', code:'Code & test', build:'Build & integrate', desk:'Computer Use', expert:'Senior advisor' }
  const plan = planTeam({ ...roster, models:(roster.models ?? []).filter(m => !isLocalRoute(m.ref)) }, choices)
  const busy = status === 'busy'
  const state = busy || status === 'done' ? status : plan.state
  const messages = {
    busy:l('Creating team…','正在创建团队…'),
    done:l('Created Hive Dev. Open the group to send a request.','Hive Dev 已创建。打开群聊即可发送需求。'),
    installed:l('Hive Dev already exists.','Hive Dev 已配置。'),
    readonly:l('Read only','只读'),
    conflict:l('A name is already in use. Check the existing group and Bots.','已有同名群或成员，请核对现有配置。不会覆盖。'),
    missing:l('Set up OpenCode Go or Zen for HY 4.1 Flash with image input. Check missing models and keys.','请在供应商设置中补齐模型和密钥。电脑操作需 OpenCode Go 或 Zen 的 HY 4.1 Flash，支持图片输入。'),
    ready:l('Create five new Bots. Chief and approvals stay unchanged.','将新建五个成员。保留 Chief 和现有审批，电脑操控需另行开启。')
  }
  const apply = async () => {
    if (lock.current || state !== 'ready') return
    lock.current = true
    setStatus('busy')
    try {
      await createTeam(plan,actions)
      setStatus('done')
    } catch {
      setStatus('error')
    } finally { lock.current = false }
  }
  return h('div', { className:'hv-team-routing' },
    h('details', null,
      h('summary', { className:'bt-set-row', style:{ cursor:'pointer',display:'list-item' } },
        l('Hive Dev · Team model routes','Hive Dev · 团队模型分工')),
      ...plan.rows.map(row => h(SettingRow, { key:row.id,
        label: row.name + ' · ' + (zh ? row.role : roles[row.id]),
        hint: (row.id === 'desk' ? 'OpenCode · HY 4.1 Flash' : row.label) + (row.conflict ? l(' · name in use',' · 同名成员') : '') },
        h(SelectMenu, {
          'aria-label':row.name, value:row.ref ?? '', placeholder:l('Select a model','选择模型'),
          options:row.options.map(m => ({ value:m.ref, label:m.ref })),
          disabled:busy || state==='done' || state==='installed' || !!roster.readOnly || !row.options.length,
          onChange:ref => { select(old => ({ ...old, [row.id]:ref })); setStatus('') }
        }))),
      h(SettingRow, { label:h('span', {role:'status'}, status==='error'
        ? l('Setup interrupted. Check your models and retry. Matching members are reused.','创建中断。请核对模型后重试，已创建且配置一致的成员会复用。')
        : messages[state]) },
        h('button', { type:'button', className:'bt-send bt-soft-sm', disabled:state!=='ready', onClick:apply },
          l('Create Hive Dev','创建 Hive Dev')))))
}
