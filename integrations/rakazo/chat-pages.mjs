// Bindings live outside the v1 tables. An older Hivebot can still open this
// profile. A standalone page never acquires a binding via an RPC argument.
export const schema =
  'CREATE TABLE IF NOT EXISTS page_chat ('+
  'page TEXT PRIMARY KEY REFERENCES pages ON DELETE CASCADE,'+
  'botId TEXT NOT NULL, groupId TEXT, chatPinnedAt INTEGER);'+
  'CREATE INDEX IF NOT EXISTS page_chat_target ON page_chat(groupId,botId,chatPinnedAt);'+
  'CREATE TABLE IF NOT EXISTS page_order (page TEXT PRIMARY KEY REFERENCES pages ON DELETE CASCADE, position INTEGER NOT NULL);'

export const binding = (db,id) => db.prepare(
  'SELECT botId,groupId,chatPinnedAt FROM page_chat WHERE page=?').get(id)
export function bind(db,id,scope){
  db.prepare('INSERT INTO page_chat VALUES (?,?,?,NULL)').run(id,scope.botId,scope.groupId)
}
export function chatFilter({groupId,botId},pins=false){
  for(const id of [groupId,botId]) if(id!==undefined && (typeof id!=='string'||!id.trim()))throw Error('Invalid chat')
  if(pins && !groupId && !botId)return ()=>false
  return row=>(!groupId || groupId===row.groupId) &&
    (!botId || (groupId && pins) || (botId===row.botId && (groupId || row.groupId===null)))
}
export function chatPins(db,req){
  const match=chatFilter(req,true)
  return db.prepare('SELECT p.id,v.title,c.botId,c.groupId FROM page_chat c JOIN pages p ON p.id=c.page '+
    'JOIN versions v ON v.page=p.id AND p.version=v.version WHERE c.chatPinnedAt IS NOT NULL '+
    'ORDER BY c.chatPinnedAt DESC,p.id').all().filter(match).map(({id,title})=>({id,title}))
}
export function setPin(db,id,pinned,destination='sidebar'){
  if(typeof pinned!=='boolean') throw Error('Invalid pin')
  if(destination==='chat'){
    const chat=binding(db,id)
    if(!chat && pinned)throw Error('This page has no chat.')
    if(chat && (chat.chatPinnedAt!==null)!==pinned){
      const last=db.prepare('SELECT max(chatPinnedAt) AS n FROM page_chat').get().n
      db.prepare('UPDATE page_chat SET chatPinnedAt=? WHERE page=?').run(
        pinned?Math.max(Date.now(),(last??0)+1):null,id)
    }
    return
  }
  if(destination!=='sidebar')throw Error('Invalid pin destination')
  const {pinned:was}=db.prepare('SELECT pinned FROM pages WHERE id=?').get(id)
  if(!!was===pinned)return
  if(pinned){
    if(db.prepare('SELECT count(*) AS n FROM pages WHERE pinned=1').get().n>=200)throw Error('At most 200 pinned pages.')
    db.prepare('INSERT OR REPLACE INTO page_order SELECT ?,coalesce(max(position),0)+1 FROM page_order').run(id)
  }else db.prepare('DELETE FROM page_order WHERE page=?').run(id)
  db.prepare('UPDATE pages SET pinned=? WHERE id=?').run(Number(pinned),id)
}

