"""Opt the local desktop into bounded subagent status, preserving DS Bot's Classic gate."""
from pathlib import Path
import shutil

HERE=Path(__file__).parent


def backend(host,change):
    shutil.copyfile(HERE/'subagent-state.mjs',host/'subagent-state.mjs')
    change(host/'channel.js',
           ("export function install(rt) {","""import { subagentState } from './subagent-state.mjs'
export function install(rt) {
  const childProgress = process.env.DS_BOT_APP==='1' ? subagentState(rt) : null"""),
           ("            return ok(await (endpoint === 'session-trace'", """            if (endpoint==='session-subagents' && body.hiveProgress===true) {
              if (!childProgress || remote || meta?.validatePageAsk) return fail('Desktop only','bot/refused')
              const listing = await listClassicSubagents(rt, body.sessionId, readSignal)
              return ok(await childProgress(listing,readSignal))
            }
            return ok(await (endpoint === 'session-trace'"""))


def frontend(client,change):
    shutil.copyfile(HERE/'subagent-ui.js',client/'subagent-ui.js')
    ui=client.parents[2]/'app/ui/src'
    change(ui/'app.js',
           ("  const teamSidebarActions = useMemo(() => ({","""  const [hiveTarget, setHiveTarget] = useState(null)
  useEffect(()=>{
    if (hiveTarget && shown!==hiveTarget.root) setHiveTarget(null)
  },[shown,hiveTarget])
  const teamSidebarActions = useMemo(() => ({"""),
           ("    openAgentSession: (...args) => { closeSidebarPanel(); closeDrawer(); return actions.openAgentSession?.(...args) },",
            """    hiveOpenChild: (root,path) => {
      closeSidebarPanel()
      closeDrawer()
      actions.openAgentSession(root)
      setHiveTarget({root,path})
    },
    openAgentSession: (...args) => { closeSidebarPanel(); closeDrawer(); return actions.openAgentSession?.(...args) },"""),
           ("          openSubagentRef: shownAgent ? openSubagentRef : undefined,",
            """          hiveTarget: shownAgent ? hiveTarget : null, setHiveTarget,
          openSubagentRef: shownAgent ? openSubagentRef : undefined,"""))
    change(ui/'chat.js',
           ("onSubagentCatalogChange, openSubagentRef }) {","onSubagentCatalogChange, openSubagentRef, hiveTarget, setHiveTarget }) {"),
           ("    setSubagentStack(path)\n  }, [])","""    setSubagentStack(path)
  }, [])
  useEffect(()=>{
    if (!classic || hiveTarget?.root!==activeSessionId || !hiveTarget) return
    classicTabs.setTab('conversation')
    selectClassicSubagent(hiveTarget.path)
    setHiveTarget(null)
  },[classic,hiveTarget,activeSessionId,selectClassicSubagent,setHiveTarget,classicTabs.setTab])"""))
    change(client/'hive.js',
           ("import { GroupDelegations }","import { AgentProgress } from './subagent-ui.js'\nimport { GroupDelegations }"),
           ("    sections.every(s => !s.length) ?","""    h(AgentProgress,{agents:roster.agents??[],useSessions,useSessionStatus,actions:rowProps.actions,
      empty:sections.every(s => !s.length) ?"""),
           ("label('No activity to show', '暂无动态')) : null,","label('No activity to show', '暂无动态')) : null}),"))
