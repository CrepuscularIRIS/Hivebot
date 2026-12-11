// mp-title.mjs —— mp-hands.mjs 建群之后读群名的那一小段（2026-12-10 第 36 轮）。单独成文件是为了能用假的标题序列来测
// （scripts/tests/mp_group_title_test.py）：读标题的函数 read、计时 now、停顿 pause 都由调用方传进来。
export const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
// 群窗口的标题就是群名，后面跟着「 — DS Bot」
export const stripTitle = (t) => String(t == null ? '' : t).replace(/ — DS Bot$/, '')
// 是不是这个新群的标题：以「You, 」开头，并且带着每个成员的名字
export const isGroupTitle = (t, members) => {
  const s = stripTitle(t)
  return s.startsWith('You, ') && members.every((m) => s.indexOf(m) > 0)
}
// 等窗口标题就是新群。read 读一次标题；最多等 leftMs 毫秒，每 150 毫秒读一次。
// 回 { title, seen, titleMs, reads }：等到了，title 是群名；没等到，title 是空的，seen 是最后一次读到的。
// 2026-12-10 第 35 轮第二次重跑：侧栏里群那一行一出来就读标题，窗口还停在上一个会话上，3 遍里 2 遍读成了成员自己的名字（K-068）。
export async function settleTitle(read, members, leftMs, { now = Date.now, pause = sleep } = {}) {
  const t0 = now()
  // read 可以是异步的（mp-hands.mjs 传的是 ev()）——第一版没有等它读完，读到的是「[object Promise]」
  let seen = stripTitle(await read()), reads = 1
  while (!isGroupTitle(seen, members) && now() - t0 < leftMs) {
    await pause(150)
    seen = stripTitle(await read())
    reads += 1
  }
  return { title: isGroupTitle(seen, members) ? seen : '', seen, titleMs: now() - t0, reads }
}
