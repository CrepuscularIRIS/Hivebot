import { ROUTER_PRESET, WORKER_PRESET } from './sessions.ts'

/**
 * 预设 id：插件自己的会话用。人不该在 DS-Bot 的预设选择器里看到它们（Settings → Agent presets、每个 Bot 的 Agent preset
 * 下拉）——选了会让 Bot 失去 TEAM_TOOLS 等原生工具（2026-12-08 走查 N04）。与 cordis.patch.yml 里登记的预设一一对应。
 */
export const INTERNAL_PRESETS: readonly string[] = [WORKER_PRESET, ROUTER_PRESET]

/** cordis 给使用方的服务是带上下文的代理；这个符号取回真正的服务实例。 */
const ORIGINAL = Symbol.for('cordis.original')
const MARK = 'hivebotInternalPresets'

type List = (this: unknown) => Promise<unknown>
interface Registry { list?: List; [key: string]: unknown }

export type VisibilityOutcome = 'hidden' | 'already' | 'unavailable'

/**
 * DS-Bot 0.4.7 的预设登记处（@deepseek-ai/dsh-agent-preset-registry）把登记过的每一条预设都列给界面，只漏掉装不上的，
 * 没有「内部、别列出」的标记（list() 只回 id、name、description、order、broken）。这里把登记处的 list() 换成滤掉内部预设的版本。
 * 只动 list()：会话照常按 id 领用预设，登记、换默认、看配置都不受影响。登记处换形状或不让改时回 unavailable，原样不动。
 */
export function hideInternalPresets(registry: unknown, internal: readonly string[] = INTERNAL_PRESETS): VisibilityOutcome {
  const raw = (registry as { [ORIGINAL]?: unknown } | null | undefined)?.[ORIGINAL]
  const target = (raw ?? registry) as Registry | null | undefined
  const original = target?.list
  if (typeof original !== 'function') return 'unavailable'
  if ((original as unknown as Record<string, unknown>)[MARK] === true) return 'already'
  const ids = [...internal]
  const list = async function (this: unknown) {
    const rows = await original.call(this)
    return Array.isArray(rows) ? rows.filter((row) => !(typeof row?.id === 'string' && ids.includes(row.id))) : rows
  }
  Object.defineProperty(list, MARK, { value: true })
  try { (target as Registry).list = list } catch { return 'unavailable' }
  return Object.hasOwn(target as object, 'list') ? 'hidden' : 'unavailable'
}

/** 插件启动时过滤一次；state 接口读 leaked——按选择器的问法现读登记处，内部预设还在列的就是它。 */
export class PresetVisibility {
  leaked: string[] = []
  /** Every id the registry listed at the last read (built-ins included): tells whether this is the registry a picker reads. */
  listed: string[] = []
  outcome: VisibilityOutcome = 'unavailable'
  constructor(private readonly registry: () => unknown, readonly internal: readonly string[] = INTERNAL_PRESETS) {}
  apply(): VisibilityOutcome {
    this.outcome = hideInternalPresets(this.registry(), this.internal)
    return this.outcome
  }
  async check(): Promise<string[]> {
    let rows: unknown
    try {
      const registry = this.registry() as Registry | null | undefined
      rows = typeof registry?.list === 'function' ? await registry.list.call(registry) : undefined
    } catch { rows = undefined } // 读不到登记处 = 当作还会被列出来（fail closed）
    this.listed = Array.isArray(rows) ? rows.filter((row) => typeof row?.id === 'string').map((row) => row.id) : []
    const listed = new Set(this.listed)
    this.leaked = this.internal.filter((id) => rows === undefined || listed.has(id))
    return this.leaked
  }
}
