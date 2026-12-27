// Execute upstream runBrowser with a new sandboxed browser and a synthetic,
// network-free site. This tests the runner, not the Docker provider or proxy.
import {pathToFileURL} from 'node:url'
import {resolve} from 'node:path'

const {runBrowser}=await import(pathToFileURL(resolve('infra/sandboxes/protected-browser/browser.mjs')))
const {chromium}=await import(pathToFileURL(process.env.HIVE_TEST_CORE))
const url='https://example.test/start'
const form=`<!DOCTYPE html><html lang="en"><title>Test calendar</title>
<form><label>Username<input required></label><label>Password<input required type="password"></label>
<button>Continue</button></form><script>
document.querySelector('form').onsubmit=e=>{
  e.preventDefault()
  if(![...document.querySelectorAll('input')].every(i=>i.value))return
  localStorage.setItem('session',crypto.randomUUID())
  document.body.innerHTML='<h1>Welcome</h1>'
}
</script></html>`
let navigations=0
const isolated={launch:async options=>{
  if(!options.chromiumSandbox)throw Error('Sandbox required')
  const browser=await chromium.launch({...options,executablePath:process.env.HIVE_TEST_CHROME,
    args:['--disable-background-networking','--host-resolver-rules=MAP * ~NOTFOUND','--no-first-run']})
  return {
    close:()=>browser.close(),
    newContext:async opts=>{
      const ctx=await browser.newContext(opts)
      const newPage=ctx.newPage.bind(ctx)
      ctx.newPage=async()=>{
        const page=await newPage()
        await page.route('**/*',route=>{
          const r=route.request()
          if(r.url()!==url||r.method()!=='GET'||!r.isNavigationRequest())return route.abort()
          navigations++
          return route.fulfill({contentType:'text/html',body:form})
        })
        return page
      }
      return ctx
    },
  }
}}
try{
  let input=''
  for await(const part of process.stdin)input+=part
  const request=JSON.parse(input)
  if(request.mode!=='sign-in'||request.url!==url)throw Error('Fixture site required')
  const result=await runBrowser(isolated,request)
  if(navigations!==1||result.storageState?.origins?.[0]?.localStorage?.[0]?.name!=='session')
    throw Error('Expected one synthetic session')
  process.stdout.write(JSON.stringify(result))
}catch(err){
  console.error('Fixture browser failed',err.name)
  process.exitCode=1
}
