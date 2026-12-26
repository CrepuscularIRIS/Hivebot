"""Extend the stock schedule form and DSH service. No second timer or task store."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    host = client.parent / 'host'
    shutil.copy(HERE / 'routines.mjs', host)
    shutil.copy(HERE / 'routine-ui.js', client)
    change(host / 'channel.js',
           ("  'schedules', 'schedule-enable',", "  'hive-routine', 'schedules', 'schedule-enable',"),
           ("        case 'schedules':", """        case 'hive-routine': {
          if (remote || process.env.DS_BOT_APP !== '1') return fail('Desktop only','bot/refused')
          await rt.load()
          const lease=rt.teamWriteLease()
          await rt.loadSecrets()
          return ok(await rt.hiveRoutine(body,()=>rt.assertTeamWriteLease(lease)))
        }
        case 'schedules':"""))
    change(host / 'schedules.js',
           ("import { defineTool }", "import { pageRoutines } from './page-routines.mjs'\nimport { routines,replyAnchor } from './routines.mjs'\nimport { defineTool }"),
           ("const TIMING_KINDS = { at:", "const TIMING_KINDS = { cron:'cron', at:"),
           ("  switch (when?.kind) {", """  switch (when?.kind) {
    case 'cron': {
      if(typeof when.expression!=='string'||when.expression.trim().split(/\\s+/).length!==5)
        throw invalid('Use a five-field cron expression.')
      return {cron:{expression:when.expression.trim(),time_zone:zone}}
    }"""),
           ("      const selector = selectorOf(body.when)", """      if (body.when?.kind==='cron' && (meta?.remote||process.env.DS_BOT_APP!=='1')) throw refused('Desktop only')
      const selector = selectorOf(body.when)"""),
           ("  const endpoints = {", """  rt.hivePageRoutine=pageRoutines(rt,()=>service,teamTask)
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
