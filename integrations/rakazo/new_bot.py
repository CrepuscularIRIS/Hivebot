"""Keep the desktop's own character picker and form, add Rakazo's creation rules."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    for name in ('new-bot-look.mjs', 'bot-preview.js'):
        shutil.copy(HERE / name, client)
    # Keep the two creation commands above the scrolling roster. Preserve the
    # original listbox, cursor order, keyboard navigation and animated thumb.
    change(client / 'new-chat.js',
           ("key: 'new', icon: h(PlusIcon)", "key: 'new', createRow: 1, icon: h(PlusIcon)"),
           ("key: 'group', icon: h(PeopleIcon)", "key: 'group', createRow: 2, icon: h(PeopleIcon)"),
           ("'data-flip': option.key,", "'data-flip': option.key, 'data-create-row': option.createRow,"))
    change(client / 'styles.js',
           ('.bt-drop-list{position:relative;', """.bt-drop:has([data-create-row]){scroll-padding-top:82px}
.bt-drop-list:has([data-create-row]){overflow:clip}
.bt-drop-list>.bt-option[data-create-row]{position:sticky;top:-6px;z-index:2;background:var(--bt-main);box-shadow:0 0 0 6px var(--bt-main)}
.bt-drop-list>.bt-option[data-create-row="2"]{top:32px}
.bt-drop-list>.bt-option[data-create-row][aria-selected=true]{background:linear-gradient(var(--bt-active),var(--bt-active)),var(--bt-main)}
.bt-drop-list:has([data-create-row][aria-selected=true])>.bt-thumb{visibility:hidden}
.bt-drop-list{position:relative;"""))
    path = client / 'create-bot.js'
    source = path.read_text()
    old_picker = source[source.index('const pick = list'):source.index('// The new-Bot form')]
    change(path,
           (old_picker, """import { lookOf } from './characters.js'
import { suggestedLook } from './new-bot-look.mjs'
import { BotPreview } from './bot-preview.js'

const randomLook = (roster, avoid) =>
  suggestedLook(DEFAULT_SHAPES, DEFAULT_COLORS, roster.bots.map(lookOf), avoid)

"""),
           ('useState(() => randomLook())', 'useState(() => randomLook(roster))'),
           ('randomLook(current)', 'randomLook(roster, current)'),
           ('  useEscape(onBack)\n  useCloseLayer(onBack)', """  const submitting = useRef(false)
  const [readingImage, setReadingImage] = useState(false)
  const back = () => { if (!submitting.current) onBack() }
  useEscape(back)
  useCloseLayer(back)"""),
           ('  const blocked = busy || clash', '  const blocked = busy || readingImage || !name.trim() || clash'),
           ('    if (blocked) return', '    if (blocked || submitting.current) return\n    submitting.current = true'),
           ('      setBusy(false)', '      submitting.current = false\n      setBusy(false)'),
           ('    avatarImage(file).then(setImage, failure => setError(failure?.message ?? String(failure)))',
            """    setReadingImage(true)
    avatarImage(file).then(setImage, failure => setError(failure?.message ?? String(failure)))
      .finally(() => setReadingImage(false))"""),
           ("{ className: 'bt-create-card' }",
            "{ className: 'bt-create-card', inert: busy || undefined, 'aria-busy': busy }"),
           ("      h('span', { key:", """      h(BotPreview, { look: previewLook, name, portalRef, onError: setError },
        h('span', { key:"""),
           ('gaze: true, pokeable: true }))', 'gaze: true, pokeable: true })))'),
           ("{ className: 'bt-create-looks' }", "{ className: 'bt-create-looks', inert: readingImage || undefined }"),
           ("className: 'bt-input', autoFocus: !inline", "className: 'bt-input', required: true, disabled: busy, autoFocus: !inline"),
           ("className: 'bt-soft', onClick: onBack", "className: 'bt-soft', disabled: busy, onClick: back"),
           ("t('Back to new chat'), onClick: onBack", "t('Back to new chat'), disabled: busy, onClick: back"),
           ("t('Close'), onClick: () => actions.closeOverlay()", "t('Close'), disabled: busy, onClick: () => { if (!submitting.current) actions.closeOverlay() }"))


def guard_destination(preload, change):
    # The native picker retains the last listing when navigation fails. Never
    # apply Save, Choose, New folder or a pending overwrite to that stale path.
    change(preload,
           ("  let asked = 0", """  let asked = 0
  let confirmedPath = false
  const ready = () => confirmedPath && here !== undefined && pathField.value === here"""),
           ("    primary.disabled = here === undefined ||", """    newFolder.disabled = !ready()
    primary.disabled = !ready() ||"""),
           ("    pathField.value = listing.path", """    pathField.value = listing.path
    confirmedPath = true"""),
           ("    const turn = (asked += 1)", """    const turn = (asked += 1)
    confirmedPath = false
    hideAsk()
    refresh()"""),
           ("    if (done || path === undefined) return", """    if (done || path === undefined || !ready()) return
    const request = asked"""),
           ("    if (answer.exists) {", """    if (request !== asked || !ready() || nameField.value.trim() !== name) return
    if (answer.exists) {"""),
           ("  pathRow.addEventListener('submit',", """  pathField.addEventListener('input', () => {
    asked += 1
    confirmedPath = false
    rows.removeAttribute('aria-busy')
    hideAsk()
    fresh.hidden = true
    refresh()
  })
  pathRow.addEventListener('submit',"""),
           ("    void call('folder', here,", """    if (!ready()) return
    void call('folder', here,"""))
