"""Reuse DS Bot's usage ledger, range calculations, native charts and settings controls."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    for name in ('usage-routes.mjs', 'usage-filters.js'):
        shutil.copy(HERE/name, client)
    change(client/'usage-page.js',
           ("import { UsageQuotasCard }", """import { filteredUsage, routeLabel } from './usage-routes.mjs'
import { UsageFilters } from './usage-filters.js'
import { UsageQuotasCard }"""),
           ('  const [view, setView] = useState(null)', '''  const [source, setView] = useState(null)
  const [selectedOwner, setOwner] = useState('')
  const [selectedModel, setModel] = useState('')
  const owner = focusOf(focusId)?.kind === 'owner' ? '' : selectedOwner
  const model = focusOf(focusId)?.kind === 'model' ? '' : selectedModel
  const view = useMemo(() => filteredUsage(source, owner, model, OWNER, MODEL), [source, owner, model])'''),
           ('    for (const row of view.rows) lifetime.set(', '    for (const row of source.rows) lifetime.set('),
           ('        sub: model.providerName ?? model.provider,', '        sub: routeLabel(model),'),
           ('  if (view.rows.length === 0) {', '  if (source.rows.length === 0) {'),
           ("""    error ? h('div', { className: 'bt-error', role: 'alert', style: { padding: 0 } }, error) : null,
    body)""", """    h(UsageFilters, {source, faces, models, owner, model, focus:face ? focus : null, part,
      onOwner:setOwner, onModel:setModel,
      clear:()=>{ setOwner(''); setModel('') },
      quick:allTime=>{
        let first = today
        if (allTime) for (const row of source.rows) {
          const day = row[HOUR].slice(0,10)
          if (day < first) first = day
        }
        pickSpan(first,today)
      }}),
    error ? h('div', { className: 'bt-error', role: 'alert', style: { padding: 0 } }, error) : null,
    error ? null : body)"""))
