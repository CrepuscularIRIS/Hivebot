const assert = require('node:assert/strict')
const test = require('node:test')
const check = require('./models.cjs')

test('HY and DeepSeek may share Go, while MiniMax requires its own direct route and ref', () => {
  const go = {apiKeyEnv:'TEAM_DS_API_KEY',baseURL:'https://opencode.ai/zen/go/v1/',
    models:[{id:'hy4-flash'}, {id:'deepseek-v4.1-flash'}]}
  const m4 = {apiKeyEnv:'TEAM_M4_API_KEY',baseURL:'https://api.minimax.cn/anthropic',
    models:[{id:'MiniMax-M4'}]}
  const result = (...p) => Object.fromEntries(check(p))
  assert.deepEqual(result(go,m4),{DeepSeek:true,HY:true,M4:true,Kimi:false,GLM:false})
  assert.equal(result({...m4,apiKeyEnv:go.apiKeyEnv}).M4,false)
  assert.equal(result({...m4,baseURL:go.baseURL}).M4,false)
  assert.equal(result({...go,models:[go.models[1]]}).HY,false)
})
