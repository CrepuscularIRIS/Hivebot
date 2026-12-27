import assert from 'node:assert/strict'
import test from 'node:test'
import { botKey, localCommands } from './commands.mjs'

test('palette respects local profile, read-only mode and desktop capabilities', () => {
  const calls = []
  const options = {
    openDesk: () => calls.push('desk'),
    actions: {
      canOpenFiles: () => true,
      canOpenTerminal: () => false,
      openFiles: () => calls.push('files'),
      newTerminal: () => calls.push('terminal'),
      openSettings: page => calls.push(page),
    },
  }
  assert.deepEqual(localCommands(options), [])
  options.localDesk = () => { throw Error('search must not request desktop control') }
  const locked = localCommands({ ...options, zh: true, readOnly: true })
  assert.deepEqual(locked.map(row => row.key), ['cmd:hive-desk'])
  assert.match(locked[0].subtitle, /仅查看/)
  const rows = localCommands(options)
  assert.ok(rows[0].keywords.includes('看板'))
  assert.deepEqual(calls, [])
  rows.forEach(row => row.run())
  assert.deepEqual(calls, ['desk', 'files', 'computer', 'schedules', 'capabilities', 'plugins'])
  options.actions.canOpenTerminal = () => true
  localCommands({ ...options, zh: true }).find(row => row.title === '新建终端').run()
  assert.equal(calls.at(-1), 'terminal')
})

test('only unmodified Ctrl or Command + 1–9 targets an existing filtered bot', () => {
  const bots = ['Chief', 'Scout']
  assert.equal(botKey({ key: '1', metaKey: true }, bots), 'Chief')
  const e = { key: '2', ctrlKey: true }
  assert.equal(botKey(e, bots), 'Scout')
  for (const extra of [{ key: '0' }, { key: '3' }, { key: '10' }, { ctrlKey: false },
                       { shiftKey: true }, { altKey: true }, { repeat: true }, { isComposing: true }])
    assert.equal(botKey({ ...e, ...extra }, bots), undefined)
})
