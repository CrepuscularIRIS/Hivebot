// Build only from the fixed Rakazo Git tree staged by page_kit.py.
import {build} from 'esbuild'
import {mkdirSync,writeFileSync,readFileSync,existsSync} from 'node:fs'
import {resolve,join} from 'node:path'
import assert from 'node:assert/strict'
import {createRequire} from 'node:module'
import {pathToFileURL} from 'node:url'
const root=resolve(process.argv[2])
mkdirSync(root,{recursive:true})
const file=name=>join(root,name)
const common={
  bundle:true,minify:true,legalComments:'eof',logLevel:'warning',metafile:true,
  alias:{
    '@rakazo/contracts/chart-limits':'./packages/contracts/src/threads/chart-limits.ts',
    '@rakazo/contracts':'./packages/contracts/src/index.ts',
    '@rakazo/core/plot':'./packages/core/src/plot/plot-spec.ts',
    '@rakazo/core/page-review':'./packages/core/src/pages/review.ts',
    '@rakazo/core':'./packages/core/src/primitives/async.ts',
    '@rakazo/ui-tokens':'./packages/ui-tokens/src/index.ts'
  },
  define:{'process.env.NODE_ENV':'"production"'},
  banner:{js:'/* Hivebot build of Rakazo ed5775f. Apache-2.0. See LICENSE, NOTICE and third-party.txt. */'}
}
const browser=await build({...common,entryPoints:['packages/page-kit/src/runtime.tsx'],
  format:'iife',platform:'browser',target:['es2020','safari15'],jsx:'automatic',outfile:file('runtime.js')})
// Keep custom pages on the original bundle. Only the host's immutable list
// template gets the desktop details action. Never send its result into the frame.
const recordsPath='packages/page-kit/src/kit/records.tsx'
const original=readFileSync(recordsPath,'utf8')
const anchor='      <div className="rk-form-end">'
assert.equal(original.split(anchor).length,2,'Review upstream RecordEditor changes')
const adapted=original.replace(anchor,anchor+`
        {editing && onFinish && list.id === 'items' ? (
          <Button label={document.documentElement.lang==='zh'?'记录详情':'Record details'}
            disabled={saving || Object.keys(draft).length>0}
            onClick={()=>{
              window.parent.postMessage({type:'rakazo-page:list',source:'items',
                id:'record-details',read:{details:editing.id}},'*')
              onFinish()
            }} />
        ) : null}`)
const managed=await build({...common,entryPoints:['packages/page-kit/src/runtime.tsx'],
  format:'iife',platform:'browser',target:['es2020','safari15'],jsx:'automatic',outfile:file('records.js'),
  plugins:[{name:'hivebot-record-details',setup(builder){
    builder.onLoad({filter:/[\\/]kit[\\/]records\.tsx$/},args=>{
      assert.equal(args.path,resolve(recordsPath))
      return {contents:adapted,loader:'tsx'}
    })
  }}]})
assert.match(readFileSync(file('records.js'),'utf8'),/record-details/)
assert.ok(!/<\/script/i.test(readFileSync(file('records.js'),'utf8')))
await build({...common,entryPoints:['packages/core/src/calendar/local-day.ts'],
  format:'esm',platform:'browser',target:'es2020',outfile:file('local-day.js')})
