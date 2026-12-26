/* page-sources {"items":{"collection":"LIST_ID","allow":["create","update","delete"]}} */
export default function Collection() {
  const zh = IS_ZH
  const list = useCollection("items")
  const [view, change] = useState("table")
  const [search, filter] = useState("")
  const today = new Date().toLocaleDateString("en-CA")
  const [month, setMonth] = useState(today.slice(0, 7))
  const choices = [
    {value: "table", label: zh ? "表格" : "Table"},
    {value: "list", label: zh ? "列表" : "List"}
  ]
  if (list.fields.some(f => f.type === "select")) choices.push({value: "board", label: zh ? "看板" : "Board"})
  if (list.fields.some(f => f.id === "due")) choices.push({value: "calendar", label: zh ? "日历" : "Calendar"})
  const secondary = list.fields.find(f => !f.primary && f.type !== "relation")
  const compact = secondary ? ["title", secondary.id] : ["title"]
  const query = search.trim().toLowerCase()
  const rows = query ? list.records.filter(r => list.fields.some(f => list.text(r, f.id).toLowerCase().includes(query))) : list.records
  function move(delta) {
    const date = new Date(month + "-01T00:00:00Z")
    date.setUTCMonth(date.getUTCMonth() + delta)
    setMonth(date.toISOString().slice(0, 7))
  }
  return <Page width="wide">
    <Segmented options={choices} value={view} onChange={change} />
    <Input type="search" value={search} onChange={filter} placeholder={zh ? "搜索记录" : "Search records"} />
    {view === "calendar" && <Section heading={month}
      actions={<Grid columns={2}><Button label={zh ? "上月" : "Previous"} onClick={() => move(-1)} />
        <Button label={zh ? "下月" : "Next"} onClick={() => move(1)} /></Grid>}>
      <MonthView month={month} today={today} events={rows.map(r => ({date:r.values.due, title:list.title(r)}))} />
    </Section>}
    {view === "board" ? <RecordBoard list={list} records={rows} groupBy="status" fields={["due","notes"]} /> :
      <RecordTable list={list} records={rows} fields={view === "list" ? compact : undefined} />}
  </Page>
}
