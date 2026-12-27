/* page-sources {"items":{"collection":"LIST_ID","allow":["create","update","delete"]}} */
export default function Collection() {
  const zh = IS_ZH
  const list = useCollection("items")
  const [view, change] = useState("table")
  const [search, filter] = useState("")
  const choices = [
    {value: "table", label: zh ? "表格" : "Table"},
    {value: "list", label: zh ? "列表" : "List"}
  ]
  if (list.fields.some(f => f.type === "select")) choices.push({value: "board", label: zh ? "看板" : "Board"})
  const secondary = list.fields.find(f => !f.primary && f.type !== "relation")
  const compact = secondary ? ["title", secondary.id] : ["title"]
  const query = search.trim().toLowerCase()
  const rows = query ? list.records.filter(r => list.fields.some(f => list.text(r, f.id).toLowerCase().includes(query))) : list.records
  return <Page width="wide">
    <Segmented options={choices} value={view} onChange={change} />
    <Input type="search" value={search} onChange={filter} placeholder={zh ? "搜索记录" : "Search records"} />
    {view === "board" ? <RecordBoard list={list} records={rows} groupBy="status" fields={["due","notes"]} /> :
      <RecordTable list={list} records={rows} fields={view === "list" ? compact : undefined} />}
  </Page>
}