const definitions=readFileSync('packages/db/src/artifacts/collections.ts','utf8')
const fields=definitions.match(/export const DEFAULT_CALENDAR_FIELDS: CollectionField\[\] = (\[[\s\S]*?\n\]);/)
assert.ok(fields,'Review the system calendar fields')
await import('./event-bundle.mjs')
// Keep the pinned Markdown renderer and its schema. The desktop supplies
// visible local rows in place of Prisma and API-specific authorization.
const originalChat=readFileSync('apps/api/src/threads/chat-export.ts','utf8')
const dismissed=readFileSync('apps/api/src/account/onboarding.ts','utf8').match(/export const FOCUS_DISMISSED_ANSWER_ID = .*?;/)
const chatLimit=originalChat.match(/const EXPORT_MAX_MESSAGES = [\d_]+;/)
assert.ok(dismissed&&chatLimit)
function extract(text,start,end){
  const a=text.indexOf(start),b=text.indexOf(end,a)
  assert.ok(a>=0&&b>a,'Review upstream export changes')
  return text.slice(a,b)
}
writeFileSync('chat-markdown.ts',[
  'import {MessageBlock,AGENT_IMPORT_ASK_ACTION_ID} from "./packages/contracts/src/threads/message-blocks.ts"',
  'import {visibleTranscriptBlock} from "./packages/contracts/src/meetings/meeting-transcript.prompt.ts"',
  'import {askOptionLetter,isSecretAskBlock,isQuestionAskBlock} from "./packages/core/src/asks/ask-kind.ts"',
  'import {resolveAskChoice} from "./packages/core/src/asks/answerable-ask.ts"',
  'import {isDeliveryMessage,isPeerReceiptBlocks} from "./packages/core/src/messages/message-visibility.ts"',
  'import {productTextLines} from "./packages/core/src/messages/product-text.ts"',
  'import {formatCompactDuration} from "./packages/core/src/routines/routine-runs.ts"',
  'export {MAX_RPC_RESPONSE_BYTES} from "./packages/core/src/primitives/response-bytes.ts"',
  'export '+chatLimit[0],dismissed[0],
  extract(readFileSync('packages/db/src/history/history-text.ts','utf8'),'function objectBlocks','export function historyReadText'),
  extract(originalChat,'export function chatExportFileName','export async function exportChat')
].join('\n'))
// Keep the original Exact projection, checkout data delimiters and English
// prompts. DS-Bot supplies the Chinese labels instead of the Lingui runtime.
writeFileSync('product-core.ts',[
  'export * from "./packages/core/src/messages/product-card.ts"',
  'export * from "./packages/core/src/messages/product-text.ts"',
  'export * from "./packages/core/src/messages/restock-notify.ts"',
].join('\n'))
for(const path of ['apps/exact/logic/thread/product-cards.ts','packages/i18n/src/products/product-buy.prompt.ts','packages/i18n/src/restock-notify.ts']){
  let text=readFileSync(path,'utf8')
  text=text.replace(/from "@rakazo\/core(?:\/thread-cards)?"/g,'from "./product-core"')
    .replace('import { t } from "@lingui/core/macro";','const t=String.raw;')
  assert.ok(!text.includes('@rakazo/core')&&!text.includes('@lingui/'))
  writeFileSync(path.split('/').at(-1),text)
}
const chart=await build({...common,entryPoints:['packages/core/src/plot/chart-runtime.ts'],
  platform:'browser',format:'iife',target:'es2020',outfile:file('chart.js')})
