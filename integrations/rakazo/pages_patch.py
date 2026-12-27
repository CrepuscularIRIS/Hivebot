"""Connect response actions to DS-Bot's profile, host lifecycle and native dialogs."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    host = client.parent / 'host'
    for name in ('collection-calendar.mjs', 'record-links.mjs', 'collections.mjs', 'collection-view.jsx', 'page-kit.mjs', 'page-routines.mjs', 'page-ask.mjs', 'page-buttons.mjs', 'chat-pages.mjs', 'chat-plot.mjs', 'chat-products.mjs', 'page-content.mjs', 'page-source.mjs', 'reply-pages.mjs', 'page-links.mjs'):
        shutil.copy(HERE / name, host)
    shutil.copy(HERE / 'pages-ui.js', client)
    shutil.copy(HERE / 'collections-ui.js', client)
    shutil.copy(HERE / 'record-details.js', client)
    shutil.copy(HERE / 'calendar-ui.js', client)
    shutil.copy(HERE / 'page-buttons.mjs', client)
    for dest in (client, host):
        (dest / 'upstream').mkdir(exist_ok=True)
        shutil.copy(HERE / 'upstream/page-reference.mjs', dest / 'upstream')
    # Page references keep their stable IDs in the model payload. Only change
    # plain segments after DS-Bot tokenizes secrets, files and mentions.
    change(client.parents[2] / 'app/ui/src/user-text.js',
           ('function UserQuoteBlock({ lines, renderOpts, interactive }) {',
            """import { pageLinksAsTitles } from '../../../ds-bot/src/client/upstream/page-reference.mjs'
