"""Extend the upstream entries tab. Keep DS-Bot's queue, budgets and journal."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(src, change):
    host, client = src / 'host', src / 'client'
    shutil.copy(HERE / 'memory-notes.mjs', host)
    shutil.copy(HERE / 'memory-tools.js', client)
    with (src.parents[1] / 'app/ui/src/app.css').open('a') as out:
        out.write('\n' + (HERE / 'memory-tools.css').read_text())
    change(host / 'channel.js',
           ("'hive-teach', 'agent-import',", "'hive-notes', 'hive-teach', 'agent-import',"),
           ("import { teach,withTaughtSkill }", """import { notes } from './memory-notes.mjs'
import { teach,withTaughtSkill }"""),
           ("        case 'hive-teach':", """        case 'hive-notes':
          if(!allowPins||remote||meta?.validatePageAsk)return fail('Desktop only','bot/refused')
          await rt.load()
          return ok(await notes(rt,body))
        case 'hive-teach':"""))
    change(host / 'memory.js',
           ('  async function memoryForget(body) {', """  // Use an exact match inside the write queue, never the tool's partial text match.
  const desktopNote = (scope,body) => files => {
    const rows=allEntries(files).map(entry=>({entry,id:entryId(entry),topic:entry.file.topic??null,text:entry.text}))
    return selectNote(body,rows,value=>projectMemory(scope.roomId,value)).entry
  }
  async function memoryForget(body,desktop=false) {"""),
           ('  async function memoryEdit(body) {','  async function memoryEdit(body,desktop=false) {'),
           ('    memoryEdit: body => withMemoryProjection(body, () => memoryEdit(body)),',
            """    hiveSecretNote: secretEntry,
    hiveForgetNote: body => withMemoryProjection(body, () => memoryForget(body,true)),
    memoryEdit: (body,desktop=false) => withMemoryProjection(body, () => memoryEdit(body,desktop)),"""))
    path = host / 'memory.js'
    source = path.read_text()
    for name in ('memoryEdit', 'memoryForget'):
        start = source.index('  async function '+name+'(')
        end = source.index('\n  }',start)
        block = source[start:end]
        key = 'select: selectPanelEntry(scope, body)'
        if block.count(key)!=1:
            raise ValueError(name)
        change(path,(block,block.replace(key,'select: desktop ? desktopNote(scope,body) : selectPanelEntry(scope, body)')))
    path.write_text("import { selectNote } from './memory-notes.mjs'\n"+path.read_text())
    # Reuse the Blob download without pulling the heavy file preview into Memory.
    files = client / 'chat-files.js'
    contents = files.read_text()
    start = contents.index('export function save(name,bytes){')
    end = contents.index('\n}',start)+2
    with (client / 'hive-save-blob.js').open('x') as out:
        out.write(contents[start:end]+'\n')
    change(files,(contents[start:end],"import {save} from './hive-save-blob.js'\nexport {save}"))
    panel = client / 'memory-panel.js'
    change(panel,
           ("import { Dialog }", """import { useNotes, NoteTools, NoteEditor, EditNote, NoteSearch } from './memory-tools.js'
import { Dialog }"""),
           ('function EntryRow({ entry, remove,', 'function EntryRow({ entry, notes, remove,'),
           ("    h('button', {\n      type: 'button', className: 'bt-mem-remove bt-mem-pin'",
            """    h(EditNote,{entry,notes}),
    h('button', {
      type: 'button', className: 'bt-mem-remove bt-mem-pin'"""),
           ('function Entries({ owner, view,','function Entries({ owner, notes, view,'),
           ('  const groups = groupEntries(view.entries)', '  const groups = groupEntries(view.entries.filter(notes.match))'),
           ("    view.tidy ? h(TidyNote,", """    h(NoteSearch,{notes}),
    view.tidy ? h(TidyNote,"""),
           ("view.limits[section.scope].toLocaleString(dateLocale()) }))),",
            """view.limits[section.scope].toLocaleString(dateLocale()) })),
        h(NoteTools,{notes,section,view})),
      notes.draft?.scope===section.scope?h(NoteEditor,{notes,section,view}):null,"""),
           ("entry, remove, pin, layer, openMove }", "entry, notes, remove, pin, layer, openMove }"),
           ("t('Nothing saved yet')))))", "notes.empty()))))"),
           ("  const openHistory = () => { setMenu(false);", """  const notes=useNotes(owner,show,page)
  const openHistory = () => { setMenu(false);"""),
           ("show(await actions.memoryForget(owner.id, entry))", "show(await notes.run('remove',entry))"),
           ("h(Entries, { owner, view,", "h(Entries, { owner, notes, view,"),
           ("      h('div', { className: 'bt-mem-foot' },", "      !notes.draft&&h('div', { className: 'bt-mem-foot' },"))
