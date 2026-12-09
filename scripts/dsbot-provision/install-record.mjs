#!/usr/bin/env node
// install-record.mjs —— 安装器的安装记录：<DS-Bot profile>/.hivebot-install.json
// 记「装插件时 DS-Bot 是哪个版本、验证过没有、第一次装和最近一次装的时间、装进去的插件摘要、从哪份 DS-Bot 装的」。
// scripts/health-check.sh 拿 dsBotVersion 和正在运行的 DS-Bot 版本比；Windows 增强包的 install.ps1 / uninstall.ps1 写、删同一个文件。
//
// 用法：
//   node install-record.mjs <file> get <key>            打印值；没有这个键、文件不存在或内容不是 JSON 对象 → 退出 1，不打任何东西
//   node install-record.mjs <file> set <key>=<value>…   并入现有记录（现有文件坏了就当空的），先写临时文件再改名
//   node install-record.mjs <file> rm                   删除；本来就没有也算成功
import fs from "node:fs";
import path from "node:path";

const ORDER = ["dsBotVersion", "versionState", "installedAt", "updatedAt", "pluginDigest", "source", "platform"];
const [file, cmd, ...rest] = process.argv.slice(2);
const usage = () => { console.error("usage: install-record.mjs <file> get <key> | set <key>=<value>… | rm"); process.exit(2); };
if (!file || !cmd) usage();

const read = () => {
  try {
    const m = JSON.parse(fs.readFileSync(file, "utf8"));
    return m && typeof m === "object" && !Array.isArray(m) ? m : null;
  } catch { return null; }
};

if (cmd === "get") {
  const m = read();
  const v = m && rest[0] in m ? m[rest[0]] : undefined;
  if (v === undefined || v === null) process.exit(1);
  process.stdout.write(typeof v === "string" ? v + "\n" : JSON.stringify(v) + "\n");
} else if (cmd === "set") {
  const updates = {};
  for (const arg of rest) {
    const i = arg.indexOf("=");
    if (i < 1 || !/^[A-Za-z][A-Za-z0-9]*$/.test(arg.slice(0, i))) usage();
    updates[arg.slice(0, i)] = arg.slice(i + 1);
  }
  if (Object.keys(updates).length === 0) usage();
  const merged = { ...(read() || {}), ...updates };
  const out = {};
  for (const k of ORDER) if (k in merged) out[k] = merged[k];
  for (const k of Object.keys(merged)) if (!(k in out)) out[k] = merged[k];
  const tmp = path.join(path.dirname(file), "." + path.basename(file) + ".tmp-" + process.pid);
  fs.writeFileSync(tmp, JSON.stringify(out, undefined, 2) + "\n");
  fs.renameSync(tmp, file);
} else if (cmd === "rm") {
  try { fs.unlinkSync(file); } catch (e) { if (e.code !== "ENOENT") throw e; }
} else usage();
