
// Append only to a disposable copy of DS-Bot 0.4.15 test/turn-error.test.js.
test('Hivebot gateway facts and group failures omit response bodies', () => {
  const raw = 'PRIVATE-FIXTURE-DETAIL'
  for (const code of ['SERVER', 'INVALID_REQUEST']) {
    for (const status of [502, 504]) {
      const facts = failureFacts({ code, status, message: raw, requestId: 'probe-id' })
      const values = Array.from(facts, row => row[2])
      assert.deepEqual(values, [code, String(status), 'probe-id'])
      slots.clear()
      effects.length = 0
      const renderRow = () => {
        scope = ''
        cursor = 0
        return expand(GroupFailureEvent({
          reply: { kind: 'failed', code, status, text: raw, requestId: 'probe-id' },
          bot: { id: 'chief', name: 'Chief' },
        }))
      }
      const row = renderRow()
      assert.ok(textOf(row).includes(String(status)))
      assert.ok(!JSON.stringify(row).includes(raw))
      const [toggle] = walk(row, el => el.type === 'button' && el.props?.className?.includes('bt-fail-row-toggle'))
      assert.ok(toggle)
      toggle.props.onClick()
      const opened = renderRow()
      assert.ok(walk(opened, el => el.type === 'dd').map(textOf).includes('probe-id'))
      assert.ok(!JSON.stringify(opened).includes(raw))
    }
  }
  assert.ok(failureFacts({ code: 'INVALID_REQUEST', status: 400, message: 'select a model' })
    .some(row => row[2] === 'select a model'))
})
