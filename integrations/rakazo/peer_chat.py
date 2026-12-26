"""Adapt the DS-Bot details drawer and exchange sheet, preserving native fallback."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    host = client.parent / 'host'
    shutil.copy(HERE / 'peer-history.mjs', host)
    shutil.copy(HERE / 'peer-chat.js', client)
    change(host / 'delivery.js',
           ('        shown: new Map(),', '        shown: new Map(),\n        peerIds: [],'),
           ('      cache.shown.set(record.id, record)', """      if (!cache.shown.has(record.id)) cache.peerIds.push(record.id)
      cache.shown.set(record.id, record)"""),
           ('    exchangesOf,\n', """    exchangesOf,
    peerLog(a,b) {
      const {peerIds,shown}=pairRecords(a,b)
      return {size:peerIds.length, last:shown.get(peerIds.at(-1)),
        rows:(start,end)=>peerIds.slice(start,end).map(id=>shown.get(id))}
    },
"""))
    change(host / 'channel.js',
           ("import { pageKit }", """import { peerHistory } from './peer-history.mjs'
import { pageKit }"""),
           ("  'duplicate-bot', 'set-prefs', 'exchange',", "  'duplicate-bot', 'set-prefs', 'peer-history', 'exchange',"),
           ("  READS.add('engine-inactive-sessions')", """  READS.add('peer-history')
  READS.add('engine-inactive-sessions')"""),
           ("        case 'exchange': {", """        case 'peer-history':
          if (!allowPins || remote || meta?.validatePageAsk) return fail('Desktop only','bot/refused')
          await rt.load()
          return ok(await peerHistory(rt,body,maskPageAnswer))
        case 'exchange': {"""))
    change(client / 'details-drawer.js',
           ("import { WorkingFolders }", """import { PeerList } from './peer-chat.js'
import { WorkingFolders }"""),
           ("        h(PermissionRow, { key: 'permission', bot, roster, actions, run }),", """        globalThis.dsBotApp?.localDesk ? h(PeerList,{key:'peers:'+bot.id,bot,roster,actions}) : null,
        h(PermissionRow, { key: 'permission', bot, roster, actions, run }),"""))
    change(client / 'overlays.js',
           ("h(ExchangeDialog, { pair: ui.exchange,", "h(ExchangeDialog, { key: JSON.stringify(ui.exchange), pair: ui.exchange,"))
    change(client / 'exchange.js',
           ("import { Bubbles }", """import { Failure, PeerCards, PeerDocument, fullExchange, watchPair } from './peer-chat.js'
import { Bubbles }"""),
           ("  const [entries, setEntries] = useState(null)", """  const [entries, setEntries] = useState(null)
  const [failed, fail] = useState(false)
  const [attempt, retry] = useState(0)
  const local = !!globalThis.dsBotApp?.localDesk"""),
           ("    let stop = false", """    if (local) return watchPair(pair[0],pair[1],setEntries,()=>fail(true))
    let stop = false"""),
           ("  }, [pair[0], pair[1]])", "  }, [pair[0], pair[1], attempt, local])"),
           ("        entries === null ? h('div', { className: 'bt-hint' }, t('Loading…'))", """        entries === null ? !failed && h('div', { className: 'bt-hint' }, t('Loading…'))"""),
           ("                  load: () => actions.exchangeText(", """                  load: () => local ? fullExchange(pair[0],pair[1],entry.id) : actions.exchangeText("""),
           ("                    h(Bubbles, { texts:", """                    h(PeerCards.Provider,{value:local ? entry.cards ?? [] : null},
                    h(Bubbles, { texts:"""),
           ("whole, lead: flat ? null : lead })))", """whole, lead: flat ? null : lead })),
                    local && entry.document ? h(PeerDocument,{pair,id:entry.id}) : null))"""),
           ("h('div', { className: 'bt-dialog-foot' }, h('button',", """h('div', { className: 'bt-dialog-foot' },
        failed && h(Failure,{retry:()=>{fail(false);retry(attempt+1)}}),
        h('button',"""))
    change(client / 'chat-products.js',
           ("import {call}", """import {PeerProducts,usePeerCards} from './peer-chat.js'
import {call}"""),
           ('  const scope=useContext(ProductContext)', """  const scope=useContext(ProductContext)
  const cards=usePeerCards()
  if(cards)return h(PeerProducts,{...props,cards})"""))
    anchor = '.hv-clip{width:448px'
    change(client / 'styles.js', (anchor, (HERE / 'peer-chat.css').read_text() + anchor))
