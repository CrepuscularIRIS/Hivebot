// Stage only the public GET and product readers. Do not install server DNS
// hooks, write to the upstream audit DB or emit URLs to server logs.
import {writeFileSync} from 'node:fs'

export async function compileWeb(build,common,file){
  writeFileSync('watch-local.ts',[
    'export const getLogger=()=>({warn(){},info(){}})',
    'export const recordSecurityEvent=()=>{}',
    'export {wallClock} from "./packages/core/src/primitives/time"',
    'export {withAbort} from "./packages/core/src/primitives/async"',
    'export {isAbandonedRequest} from "./packages/core/src/primitives/user-error"',
    'export {parseRetryAfter} from "./packages/core/src/primitives/retry-policy"',
    'export {ResponseTooLargeError,readBoundedResponseBytes} from "./packages/core/src/primitives/response-bytes"',
    'export {flatProductText} from "./packages/core/src/messages/product-text"',
    // Only readJsonItems with no credentials. Do not silently serve other callers.
    'export function redactSecrets(value,secrets){if(secrets.length)throw Error("Unsupported secrets");return value}',
    'export function eventPassesFilter(){throw Error("Unsupported filter")}',
    'export function jsonRoutineEvent(){throw Error("Unsupported event")}'
  ].join('\n'))
  return build({...common,alias:{...common.alias,
    '@rakazo/core':'./watch-local.ts',
    '@rakazo/core/egress':'./packages/core/src/primitives/egress.ts',
    '@rakazo/db':'./watch-local.ts','@rakazo/logging':'./watch-local.ts'},
    stdin:{resolveDir:process.cwd(),contents:[
      'export {watchToolRefusal,toolRequiresApproval} from "./packages/core/src/runs/action-approval"',
      'export {resolveWatchArgs} from "./packages/adapters/src/routines/routine-watch-args"',
      'export {fetchSafeWebBytes} from "./packages/adapters/src/web/web-ssrf"',
      'export {readHttp} from "./packages/adapters/src/routines/routine-http-watch"',
      'export {checkRestockPage,compareRestockObservation} from "./packages/adapters/src/routines/routine-restock-watch"',
      'export {readRestockPage} from "./packages/adapters/src/routines/routine-restock-page"',
      'export {RoutineWatchRetry,RoutineWatchError} from "./packages/adapters/src/routines/routine-watch-errors"',
      'export {isBlockedHostname} from "./packages/contracts/src/clients/network-host"',
      'export {urlSite} from "./packages/core/src/primitives/egress"'
    ].join('\n')},format:'cjs',platform:'node',target:'node24',outfile:file('web.cjs')})
}
