"""Wire reviewed templates through DS-Bot's existing roster, capabilities and schedules."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(src, change):
    host, client = src / 'host', src / 'client'
    shutil.copy(HERE / 'bot-templates.mjs', host)
    shutil.copy(HERE / 'template-picker.js', client)
    with (src.parents[1] / 'app/ui/src/app.css').open('a') as styles:
        styles.write('\n' + (HERE / 'template-picker.css').read_text())
    change(host / 'store.js', ('hiveOpenWork: {},', 'hiveTemplateTasks: {}, hiveOpenWork: {},'))
    change(host / 'capabilities.js', ('    capabilityLibraryView: libraryView,',
                                      '    templateMutation: serializeMutation,\n    capabilityLibraryView: libraryView,'))
    change(host / 'roster.js',
           ('import { recordInstructions,', """import { templateKey,saveTemplate } from './bot-templates.mjs'
import { recordInstructions,"""),
           ('async function buildBot(cleanName, { role', 'async function buildBot(cleanName, { [templateKey]: template, role'),
           ('      const bot = state.bots[id]\n      const greeting', """      const bot = state.bots[id]
      // Publish only through saveTemplate, with its skill and paused task.
      if (template) delete state.bots[id]
      const saveCreated = () => template?.publish ? template.publish(bot) : template ? saveTemplate(rt,bot,template) : rt.save()
      const greeting"""),
           ('        bot.kickoff = greeting\n        await rt.save()', '        if (!template) bot.kickoff = greeting\n        await saveCreated()'),
           # Rakazo template creation never starts an introductory model turn.
           ('        .then(() => sendKickoff(bot, greeting))',
            '        .then(() => template ? undefined : sendKickoff(bot, greeting))'),
           ('      await rt.save()\n      await scopeTools()', '      await saveCreated()\n      await scopeTools()'),
           ('        delete state.hiveOpenWork?.[id]\n        rt.forgetBotRequests',
            '        delete state.hiveOpenWork?.[id]\n        for(const [key,row] of Object.entries(state.hiveTemplateTasks??{}))if((row.botId??key)===id)delete state.hiveTemplateTasks[key]\n        rt.forgetBotRequests'),
           ('  async function deleteBot(id, permit) {', """  async function deleteBot(id, permit) {
    if (rt.templateBusy?.(id)) throw Error('Wait for the task to finish saving.')"""))
    change(host / 'channel.js',
           ("  'create-bot', 'bot-lifecycle',", "  'create-bot', 'bot-templates', 'bot-lifecycle',"),
           ('export function install(rt) {', """import { listTemplates,fromTemplate } from './bot-templates.mjs'
export function install(rt) {"""),
           ("        case 'create-bot': {\n          await rt.bootstrap()\n          const bot = await rt.createBot({ name: body.name, role: body.role,",
            """        case 'bot-templates':
          if(!allowPins||remote||meta?.validatePageAsk)return fail('Desktop only','bot/refused')
          await rt.load()
          return ok(listTemplates(rt,body.zh===true))
        case 'create-bot': {
          if(body.template!==undefined&&(!allowPins||remote||meta?.validatePageAsk))return fail('Desktop only','bot/refused')
          await rt.bootstrap()
          const options = { name: body.name, role: body.role,"""),
           ('agentPreset: body.agentPreset, section: body.section, sectionId: body.sectionId })\n          return ok(bot)',
            """agentPreset: body.agentPreset, section: body.section, sectionId: body.sectionId }
          return ok(body.template===undefined?await rt.createBot(options):await fromTemplate(rt,body,options))"""),
           ('          await rt.checkSchedule(endpoint, body ?? {})', """          if(meta?.validatePageAsk&&String(body?.id).startsWith('template-'))return fail('Desktop only','bot/refused')
          await rt.checkSchedule(endpoint, body ?? {})"""))
    change(host / 'bot-lifecycle.mjs', ("""      if (!group) rt.checkBotSettingsAccess?.(subject, undefined)""",
        """      if (!group && rt.templateBusy?.(id)) changed()
      if (!group) rt.checkBotSettingsAccess?.(subject, undefined)"""))
    change(host / 'schedules.js',
           ('export function install(rt) {', """import { templateTasks } from './bot-templates.mjs'
export function install(rt) {"""),
           ('  const withEvents=view=>localTasks.project(view,entry=>{', """  const drafts=templateTasks(rt,()=>service,(task,sid)=>{
    const mask=rt.groupVaultMask(sid)
    return mask?projectSchedule(task,mask):task
  })
  rt.templateBusy=botId=>Object.entries(state.hiveTemplateTasks??{}).some(([key,row])=>(row.botId??key)===botId&&drafts.busy.has(row.id))
  const withEvents=view=>localTasks.project(process.env.DS_BOT_APP==='1'?drafts.project(view):view,entry=>{"""),
           ('  rt.hiveRoutine=routines({runtime:rt,', '  const scheduledRoutine=routines({runtime:rt,'),
           ('  const endpoints = {', """  rt.hiveRoutine=async(body,check)=>{
    if(!drafts.isDraft(body?.id))return scheduledRoutine(body,check)
    check()
    if(!['edit','history'].includes(body.action))throw refused('Resume this task first.')
    const result=await drafts.change(body,body.action)
    return body.action==='history'?result:withEvents(await schedulesView())
  }
  const endpoints = {"""),
           ('    const result=await endpoints[endpoint](body??{},meta??{})', """    if(drafts.isDraft(body?.id)){
      if(meta?.remote||process.env.DS_BOT_APP!=='1'||!['schedule-pause','schedule-delete'].includes(endpoint))
        throw refused('Desktop only')
      await drafts.change(body,endpoint==='schedule-delete'?'delete':'resume')
      return withEvents(await schedulesView())
    }
    const result=await endpoints[endpoint](body??{},meta??{})"""))
    change(client / 'create-bot.js',
           ("import { BotPreview }", """import { TemplatePicker } from './template-picker.js'
import { BotPreview }"""),
           ("  const [instructions, setInstructions] = useState('')", """  const [instructions, setInstructions] = useState('')
  const [template,select]=useState(null), [browsing,browse]=useState(false)
  const saved=useRef()
  const pickTemplate=entry=>{
    if(entry?.botId){onCreated({id:entry.botId});return}
    if(!template)saved.current={name,role,instructions}
    const next=entry??saved.current
    setName(next.name);setRole(next.role);setInstructions(next.instructions)
    select(entry);browse(false);setError('')
  }"""),
           ('      onCreated(bot)\n    } catch (failure) {', """      onCreated(bot)
    } catch (failure) {
      if(template && failure?.code==='bot/refused')browse(true)"""),
           ('  const blocked = busy || readingImage', '  const blocked = browsing || busy || readingImage'),
           ('      const bot = await actions.createBot(createPayload({ name: finalName,', '      const payload=createPayload({ name: finalName,'),
           ('ownLook, sectionId: start?.sectionId }))\n      onCreated(bot)', """ownLook, sectionId: start?.sectionId })
      if(template){
        const {id,version,skill,reuse}=template
        payload.template={id,version,skill,reuse}
      }
      const bot=await actions.createBot(payload)
      onCreated(bot)"""),
           ("    h('div', { className: 'bt-create-preview' },", """    globalThis.dsBotApp?.localDesk?h(TemplatePicker,{template,browsing,browse,pick:pickTemplate}):null,
    h('div', { className: 'bt-create-preview' },"""),
           ('value: role, placeholder:', 'value: role, readOnly: !!template, placeholder:'),
           ('value: instructions, placeholder:', 'value: instructions, readOnly: !!template, placeholder:'))
    change(client / 'bot-settings.js',
           ("import { OpenWork }", """import { TemplateSetup } from './template-picker.js'
import { OpenWork }"""),
           ("    h(Card, { title: t('Profile') },",
            """    globalThis.dsBotApp?.localDesk && bot.hiveTemplate && !bot.hiveArchive ? h(TemplateSetup,{bot,actions}):null,
    h(Card, { title: t('Profile') },"""))
    change(client / 'schedules.js',
           ("  const choices=initial==='output'?", """  const choices=entry?.id?.startsWith('template-')?[['cron','Cron']]:initial==='output'?"""))
