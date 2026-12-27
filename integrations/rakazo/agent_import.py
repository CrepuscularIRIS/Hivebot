"""Native, local-only member import within the existing create sheet."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(src, change):
    host, client = src / 'host', src / 'client'
    shutil.copy(HERE / 'agent-import.mjs', host)
    shutil.copy(HERE / 'import-picker.js', client)
    with (src.parents[1] / 'app/ui/src/app.css').open('a') as styles:
        styles.write('\n' + (HERE / 'import-picker.css').read_text())
    change(host / 'capabilities.js', ('    templateMutation: serializeMutation,', """    validImportSkill(name){
      try{return validateCapabilityName(name)===name}catch{return false}
    },
    templateMutation: serializeMutation,"""))
    # Same limits, queue and duplicate checks as the memory panel. Avoid
    # memoryView because its background summary would start a model request.
    change(host / 'memory.js', ('    memoryEnabled: true, renewMemory,', """    validImportMemory:text=>!entryProblem(cleanEntry(text)),
    async importOwnMemory(botId,raw){
      const panel=panelOf({botId}),scope=panel.scopes.own
      const meta={source:'memory panel',by:'user',added:today()}
      await addEntry({scope,text:userEntry(raw),meta,actor:USER,label:panelLabel(panel,scope)})
    },
    memoryEnabled: true, renewMemory,"""))
    change(host / 'channel.js',
           ('tasks: _rawTasks, ...bot }) => {', 'tasks: _rawTasks, hiveImport, ...bot }) => {'),
           ('        ...bot, sessionId: partId,', """        ...(hiveImport ? {hiveImport:{source:hiveImport.source,manual:hiveImport.manual,skills:hiveImport.skills}} : {}),
        ...bot, sessionId: partId,"""),
           ("'create-bot', 'bot-templates',", "'create-bot', 'agent-import', 'bot-templates',"),
           ("import { listTemplates,fromTemplate }", """import { agentImport } from './agent-import.mjs'
import { listTemplates,fromTemplate }"""),
           ("        case 'bot-templates':", """        case 'agent-import':
          if(!allowPins||remote||meta?.validatePageAsk)return fail('Desktop only','bot/refused')
          await rt.load()
          if(body.action==='commit')await rt.bootstrap()
          return ok(await agentImport(rt,body))
        case 'bot-templates':"""))
    change(client / 'team-core/actions.js',
           ('    createBot: payload =>', "    importMembers: payload => after(call('agent-import', payload)),\n    createBot: payload =>"))
    change(client / 'create-bot.js',
           ("import { TemplatePicker }", """import { ImportPicker } from './import-picker.js'
import { TemplatePicker }"""),
           ('  const [template,select]', '  const [importing,setImporting]=useState(false)\n  const [template,select]'),
           ("  const card = h('div', { className: 'bt-create-card',", """  const card = importing?h(ImportPicker,{actions,onCreated,lock:value=>{submitting.current=value;setBusy(value)},back:()=>setImporting(false)}):h('div', { className: 'bt-create-card',"""),
           ('h(TemplatePicker,{template,browsing,browse,pick:pickTemplate})',
            'h(TemplatePicker,{template,browsing,browse,pick:pickTemplate,openImport:busy?null:()=>setImporting(true)})'))
    change(client / 'bot-settings.js',
           ('import { TemplateSetup }', 'import { ImportSetup } from "./import-picker.js"\nimport { TemplateSetup }'),
           ('    globalThis.dsBotApp?.localDesk && bot.hiveTemplate', """    globalThis.dsBotApp?.localDesk && bot.hiveImport && !bot.hiveArchive?h(ImportSetup,{bot,actions}):null,
    globalThis.dsBotApp?.localDesk && bot.hiveTemplate"""))
    change(client / 'template-picker.js',
           ('TemplatePicker({template,browsing,browse,pick})', 'TemplatePicker({template,browsing,browse,pick,openImport})'),
           ('()=>pick(null)):null),', """()=>pick(null)):
        openImport&&!browsing?button(l('Import Bots','导入 Bot'),openImport):null),"""))
