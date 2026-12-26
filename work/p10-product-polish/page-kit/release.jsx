export default function Release() {
  const [period, setPeriod] = usePageState("period", "Week")
  const [query, setQuery] = usePageState("question", "")
  const [note, setNote] = usePageState("personal", "")
  const [response, setResponse] = useState("")
  const week = period === "Week"
  function confirmDay() {
    setResponse("Checking…")
    askBot(query).then(setResponse).catch(() => setResponse("Not sent"))
  }
  return (
    <Page title="Release report">
      <Segmented options={["Week", "Month"]} value={period} onChange={setPeriod} />
      <Metrics metrics={[
        {label: "Completed", value: week ? "43" : "156"},
        {label: "Release", value: "Friday"}
      ]} />
      <Input label="Private note" value={note} onChange={setNote} />
      <Input label="Question" value={query} onChange={setQuery} />
      <Button variant="primary" label="Ask about release" disabled={!query.trim()} onClick={confirmDay} />
      {response && <Text>{response}</Text>}
      <Grid columns={2}>
        <ReplyButton label="Draft reply" reply="Please review the release." />
        <CopyButton label="Copy date" text="Friday" copiedLabel="Copied date" />
      </Grid>
    </Page>
  )
}