// Use the same membership rule for preview and commit. Keep DB code out of the desktop.
const nameSource=readFileSync('apps/api/src/routes/bots.ts','utf8')
const copyName=nameSource.match(/function duplicateBotName\(name: string\) \{[^]*?\n\}/)?.[0]
assert.ok(copyName)
const groupRules=[
  extract(readFileSync('packages/contracts/src/spaces/groups.ts','utf8'),
    'export const GROUP_MEMBER_MIN','/** Preserve pick order'),
  extract(readFileSync('packages/core/src/bots/display-name.ts','utf8'),
    'export function isOpaqueName','export function accountDisplay'),
  'export '+copyName,
  'export '+extract(readFileSync('packages/adapters/src/bots/child-bots.ts','utf8'),
    'function groupsDissolvedByRemovingBot','/** The groups '),
].join('\n')
writeFileSync('group-rules.ts',groupRules)
const host=await build({...common,stdin:{resolveDir:process.cwd(),contents:[
  "export * from './group-rules.ts'",
  "export {peerConversations} from './packages/core/src/peers/peer-messages.ts'",
  "export * from './event-entry.ts'",
  "export * from './chat-markdown.ts'",
  "export {skippedImageMarker} from './packages/core/src/messages/attachments.prompt.ts'",
  "import {isModelImageBlock} from './packages/contracts/src/threads/message-blocks.ts'",
  extract(readFileSync('packages/core/src/messages/attachments.ts','utf8'),'export function skippableMessageImages','export function attachmentKindForMimeType'),
  'export const DEFAULT_CALENDAR_FIELDS = '+fields[1],
  "export {buildComposerMentionOptions, resolveComposerSendPlan} from './packages/core/src/composer/composer-mentions.ts'",
  "export {routineRunAt,routineRunLateness,formatCompactDuration,routineHistoryPage} from './packages/core/src/routines/routine-runs.ts'",
  "export {calendarOccurrences} from './packages/core/src/calendar/occurrences.ts'",
  "export {CalendarEntrySchema,CalendarRangeInput,CreateCalendarEntryInput,UpdateCalendarEntryInput,DeleteCalendarEntryInput} from './packages/contracts/src/artifacts/calendar.ts'",
  "export {pageCollectionBindings} from './packages/page-kit/src/compile.ts'",
  "export {collectionRecordTitle} from './packages/core/src/collections/record-format.ts'",
  "export {CollectionRecordRelationLinkSchema,CollectionRecordActivitySchema} from './packages/contracts/src/artifacts/collections.ts'",
  "export {parseRecordValues} from './packages/core/src/collections/record-values.ts'",
  "export {CreateCollectionInput,UpdateCollectionInput,defaultCollectionFields} from './packages/contracts/src/artifacts/collections.ts'",
  "export {ReadPageCollectionInputSchema,WritePageCollectionInputSchema,PageCollectionReadSchema,PageCollectionWriteSchema} from './packages/contracts/src/artifacts/page-collections.ts'",
  "export {checkPageSource} from './packages/page-kit/src/validate.ts'",
  "export * from './product-core.ts'",
  "export * from './product-cards.ts'",
  "export * from './product-buy.prompt.ts'",
  "export * from './restock-notify.ts'",
  "export {ProductsInputSchema,ProductItemSchema} from './packages/contracts/src/threads/message-blocks.ts'",
  "export {mentionedGroupBotIds} from './packages/core/src/composer/group-mentions.ts'",
  "export {assertPlotDataWithinLimits,supportedPlotNames} from './packages/core/src/plot/plot-spec.ts'",
  "export {searchChartCatalog} from './packages/core/src/plot/plot-catalog.ts'",
  "export {chartViewerDocument,pageViewerDocument,pageStateRequest,pageAskRequest,pageRoutineActionRequest} from './packages/core/src/computers/artifact-sandbox.ts'",
  "export {PageStateSchema,pageStateBytes} from './packages/contracts/src/artifacts/page-reader-state.ts'",
].join('\n'),loader:'ts'},format:'cjs',platform:'node',target:'node24',outfile:file('compiler.cjs')})
const compiler=createRequire(import.meta.url)(file('compiler.cjs'))
assert.equal(compiler.GROUP_MEMBER_MIN,2)
assert.equal(compiler.duplicateBotName('Launch'),'Launch copy')
const fixture='export default function Plan(){const [n,set]=usePageState("count",0);return <Page title="Plan"><Button label="Ask" onClick={()=>askBot("Next?").then(()=>set(n+1))}/></Page>}'
const checked=compiler.checkPageSource(fixture)
assert.equal(checked.ok,true,JSON.stringify(checked.errors))
assert.deepEqual(checked.abilities,['ask'])
assert.equal(compiler.checkPageSource('import fs from "node:fs";'+fixture).ok,false)
assert.ok(!/<\/script/i.test(readFileSync(file('runtime.js'),'utf8')))
const web=await (await import('./web-bundle.mjs')).compileWeb(build,common,file)
// Keep the upstream editor state and renderer, binding to the desktop's
// React instance and native sharp. No Prisma, web transport or global logger.
const marksPath='./packages/contracts/src/artifacts/image-markup.ts'
const hook=readFileSync('packages/chat-ui/src/use-image-markup.ts','utf8')
const cleanup='import { bestEffort } from "@rakazo/logging/best-effort";'
assert.ok(hook.includes(cleanup))
writeFileSync('markup-hook.ts',hook.replace(cleanup,
  'const bestEffort = (_:string,task:Promise<unknown>) => task.catch(()=>undefined)'))
const edit=await build({...common,alias:{...common.alias,
    '@rakazo/core':'./packages/core/src/primitives/client-id.ts','@rakazo/contracts':marksPath},
  stdin:{resolveDir:process.cwd(),contents:[
    "export {useImageMarkup} from './markup-hook.ts'",
    "export {isMarkableImageMimeType,IMAGE_MARK_NOTE_MAX_LENGTH,IMAGE_MARK_LAYERS,imageMarkAnchor,imageMarkBox,imageMarkPointAt} from '"+marksPath+"'",
  ].join('\n')},external:['react'],platform:'browser',format:'esm',target:'es2020',outfile:file('image-marks.mjs')})
