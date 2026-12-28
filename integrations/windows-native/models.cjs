// Resolve YAML from our pinned install, never from the user's data directory.
const { createRequire } = require('node:module')
const { readFileSync } = require('node:fs')
const { join } = require('node:path')

const go = 'https://opencode.ai/zen/go/v1'
const expected = [
  ['DeepSeek', 'deepseek-v4.1-flash', go, 'DS'],
  ['HY', 'hy4-flash', go, 'DS'],
  ['Kimi', 'k3.1-pro', 'https://api.kimi.com/coding', 'KIMI'],
  ['GLM', 'glm-5.4', 'https://open.bigmodel.cn/api/anthropic', 'GLM'],
  ['M4', 'MiniMax-M4', 'https://api.minimax.cn/anthropic', 'M4']
]

function check(providers) {
  return expected.map(([label, model, baseURL, key]) => {
    const match = providers.some(p =>
      p?.baseURL?.replace(/\/+$/, '') === baseURL &&
      p.apiKeyEnv === 'TEAM_' + key + '_API_KEY' &&
      Array.isArray(p.models) && p.models.some(m => m?.id === model))
    return [label,match]
  })
}

if (require.main === module) {
  try {
    const yaml = createRequire(join(process.cwd(),'package.json'))('yaml')
    const rows = yaml.parse(readFileSync(process.argv[2],'utf8'),{maxAliasCount:30})
    const matches = rows.filter(r => r?.id === 'llm-pi-ai')
    if (matches.length !== 1 || matches[0].disabled) throw Error()
    const results = check(Object.values(matches[0].config.providers))
    for (const [name,ok] of results) console.log(ok ? 'MATCH' : 'CHECK', name)
    console.log('Local profile only. No keys resolved, no provider requests.')
    if (results.some(([,ok]) => !ok)) process.exitCode = 2
  } catch {
    console.error('Cannot verify providers in profiles/ds-bot/cordis.patch.yml. Profile unchanged.')
    process.exitCode = 1
  }
}
module.exports = check
