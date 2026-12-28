// Reviewed text from Build 1. Never evaluate code from the live ledger.
import assert from 'node:assert/strict'
import test from 'node:test'

const isNonEmptyButtonName = (name) => typeof name === "string" && name.trim().length > 0
test('synthetic delivery accepts only non-blank strings', () => {
  for (const input of ['创建第一条内容',' 新建 ','A']) assert.equal(isNonEmptyButtonName(input),true)
  for (const input of ['', ' ', '\t\n', '　', null, undefined, 0, true, {}, []])
    assert.equal(isNonEmptyButtonName(input),false)
})