const slots=extract(readFileSync('apps/api/src/content/artifact-markup.ts','utf8'),
  'const MAX_CONCURRENT_MARKUP_RENDERS','/**\n * A copy of a picture in this chat')
writeFileSync('image-contracts.ts',"export * from '"+marksPath+"'\nexport {ATTACHMENT_MAX_BYTES} from './packages/contracts/src/threads/attachments.ts'")
const render=await build({...common,alias:{...common.alias,'@rakazo/contracts':'./image-contracts.ts'},
  stdin:{resolveDir:process.cwd(),loader:'ts',contents:[
    "export * from './packages/adapters/src/media/image-markup.ts'",
    "export {ImageMarksSchema,isMarkableImageMimeType} from '"+marksPath+"'",
    slots
  ].join('\n')},external:['sharp'],platform:'node',format:'cjs',target:'node24',outfile:file('image-render.cjs')})
// Bind the original playback lifecycle to the desktop chunk reader. Cancel
// outstanding reads as well as releasing the blob on unmount.
const playbackHook=extract(readFileSync('apps/web/src/components/messages/ArtifactFileCard.tsx','utf8'),
  'function useArtifactPlayback(', 'type PlayableArtifactProps')
  .replace('= { cancelled: false, started: false }','= { cancelled: false, started: false, controller: new AbortController() }')
  .replace('current.cancelled = true;', 'current.cancelled = true; current.controller.abort();')
  .replace('fetchArtifactBytes(target, artifactId)', 'target(current.controller.signal)')
assert.ok(playbackHook.includes('target(current.controller.signal)') && playbackHook.includes('current.controller.abort()')
  && playbackHook.includes('controller: new AbortController()'))
const playback=await build({...common,stdin:{resolveDir:process.cwd(),loader:'ts',contents:[
  "import {useEffect,useRef,useState} from 'react'",
  "export {artifactPreviewKind} from './packages/contracts/src/threads/attachments.ts'",
  'export '+playbackHook,
].join('\n')},external:['react'],platform:'browser',format:'esm',target:'es2020',outfile:file('playback.mjs')})
// Use the original extraction, ordering and spreadsheet escaping. Only the
// default messages are needed from the React context in the utility bundle.
const chatUI='packages/chat-ui/src/'
writeFileSync(chatUI+'markdown-copy.ts',extract(readFileSync(chatUI+'markdown-copy.tsx','utf8'),
  'export const defaultMarkdownCopy:', 'const MarkdownCopyContext'))
const tables=await build({...common,
  alias:{'@rakazo/contracts':'./packages/contracts/src/text/markdown-text.ts'},
  stdin:{resolveDir:process.cwd(),loader:'ts',contents:[
    "export * from './packages/chat-ui/src/table-utils.ts'",
    "export {defaultMarkdownCopy} from './packages/chat-ui/src/markdown-copy.ts'"
  ].join('\n')},platform:'browser',format:'esm',target:'es2020',outfile:file('table-utils.mjs')})
const scroll=await build({...common,stdin:{resolveDir:process.cwd(),loader:'ts',contents:[
  "export * from './apps/web/src/lib/chat/transcript-scroll.ts'",
  "export {needsTimeSeparator} from './packages/core/src/messages/time-separators.ts'"
].join('\n')},
  platform:'browser',format:'esm',target:'es2020',outfile:file('transcript-scroll.mjs')})
const history=await build({...common,stdin:{resolveDir:process.cwd(),loader:'ts',
  contents:"export {loadPeerHistory} from './packages/core/src/peers/peer-history.ts'"},
  platform:'browser',format:'esm',target:'es2020',outfile:file('peer-history.mjs')})
