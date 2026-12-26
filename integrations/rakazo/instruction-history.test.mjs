import { test } from 'node:test'
import assert from 'node:assert/strict'
import { instructionService, recordInstructions } from './instruction-history.mjs'

function fixture() {
  const bot = { id: 'nova', instructions: 'first' }
  const state = { bots: { nova: bot } }
  let queue = Promise.resolve()
  let injected
  const commits = []
  const rt = {
    state,
    save(options) {
      assert.ok(options.required && options.syncRename)
      const task = queue.then(async () => {
        const before = JSON.stringify(state)
        const revert = options.stage()
        const staged = JSON.stringify(state)
        revert()
        assert.equal(JSON.stringify(state), before)
        await injected?.(state)
        options.beforeCommit()
        options.commit()
        assert.equal(JSON.stringify(state), staged)
      })
      queue = task.catch(() => {})
      return task
    },
  }
  const run = instructionService(rt, id => state.bots[id], (bot, prev) => commits.push(prev.instructions))
  const read = () => run({ id: 'nova', action: 'read' })
  const write = (view, patch) => run({ id: 'nova', expected: view.instructions,
    head: view.versions[0]?.id ?? null, action: 'edit', ...patch })
  return { state, bot, run, read, write, commits, inject: fn => { injected = fn } }
}
const conflict = { code: 'bot/instruction-conflict' }

test('one concurrent change wins, no-op, restore, stale undo, ABA and empty instructions', async () => {
  const { read, write, commits } = fixture()
  const original = await read()
  await write(original, { instructions: '  first ' })
  assert.deepEqual(commits, [])
  const a = write(original, { instructions: 'second' })
  const b = write(original, { instructions: 'third' })
  const saved = await a
  await assert.rejects(b, conflict)
  assert.deepEqual(commits, ['first'])
  const first = saved.versions[0].id
  const reversed = await write(saved, { action: 'restore', versionId: first })
  assert.equal(reversed.instructions, 'first')
  await assert.rejects(write(original, { instructions: 'old tab' }), conflict)
  await assert.rejects(write(reversed, { action: 'undo', versionId: first }), conflict)
  const again = await write(reversed, { action: 'undo', versionId: reversed.versions[0].id })
  assert.equal(again.instructions, 'second')
  const empty = await write(again, { instructions: '' })
  assert.equal(empty.instructions, '')
  assert.equal(empty.versions.length, 4)
})

test('I/O failure, deletion and a tool edit before rename cannot publish a stale draft', async () => {
  const { state, bot, read, write, commits, inject } = fixture()
  const original = await read()
  inject(() => { throw new Error('EIO') })
  await assert.rejects(write(original, { instructions: 'lost' }), /EIO/)
  assert.deepEqual(await read(), original)
  inject(() => {
    recordInstructions(state, bot, 'new', 'agent')
    bot.instructions = 'new'
  })
  await assert.rejects(write(original, { instructions: 'lost' }), conflict)
  const changed = await read()
  assert.equal(changed.versions[0].reason, 'agent')
  inject(() => { delete state.bots.nova })
  await assert.rejects(write(changed, { instructions: 'lost' }), conflict)
  assert.deepEqual(commits, [])
})

test('twenty versions per Bot, no caller-selected unknown version or oversized write', async () => {
  const { read, run, write } = fixture()
  let view = await read()
  for (let i = 0; i < 22; i++) view = await write(view, { instructions: 'revision-' + i })
  assert.equal(view.versions.length, 20)
  assert.equal(view.versions.at(-1).instructions, 'revision-1')
  await assert.rejects(write(view, { action: 'restore', versionId: 'absent' }), conflict)
  await assert.rejects(run({ id: 'nova', action: 'restore', versionId: view.versions[0].id }), conflict)
  await assert.rejects(run({ id: 'constructor', action: 'read' }), /Unknown Bot/)
  await assert.rejects(write(view, { instructions: 'A'.repeat(20001) }), /20,000/)
  assert.deepEqual(await read(), view)
})
