"""One-shot discovery and scoped grants on the native DS-Bot capability library."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(src, change):
    host, client = src / 'host', src / 'client'
    shutil.copy(HERE / 'tool-access.mjs', host)
    shutil.copy(HERE / 'tool-server.js', client)
    shutil.copy(HERE / 'tool-approval.mjs', host)
    shutil.copy(HERE / 'tool-approval.js', client)
    change(host / 'tools.js',
           ('const result = await rt.changeCapabilityAttachment(endpoint, args, self)',
            """const result = await rt.changeCapabilityAttachment(endpoint, args, self, exec)
          if (result.message) return result.message"""))
    change(src.parents[1] / 'app/ui/src/session-chat.js',
           ('import { ToolSteps,', """import { ToolApproval, approvalId } from '../../../ds-bot/src/client/tool-approval.js'
import { ToolSteps,"""),
           ('const hasBotToolInTree = block => classifyToolTree(block) > 0',
            'const hasBotToolInTree = block => classifyToolTree(block) > 0 || !!approvalId(block)'),
           ("        case 'tool': return h(SessionToolRow,", """        case 'tool':
          if (!classic && globalThis.dsBotApp?.localDesk && approvalId(row.block))
            return h(ToolApproval,{block:row.block,sessionId,useRoster:resolvedUseRoster,actions,readOnly})
          return h(SessionToolRow,"""))
    with (src.parents[1] / 'app/ui/src/app.css').open('a') as out:
        out.write('\n' + (HERE / 'tool-server.css').read_text())
    change(host / 'channel.js',
           ("'capability-save', 'capability-delete',","'hive-mcp', 'capability-save', 'capability-delete',"),
           ("        case 'capability-save':","""        case 'hive-mcp':
          if (!allowPins || remote || meta?.validatePageAsk) return fail('Desktop only','bot/refused')
          await rt.load()
          return ok(await rt.hiveMcp(body))
        case 'capability-save':"""))
    path = host / 'capabilities.js'
    change(path,
           ("import { createMcpClientLoader }","""import { requestAccess,paintAccess,resumeAccess } from './tool-approval.mjs'
import { mcpConnectedPrompt } from './upstream/page-kit/connected.mjs'
import { activeNames, limited, manage, registerTool } from './tool-access.mjs'
import { createMcpClientLoader }"""),
           ("  const builtinOnly = name =>", """  const activeCaps = bot => activeNames(bot,state.capabilities?.items??{})
  const builtinOnly = name =>"""),
           ("    if (previous && !ui) editCheck", """    if (previous?.hiveManaged && !ui) throw new Error('Only the user can edit a restricted tool server.')
    if (previous && !ui) editCheck"""),
           ("      const transport = body.transport === 'streamable-http' ?", """      if (previous?.hiveManaged) item.hiveManaged = true
      if (previous?.hiveLimits) item.hiveLimits = previous.hiveLimits
      if (previous) item.updatedAt=Math.max(now,previous.updatedAt+1)
      const transport = body.transport === 'streamable-http' ?"""),
           ("        if (!child || !['mcp', 'skill'].includes(child.kind)) throw new Error(`Packs can include",
            """        if (child?.hiveLimits) throw new Error('Remove individual grants before adding this server to a pack.')
        if (!child || !['mcp', 'skill'].includes(child.kind)) throw new Error(`Packs can include"""),
           ("    if (!ui) editCheck(item, botId, 'delete')", """    if (item.hiveManaged && !ui) throw new Error('Only the user can delete a restricted tool server.')
    if (!ui) editCheck(item, botId, 'delete')"""),
           ("      if (nextOwned.length > 0) item.ownedSecrets = nextOwned", """      if (nextOwned.length > 0) item.ownedSecrets = nextOwned
      if (previous?.hiveCards && canonicalJson(mountSpecFor(item)) === canonicalJson(mountSpecFor(previous)))
        item.hiveCards = previous.hiveCards
      if (previous?.hiveLimits && canonicalJson(mountSpecFor(item)) !== canonicalJson(mountSpecFor(previous))) {
        throw new Error('Revoke selected tools before changing this server connection.')
      }"""),
           ("{ name, bot: targetRef, mode }, callerId) => serializeMutation", "{ name, bot: targetRef, mode }, callerId, exec) => serializeMutation"),
           ("    const result = await applyAttachment(target,", """    if (endpoint === 'attach' && process.env.DS_BOT_APP==='1' && exec) {
      if(item.kind==='mcp'){
        if(target!==caller || mode==='catalog') throw new Error('Ask the user to choose this Bot or catalog mode in Shared capabilities.')
        return requestAccess(rt,ensureLibrary(),item,target,exec,commitMutation)
      }
      if(item.items?.some(child=>own(library(),child)?.kind==='mcp')) throw new Error('Ask the user to enable this pack in Shared capabilities.')
    }
    if (endpoint === 'attach' && (item.hiveManaged || item.items?.some(child=>own(library(),child)?.hiveManaged))) {
      throw new Error('Ask the user to grant this server in Shared capabilities.')
    }
    const result = await applyAttachment(target,"""),
           ("    const wasEmpty = beforeCapabilities.length === 0", """    const libraryItems=state.capabilities?.items
    const oldServer=libraryItems?.[name]
    const changedServer=oldServer?.hiveCards ? {...oldServer,updatedAt:Math.max(Date.now(),oldServer.updatedAt+1)} : null
    if(changedServer)paintAccess(changedServer,bot.id,attached,false)
    const wasEmpty = beforeCapabilities.length === 0"""),
           ("          bot.packs = nextPacks", """          bot.packs = nextPacks
          if(changedServer)libraryItems[name]=changedServer"""),
           ("          if (bot.capabilities === nextCapabilities) {", """          if(changedServer && libraryItems[name]===changedServer)libraryItems[name]=oldServer
          if (bot.capabilities === nextCapabilities) {"""),
           ("    const hadCapabilities = Object.hasOwn(bot, 'capabilities')", """    if (limited(own(library(),name),bot.id)) throw new Error('Manage selected tools in Shared capabilities.')
    const hadCapabilities = Object.hasOwn(bot, 'capabilities')"""),
           ("    const desired = bot ? expandCapabilityNames(bot.capabilities, library())", "    const desired = bot ? expandCapabilityNames(activeCaps(bot), library())"),
           ("if ((bot.capabilities ?? []).length === 0 && !loaded.get", "if (activeCaps(bot).length === 0 && !loaded.get"),
           ("const bots = allBots.filter(bot => (bot.capabilities ?? []).length > 0)","const bots = allBots.filter(bot => activeCaps(bot).length > 0)"),
           ("if ((bot?.capabilities ?? []).length > 0 || (loaded.get","if (activeCaps(bot).length > 0 || (loaded.get"),
           ("    const caps = bot.capabilities\n    if (Array.isArray(caps))", "    const caps = activeCaps(bot)\n    if (Array.isArray(caps))"),
           ("      const caps = bot.capabilities\n      key +=", "      const caps = activeCaps(bot)\n      key +="),
           ("null : canonicalJson(mountSpecFor(item))", "null : canonicalJson([mountSpecFor(item),item.hiveLimits??null])"),
           ("update(canonicalJson(configKeyValue))", "update(canonicalJson([configKeyValue,activeItem.hiveLimits?.[bot.id]??null]))"),
           ("            scopedTools.register = (...args) => register(() => tools.register(...args))",
            """            scopedTools.register = definition => registerTool(activeItem,bot.id,definition,
              ()=>{
                const current=own(library(),name)
                if (!mounted.active || !current || !desiredStillIncludes()) return
                if (current.hiveManaged && !limited(current,bot.id) &&
                    !expandCapabilityNames([...(bot.capabilities??[]),...(bot.packs??[])],library()).has(name)) return
                return current
              },
              guarded=>register(()=>tools.register(guarded)))"""),
           ("    capabilityLibraryView: libraryView,", """    hiveMcp(body){
      const run=()=>manage(rt,body,{
        items:ensureLibrary(),commit:commitMutation,
        async host(){
          const plugin=await loadMcpPlugin()
          return ctx.get('mcpClientHost')??new plugin.McpClientHost(ctx)
        },
        async configure(item,bot){
          await rt.loadSecrets?.()
          const names=referencedSecretNames(item)
          if(names.size)await rt.resolveExternalForBot?.(bot.id,{names})
          return configFor(item,bot.id)
        },
        async save(item,bot,names,check){
          const limits={...item.hiveLimits}
          if(names.length)limits[bot.id]=names
          else delete limits[bot.id]
          const updated={...item,hiveManaged:true,updatedAt:Math.max(Date.now(),item.updatedAt+1)}
          paintAccess(updated,bot.id,names.length>0,!!body.card)
          if(Object.keys(limits).length)updated.hiveLimits=limits
          else delete updated.hiveLimits
          const before=bot.capabilities,packs=bot.packs
          const next=(before??[]).filter(name=>name!==item.name)
          const remaining=(packs??[]).filter(name=>name!==item.name)
          const items=ensureLibrary()
          await commitMutation({
            apply(){
              check()
              items[item.name]=updated
              bot.capabilities=next
              bot.packs=remaining
            },
            rollback(){
              if(items[item.name]===updated)items[item.name]=item
              if(bot.capabilities===next)bot.capabilities=before
              if(bot.packs===remaining)bot.packs=packs
            }
          })
          await trackBotAgents(bot)
          void scheduleReconcile()
        }
      })
      if(body?.op==='probe')return run()
      return serializeMutation(run).then(async result=>{
        if(body.op==='select'&&body.card) result.resumed=await resumeAccess(rt,ensureLibrary(),body,mcpConnectedPrompt)
        return result
      })
    },
    capabilityLibraryView: libraryView,"""))
    change(client / 'capability-settings.js',
           ("import { PlusIcon }", """import { Assignments } from './tool-approval.js'
import { ServerTools,restricted } from './tool-server.js'
import { PlusIcon }"""),
           ("    draft && !readOnly ? h(CapabilityForm,", """    h(Assignments,{roster,items}),
    draft && !readOnly ? h(CapabilityForm,"""),
           ('function CapabilityRow({ item, onEdit,','function CapabilityRow({ item, roster, actions, onEdit,'),
           ("  const detail = item.kind === 'pack'", """  const [expanded,open]=useState(false)
  const detail = item.kind === 'pack'"""),
           ("        item.builtin ? null : h('button', { type: 'button', className: 'bt-soft bt-soft-sm', disabled, onClick: onEdit }",
            """        item.kind==='mcp' && !item.builtin ? h(ServerTools,{item,roster,actions,expanded,open,disabled,trigger:true}) : null,
        item.builtin ? null : h('button', { type: 'button', className: 'bt-soft bt-soft-sm', disabled, onClick: onEdit }"""),
           ("t('Click again to delete.') : t('Delete')))))", """t('Click again to delete.') : t('Delete')))),
    expanded && h(ServerTools,{item,roster,actions,expanded,open,disabled,key:item.updatedAt}))"""),
           ("          key: item.name,\n          item,", "          key: item.name,\n          item,roster,actions,"),
           ("      const saved = savedMode(item.name)", """      const grants=item.hiveLimits?.[bot.id]
      if(grants)return restricted(item,grants,statusText(statuses[item.name]))
      const saved = savedMode(item.name)"""))
    change(client / 'team-core/actions.js',
           ("    saveCapability: capability =>", """    saveServerTools: request => after(call('hive-mcp',request)),
    saveCapability: capability =>"""))
