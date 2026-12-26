# DSH 换基线试验 · 2026-12-26

**结论：未切换。** DS-Bot e818174 的桌面契约依赖 DSH 0.2.2-rc.5。此次尝试 npm latest 指向的 0.3.0-rc.4，标签属于候选版。只在一次性目录试装，不覆盖原应用或用户数据。见[故障摘录和 96 个直接依赖的查询结果](dsh-probe.txt)。

1. Node 24.21.0 低于新版引擎要求。独立安装 Node 24.24.0 和 @deepseek-ai/dsh@0.3.0-rc.4 后，使用空 HOME 和独立 DSH_HOME 执行 dsh --version，返回 0.3.0-rc.4。
2. DS 的 app 与 app/engine 声明的 96 个不同 DSH 包，试查同版本时 3 个返回 404。直接上调会遇到 Cordis 对等依赖冲突、PTC executor 和 office 工具缺包，另有 macOS 可选驱动缺包。
3. 仅作兼容性诊断，将 Cordis 改为 4.2.1，group 和 include 改为 1.2.1。按新版预设改用 tool-registry-ptc、tool-registry-native，调整对等版本和引擎清单，暂去掉缺失的 office 工具及 macOS 可选驱动。干净目录重新解析依赖并执行 npm run build，Vite 完成。工具注册与执行语义仍未迁移，这一实验产物不可用于交付。
4. 在桌面副本替换引擎、依赖、Node 和 UI。首次启动遇到 entryListSchema 缺失，改用 Cordis 的 parseEntryYaml 和 stringifyEntryYaml，补齐文件依赖指向的 engine 目录。再次启动发现 dsh-tool-cordis/host 已不导出，connection.authenticatedUrl 也不再存在。新版把启动授权分到 dsh-host-authentication-token，DS-Bot 的 app/src/host.mjs、app/engine/index.js 仍使用旧连接接口。未绕过身份验证。
5. 后续应单独适配官方认证模块、工具注册和原生执行、Office、平台驱动与 Pstack，验证未授权访问被拒、审批、重启和真实工具调用，再决定是否换基线。当前原应用与交付副本都保留原引擎。

复查以下最小条件即可确认直接升级遇到的缺包。运行环境使用 Node 24.24.0。历史标签会变，复验传确切版本。

```bash
npm view @deepseek-ai/dsh dist-tags --json
npm view @deepseek-ai/dsh@0.3.0-rc.4 engines
npm view @deepseek-ai/dsh-app-boot@0.3.0-rc.4 peerDependencies
for part in experimental-cua-macos tool-executor-ptc tool-office; do
  npm view "@deepseek-ai/dsh-$part@0.3.0-rc.4" version
done
```