function UserQuoteBlock({ lines, renderOpts, interactive }) {"""),
           ('          renderSegments(ln.segments, { ...renderOpts,',
            """          renderSegments(ln.segments.map(seg=>seg.kind==='text' && seg.text.includes('(page:')
            ? {...seg,text:pageLinksAsTitles(seg.text)} : seg), { ...renderOpts,"""))
    change(client.parents[2] / 'app/ui/src/composer-rails.js',
           ("import { quotePreviewText }", """import { pageLinksAsTitles } from '../../../ds-bot/src/client/upstream/page-reference.mjs'
import { quotePreviewText }"""),
           ("    const preview = quotePreviewText(item.quote, 72)",
            "    const preview = quotePreviewText(pageLinksAsTitles(item.quote), 72)"))
    change(host / 'storage-manifest.js',
           ("    name: 'coordination.sqlite',", """    name: 'hive-pages.sqlite',
    scope: 'bot-home',
    kind: 'file',
    owner: 'src/host/reply-pages.mjs',
    writeDiscipline: 'sqlite-tx',
    writeLeaseRequired: true,
    recovery: 'Private snapshots and versions. SQLite transactions fenced by the team lease.',
    rebuildable: false,
    hideFromBots: true,
    moveWithData: true,
    sqliteSidecars: true,
    privacyClass: 'home-generic',
    privacyTier: 'host',
    privacyShared: true,
  }),
  entry({
    name: 'coordination.sqlite',"""))
    change(host / 'constants.js',
           ("  'open_canvas', 'open_reader',\n]\n// Team-meta", """  'open_canvas', 'open_reader',
  ...(process.env.DS_BOT_APP === '1' ? ['save_page','render_plot','show_products'] : []),
]
// Team-meta"""),
           ("  'browser_handoff',\n  'ask_user', 'show_view',", """  'browser_handoff',
  ...(process.env.DS_BOT_APP === '1' ? ['save_page','render_plot','show_products'] : []),
  'ask_user', 'show_view',"""))
    change(host / 'tools.js',
           ("import { defineTool }", """import { prepareProducts, productSpec } from './chat-products.mjs'
import { plotSpec } from './chat-plot.mjs'
import { agentScope, pageSpec } from './chat-pages.mjs'
import { maskSecrets as maskPage } from '../shared/secret-mask.js'
import { defineTool }"""),
           ("  rt.teamTools.push(defineTool({\n    name: 'show_view',", """  if (process.env.DS_BOT_APP === '1') rt.teamTools.push(defineTool({
    ...productSpec, output,
    async execute(args, exec) {
      try {
        await rt.load()
        const session=exec.agent?.id
        agentScope(rt,session)
        const masked=rt.redactGroupVault?.(session,args) ?? args
        return JSON.stringify(prepareProducts(masked,text=>maskPage(rt.groupVaultMask?.(session)?.(text) ?? text)))
      } catch(e) { return JSON.stringify({error:e.shop?'Use a title, images array and public HTTPS link for each product.':'Local chat required.'}) }
    },
  }))
  if (process.env.DS_BOT_APP === '1') rt.teamTools.push(defineTool({
    ...plotSpec, output,
    async execute(args, exec) {
      try {
        await rt.load()
        const session=exec.agent?.id
        agentScope(rt,session)
        return JSON.stringify(rt.preparePlot(rt.redactGroupVault?.(session,args) ?? args,maskPage))
      } catch(e) { return JSON.stringify({error:e.message}) }
    },
  }))
  if (process.env.DS_BOT_APP === '1') rt.teamTools.push(defineTool({
    ...pageSpec, output,
    async execute(args, exec) {
      try {
        await rt.load()
        const session = exec.agent?.id
        const scope = () => agentScope(rt,session)
        scope()
        const input = {...(rt.redactGroupVault?.(session,args) ?? args)}
        for (const field of ['source','title']) if (typeof input[field]==='string') input[field]=maskPage(input[field])
        const result = await rt.hivePageStore().fromBot(input,rt.teamWriteLease(),scope)
        return JSON.stringify(result)
      } catch (e) { return JSON.stringify({error:e.message}) }
    },
  }))
  rt.teamTools.push(defineTool({
    name: 'show_view',"""))
    change(host / 'channel.js',
           ('import { setMessagePin }', """import { shopping } from './chat-products.mjs'
import { pageLibrary } from './reply-pages.mjs'
import { pageKit } from './page-kit.mjs'
import { pageAsks } from './page-ask.mjs'
import { mentionsIn as pageMentions } from './groups.js'
import { maskSecrets as maskPageAnswer } from '../shared/secret-mask.js'
import { replyContent } from './page-source.mjs'
import { setMessagePin }"""),
           ("'auto-read', 'message-pin'", "'reply-pages', 'auto-read', 'message-pin'"),
           ("  const allowPins = process.env.DS_BOT_APP === '1'", """  const allowPins = process.env.DS_BOT_APP === '1'
  const kit=allowPins?pageKit():null
  if(kit)rt.preparePlot=kit.preparePlot
  const shop=allowPins?shopping(rt,req=>replyContent(rt,req),maskPageAnswer):null
  const askPage=pageAsks(rt,pageMentions,maskPageAnswer,Date.now,kit)
  let library
  rt.hivePageStore = () => library ??= pageLibrary(rt.home,req=>replyContent(rt,req),lease=>rt.assertTeamWriteLease(lease),kit,
    (db,page,req,check)=>rt.hivePageRoutine(db,page,req,check,maskPageAnswer))"""),
           ("            delivered = await rt.sendUser({", """            if (meta?.validatePageAsk) await meta.validatePageAsk()
            delivered = await rt.sendUser({"""),
           ("        case 'message-pin':", """        case 'reply-pages': {
          if (!allowPins || remote) return fail('Desktop only','bot/refused')
          await rt.load()
          if (typeof body.op==='string' && body.op.startsWith('routine-')) await rt.loadSecrets()
          if (typeof body.op==='string' && body.op.startsWith('shop-')) {
            try { return ok(await shop(body,signal)) }
            catch(e) { return ok({shopError:e.shop??'unavailable'}) }
          }
          if (body.op==='diagram-viewer') {
            try { return ok(await kit.diagram()) }
            catch { return ok({error:true}) }
          }
          if (body.op==='chart-viewer') {
            try { return ok(await kit.chart(body.code,body.theme)) }
            catch { return ok({error:true}) }
          }
          if (body.op==='attachment-viewer') return ok(await kit.attachmentViewer())
          if (body.op==='frame-reply') {
            const page=await rt.hivePageStore().request({op:'get',pageId:body.pageId},rt.teamWriteLease())
            const bot=page.botId && rt.botOf(page.botId)
            const room=page.groupId && rt.roomOf(page.groupId)
            if(!bot || page.version!==body.expected || page.blocks[0]?.kit!==true ||
                (page.groupId && (!room?.members.includes(bot.id) || rt.roomHasImOrigin?.(page.groupId))))
              return fail('Page chat unavailable. Reopen the page.','bot/refused')
            return ok({id:room?.id??bot.id,sessionId:room?rt.sessionOfRoom(room):rt.chatOf(bot.id)})
          }
          if (typeof body.op==='string' && body.op.startsWith('ask-')) return ok(await askPage(body))
          return ok(await rt.hivePageStore().request(body,rt.teamWriteLease()))
        }
        case 'message-pin':"""),
           ('      void stagedUploads.dispose()', """      library?.dispose()
      void stagedUploads.dispose()"""))
    change(client / 'team-core/actions.js',
           ('    pinStore: roster,', """    pages: req => call('reply-pages',req),
    pinStore: roster,"""))
    change(client / 'message-pin-ui.js',
           ('  return {mark,pinned, busy,', '  return {owner:item.id,mark,pinned, busy,'))
    change(client / 'cells.js',
           ('import { useSpeech }', """import { createPageTitle, openPages, PageCards, pageLabels } from './pages-ui.js'
import { FileIcon as PageIcon } from './icons.js'
import { useSpeech }"""),
           ('normalizeFileLinks(linkMentions(shown, roster.bots, selfId, mentionTime, shownMentionRefs))',
            'normalizeFileLinks(linkMentions(pageLabels(shown), roster.bots, selfId, mentionTime, shownMentionRefs))'),
           ("        control),\n      h(ReplyGuide,", """        control,
        !live && !folded && shown.includes('(page:') ? h(PageCards,{text:shown,roster,sessionId,actions}) : null),
      h(ReplyGuide,"""),
           ('      speech.option?.(close),', """      pin && text?.trim() ? item(createPageTitle(),PageIcon,()=>openPages({
        owner:pin.owner,sessionId:imageSessionId,messageId:pinId
      })) : null,
      speech.option?.(close),"""))
    change(client / 'palette.js',
           ('import { localCommands,', """import { openCollections, collectionLabel, openCalendar } from './collections-ui.js'
import { calendarLabel } from './calendar-ui.js'
import { openPages, usePageSearch } from './pages-ui.js'
import { FileIcon as PageIcon } from './icons.js'
import { localCommands,"""),
           ('  const botRows = people.filter(', """  const pageRows=usePageSearch(actions,wanted,desktop && !roster.readOnly)
  if(pageRows.length)sections.push([language().startsWith('zh')?'页面':'Pages',pageRows])
  const botRows = people.filter("""),
           ('    ...localCommands({ localDesk:', """    desktop && !roster.readOnly && actions.pages && {
      key:'cmd:hive-calendar',title:calendarLabel(),keywords:['Calendar','Agenda','日历','议程'],icon:h(PageIcon),run:()=>openCalendar()
    },
    desktop && !roster.readOnly && actions.pages && {
      key:'cmd:hive-collections',title:collectionLabel(),keywords:['Collections','Lists','集合'],icon:h(PageIcon),run:()=>openCollections()
    },
    desktop && !roster.readOnly && actions.pages && {
      key:'cmd:hive-pages',title:language().startsWith('zh')?'页面':'Pages',
      keywords:['Pages','页面'],icon:h(PageIcon),run:()=>openPages()
    },
    ...localCommands({ localDesk:"""))
    change(client / 'sidebar.js',
           ('import { LocalDesk }', """import { PageDesk, pageLabels } from './pages-ui.js'
import { chartPreview } from './chat-charts.js'
import { LocalDesk }"""),
           ('  const preview = livePreview || roster.botTails?.[id]?.preview',
            '  const preview = chartPreview(pageLabels(livePreview || roster.botTails?.[id]?.preview))'),
           (r"  const preview = room.preview?.replace(/\s+/g, ' ').trim() || fallback",
            r"  const preview = chartPreview(pageLabels(room.preview?.replace(/\s+/g, ' ').trim() || fallback))"),
           ('    wideContent && roster.ready ? h(HiveTools,', """    desktopPins() && roster.ready && !roster.readOnly
      ? h(PageDesk,{actions,showPins:wideContent && pane==='chats'}) : null,
    wideContent && roster.ready ? h(HiveTools,"""))
    change(client / 'local.js',
           ('import { Dialog }', """import { FileIcon,ListCheckIcon,CalendarIcon as CollectionCalendarIcon } from './icons.js'
import { calendarLabel } from './calendar-ui.js'
import { openCollections, collectionLabel, openCalendar } from './collections-ui.js'
import { openPages } from './pages-ui.js'
import { Dialog }"""),
           ("      link(l('Plugins','插件'),PlugIcon,settings('plugins'))", """      link(l('Plugins','插件'),PlugIcon,settings('plugins')),
      link(l('Pages','页面'),FileIcon,()=>openPages(),!!roster.readOnly),
      link(collectionLabel(),ListCheckIcon,()=>openCollections(),!!roster.readOnly),
      link(calendarLabel(),CollectionCalendarIcon,()=>openCalendar(),!!roster.readOnly)"""))
    change(client / 'styles.js',
           ('.hv-pin-trigger{display:inline-flex}', (HERE / 'pages.css').read_text() + '.hv-pin-trigger{display:inline-flex}'))
    with (client.parents[1] / 'test/sections.test.js').open('a') as out:
        out.write('\n' + (HERE / 'pages-host.check.js').read_text())
