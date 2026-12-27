// node native.mjs /path/to/built/app
import { EventEmitter } from 'node:events'
import { pathToFileURL } from 'node:url'
import { resolve } from 'node:path'
import assert from 'node:assert/strict'
const { createNotifications } = await import(pathToFileURL(resolve(process.argv[2], 'resources/app/src/notifications.mjs')))
const shown = []
class Notification extends EventEmitter {
  constructor(options) { super(); this.options = options }
  show() { if (this.options.title === 'fail') throw Error('unavailable'); shown.push(this) }
  close() { this.closed = true; this.emit('close') }
}
const notices = createNotifications({ Notification })
const opened = []
const send = sessionId => notices.show({ sessionId, title: sessionId, body:'Waiting for you' },
  { open: () => opened.push(sessionId) })
assert.ok(send('bot'))
assert.ok(send('room'))
assert.ok(send('bot'))
assert.equal(shown[0].closed,true)
shown[0].emit('click')
notices.dismiss('room')
assert.equal(shown[1].closed,true)
shown[1].emit('click')
assert.deepEqual(opened,[])
shown[2].emit('click')
shown[2].emit('click')
assert.deepEqual(opened,['bot'])
assert.equal(send('fail'),false)
assert.ok(send('room'))
notices.clear()
shown[3].emit('click')
assert.deepEqual(opened,['bot'])
console.log('PASS native banner replacement, per-chat dismissal, stale click, open once, failure and clear (fake OS)')

const delayed = notices.request({sessionId:'a',title:'a'})
shown.at(-1).emit('failed')
assert.equal(await delayed,false)
const accepted = notices.request({sessionId:'b',title:'b'})
shown.at(-1).emit('show')
assert.equal(await accepted,true)
assert.equal(await notices.request({title:'fail'}),false)
notices.clear()
console.log('PASS native submission, immediate failure, asynchronous failure (fake OS)')
