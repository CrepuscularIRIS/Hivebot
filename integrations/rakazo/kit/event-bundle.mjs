// Only run on the fresh staging tree from the pinned Git archive.
// Keep HTTP limits, schema handling, cursor and filter decisions from Rakazo.
// Substitute DS-Bot for the platform logger and database / OAuth services.
import {readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'

const read=path=>readFileSync(path,'utf8')
function part(path,from,to){
  const source=read(path)
  assert.equal(source.split(from).length,2,from)
  if(to)assert.equal(source.split(to).length,2,to)
  const cut=source.slice(source.indexOf(from),to?source.indexOf(to):undefined)
  assert.ok(cut)
  return cut
}
const mcp='packages/adapters/src/mcp/'
for(const [path,levels] of [['mcp-request-protocol.ts','../../../'],['events/event-protocol.ts','../../../../']]){
  const file=mcp+path
  const source=read(file)
  assert.ok(source.includes('from "@rakazo/core"'))
  writeFileSync(file,source.replace('from "@rakazo/core"','from "'+levels+'../event-http.ts"')
    .replace('import { bestEffort } from "@rakazo/logging";','const bestEffort=async(_,work)=>{try{await work}catch{}};'))
}
writeFileSync('event-http.ts',[
  'export * from "./packages/core/src/primitives/http-response.ts"',
  'export {withAbort} from "./packages/core/src/primitives/async.ts"'
].join('\n'))
writeFileSync('event-entry.ts',[
  'import {createHash} from "node:crypto"',
  'import {eventList,McpEventRequestError} from "./packages/adapters/src/mcp/events/event-protocol.ts"',
  'export * from "./packages/adapters/src/mcp/events/event-protocol.ts"',
  'import {mcpHeaderParams} from "./packages/adapters/src/mcp/mcp-param-headers.ts"',
  'export * from "./packages/adapters/src/mcp/mcp-param-headers.ts"',
  'import {McpEventArgumentFieldSchema} from "./packages/contracts/src/routines/routine-watch.ts"',
  // Files use the original compareReading, with no value secrets. DS-Bot
  // masks the resulting relative names before they leave the host.
  'const RoutineWatchError=Error',
  'const redactSecrets=(value,secrets)=>{if(secrets.length)throw Error("Unsupported watch secrets");return value}',
  part('packages/adapters/src/routines/routine-watch-reading.ts','export const MAX_TRACKED_ENTRIES','export function readItems'),
  part('packages/adapters/src/routines/routine-watch-reading.ts','export function sha256','export function toolResultText'),
  'export {RoutineWatchSchema,ROUTINE_WATCH_DEFAULT_MINUTES,ROUTINE_WATCH_MIN_MINUTES} from "./packages/contracts/src/routines/routine-watch.ts"',
  'export {McpRoutineEventTypeSchema,McpRoutineEventSchema} from "./packages/contracts/src/routines/routine-watch.ts"',
  'export {RoutineEventFilterSchema} from "./packages/contracts/src/routines/routine-subscriptions.ts"',
  part('packages/core/src/routines/mcp-event-draft.ts','export function readMcpEventArguments'),
  part('packages/core/src/routines/inbound-routine.ts','const EVENT_PATH_MAX_DEPTH','export function routinesStartedBy'),
  part(mcp+'events/event-client.ts','async function pollTypes','export async function validateMcpRoutineEvent'),
  part('packages/adapters/src/routines/routine-mcp-watch.ts','const NO_MATCHING_EVENT'),
  'export {pollTypes,argumentFields,acceptsArguments}'
].join("\n"))
