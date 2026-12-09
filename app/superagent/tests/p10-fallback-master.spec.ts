// p10（2026-12-09，K-040 / AC-6）：接入 DS-Bot 时，插件不自建「兜底主会话」。
// 此前：引擎起来后的头一两秒 DS-Bot 还没把 Chief 建出来，插件发现不到主 bot，就按独立部署在状态目录里建了一个
// 空的编排会话（DS-Bot 会话库里多一个会话、工作区登记里多一条）。Chief 出现后插件改绑过去，这个空会话再没人用，
// 却一直留着——撤销接入后也在（K-040）。有没有 key、选没选模型都一样：DS-Bot 首启就会建 Chief，空窗只在引擎起来后的头一两秒。
// 规则：配了发现目录（安装器写的 dataDir / $PBOTS_DATA_DIR）= 主会话归外部主程序，没发现就等，不建。
import { describe, expect, it } from 'vitest'
import { ensuresMaster } from '../src/app/master-id.js'

const fb = 'orchestrator-16d4eddf906d827346e482784dd78f7b'
const dir = '/home/u/.ds-bot/bot'

describe('主会话的 ensure：接入 DS-Bot 时不建兜底会话', () => {
  it('独立部署（没配发现目录）：没发现主会话就建自己的兜底会话——照旧', () => {
    expect(ensuresMaster({ pinned: false, discoveryDir: undefined, masterId: fb, fallbackId: fb })).toBe(true)
  })
  it('配了发现目录：主会话还没出现的那段里不建兜底会话，等主程序把主 bot 建出来', () => {
    expect(ensuresMaster({ pinned: false, discoveryDir: dir, masterId: fb, fallbackId: fb })).toBe(false)
  })
  it('配了发现目录：已经发现的 / 上次记下的主会话照旧 ensure（被监听的主会话在那边只 attach）', () => {
    expect(ensuresMaster({ pinned: false, discoveryDir: dir, masterId: 'session-chief', fallbackId: fb })).toBe(true)
  })
  it('钉定了主会话（masterSessionId）：钉哪个 ensure 哪个，不受发现目录影响', () => {
    expect(ensuresMaster({ pinned: true, discoveryDir: dir, masterId: 'session-pinned', fallbackId: fb })).toBe(true)
    expect(ensuresMaster({ pinned: true, discoveryDir: dir, masterId: fb, fallbackId: fb })).toBe(true)
  })
  it('发现目录是空串（$PBOTS_DATA_DIR 导出到空值）当没配：独立部署照旧建', () => {
    expect(ensuresMaster({ pinned: false, discoveryDir: '', masterId: fb, fallbackId: fb })).toBe(true)
  })
})
