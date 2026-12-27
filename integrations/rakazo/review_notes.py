"""Use the DS-Bot memory queue and native crash recovery for reviewed additions."""
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent


def apply(src, change):
    host, client = src / 'host', src / 'client'
    shutil.copy(HERE / 'review-notes.mjs', host)
    shutil.copy(HERE / 'review-list.js', client)
    with (src.parents[1] / 'app/ui/src/app.css').open('a') as out:
        out.write('\n' + (HERE / 'review-list.css').read_text())
    change(host / 'tools.js',
           ('import { installOpenWork,', """import { installSuggestions,canSuggest,suggestionTool } from './review-notes.mjs'
import { installOpenWork,"""),
           ('  installOpenWork(rt,defineTool,output)', """  installOpenWork(rt,defineTool,output)
  installSuggestions(rt,defineTool,output)"""),
           ("scopeKeyOf(id) + ':' + openWorkAllowed(rt,id)",
            "scopeKeyOf(id) + ':' + openWorkAllowed(rt,id) + ':' + canSuggest(rt,id)"),
           ('    if (!openWorkAllowed(rt,id)) for', """    if (!canSuggest(rt,id)) hidden.add(suggestionTool)
    if (!openWorkAllowed(rt,id)) for"""))
    change(host / 'channel.js',
           ("'hive-notes', 'hive-teach',", "'hive-suggestions', 'hive-notes', 'hive-teach',"),
           ("        case 'hive-notes':", """        case 'hive-suggestions':
          if(!allowPins||remote||meta?.validatePageAsk||!['list','review'].includes(body?.op))
            return fail('Desktop only','bot/refused')
          await rt.load()
          if(!rt.memoryEnabled)return fail('Memory unavailable','bot/refused')
          return ok(await rt.hiveReview(body))
        case 'hive-notes':"""))
    change(host / 'memory.js',
           ("import { selectNote }", """import { reviewQueue } from './review-notes.mjs'
import { selectNote }"""),
           ('async function addEntryNow({ scope, topic, text, meta, actor, label, moving = false, signal })',
            'async function addEntryNow({ scope, topic, text, meta, actor, label, moving = false, signal, review })'),
           ("    await publish({ op: 'add', scope: scopeKey(scope), steps, row: { op: 'add', scope:",
            """    // One native pending record covers the accepted note AND its removal
    // from the review queue. Recovery can finish both writes before another read.
    if (review) steps.push(review.step)
    await publish({ op: 'add', scope: scopeKey(scope), steps, beforeCommit:review?.check, row: { op: 'add', scope:"""),
           ('  async function memoryEndpoint(endpoint, body) {', """  function suggestionStore(botId,check,run) {
    return settled(async()=>{
      check()
      const scope=ownScope(botId)
      const path=join(dirOf(scope),'hive-suggestions.json')
      const raw=await readTextAsync(path)
      const save=rows=>writeText(path,JSON.stringify(rows),check)
      return run({
        rows:raw?JSON.parse(raw):[],save,
        async approve(value,rest) {
          const panel=panelOf({botId})
          const text=userEntry(value)
          if(text!==value)throw new Error('Use one plain sentence without formatting.')
          const review={step:writeStep(path,JSON.stringify(rest)),check}
          const meta={source:'memory panel',by:'user',added:today()}
          const result=await addEntryNow({scope,text,meta,actor:USER,label:panelLabel(panel,scope),review})
          // Already in this Bot's memory. Only the pending list changes.
          if(!result.changed)await save(rest)
        }
      })
    })
  }

  async function memoryEndpoint(endpoint, body) {"""),
           ('    hiveSecretNote: secretEntry,', """    hiveReview:(request,exec)=>reviewQueue(rt,suggestionStore,request,exec),
    hiveSecretNote: secretEntry,"""))
    for path in (client / 'overlays.js', src.parents[1] / 'app/ui/src/overlays-lazy.js'):
        change(path,('if (bot) return { id: bot.id, name: bot.name }',
                     'if (bot) return { id: bot.id, name: bot.name, private: bot.private === true }'))
    change(client / 'memory-panel.js',
           ("import { useNotes,", """import { ReviewList } from './review-list.js'
import { useNotes,"""),
           ("  if (!view.summary) return h(Fragment, null, failed,", """  // A direct approval refreshes the entries without requesting a model
  // summary. Offer the native regeneration control instead of a permanent loader.
  if (owner.private && !view.summary && !view.summarizing && !failed)
    return h('div',{className:'bt-mem-section'},
      h('ul',{className:'bt-mem-list'},view.entries.filter(e=>e.scope==='own'&&!e.expired).slice(0,3)
        .map(e=>h('li',{key:e.id,className:'bt-mem-entry'},h('span',{className:'bt-mem-entry-text'},e.text)))),
      h('button',{type:'button',className:'bt-soft bt-soft-sm',onClick:regenerate},t('Regenerate summary')))
  if (!view.summary) return h(Fragment, null, failed,"""),
           ("      h('div', { className: 'bt-mem-body' },", """      h('div', { className: 'bt-mem-body' },
        owner.private && page==='summary' && view && !leaving
          ? h(ReviewList,{owner,limit:view.limits.entry,reload:load}) : null,"""))
