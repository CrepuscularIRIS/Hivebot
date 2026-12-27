// Inserted in the temporary upstream test suite only. No browser or network login.
const vaultEncryption=new EncryptedSecretStore(randomUUID())
const vaultStorage={cookies:[],origins:[
  {origin:'https://example.test',localStorage:[{name:'session',value:randomUUID()}]},
  {origin:'https://other.test',localStorage:[{name:'other',value:randomUUID()}]},
]}
const vaultLaunch=vi.fn(async(request:unknown)=>{
  if(!process.env.HIVE_TEST_CORE)return {storageState:vaultStorage}
  const {spawn}=await import('node:child_process')
  const {once}=await import('node:events')
  const {join}=await import('node:path')
  const child=spawn(process.execPath,[join(process.env.HIVE_CASE!,'../organization-vault/browser.mjs')],{
    timeout:17000,stdio:['pipe','pipe','inherit'],
    env:{HOME:process.env.HOME,PATH:process.env.PATH,TMPDIR:process.env.HIVE_TMP,
      HIVE_TEST_CORE:process.env.HIVE_TEST_CORE,HIVE_TEST_CHROME:process.env.HIVE_TEST_CHROME},
  })
  let output=''
  child.stdout.setEncoding('utf8')
  child.stdout.on('data',part=>output+=part)
  child.stdin.end(JSON.stringify(request))
  const [code]=await once(child,'close')
  if(code!==0)throw Error('Isolated test browser failed')
  console.log('PASS upstream runBrowser, sandboxed Chrome, synthetic form and session')
  return JSON.parse(output)
})
