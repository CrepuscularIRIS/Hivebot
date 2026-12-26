// Local to one DS-Bot browser profile. Do not persist destinations, paths,
// queries or fragments. A storage error must not grant a silent exception.
export const preferenceKey = 'hivebot.chatLinkSites.v1'
export function decode(value) {
  if (value === null) return {direct: true, sites: []}
  try {
    const {direct, sites} = JSON.parse(value)
    if (typeof direct === 'boolean' && Array.isArray(sites) &&
        sites.every(site => typeof site === 'string' && site.length && !/[\s/?#@]/.test(site))) {
      return {direct, sites: [...new Set(sites)].sort()}
    }
  } catch {}
  return {direct: false, sites: []}
}

export function preferences(storage, policy) {
  function snapshot() {
    try { return storage().getItem(preferenceKey) }
    catch { return undefined }
  }
  function update(edit) {
    const current = snapshot()
    if (current === undefined) throw Error('Preferences unavailable')
    const next = edit(decode(current))
    storage().setItem(preferenceKey, JSON.stringify(next))
  }
  return {
    snapshot,
    list: () => decode(snapshot()).sites,
    setDirect: direct => update(value => ({...value, direct: direct === true})),
    trust(url) {
      const site = policy.markdownLinkSite(url)
      if (!site) throw Error('Invalid website')
      update(value => ({...value, sites: [...new Set([...value.sites, site])].sort()}))
      return {site}
    },
    remove(site) {
      update(value => ({...value, sites: value.sites.filter(item => item !== site)}))
      return {ok: true}
    },
    confirm(url, origin) {
      const {direct, sites} = decode(snapshot())
      return policy.markdownLinkNeedsPrompt(url, origin, direct ? 'all' : sites)
    },
  }
}
