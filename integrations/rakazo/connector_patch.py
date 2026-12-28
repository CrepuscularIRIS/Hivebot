"""Keep DS-Bot connector actions, transport and approval flow."""
from pathlib import Path
import shutil


def apply(client,change):
    shutil.copy(Path(__file__).with_name('connector-command.mjs'),client)
    change(client/'connectors.js',
        ("import { hostText, t }", """import { splitConnectorCommand } from './connector-command.mjs'
import { hostText, language, t }"""),
        ("  const ready = name.trim() !== '' && (kind === 'url' ? url.trim() !== '' : command.trim() !== '')",
         """  const spec = kind === 'command' ? splitConnectorCommand(command) : null
  const ready = name.trim() !== '' && (kind === 'url' ? url.trim() !== '' : !!spec)"""),
        ("          // A command has nowhere", """          kind === 'command' ? h('span',{key:'hint',className:'bt-set-hint',role:command.trim()&&!spec?'alert':'note'},
            language().startsWith('zh')
              ? (command.trim()&&!spec?'请检查引号，不能使用管道或重定向。':'仅运行可信程序，不要填写密钥。路径含空格时加引号。连接后在 Bot 详情中授权。')
              : (command.trim()&&!spec?'Check quotes. Pipes and redirects are unsupported.':'Use a trusted local executable. Quote paths with spaces. No keys here. Grant access in Bot details.')) : null,
          // A command has nowhere"""),
        ("actions.connectorAdd({ name: name.trim(), command: command.trim() })",
         "actions.connectorAdd({ name: name.trim(), ...spec })"))
    change(client/'connectors-page.js',
        ("import { hostText, t }","import { hostText, language, t }"),
        ("function ConnectedSummary({ apps, count, onClick }) {\n  if (count === 0) return null",
         """function ConnectedSummary({ apps, count, attention, onClick }) {
  if (count === 0 && !attention) return null"""),
        ("    t('{count} connected', { count }), h(ChevronRightIcon))", """    t('{count} connected', { count }),
    attention ? (language().startsWith('zh') ? ' · '+attention+' 个待处理' : ' · '+attention+' pending') : null,
    h(ChevronRightIcon))"""),
        ("  const count = accounts.length + connected.filter(app => app.id !== 'mail').length",
         """  const attention = connected.filter(app => app.id !== 'mail' && app.state !== 'ready').length
  const count = marks.length - attention"""),
        ("        count === 0 ? h('div',","        count === 0 && !attention ? h('div',"),
        ("h(ConnectedSummary, { apps: marks, count, onClick:", "h(ConnectedSummary, { apps: marks, count, attention, onClick:"))
    change(client/'settings-overview.js',
        ("app.id !== 'mail' && app.state !== 'off'", "app.id !== 'mail' && app.state === 'ready'"))
    change(client/'bot-connectors.js',
        ("actions.connectorSet(connector.id, { offFor: next })",
         "actions.connectorSet(connector.id, connector.scoped ? {botId:bot.id, enabled:checked} : {offFor:next})"))
    host = client.parent/'host/connectors/index.js'
    edit = 'await saveState(id, { custom, connectedAt: Date.now() })'
    source = host.read_text()
    if source.count(edit) != 2:
        raise ValueError('Incompatible connector create/import paths')
    host.write_text(source.replace(edit,"await saveState(id, { custom, connectedAt: Date.now(), hiveAllowed:[], offFor:Object.keys(state.bots ?? {}) })"))
    change(host,
        ("  const offFor = id => state.connectors?.[id]?.offFor ?? []", """  // New custom servers require an explicit grant, including for future Bots.
  const offFor = id => {
    const saved = state.connectors?.[id]
    if (!Array.isArray(saved?.hiveAllowed)) return saved?.offFor ?? []
    return Object.keys(state.bots ?? {}).filter(id => !saved.hiveAllowed.includes(id))
  }"""),
        ("      offFor: saved?.offFor ?? [],", """      offFor: offFor(entry.id),
      ...(Array.isArray(saved?.hiveAllowed) ? {scoped:true} : {}),"""),
        ("      await mutateConnector(entry.id, () => saveState(entry.id, patch))", """      await mutateConnector(entry.id, async () => {
        const saved = state.connectors?.[entry.id]
        if (Array.isArray(saved?.hiveAllowed)) {
          if (body.offFor !== undefined) {
            // The native legacy switch sends a full exclusion list. Freeze the
            // complement to current Bots so a later join cannot inherit access.
            if (!Array.isArray(body.offFor) || body.botId !== undefined || body.enabled !== undefined ||
                body.offFor.some(id=>typeof id !== 'string' || !Object.hasOwn(state.bots,id)))
              throw new Error('Invalid Bot selection.')
            patch.hiveAllowed = Object.keys(state.bots).filter(id=>!patch.offFor.includes(id))
          } else if (body.botId !== undefined || body.enabled !== undefined) {
            if (typeof body.botId !== 'string' || !Object.hasOwn(state.bots,body.botId) ||
                typeof body.enabled !== 'boolean') throw new Error('Choose an existing Bot.')
            const allowed = new Set(saved.hiveAllowed)
            if (body.enabled) allowed.add(body.botId)
            else allowed.delete(body.botId)
            patch.hiveAllowed = [...allowed]
            patch.offFor = Object.keys(state.bots).filter(id=>!allowed.has(id))
          }
        } else if (body.botId !== undefined || body.enabled !== undefined) {
          throw new Error('Connector changed. Reopen Bot settings.')
        }
        try { await saveState(entry.id,patch) }
        catch (error) {
          if (Array.isArray(saved?.hiveAllowed)) state.connectors[entry.id]=saved
          throw error
        }
      })"""))


def test_cases(ds):
    # Reuse the upstream in-memory connector loader. No external services.
    folder = ds/'test'
    with (folder/'hive-connectors.test.js').open('x') as output:
        output.write((folder/'connectors.test.js').read_text())
        output.write("""
test('custom connector grants restrict the DS Bot tool mask, including later Bots', async t => {
  const {ctx,home,rt}=setup()
  t.after(async()=>{await ctx.dispose();rmSync(home,{recursive:true,force:true,maxRetries:5})})
  await call(ctx,'state',{})
  const added=await call(ctx,'connector-add',{name:'Field Notes',command:'example',args:['--offline']})
  assert.equal(added.ok,true)
  const item=added.value.connectors.find(row=>row.name==='Field Notes')
  const {id}=item
  assert.deepEqual(item.offFor,['m1'])
  const hidden=bot=>rt.connectorOffFor(bot).includes('mcp__'+id+'__')
  assert.ok(hidden('m1'))
  assert.equal((await call(ctx,'connector-set',{id,offFor:['missing']})).ok,false)
  assert.equal((await call(ctx,'connector-set',{id,botId:'m1',enabled:true})).ok,true)
  assert.equal(hidden('m1'),false)
  rt.state.bots.later={...rt.state.bots.m1,id:'later',sessionId:'later'}
  assert.ok(hidden('later'))
  assert.equal((await call(ctx,'connector-set',{id,botId:'m1',enabled:false})).ok,true)
  assert.ok(hidden('m1'))
})
""")
