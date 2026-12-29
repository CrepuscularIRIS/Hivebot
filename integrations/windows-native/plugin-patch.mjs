// An opt-in check is scoped to one open plugin detail. Never grant activation,
// touch the pinned desktop/provider, or allow a registry to jump release lines.
const stable=/^(0|[1-9]\d{0,7})\.(0|[1-9]\d{0,7})\.(0|[1-9]\d{0,7})$/
// DSH 0.2.2-rc.5 reports update: 'registry' | 'git', not an updatable flag.
// The DS Bot UI can only pass a version. Git updates require a pinned spec.
export function registryBundle(b) {
  return b?.update==='registry' && b.availability==='profile' && b.installed===true &&
    !b.official && !b.optional && !b.readOnlyReason && !b.error
}
export function eligible(p) {
  return !!p && p.kind==='dsh' && p.installed && p.updatable && !p.custom && !p.builtin && !p.official &&
    !p.killed && !p.consentRequired && !p.slot && !p.desired && !p.active && !p.enabled && !p.restartReason && !p.error &&
    (!p.status||p.status==='inactive') && typeof p.packageName==='string' && !!p.packageName &&
    !/computer-use|cua-driver|^@deepseek-ai\//i.test(p.packageName) && stable.test(p.version)
}
export function patchFor(current,result) {
  if(!stable.test(current)||result?.status==='refused'||!Array.isArray(result?.versions))return null
  const [major,minor,patch]=current.split('.')
  let best=+patch
  for(const row of result.versions) {
    if(!row||typeof row.version!=='string'||row.bundle!==true||row.incompatible||row.deprecated||!stable.test(row.version))continue
    const [a,b,c]=row.version.split('.')
    if(a===major&&b===minor&&+c>best)best=+c
  }
  return best>+patch?[major,minor,best].join('.'):null
}
export async function stagePatch(plugin,expected,pm,bundle) {
  if(!eligible(plugin)||!registryBundle(bundle)||bundle?.enabled!==false||bundle.name!==expected?.packageName||
    plugin.packageName!==bundle.name||plugin.version!==expected?.version||bundle.version!==plugin.version||
    typeof pm?.listVersions!=='function')throw Error('Plugin state changed. Reopen the detail before updating.')
  const result=await pm.listVersions(bundle.name)
  if(result?.status!=='listed'||!Array.isArray(result.versions))throw Error('Cannot check plugin versions. Check the registry and retry.')
  if(result.installed!==plugin.version)throw Error('Plugin version changed during update.')
  const target=patchFor(plugin.version,result)
  if(bundle.enabled!==false||bundle.version!==expected.version)throw Error('Plugin state changed during update.')
  return target
}

// Bypass the host's display cache here: refreshBundles can keep stale rows after I/O failure.
export async function applyPatch(pm,expected,version){
  const read=async()=>{
    const rows=(await pm.listBundles()).filter(b=>b.name===expected.packageName)
    return rows.length===1?rows[0]:null
  }
  const current=await read()
  if(!registryBundle(current)||current.enabled!==false||current.version!==expected.version)
    throw Error('Plugin state changed. Reopen the detail before updating.')
  const res=await pm.updateBundle(current.name,version)
  const action=res?.result?.application
  if(action==='restart-required'||res?.restore?.application==='restart-required')return res
  const after=await read()
  if(action==='applied'&&registryBundle(after)&&after.enabled===false&&after.version===version)return res
  if((action==='failed'||action==='cancelled')&&registryBundle(after)&&after.enabled===false&&after.version===expected.version)
    throw Error('Update failed. Previous version verified and still disabled.')
  throw Error('Cannot verify plugin state. Check Engine plugins before enabling.')
}
