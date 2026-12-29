// Resolve YAML from our pinned install, never from the user's data directory.
const { createRequire } = require('node:module')
const { readFileSync } = require('node:fs')
const { join } = require('node:path')

// The template verifier and the user-initiated UI probes use one route map.
const {roles,protocol} = require('./route-check.mjs')
const labels = {Lead:'DeepSeek',Desktop:'HY',Plan:'Kimi','Build 1':'GLM',Expert:'M4',Scout:'Scout'}

function check(providers) {
  return roles.filter(([name]) => Object.hasOwn(labels,name)).map(([name,id,model,base,ref]) => {
    const p=providers?.[id]
    const match=typeof p?.baseURL==='string' && p.baseURL.replace(/\/$/,'')===base &&
      p.api===protocol(base) && p.apiKeyEnv===ref &&
      Array.isArray(p.models) && p.models.some(m=>m?.id===model)
    return [labels[name],match]
  })
}

if (require.main === module) {
  try {
    const yaml = createRequire(join(process.cwd(),'package.json'))('yaml')
    const rows = yaml.parse(readFileSync(process.argv[2],'utf8'),{maxAliasCount:30})
    const matches = rows.filter(r => r?.id === 'llm-pi-ai')
    if (matches.length !== 1 || matches[0].disabled) throw Error()
    const results = check(matches[0].config.providers)
    for (const [name,ok] of results) console.log(ok ? 'MATCH' : 'CHECK', name)
    console.log('Local profile only. No keys resolved, no provider requests.')
    if (results.some(([,ok]) => !ok)) process.exitCode = 2
  } catch {
    console.error('Cannot verify providers in profiles/ds-bot/cordis.patch.yml. Profile unchanged.')
    process.exitCode = 1
  }
}
module.exports = check
