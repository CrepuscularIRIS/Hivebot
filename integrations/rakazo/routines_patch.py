"""Extend the stock schedule form and DSH service. No second timer or task store."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    host = client.parent / 'host'
    for name in ('event-source.mjs','routine-events.mjs'):
        shutil.copy(HERE / name, host)
    shutil.copy(HERE / 'routine-event-ui.js', client)
    change(host / 'plugins/index.js',
           ("  rt.plugins = {", """  // Only already activated, non-slot MCP servers available to this bot.
  // The private config stays inside the host. Recheck it before every fetch.
  rt.prepareHiveEvents=async(botId,serverId)=>{
    if(stopped||isReadOnly()||!rt.botOf(botId))return
    const store=pluginStore()
    const pending=Object.entries(store.enabled).some(([id,enabled])=>{
      if(enabled!==true||(serverId&&id!==serverId)||own(store.offFor,id)?.includes(botId)||
        activeMounts.has('plugin:'+id))return false
      const entry=findKnownEntry(id)
      return entry?.kind==='mcp'&&!entry.slot&&(entry.install?.mcp??entry.mcp)?.transport==='streamable-http'
    })
    if(pending)await reconcileAll()
  }
  rt.hiveEventSources=botId=>{
    if(stopped||isReadOnly()||!rt.botOf(botId))return []
    const store=pluginStore(),sources=[]
    for(const [id,enabled] of Object.entries(store.enabled)){
      if(enabled!==true||own(store.offFor,id)?.includes(botId))continue
      const mount=activeMounts.get('plugin:'+id)
      if(mount?.kind!=='mcp')continue
      const entry=findKnownEntry(id)
      const raw=entry?.install?.mcp??entry?.mcp
      if(entry?.slot||entry?.kind!=='mcp'||raw?.transport!=='streamable-http')continue
      try{
        const config=resolveMcpRuntimeConfig(id,raw)
        if(fingerprint(config)!==mount.configHash)continue
        const url=new URL(config.url)
        if(url.username||url.password||url.hash||!(url.protocol==='https:'||
          (url.protocol==='http:'&&['127.0.0.1','[::1]'].includes(url.hostname))))continue
        const refs=extractSecretRefs({...raw.headers,url:raw.url},'event')
        const secrets=refs.map(key=>rt.secretValue?.(key.split(':').at(-1))).filter(Boolean)
        sources.push({id,name:entry.name,revision:mount.configHash,config:{...config,secrets}})
      }catch{}
    }
    return sources
  }
  rt.plugins = {"""))
    shutil.copy(HERE / 'routines.mjs', host)
    shutil.copy(HERE / 'routine-mentions.mjs', host)
    shutil.copy(HERE / 'routine-chips.js', client)
    shutil.copy(HERE / 'routine-ui.js', client)
    change(host / 'channel.js',
           ("  'schedules', 'schedule-enable',", "  'hive-routine', 'schedules', 'schedule-enable',"),
           ("        case 'schedules':", """        case 'hive-routine': {
          if (remote || process.env.DS_BOT_APP !== '1') return fail('Desktop only','bot/refused')
          await rt.load()
          const lease=rt.teamWriteLease()
          await rt.loadSecrets()
          if(body.action?.startsWith?.('event-')) return ok(await rt.hiveEvents.call(body,()=>rt.assertTeamWriteLease(lease)))
          if(body.action?.startsWith?.('mention-')) return ok(await rt.hiveMentions(body,()=>rt.assertTeamWriteLease(lease)))
          return ok(await rt.hiveRoutine(body,()=>rt.assertTeamWriteLease(lease)))
        }
        case 'schedules':"""))
    change(host / 'schedules.js',
           ("import { defineTool }", "import { routineEvents } from './routine-events.mjs'\nimport { routineMentions } from './routine-mentions.mjs'\nimport { maskSecrets as maskRoutineSecrets } from '../shared/secret-mask.js'\nimport { pageRoutines } from './page-routines.mjs'\nimport { routines,replyAnchor } from './routines.mjs'\nimport { defineTool }"),
           ("const TIMING_KINDS = { at:", "const TIMING_KINDS = { cron:'cron', at:"),
           ("  switch (when?.kind) {", """  switch (when?.kind) {
    case 'cron': {
      if(typeof when.expression!=='string'||when.expression.trim().split(/\\s+/).length!==5)
        throw invalid('Use a five-field cron expression.')
      return {cron:{expression:when.expression.trim(),time_zone:zone}}
    }"""),
           ("      const selector = selectorOf(body.when)", """      if (body.when?.kind==='cron' && (meta?.remote||process.env.DS_BOT_APP!=='1')) throw refused('Desktop only')
      const selector = selectorOf(body.when)"""),
           ("        await service.edit({ id: body.id, action: 'delete' })", """        await service.edit({ id: body.id, action: 'delete' })
        await rt.hiveEvents?.forget(body.id)"""),
           ("  const endpoints = {", """  rt.hiveEvents=routineEvents(rt,()=>service,maskRoutineSecrets)
  if(process.env.DS_BOT_APP==='1'&&typeof ctx.effect==='function'){
    ctx.effect(()=>{
      rt.hiveEvents.start()
      return ()=>rt.hiveEvents.dispose()
    },'Hivebot: authorized MCP event checks')
  }
  rt.hiveMentions=routineMentions(rt,()=>service,maskRoutineSecrets)
  rt.hivePageRoutine=pageRoutines(rt,()=>service,teamTask)
  rt.hiveRoutineContext=message=>message.source?.kind==='schedule'
    ? isScheduleChangeNotice(message) : isContextOnlySource(message.source)
  rt.hiveRoutine=routines({runtime:rt,getService:()=>service,view:schedulesView,teamTask,
    locate:(sid,mid)=>ownerOf(sid)?.roomId?null:replyAnchor(rt,sid,mid),
    timing:when=>timingOf(selectorOf(when)),ownerOf:id=>known(ownerOf(id)),mask:id=>rt.groupVaultMask(id)})
  const endpoints = {"""))
    change(client / 'team-core/actions.js',
           ("    schedules: () => call('schedules'),", """    routine: body => call('hive-routine',body),
    schedules: () => call('schedules'),"""))
    change(client / 'schedules.js',
           ("import { BotAvatar,", """import {RoutineTools,editRoutine,hasRoutines,Zone,localAt,label as routineLabel} from './routine-ui.js'
import { BotAvatar,"""),
           ("  isScript && expanded ? h('div',", """  expanded && !isScript && !readOnly && hasRoutines(actions)
    ? h(RoutineTools,{task,actions,onView,roster,Form:TaskForm}) : null,
  isScript && expanded ? h('div',"""),
           ("function TaskForm({ roster, actions, start,", "function TaskForm({ roster, actions, start, entry,"),
           ("  const [title, setTitle] = useState('')", "  const [title, setTitle] = useState(entry?.title??'')"),
           ("  const [prompt, setPrompt] = useState('')", "  const [prompt, setPrompt] = useState(entry?.prompt??'')"),
           ("  const [kind, setKind] = useState(() => (!canPrompt && canScript ? 'every' : 'daily'))", """  const initial=entry?.kind==='after'?'at':entry?.kind
  const [kind,setKind]=useState(initial??(!canPrompt&&canScript?'every':'daily'))
  const [zone,setZone]=useState(entry?.timeZone??localZone())
  const [expression,setExpression]=useState(entry?.expression??'0 9 * * 1-5')
  const custom=mode==='prompt'&&hasRoutines(actions)
  const choices=custom?[...KINDS,['cron','Cron'],...(initial==='rrule'?[['rrule','Custom schedule']]:[])]:KINDS"""),
           ("useState(inAnHour)", "useState(()=>entry?.scheduledAt?localAt(entry.scheduledAt):inAnHour())"),
           ("useState('09:00')", "useState(entry?.time?.slice(0,5)??'09:00')"),
           ("useState([1, 2, 3, 4, 5])", "useState(entry?.weekdays??[1, 2, 3, 4, 5])"),
           ("useState(() => (!canPrompt && canScript ? 5 : 1))", "useState(()=>entry?.everySeconds?entry.everySeconds/60:(!canPrompt&&canScript?5:1))"),
           ("useState(() => (!canPrompt && canScript ? 'minutes' : 'hours'))", "useState(()=>entry?.everySeconds||(!canPrompt&&canScript)?'minutes':'hours')"),
           ("  const validAt =", """  const timingKey=JSON.stringify({kind,at,time,weekdays,count:String(count),unit,zone,expression})
  const initialKey=useRef(timingKey)
  const validAt ="""),
           ("  const timing = () => {", """  const timing = () => {
    if(kind==='cron')return {kind,expression,timeZone:zone.trim()}
    if(kind==='rrule')return null"""),
           ("return { kind, time, timeZone: localZone(),", "return { kind, time, timeZone: zone.trim(),"),
           ("    void actions.scheduleCreate(payload)", """    const request=entry?editRoutine(actions,entry,payload,kind!=='rrule'&&timingKey!==initialKey.current):actions.scheduleCreate(payload)
    void request"""),
           ("        className: 'bt-task-bot',", "        className: 'bt-task-bot',disabled:!!entry,"),
           ("}, KINDS.map(([id, label])", "}, choices.map(([id, label])"),
           ("        kind === 'at' ? h('input',", """        kind==='cron'?h('input',{className:'bt-input',value:expression,'aria-label':'Cron',placeholder:'0 9 * * 1-5',
          onChange:e=>setExpression(e.target.value)}):null,
        kind === 'at' ? h('input',"""),
           ("    testResult ? h('div',", """    custom&&['weekly','daily','cron'].includes(kind)?h(Zone,{zone,set:setZone}):null,
    testResult ? h('div',"""),
           ("busy ? t('Creating…') : t('Create task')", """entry?(busy?routineLabel('Saving…','正在保存…'):routineLabel('Save changes','保存更改')):busy ? t('Creating…') : t('Create task')"""))
    # Classic DS-Bot uses its own menu/submit path. Keep the ordinary send code
    # responsible for uploads, quote rendering, failed sends and draft recovery.
    change(client.parents[2] / 'app/ui/src/composer-area.js',
           ("import { roomTrigger }", """import { useRoutineChips } from '../../../ds-bot/src/client/routine-chips.js'
import { roomTrigger }"""),
           ("  const menuItems = useMemo(", """  const chips = useRoutineChips(actions,isTeamChat?sessionId:null,trigger,disabled,setError,setCommandNotice,()=>field.current?.focus?.({preventScroll:true}))
  const baseMenuItems = useMemo("""),
           ("  const clampedMenuIndex =", """  const menuItems = chips.panel?[]:composerMenus&&chips.menu.length?[...baseMenuItems,...chips.menu]:baseMenuItems
  const clampedMenuIndex ="""),
           ("    if (!item || !trigger) return", """    if (!item || !trigger) return
    if (item.routine && !chips.pick(item.routine)) return"""),
           ("  const hasDraft = text.trim()", "  const hasDraft = chips.active || text.trim()"),
           ("  const submit = async (options = {}) =>", "  const submit = async (options = {}, afterTasks = false) =>"),
           ("    if ((value === '' && items.length === 0) || disabled) return", """    const withTasks = chips.active && !afterTasks
    if ((!withTasks && value === '' && items.length === 0) || disabled) return"""),
           ("    const originDraftId = draftScopeId", """    if(withTasks){
      const version=draftEditSeqRef.current
      const valid=()=>mountedRef.current && chatKeyRef.current===chatKey && sessionIdRef.current===sessionId &&
        version===draftEditSeqRef.current && sameSubmittedComposer(textRef.current,attachmentsRef.current,quotesRef.current,
          {rawText,files:items,quotes:stagedQuotes})
      return chips.reviewTasks(valid,()=>submit(options,true),value!==''||items.length>0)
    }
    const originDraftId = draftScopeId"""),
           ("  const canSteerQueuedEmpty = !disabled", "  const canSteerQueuedEmpty = !disabled && !chips.active"),
           ("  const canSendQueuedEmpty = !disabled", "  const canSendQueuedEmpty = !disabled && !chips.active"),
           ("          if (text.trim() === '' && (quotesRef.current?.length", "          if (!chips.active && text.trim() === '' && (quotesRef.current?.length"),
           ("        if (event.key !== 'Escape') lastEscAt.current = 0", """        if (event.key !== 'Escape') lastEscAt.current = 0
        if(chips.active && !event.repeat && !isComposing(event) &&
          ((chips.panel && event.key==='Escape') || (!chips.panel && !text && event.key==='Backspace' &&
            !event.metaKey && !event.ctrlKey && !event.altKey))){
          event.preventDefault()
          chips.back()
          return
        }"""),
           ("      'data-multiline': (text.includes(", "      'data-multiline': (chips.active || text.includes("),
           ("    h(ComposerQuotes, {", "    chips.panel, chips.rail,\n    h(ComposerQuotes, {"))
