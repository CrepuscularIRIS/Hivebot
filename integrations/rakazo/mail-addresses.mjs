// Both the composer and the trusted mail bridge preview the same recipients.
// A malformed display name must never hide a second destination.
function addresses(raw) {
  if (typeof raw !== 'string' || raw.length > 3300 ||
      /[\x00-\x1f\x7f\u200b-\u200f\u2028-\u202e\u2066-\u2069]/u.test(raw)) return null
  const list = []
  const add = value => {
    const parts = value.split('@')
    if (parts.length !== 2 || value.length > 254) return false
    const [name, domain] = parts
    if (!/^[a-z0-9_+'.\-]+$/i.test(name) || name.startsWith('.') ||
        name.endsWith("'") || name.endsWith('.') || name.includes('..')) return false
    const labels = domain.split('.')
    if (labels.length < 2 || !/^[a-z]{2,}$/i.test(labels.at(-1)) ||
        labels.some(p => !/^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/i.test(p))) return false
    list.push(name + '@' + domain.toLowerCase())
    return true
  }
  let segment = '', quoting = false, escaped = false
  const flush = () => {
    const item = segment.trim()
    segment = ''
    if (!item) return true
    if (!item.includes('<')) return item.split(/\s+/u).every(add)
    const named = /^([^<>@]*)<([^<>]+)>$/u.exec(item)
    return !!named && add(named[2].trim())
  }
  for (const ch of raw) {
    if (escaped) {
      if (ch !== '"' && ch !== '\\') return null
      escaped = false
    } else if (quoting && ch === '\\') escaped = true
    else if (ch === '"') quoting = !quoting
    else if (!quoting && ',;，；'.includes(ch)) {
      if (!flush()) return null
      continue
    }
    segment += ch
  }
  return !quoting && flush() ? list : null
}

export function recipientList(toRaw, ccRaw) {
  const to = addresses(toRaw), cc = addresses(ccRaw)
  if (!to?.length || !cc) return {error:'address'}
  const all = [...to, ...cc]
  if (all.length > 10) return {error:'limit'}
  if (new Set(all.map(item=>item.toLowerCase())).size !== all.length) return {error:'duplicate'}
  return {to, cc}
}