// Scope comes exclusively from the live DSH session. Never accept an owner,
// group, approval, visibility, or source reply from model-supplied arguments.
export function agentScope(rt,sessionId){
  const room=rt.groupOwners.get(sessionId)
  const botId=room?.botId??rt.chatOwners.get(sessionId)
  if(!sessionId || rt.taskOwners?.has(sessionId) || !botId || !rt.botOf(botId) ||
     (room ? !rt.roomOf(room.roomId)?.members.includes(botId) || rt.roomHasImOrigin?.(room.roomId) :
       rt.chatOf(botId)!==sessionId)) throw Error('Only available in your current local chat.')
  return {botId,groupId:room?.roomId??null}
}
export function reachable(row,scope){
  // DS private and group contexts have independent disclosure boundaries.
  return !!row && (scope.groupId ? row.groupId===scope.groupId : !row.groupId && row.botId===scope.botId)
}
export const pageSpec={
  name:'save_page',
  description:'Save a local page for this chat using title and source (plain text, fenced chart JSON, or Page Kit JSX with an exported default component, usePageState, askBot and RunRoutineButton. Use help for syntax). Use list or read by pageId. To update, read first and supply pageId and version. Never publish. Include the returned Markdown page link in your reply.',
  parameters:{
    title:{type:'string',description:'Page title (up to 200 characters)'},
    source:{type:'string',description:'Full source. Plain text with optional fenced chart JSON using a barY mark.'},
    pageId:{type:'string',description:'Id returned by save_page'},
    version:{type:'integer',description:'Latest version for an edit'},
    list:{type:'boolean',description:'List pages in the current conversation'},
    cursor:{type:'string',description:'Continue from nextCursor'},
    help:{type:'boolean',description:'Get usage and a chart example'},
    pin:{type:'boolean',description:'Pin in the sidebar if requested by the user'},
  },
}
export function agentOp(db,links,args,scope){
  if(Object.keys(args).some(k=>!Object.hasOwn(pageSpec.parameters,k)))throw Error('Unsupported page option.')
  if(args.help===true)return {result:{routine:'Use <RunRoutineButton label="Run review" routineId="schedule-..." /> with a real existing active schedule ID from this same private bot chat. No arguments. The owner must confirm in the desktop. Never claim a run from saving a page.',kit:'Interactive source example: export default function App(){const [v,set]=usePageState("draft","");const [a,answer]=useState("");return <Page title="Plan"><Input label="Question" value={v} onChange={set}/><Button label="Ask" onClick={()=>askBot(v).then(answer).catch(()=>answer("Cancelled"))}/><Text>{a}</Text></Page>} Reader state is private. No external imports, network, or automatic questions.',ask:'For an interactive question use this full source, with literal Text or Button children only: const App = () => <Page title="Plan"><Text>Next steps</Text><Button label="Ask" onClick={() => askBot("Next?")} /></Page>;\nexport default App;\n',guide:'Use title and source. Optional chart: \x60\x60\x60chart\n{"spec":{"marks":[{"type":"barY","options":{"x":"day","y":"total"}}]},"data":[{"day":"Mon","total":12}]}\n\x60\x60\x60'}}
  if(args.list===true){
    const rows=db.prepare('SELECT p.id AS pageId,p.version,v.title,p.updated,c.botId,c.groupId FROM pages p JOIN page_chat c ON c.page=p.id '+
      'JOIN versions v ON v.page=p.id AND v.version=p.version ORDER BY p.updated DESC,p.id DESC').all().filter(r=>reachable(r,scope))
    const offset=args.cursor?rows.findIndex(r=>r.pageId===args.cursor)+1:0
    if(args.cursor && !offset)throw Error('Invalid page cursor.')
    const pages=rows.slice(offset,offset+30).map(({pageId,title,version,updated})=>({pageId,title,version,updatedAt:new Date(updated).toISOString()}))
    return {result:{pages,nextCursor:offset+pages.length<rows.length?pages.at(-1).pageId:null}}
  }
  if(args.pin!==undefined && typeof args.pin!=='boolean') throw Error('Invalid pin')
  if(args.pageId===undefined)return {op:'new',title:args.title,text:args.source}
  const id=args.pageId
  if(typeof id!=='string'||!reachable(binding(db,id),scope))throw Error('Page unavailable in this chat.')
  const {version,title}=db.prepare('SELECT p.version,v.title FROM pages p JOIN versions v ON v.page=p.id AND p.version=v.version WHERE p.id=?').get(id)
  const base={pageId:id,expected:version}
  if(args.source===undefined && args.title===undefined)return args.pin===undefined?{op:'get',...base}:{op:'pin',...base,pinned:args.pin}
  if(links.url(id))throw Error('Revoke the link in Pages before editing this shared page.')
  if(args.version!==version)throw Error('Read the current page and pass its version.')
  return {...base,op:args.source===undefined?'rename':'edit',title:args.title??title,text:args.source}
}
