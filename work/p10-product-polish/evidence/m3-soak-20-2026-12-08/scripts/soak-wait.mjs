// soak-wait.mjs —— soak.mjs 里「等」的那几段（2026-12-10 第 36 轮从 soak.mjs 里搬出来）。
// 单独成文件是为了能用假的状态序列来测：scripts/tests/soak_wait_test.py 用 node 导入它，喂一串假的 state() 读数、假时钟。
// 这里的函数都不自己去读状态：调用方把「读一次状态」的函数 read 传进来；计时（now）和停顿（pause）也能换掉。
// 返回的毫秒数：等到 = 从开始等到满足条件的毫秒数；没等到 = -1。
//
// 两件容易读错的事（第 35 轮作者两次重跑都停在暖场，K-067）：
// · 轮次号（latestTurn）在发话那一刻就前进，Chief 还没开口时也读得到「轮次变大了、人空着」。它回没回话要看 lastBotAt
//   （它上一条回话的时间：DS-Bot 的 parts.js 只在回话落进会话时更新它）。
// · 会话尾（latestTurn、preview、lastBotAt）是 DS-Bot 异步从记录里加载的（parts.js 的 fillTail），引擎刚起来那几秒还没有值。
//   没有值就是不知道，不能当成 0。

export const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
export const botOf = (v, id) => ((v && v.bots) || []).find((b) => b.id === id) || {}
// 它的会话尾加载出来没有。DS-Bot 的 bot 条目上带着会话尾（channel.js 的 …botTailOf(bot.id)）：没加载出来时 lastAt、preview 整个不在；
// 加载出来之后 lastAt 一定有（空的会话是 0），preview 是 '' 或者最后一条的预览；latestTurn、lastBotAt 要有过才会有。
// 不能拿轮次号当标志：轮转之后 Chief 的新会话是空的，一直没有轮次号（第 36 轮第一次重跑，轮转之后 13 个单元全被这一条挡住）。
export const tailReady = (v, id) => botOf(v, id).lastAt !== undefined
// 它现在到第几轮。会话尾没加载出来时是 undefined（和任何数比大小都是 false）；加载出来的空会话是 0
export const turnOf = (v, id) => { if (!tailReady(v, id)) return undefined; const n = botOf(v, id).latestTurn; return Number.isFinite(n) ? n : 0 }
export const lastTurn = turnOf
// 它上一条回话落进会话的时间（毫秒时间戳）；一条都没有、或者还没加载出来，是 0
export const replyAt = (v, id) => Number(botOf(v, id).lastBotAt) || 0
export const idleNow = (v, id) => { const a = ((v && v.activity) || {})[id]; return a === undefined || a === null || a === 'idle' }

// 一组数的中位数（排序后取中间一个；偶数个取中间两个的平均；空的是 0）。K-069：soak.mjs 原来取的是按时间顺序排在中间的那一个
export const median = (arr) => {
  const a = arr.filter((x) => Number.isFinite(x)).sort((p, q) => p - q)
  const n = a.length
  return n ? (n % 2 ? a[(n - 1) / 2] : (a[n / 2 - 1] + a[n / 2]) / 2) : 0
}

// 等这几个 Bot 的会话尾加载出来（看 lastAt 在不在；latestTurn、preview 空会话可以没有）。没等到 -1
export async function waitTails(read, ids, limit, { now = Date.now, pause = sleep } = {}) {
  const t0 = now()
  while (now() - t0 < limit) {
    const v = await read()
    if (v && ids.every((id) => tailReady(v, id))) return now() - t0
    await pause(1000)
  }
  return -1
}

// 等它空下来（连着两次读到空闲）。没等到 -1
export async function waitIdle(read, id, limit, { now = Date.now, pause = sleep } = {}) {
  const t0 = now()
  let calm = 0
  while (now() - t0 < limit) {
    const v = await read()
    if (v) { calm = idleNow(v, id) ? calm + 1 : 0; if (calm >= 2) return now() - t0 }
    await pause(1000)
  }
  return -1
}

// 等这个 Bot 真的开新一轮。只看 activity 不行：上一件活的 work 记录会晚一点才从 running 变成完成，
// 那一刻 activity 已经不是空闲——2026-12-08 第二次 20 单元，单元 11 和 16 因此在 Chief 还没派活的时候就「中断」了。
// 没等到 -1
export async function waitTurn(read, id, turn0, limit, { now = Date.now, pause = sleep } = {}) {
  const t0 = now()
  while (now() - t0 < limit) {
    const v = await read()
    const turn = v ? turnOf(v, id) : undefined
    if (turn !== undefined && turn > turn0) return now() - t0
    await pause(500)
  }
  return -1
}

// 等它对一句话做出回应并空下来。before 是发话之前记下的 { replyAt, preview }（那时会话尾要已经加载出来）。
// 三种收工的情形，都还要连着三次读到空闲：
//   replied = true  —— 它的新回话落进了会话（lastBotAt 比 before.replyAt 晚）。
//   replied = false —— 它干过活（读到过「忙」）并且界面上的末条换了，但没有新的回话条目：这一轮结束了却没有回话
//                       （末条是我们发的那句，或者别的不是回话的条目）。这一种是照读数写的，没有在真引擎上对照过源码：
//                       第 36 轮只读审查指出，按 parts.js 读报错卡不是会话条目、不会换末条——模型服务不通时要等满上限才判不过（K-072）；
//   超时            —— ms = -1。
// 只看轮次号不行：轮次号在发话那一刻就前进，Chief 还没开口时也是「轮次变大了、人空着」，末条还是上一句，
// 甚至是我们自己发的那句（里面也有 PONG 这个词）——第 35 轮第二次重跑就是这样拿上一句判了不过。
export async function waitReplied(read, id, before, limit, { now = Date.now, pause = sleep } = {}) {
  const t0 = now()
  let calm = 0, ran = false
  while (now() - t0 < limit) {
    const v = await read()
    if (v) {
      const replied = replyAt(v, id) > (Number(before && before.replyAt) || 0)
      const shown = String(botOf(v, id).preview || '') !== String(before && before.preview)
      ran = ran || !idleNow(v, id)
      calm = idleNow(v, id) ? calm + 1 : 0
      if (calm >= 3 && (replied || (ran && shown))) return { ms: now() - t0, preview: String(botOf(v, id).preview || ''), replied }
    }
    await pause(1000)
  }
  return { ms: -1, preview: '', replied: false }
}
