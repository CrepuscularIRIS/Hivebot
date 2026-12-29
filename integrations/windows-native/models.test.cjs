const assert = require('node:assert/strict')
const test = require('node:test')
const check = require('./models.cjs')

test('doctor checks the exact provider binding and protocol, including the separate Scout reference', () => {
  const go = {api:'openai-completions',apiKeyEnv:'TEAM_DS_API_KEY',baseURL:'https://opencode.ai/zen/go/v1/',
    models:[{id:'hy4-flash'},{id:'deepseek-v4.1-flash'}]}
  const m4 = {api:'anthropic-messages',apiKeyEnv:'TEAM_M4_API_KEY',baseURL:'https://api.minimax.cn/anthropic',
    models:[{id:'MiniMax-M4'}]}
  const result = overrides => Object.fromEntries(check({'team-ds':go,'opencode-go':go,'team-m4':m4,...overrides}))
  assert.deepEqual(result(),{DeepSeek:true,HY:true,M4:true,Kimi:false,GLM:false,Scout:false})
  assert.equal(result({'team-ds-scout':{...go,apiKeyEnv:'TEAM_DS_API_KEY_2'}}).Scout,true)
  assert.equal(result({'team-m4':{...m4,apiKeyEnv:go.apiKeyEnv},decoy:m4}).M4,false)
  assert.equal(result({'team-m4':{...m4,baseURL:go.baseURL}}).M4,false)
  assert.equal(result({'team-m4':{...m4,api:go.api}}).M4,false)
  assert.equal(result({'opencode-go':{...go,models:[go.models[1]]}}).HY,false)
})
