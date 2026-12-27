import { createElement as h } from 'react'
import { language, t } from './i18n.js'
import { SelectMenu } from './select-menu.js'
import { usageOptions } from './usage-routes.mjs'

const label = (en,zh) => language().startsWith('zh') ? zh : en
export function UsageFilters({ source, faces, models, owner, model, focus, onOwner, onModel, clear, part, quick }) {
  const unavailable = label('No longer available', '记录已不可用')
  const ownerLabel = label('All members and chats', '全部成员与会话')
  const modelLabel = label('All model routes', '全部模型线路')
  const showOwner = focus?.kind !== 'owner'
  const showModel = focus?.kind !== 'model'
  const routeNames = models.map(m => [m.name,m.sub].filter(Boolean).join(' · '))
  return h('div', { className:'hv-usage', 'data-calls':part.total.calls, 'data-tokens':part.total.total },
    h('div', {className:'hv-usage-controls'},
      showOwner ? h(SelectMenu, { 'aria-label':ownerLabel, value:owner, onChange:onOwner,
        options:usageOptions(source.owners,faces.map(o=>o.name),ownerLabel,owner,unavailable) }) : null,
      showModel ? h(SelectMenu, { 'aria-label':modelLabel, value:model, onChange:onModel,
        options:usageOptions(source.models,routeNames,modelLabel,model,unavailable) }) : null,
      h('button', {type:'button',className:'bt-soft bt-soft-sm',onClick:()=>quick(false)}, t('Today')),
      h('button', {type:'button',className:'bt-soft bt-soft-sm',onClick:()=>quick(true)}, label('All time','全部时间')),
      owner || model ? h('button',{type:'button',className:'bt-soft bt-soft-sm',onClick:clear},label('Clear filters','清除筛选')) : null),
    h('div', {className:'hv-usage-note',role:'status'},
      part.total.calls === 0 && !source.scanning
        ? label('No usage for this selection.', '当前筛选范围内没有用量。')
        : label('Local calls by recorded provider. Account quotas are separate.', '按本机记录的服务商统计调用，账户额度单独显示。')))
}
