// Indexes belong to one response. Retain stable keys across DS Bot ledger refreshes.
export function filteredUsage(source, owner, model, ownerColumn, modelColumn) {
  if (!source || (!owner && !model)) return source
  const who = owner ? source.owners.findIndex(x => x.key === owner) : null
  const route = model ? source.models.findIndex(x => x.key === model) : null
  const rows = who === -1 || route === -1 ? [] : source.rows.filter(row =>
    (who === null || row[ownerColumn] === who) && (route === null || row[modelColumn] === route))
  return { ...source, rows }
}

// Display the stored provider identity. Never infer the provider from a model logo.
export function routeLabel(model) {
  const id = model.provider || ''
  return model.providerName && model.providerName !== id
    ? [model.providerName, id].filter(Boolean).join(' · ') : id
}

export function usageOptions(records, labels, all, selected, missing) {
  const counts = new Map()
  for (const label of labels) counts.set(label, (counts.get(label) || 0) + 1)
  const options = records.map(({key}, i) => ({
    value: key,
    label: counts.get(labels[i]) > 1 ? labels[i] + ' · ' + (i + 1) : labels[i],
  }))
  if (selected && !options.some(o => o.value === selected)) options.push({value:selected, label:missing, disabled:true})
  return [{value:'', label:all}, ...options]
}
