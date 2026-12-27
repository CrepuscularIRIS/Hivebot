"""Use the native DS-Bot secret store and scope controls. Never grant every bot by default."""


def apply(src,change):
    card = src/'client/secret-card.js'
    text = card.read_text()
    start = text.index("    h('div', { className: 'bt-secret-edit-label' }, t('Who may use it')),")
    end = text.index("    h('div', { className: 'bt-secret-row-actions' },", start)
    controls = text[start:end]
    change(card,
        ("import { dateLocale, t }", "import { dateLocale, language, t }"),
        ("const [scope, setScope] = useState('all')","const [scope, setScope] = useState('bot')"),
        ("function AddSecret({ actions, run, onDone }) {", """function AddSecret({ actions, run, onDone, roster }) {
  const [mode,setMode] = useState('some')
  const [picked,setPicked] = useState([])
  const disabled = !!roster.readOnly
  const toggle = id => setPicked(ids => ids.includes(id) ? ids.filter(v=>v!==id) : [...ids,id])
  const scope = mode==='all' ? 'all' : picked.filter(id=>roster.bots.some(bot=>bot.id===id))
  const zh = language().startsWith('zh')"""),
        ("h(AddSecret, { actions, run, onDone:", "h(AddSecret, { roster, actions, run, onDone:"),
        ("  const ready = nameReady &&", """  const normalized = name.trim().toUpperCase().replace(/^DSH_SECRET_/,'').replace(/-+/g,'_')
  const duplicate = (roster.secrets ?? []).some(item=>item.name===normalized)
  const ready = !disabled && !duplicate && nameReady &&"""),
        ("{ name, purpose, reference: reference.trim(), scope: 'all' }",
         "{ name, purpose, reference: reference.trim(), scope, createOnly:true }"),
        ("{ name, purpose, value, scope: 'all' }", "{ name, purpose, value, scope, createOnly:true }"),
        ("""    h('div', { className: 'bt-secret-row-actions' },
      h('span', { className: 'bt-set-hint' }, t('New keys are for all Bots; narrow it down afterwards.')),""",
         """    duplicate ? h('span',{role:'alert',className:'bt-error'},zh?'密钥已存在，请展开原条目替换。':'This key exists. Open the saved key to replace it.') : null,
""" + controls.replace("secret.name", "name || t('Key name')").replace("name: `scope-${name || t('Key name')}`", "name: 'hive-new-secret'") + """    h('div', { className: 'bt-secret-row-actions' },
      h('span', { className: 'bt-set-hint',role:'status' },mode==='all'
        ? (zh?'包括将来新建的 Bot。':'Includes future Bots.')
        : scope.length ? (zh?'仅选中的 Bot 可用。':'Only selected Bots can use this key.')
        : (zh?'暂不授权，保存后仍可分配。':'No access yet. You can assign Bots later.')),"""))
    change(src/'host/secrets.js',
        ("scope = body.scope === 'bot' ? [botId] : 'all'", "scope = body.scope === 'all' ? 'all' : [botId]"),
        ("""      const existing = secrets.get(name)
      if (hasRefInput) {""", """      const existing = secrets.get(name)
      if (body.createOnly === true && existing) throw new Error('Key already exists')
      const savedScope = body.scope !== undefined ? cleanScope(body.scope) : existing?.scope ?? []
      if (hasRefInput) {"""))
    host = src/'host/secrets.js'
    before = "scope: body.scope !== undefined ? cleanScope(body.scope) : existing?.scope ?? 'all',"
    text = host.read_text()
    if text.count(before)!=2:
        raise ValueError('Incompatible secret scope handling')
    host.write_text(text.replace(before,'scope: savedScope,'))


def test_cases(ds):
    """Generate separate cases in the throwaway checkout, leaving pinned tests intact."""
    root = ds/'test'
    def adapt(original,target,edits,extra=''):
        text = (root/original).read_text()
        for old,new,count in edits:
            if text.count(old)!=count:
                raise ValueError(f'Incompatible {original} fixture')
            text = text.replace(old,new)
        with (root/target).open('x') as out:
            out.write(text+extra)

    # These three assertions are exactly where our UI defaults depart from DS-Bot.
    adapt('secret-card-multiline.test.js','hive-vault-ui.test.js',[
        ("value: multiValue, scope: 'all' })", "value: multiValue, scope: [], createOnly: true })",1),
        ("value: multiValue, scope: 'all'", "value: multiValue, scope: 'bot'",1),
        ("reference: exactMax, scope: 'all'", "reference: exactMax, scope: 'bot'",1),
    ])
    # Keep all Host assertions. Cases that exercise granted access must request it.
    adapt('secrets.test.js','hive-vault-host.test.js',[
        ("requestId: request.id, value: `  ${value}", "requestId: request.id, scope: 'all', value: `  ${value}",1),
        ("const saved = await bench.call('secret-set', { requestId: request.id, value })",
         "const saved = await bench.call('secret-set', { requestId: request.id, value, scope: 'all' })",1),
        ("{ name, value: initial }", "{ name, value: initial, scope: ['b2'] }",2),
        ("{ name, value, purpose }", "{ name, value, purpose, scope: ['b2'] }",1),
        ("const saved = await bench.call('secret-set', { name: 'TEST_TOKEN', value: '12345678' })\n  assert.equal(saved.ok, true, JSON.stringify(saved.error))\n  assert.deepEqual(rt.secretEnvForSession",
         "const saved = await bench.call('secret-set', { name: 'TEST_TOKEN', value: '12345678', scope: ['b2'] })\n  assert.equal(saved.ok, true, JSON.stringify(saved.error))\n  assert.deepEqual(rt.secretEnvForSession",1),
        ("{ name: 'STREAM_KEY', value: fresh()", "{ name: 'STREAM_KEY', scope: ['b2'], value: fresh()",1),
    ],"""
test('Hivebot omitted scopes cannot grant another bot access', async t => {
  const bench = start()
  t.after(bench.stop)
  const name = 'PRIVATE_TEST'
  const value = fresh()
  const created = await bench.call('secret-set', { name, value })
  assert.deepEqual(created.value.scope, [])
  assert.deepEqual(rt.secretEnvForSession('b2'), {})
  assert.equal((await bench.call('secret-set',{ name, value, scope:'all', createOnly:true })).ok,false)
  assert.deepEqual(rt.secretEnvForSession('c3'), {})
  await bench.tool('request_secret', {name:'ONLY_THIS_BOT', purpose:'Test'}, 'b2')
  const [request] = (await bench.view()).secretRequests.b2
  const accepted = await bench.call('secret-set', { requestId:request.id, value:fresh() })
  assert.deepEqual(accepted.value.scope,['b2'])
  assert.ok(rt.secretEnvForSession('b2').DSH_SECRET_ONLY_THIS_BOT)
  assert.deepEqual(rt.secretEnvForSession('c3'), {})
  assert.equal((await bench.call('secret-update',{name:'ONLY_THIS_BOT',scope:[]})).ok,true)
  assert.deepEqual(rt.secretEnvForSession('b2'), {})
})
""")
