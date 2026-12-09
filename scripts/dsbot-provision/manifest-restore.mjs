#!/usr/bin/env node
// manifest-restore.mjs —— 撤销接入时让 profile 的 package.json 逐字节回到接入前（AC-6）。
//
// 为什么要它：DS-Bot 首启写的 package.json 里有 "dependencies": {}（dsh-app-boot initProfile）。Linux 接入用 pnpm add 写入
// dsh-superagent、撤销用 pnpm remove——pnpm 把 dependencies 键整个删掉：文件语义相同，字节不同（2026-12-09 实测）。
// patch-merge 的 bundle-add / bundle-remove（Windows 用）不动 dependencies 键，本来就能逐字节回去。
//
// 做法：provision.sh 第一次接入时把原文件备份成 package.json.pre-hivebot（同 cordis.patch.yml.pre-hivebot）。
// 撤销时这里判断「现在的文件去掉我们加的两处（bundles 里的 dsh-superagent、dependencies 里的 dsh-superagent）」
// 是否与备份逐字节相同：
//   相同        → 把备份放回（state=restored），备份删掉；
//   不同        → 使用者接入后改过别的东西：保留现在的文件（state=kept），备份留着；
//   没有备份    → 什么都不做（state=absent）：旧版安装器接入的、或 DS-Bot 还没启动过就装的（骨架是安装器自己写的）。
//
// 用法：node manifest-restore.mjs restore <package.json> <备份文件>
//   退出码 0 = 三种状态之一（见 stdout 的 state=…）；1 = 现在的文件不是合法 JSON 或读不了——什么都不写。
import { existsSync, readFileSync, renameSync, writeFileSync } from 'node:fs'
import { statSync, unlinkSync } from 'node:fs'

const NL = '\n'
const OURS = 'dsh-superagent'

class Bail extends Error {}
const fail = (message) => { throw new Bail(message) }

function parse(text, what) {
  try { return JSON.parse(text) } catch (error) { fail(what + ' 不是合法 JSON（' + error.message + '）——原文件没动') }
}

/** 现在的 manifest 去掉我们加的两处（bundles 里的 dsh-superagent、dependencies 里的 dsh-superagent）。 */
function withoutOurs(model) {
  const copy = structuredClone(model)
  if (Array.isArray(copy.dsh?.profile?.bundles)) copy.dsh.profile.bundles = copy.dsh.profile.bundles.filter((name) => name !== OURS)
  if (copy.dependencies && typeof copy.dependencies === 'object' && OURS in copy.dependencies) delete copy.dependencies[OURS]
  return copy
}
/** pnpm remove 会把空的 dependencies 键整个删掉（引擎首启写的是 "dependencies": {}）。比较时两边都把「空的或没有的
 *  dependencies」看成同一件事；备份里本来就没有这个键的，现在的文件里也不能凭空多出来。 */
function normalise(model, backupHadKey) {
  const copy = structuredClone(model)
  const has = Object.prototype.hasOwnProperty.call(copy, 'dependencies')
  const empty = has && copy.dependencies && typeof copy.dependencies === 'object' && Object.keys(copy.dependencies).length === 0
  if (empty) delete copy.dependencies
  if (!backupHadKey && has && !empty) return null   // 备份里没有 dependencies，现在却有别的依赖 → 不是我们造成的，不还原
  return copy
}

/** 键按字典序、数组保序的稳定序列化，只用来比较两个对象是否相同。 */
function canonical(value) {
  if (Array.isArray(value)) return '[' + value.map(canonical).join(',') + ']'
  if (value && typeof value === 'object') return '{' + Object.keys(value).sort().map((k) => JSON.stringify(k) + ':' + canonical(value[k])).join(',') + '}'
  return JSON.stringify(value)
}

function restore(pkgFile, backupFile) {
  if (!existsSync(pkgFile)) fail('找不到 ' + pkgFile)
  const currentText = readFileSync(pkgFile, 'utf8')
  if (!existsSync(backupFile)) { console.log('state=absent'); return }
  const backupText = readFileSync(backupFile, 'utf8')
  const current = parse(currentText, pkgFile)
  const backup = parse(backupText, backupFile + '（接入前的备份）')
  // 比较的是「去掉我们的两处之后的对象」与备份对象：键的顺序、空对象、缩进都按引擎的写法归一后再比字节。
  const oursRemoved = normalise(withoutOurs(current), Object.prototype.hasOwnProperty.call(backup, 'dependencies'))
  const backupNormalised = normalise(backup, true)
  // 比较内容而不是字节：现在的文件可能被 pnpm 换过键的顺序（dependencies 挪到 dsh 前面）。数组顺序保留（bundles 是有序的）。
  const same = oursRemoved !== null && canonical(oursRemoved) === canonical(backupNormalised)
  if (!same) { console.log('state=kept'); return }
  const mode = statSync(pkgFile).mode & 0o777
  // 先写临时文件再改名：中途失败不留半个文件
  const tmp = pkgFile + '.hivebot-restore-tmp'
  writeFileSync(tmp, backupText, { mode })
  renameSync(tmp, pkgFile)
  unlinkSync(backupFile)
  console.log('state=restored')
}

function main(argv) {
  const [command, pkgFile, backupFile] = argv
  if (command !== 'restore' || !pkgFile || !backupFile) {
    console.error('用法: manifest-restore.mjs restore <package.json> <备份文件>')
    process.exit(2)
  }
  try { restore(pkgFile, backupFile) } catch (error) {
    if (!(error instanceof Bail)) throw error
    console.error('manifest-restore: ' + error.message)
    process.exit(1)
  }
}

main(process.argv.slice(2))
