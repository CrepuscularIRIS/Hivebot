// Shared build for Local 4 and Windows Native. No repository scripts or credentials.
import {build} from 'esbuild'
import {readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'

export async function buildMarket(common,file,extract){
  writeFileSync('market-core.ts',[
    "export * from './packages/core/src/primitives/async.ts'",
    "export * from './packages/core/src/primitives/records.ts'",
    "export * from './packages/core/src/skills/agent-skill.ts'",
    "export * from './packages/core/src/primitives/client-error.ts'",
    "export * from './packages/core/src/primitives/http-response.ts'",
    "export * from './packages/core/src/integrations/plugin-catalog.ts'"
  ].join('\n'))
  const samples=Object.fromEntries(['hello-world','mcp-server'].map(name=>{
    const paths=name==='hello-world'?['plugin.json','skills/say-hello/SKILL.md']:
      ['plugin.json','mcp.json','skills/search-docs/SKILL.md']
    return [name,paths.map(path=>({path,content:readFileSync('examples/plugins/'+name+'/'+path,'utf8')}))]
  }))
  const pluginSource=readFileSync('packages/core/src/integrations/plugin-catalog.ts','utf8')
  const pluginSearch=await build({...common,stdin:{loader:'ts',contents:[
    extract(pluginSource,'function searchWords(', 'function brandKey('),
    extract(pluginSource,'export function skillPacks(', '/** Personal and organization skills'),
    extract(pluginSource,'const SKILL_DIRECTORY_QUERY_MIN =', '/** The saved skills are readable')
  ].join('\n')},
    platform:'browser',format:'esm',target:'es2020',outfile:file('plugin-search.mjs')})
  const market=await build({...common,alias:{...common.alias,'@rakazo/core':'./market-core.ts'},
    stdin:{resolveDir:process.cwd(),loader:'ts',contents:[
      "export * from './packages/adapters/src/integrations/plugin-connectors.ts'",
      "export * from './packages/adapters/src/integrations/plugin-marketplace.ts'",
      "export {searchSkillDirectory} from './apps/api/src/integrations/skill-directory.ts'",
      "export * from './packages/core/src/integrations/plugin-catalog.ts'",
      "export {parseSkillMd} from './packages/core/src/skills/agent-skill.ts'",
      "export {readBoundedText} from './packages/adapters/src/integrations/connector-http.ts'",
      "export const examples="+JSON.stringify(samples)
    ].join('\n')},
    plugins:[{name:'no-implicit-network',setup(b){
      b.onLoad({filter:/plugin-connectors\.ts$/},args=>{
        const raw=readFileSync(args.path,'utf8')
        const from=raw.indexOf('export function pluginSourceHeaders('),to=raw.indexOf('export async function fetchGitHubRepo(')
        assert.ok(from>0&&to>from)
        return {loader:'ts',contents:raw.slice(0,from).replace('import { fetchSafeWebText } from "../web/web-ssrf.js";','')+
          'export const readPublicPluginText=async()=>{throw Error("Network disabled")}\n'+raw.slice(to)}
      })
    }}],platform:'node',format:'cjs',target:'node24',outfile:file('plugin-market.cjs')})
  return {market,pluginSearch}
}
