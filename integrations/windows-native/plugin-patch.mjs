// An opt-in check is scoped to one open plugin detail. Never grant activation,
// touch the pinned desktop/provider, or allow a registry to jump release lines.
const stable=/^(0|[1-9]\d{0,7})\.(0|[1-9]\d{0,7})\.(0|[1-9]\d{0,7})$/
export function eligible(p) {
  return !!p && p.kind==='dsh' && p.installed && p.updatable && !p.custom && !p.builtin &&
    !p.slot && !p.desired && !p.active && !p.enabled && !p.restartReason && !p.error &&
    p.status!=='restart-required' && typeof p.packageName==='string' && !!p.packageName &&
    !/computer-use|cua-driver|^@deepseek-ai\//i.test(p.packageName) && stable.test(p.version)
}
export function patchFor(current,result) {
  if(!stable.test(current)||result?.status==='refused'||!Array.isArray(result?.versions))return null
  const [major,minor,patch]=current.split('.')
  let best=+patch
  for(const row of result.versions) {
    if(!row||typeof row.version!=='string'||row.bundle===false||row.incompatible||row.deprecated||!stable.test(row.version))continue
    const [a,b,c]=row.version.split('.')
    if(a===major&&b===minor&&+c>best)best=+c
  }
  return best>+patch?[major,minor,best].join('.'):null
}
export async function stagePatch(plugin,expected,pm,bundle) {
  if(!eligible(plugin)||bundle?.enabled!==false||bundle.name!==expected?.packageName||
    plugin.packageName!==bundle.name||plugin.version!==expected?.version||bundle.version!==plugin.version||
    typeof pm?.listVersions!=='function')throw Error('Plugin state changed. Reopen the detail before updating.')
  const target=patchFor(plugin.version,await pm.listVersions(bundle.name))
  if(bundle.enabled!==false||bundle.version!==expected.version)throw Error('Plugin state changed during update.')
  return target
}