const diffSource=readFileSync('packages/core/src/bots/instruction-diff.ts','utf8')
const markerSource=readFileSync('packages/core/src/messages/events.ts','utf8')
const marker=markerSource.match(/^export const REDACTED_MARKER = .+;$/m)?.[0]
const limit=readFileSync('packages/contracts/src/bots/bot.ts','utf8').match(/^export const BOT_INSTRUCTIONS_MAX_LENGTH = 20000;$/m)?.[0]
assert.ok(marker && limit && diffSource.startsWith('import { REDACTED_MARKER }'))
const helper=await build({...common,stdin:{resolveDir:process.cwd(),loader:'ts',contents:[
  extract(readFileSync('packages/contracts/src/bots/bot.ts','utf8'),
    'export const BOT_DESCRIPTION_MAX_LENGTH', 'export const BOT_INSTRUCTIONS_MAX_LENGTH'),
  readFileSync('packages/core/src/primitives/slice-well-formed.ts','utf8'),
  readFileSync('apps/web/src/lib/bots/bot-profile-patch.ts','utf8').replace(/^import .*$/gm,''),
  marker, limit, diffSource.slice(diffSource.indexOf('\n')),
  extract(readFileSync('packages/core/src/runs/run-state.ts','utf8'),
    'export const STOPPED_HELPER_RESULT', '/** A helper only holds up computer operations'),
  extract(readFileSync('apps/web/src/lib/chat/tool-activity-preference.ts','utf8'),
    'export function normalizeToolActivityEnabled', 'export const toolActivityPreference'),
  extract(readFileSync('apps/web/src/lib/models/composer-model-picker-preference.ts','utf8'),
    'export function normalizeComposerModelPicker', 'export const composerModelPickerPreference')
].join('\n')
},platform:'browser',format:'esm',target:'es2020',outfile:file('helper.mjs')})
const attachmentSource=readFileSync('packages/core/src/messages/attachments.ts','utf8')
const attachments=await build({...common,stdin:{resolveDir:process.cwd(),loader:'ts',contents:[
  "import {isAllowedAttachmentMimeType} from './packages/contracts/src/threads/attachments.ts'",
  "export {isAttachmentAudioMimeType,artifactPreviewKind} from './packages/contracts/src/threads/attachments.ts'",
  "export * from './packages/core/src/calls/speech-rate.ts'",
  "export * from './apps/web/src/lib/pages/file-preview-selection.ts'",
  extract(attachmentSource,'const EXTENSION_MIME_TYPES:', 'const OFFICE_MIME_TYPES:'),
].join('\n')},platform:'browser',format:'esm',target:'es2020',outfile:file('attachments.mjs')})
const {diagramBundle}=await import('./diagram-bundle.mjs')
const diagrams=await diagramBundle(common,file,extract)
// Share the pinned chat site boundary (including private suffixes) with the
// desktop settings list. Keep the upstream URL parser out of the React layer.
const linksText=readFileSync('packages/core/src/user-markdown/links.ts','utf8')
const linkPolicy=await build({...common,alias:{'@rakazo/contracts':'./packages/contracts/src/text/trim-chars.ts'},
  format:'esm',platform:'browser',target:'es2020',outfile:file('chat-links.mjs'),
  stdin:{resolveDir:process.cwd(),loader:'ts',contents:[
    "import {urlSite} from './packages/core/src/primitives/egress.ts'",
    extract(linksText,'export const protocolPattern', 'const safeProtocols'),
    extract(linksText,'export function normalizeMarkdownUrl(', 'export function sanitizeMarkdownUrl('),
    extract(readFileSync(chatUI+'markdown.ts','utf8'),'const httpUrlProtocols =','const imageLinkProtocols =')
  ].join('\n')}})
// Exact's board accepts a transport and a bot-name lookup. Keep the actual
// actions, legacy archive handling, labels and wire payloads from the pin.
const boardSource=readFileSync('apps/exact/logic/board/board.ts','utf8')
const shapes=readFileSync('apps/exact/src/board/shapes.contract','utf8')
function choicesOf(name,expected){
  const line=shapes.split('\n').find(s=>s.startsWith('fn '+name+'('))
  const pairs=[...line.matchAll(/LabeledChoice\(key="([^"]+)", label="([^"]+)"\)/g)].map(m=>m.slice(1))
  assert.deepEqual(pairs.map(x=>x[0]),expected)
  return JSON.stringify(Object.fromEntries(pairs))
}
const ticketDrag=await build({...common,format:'esm',platform:'browser',target:'es2020',
  outfile:file('ticket-drag.mjs'),external:['react'],entryPoints:['packages/ui-web/src/hooks/use-column-drag.ts']})
// Only reviewed templates, no connector catalog or remote code.
// The desktop supplies a bounded anonymous GitHub reader. Do not import
// server fetch implementations or inherit operator environment credentials.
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
const connected=await build({...common,stdin:{loader:'ts',contents:extract(
  readFileSync('apps/api/src/bots/hidden-turns.prompt.ts','utf8'),
  'export function mcpConnectedPrompt(', 'export function appConnectedPrompt(')},
  platform:'node',format:'esm',target:'node24',outfile:file('connected.mjs')})
const grants=readFileSync('packages/core/src/integrations/mcp-server-update.ts','utf8')
const toolAccess=await build({...common,stdin:{resolveDir:process.cwd(),loader:'ts',contents:[
  "import {McpToolNamesSchema} from './packages/contracts/src/integrations/mcp.ts'",
  extract(markerSource,'export function humanizeToolName(', '/** Reverses humanizeToolName'),
  grants.slice(grants.indexOf('export type McpToolDraft ='))
].join('\n')},platform:'neutral',format:'esm',target:'es2020',outfile:file('tool-access.mjs')})
const suggestionSource=readFileSync('packages/db/src/bots/memory-suggestions.ts','utf8')
const reviewKit=await build({...common,stdin:{resolveDir:process.cwd(),loader:'ts',contents:[
  "export * from './packages/adapters/src/memory/memory-suggestions.prompt.ts'",
  "export {looksLikeCredential} from './packages/core/src/agent-import/credentials.ts'",
  "export {MEMORY_SUGGESTION_MAX_LENGTH,MemorySuggestionListSchema,ReviewMemorySuggestionInput} from './packages/contracts/src/bots/bot-memory.ts'",
  extract(suggestionSource,'const SUGGESTION_SELECT =','/**\n * Pending suggestions the actor may see'),
  'export {PENDING_SUGGESTIONS_PER_MEMBER}'
].join('\n')},platform:'node',format:'cjs',target:'node22',outfile:file('review-notes.cjs')})
const teachKit=await build({...common,stdin:{resolveDir:process.cwd(),loader:'ts',contents:[
  "export * from './packages/core/src/skills/teach-playbook.ts'",
  "export {DEFAULT_TEACH_RECORDING_TTL_MS} from './packages/core/src/skills/teach-recording.ts'",
  "export {SkillPlaybookSchema,TeachRecordingEventSchema} from './packages/contracts/src/skills/taught-skills.ts'"
].join('\n')},platform:'node',format:'cjs',target:'node22',outfile:file('teach-skills.cjs')})
const importKit=await build({...common,stdin:{resolveDir:process.cwd(),loader:'ts',contents:[
  "export * from './packages/core/src/agent-import/index.ts'",
  "export {parseSkillMd} from './packages/core/src/skills/agent-skill.ts'"
].join('\n')},platform:'node',format:'cjs',target:'node22',outfile:file('agent-import.cjs')})
const templateSource=readFileSync('packages/core/src/bots/bot-templates.ts','utf8')
const zhCatalog=new Map()
for(const block of readFileSync('packages/i18n/locales/zh-CN/messages.po','utf8').split('\n\n')){
  if(!block.includes('bot-template-copy.ts'))continue
  const entries=block.split(/^msg(?:id|str) /m).slice(1)
  if(entries.length===2)zhCatalog.set(...entries.map(item=>item.trim().split('\n').map(s=>JSON.parse(s)).join('')))
}
assert.ok(zhCatalog.has("Morning briefing"))
const templateKit=await build({...common,stdin:{resolveDir:process.cwd(),loader:'ts',contents:[
  extract(templateSource,'export const BOT_TEMPLATES:', 'export function botTemplateApps('),
  templateSource.slice(templateSource.indexOf('export function botTemplateInstructionsText(')),
  'export const translated='+JSON.stringify(Object.fromEntries(zhCatalog))
].join('\n')},platform:'node',format:'esm',target:'node22',outfile:file('bot-templates.mjs')})
const workList=await build({...common,entryPoints:['packages/core/src/bots/open-work-list.ts'],
  platform:'neutral',format:'esm',target:'es2020',outfile:file('open-work-list.mjs')})
const workSource=readFileSync('packages/adapters/src/runtime/context/scratchpad-context.ts','utf8')
assert.ok(workSource.includes('function formatOpenItems('))
const workKit=await build({...common,stdin:{resolveDir:process.cwd(),loader:'ts',contents:[
  "export * from './packages/adapters/src/tasks/scratchpad-tools.ts'",
  "export {CreateScratchpadItemInput} from './packages/contracts/src/bots/scratchpad.ts'",
  "import {byteLength,truncateUtf8} from './packages/core/src/primitives/utf8.ts'",
  "import {escapePromptData} from './packages/contracts/src/text/prompt-data.ts'",
  "import {scratchpadCompletedNote,SCRATCHPAD_CLOSING,SCRATCHPAD_CUT_HINT,SCRATCHPAD_PREAMBLE,scratchpadMoreItemsNote,scratchpadParkedNote} from './packages/adapters/src/runtime/context/scratchpad-context.prompt.ts'",
  extract(workSource,'const MAX_SCRATCHPAD_CONTEXT_BYTES','type ScratchpadScope'),
  workSource.slice(workSource.indexOf('function formatOpenItems(')),
  "export {formatOpenItems,MAX_SCRATCHPAD_CONTEXT_BYTES,scratchpadCompletedNote,escapePromptData,truncateUtf8,byteLength}"
].join('\n')},platform:'node',format:'esm',target:'node22',outfile:file('open-work.mjs')})
const tickets=await build({...common,format:'esm',platform:'neutral',target:'es2020',outfile:file('tickets.mjs'),
  stdin:{loader:'ts',contents:[
    'export const statuses='+choicesOf('ticketStatuses',['todo','doing','review','blocked','done','closed']),
    'export const priorities='+choicesOf('ticketPriorities',['low','normal','high','urgent']),
    'export function board(rpc,chatName,isGone){',
    'const Refusal=Error,reply=work=>work()',
    boardSource.slice(boardSource.indexOf('type Card =')).replace('export const boardSources:', 'const boardSources:'),
    'return { ...boardSources, card }}',
  ].join('\n')}})
const teamKit=await build({...common,format:'esm',platform:'node',target:'node22',outfile:file('team-kit.mjs'),
  // The upstream skill parser's YAML dependency loads Node built-ins via CommonJS.
  banner:{js:common.banner.js+"\nimport {createRequire} from 'node:module';const require=createRequire(import.meta.url);"},
  stdin:{resolveDir:process.cwd(),loader:'ts',contents:[
    'export {createORPCClient} from "@orpc/client"',
    "export {parseSkillMd,extractForcedSkillName,extractRoutineSkillMentions} from './packages/core/src/skills/agent-skill.ts'",
    "export {looksLikeCredential,containsRandomToken} from './packages/core/src/agent-import/credentials.ts'",
    "export {AiConsentStatusSchema,AI_DISCLOSURE_VERSION} from './packages/contracts/src/account/ai-consent.ts'",
    "export {BotTemplateContentSchema,BotTemplateListingSchema,BotTemplateSharingSchema,BotTemplateShareSchema,CreateBotFromTemplateInput,ReviewBotTemplateShareInput,ShareBotTemplateInput} from './packages/contracts/src/bots/bot-template.ts'",
    'export {RPCLink} from "@orpc/client/fetch"',
    "export {isSecretAskBlock,isQuestionAskBlock} from './packages/core/src/asks/ask-kind.ts'",
    extract(readFileSync('packages/contracts/src/artifacts/page-apps.ts','utf8'),
      'export const PAGE_WEB_APP_SPACE_PARAM =', ';')+';',
    extract(readFileSync('packages/contracts/src/threads/external-conversations.ts','utf8'),
      'export function externalConversationAsksPath(', '/** A team-chat conversation'),
    extract(readFileSync('packages/contracts/src/threads/message-blocks.ts','utf8'),
      'export const AGENT_IMPORT_ASK_ACTION_ID =', ';')+';',
    extract(readFileSync('apps/web/src/lib/query/rpc.ts','utf8'),
      'export function withSpaceHeaders(', 'const responseListeners').replace('selectedSpaceId()', 'null'),
    extract(readFileSync('packages/core/src/asks/answerable-ask.ts','utf8'),
      'export function askSelection(', 'export function toggleAskChoice('),
  ].join('\n')}})
const teamRuntime=await import(pathToFileURL(file('team-kit.mjs')).href)
assert.equal(teamRuntime.parseSkillMd('---\nname: Digest\ndescription: Prepare an update\n---\nHello').body.trim(),'Hello')
const steps=await build({...common,format:'esm',platform:'browser',target:'es2020',outfile:file('tool-steps.mjs'),
  stdin:{resolveDir:process.cwd(),loader:'ts',contents:[
    extract(markerSource,'export function humanizeToolName(', '/** "GMAIL_SEND_EMAIL"'),
    extract(markerSource,'export function appendToolStep(', '/** Puts a note on the newest step'),
    extract(readFileSync('packages/core/src/routines/routine-runs.ts','utf8'),
      'export function formatCompactDuration(', '/** When a run is shown'),
    extract(readFileSync('apps/web/src/lib/chat/tool-activity-view.ts','utf8'),
      'export function toolStepCount(', 'export function renderableMessageBlocks('),
    extract(readFileSync('apps/web/src/components/messages/ToolActivityDisclosure.tsx','utf8'),
      'export const LIVE_TOOL_STEP_WINDOW', 'export function ToolSteps('),
  ].join('\n')}})
const retry=await build({...common,format:'esm',platform:'browser',target:'es2020',outfile:file('run-retry.mjs'),
  stdin:{resolveDir:process.cwd(),loader:'ts',contents:[
    extract(readFileSync('packages/core/src/runs/run-state.ts','utf8'),
      'export function canRetryRun(', 'export const BACKGROUND_HELPER_TRIGGER'),
    extract(readFileSync('packages/core/src/runs/run-error.ts','utf8'),
      'export function runErrorOffersRetry(', 'export function isPausedModelEndpoint('),
    readFileSync('apps/web/src/lib/chat/run-error-storage.ts','utf8'),
  ].join('\n')}})
const newBot=await build({...common,format:'esm',platform:'browser',target:'es2020',outfile:file('new-bot.mjs'),
  stdin:{resolveDir:process.cwd(),loader:'ts',contents:[
    extract(readFileSync('packages/core/src/bots/bot-look.ts','utf8'),
      'export function pickLeastUsed', '/** An existing bot'),
    'export '+extract(readFileSync('apps/web/src/pages/shell/bots/avatar-download.ts','utf8'),
      'function avatarFileBase(', 'function rasterExtension(')
  ].join('\n')}})
const choices=await build({...common,format:'esm',platform:'browser',target:'es2020',outfile:file('ask-choices.mjs'),
  stdin:{resolveDir:process.cwd(),loader:'ts',contents:extract(
    readFileSync('packages/core/src/asks/answerable-ask.ts','utf8'),
    'export function askSelection(', 'export function selectedAskActionLabel(')}})
const licenses=new Map()
for(const result of [browser,managed,host,web,edit,render,playback,attachments,chart,helper,history,scroll,tables,diagrams,linkPolicy,choices,newBot,retry,steps,teamKit,market,pluginSearch,toolAccess,connected,reviewKit,teachKit,importKit,templateKit,workList,workKit,tickets,ticketDrag]){
  for(const {inputs} of Object.values(result.metafile.outputs))for(const path of Object.keys(inputs)){
    if(!path.startsWith('node_modules/'))continue
    const folder=path.match(/^node_modules\/(?:@[^/]+\/)?[^/]+/)[0]
    if(licenses.has(folder))continue
    const pkg=JSON.parse(readFileSync(join(folder,'package.json')))
    const license=['LICENSE','LICENSE.md','LICENSE.txt','LICENSE-MIT','license','license.md','LICENSE-MIT.txt','COPYING','license.txt']
      .map(f=>join(folder,f)).find(existsSync)
    if(!license&&pkg.name==='fastdom'){
      const notice=readFileSync(join(folder,'README.md'),'utf8').split('## License')[1]
      assert.match(notice,/Copyright.*Wilson Page/)
      assert.match(notice,/THE SOFTWARE IS PROVIDED/)
      licenses.set(folder,pkg.name+' '+pkg.version+' '+pkg.license+'\n'+notice)
      continue
    }
    assert.ok(license,'Missing license for '+folder)
    licenses.set(folder,pkg.name+' '+pkg.version+' '+pkg.license+'\n'+readFileSync(license,'utf8'))
  }
}
writeFileSync(file('third-party.txt'),[...licenses.values()].sort().join('\n\n'))
console.log('PASS Rakazo Page Kit compile and runtime, bundled license files:',licenses.size)
