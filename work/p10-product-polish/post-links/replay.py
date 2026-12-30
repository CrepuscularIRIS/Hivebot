"""Real Electron in private Xvfb. Only loopback responses, intercept all link activations."""
from pathlib import Path
import sys
from http.server import BaseHTTPRequestHandler
import json, time

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'quiet-replay'))
from guard import verify
verify()
url='https://x.com/XDevelopers/status/463440424141459456?s=20'
prompt='请把两个 X 帖子链接整理一下，方便我稍后阅读。'
body=f"""这里是你提到的两条链接。点击卡片可以前往 X 核对原文。

[开发者社区动态与产品更新]({url})

https://x.com/i/status/1921234567891234567

行内引用 [来源]({url}) 与普通网址 [参考资料](https://x.com.example.org/demo/status/123) 保持不变。"""

class Server(BaseHTTPRequestHandler):
    def log_message(self,*_): pass
    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        text=body if req.get('tools') and prompt in json.dumps(req['messages'],ensure_ascii=False) else 'Ready.'
        self.send_response(200)
        self.send_header('Content-Type','text/event-stream')
        self.end_headers()
        for content,reason in [(text,None),('','stop')]:
            obj=dict(id='chatcmpl-links',model='ui-replay',object='chat.completion.chunk',
                     created=int(time.time()),choices=[dict(index=0,delta=dict(content=content,role='assistant'),finish_reason=reason)])
            self.wfile.write(('data: '+json.dumps(obj)+'\n\n').encode())
        self.wfile.write(b'data: [DONE]\n\n')

local='local' in sys.argv[3:]
zh='zh' in sys.argv[3:]
def exercise(p,output):
    remote=[]
    p.route('https://**/*',lambda r:(remote.append(r.request.url),r.abort()))
    p.evaluate("""()=>{
      window.open=()=>{throw Error('unexpected handoff')}
      window.nativeLinks=[]
      document.addEventListener('click',e=>{
        const a=e.target.closest('a[href]')
        if(a&&!e.defaultPrevented){nativeLinks.push(a.href);e.preventDefault()}
      })
      window.copies=[]
      Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{copies.push(t)}}})
    }""")
    if local:
        p.evaluate("""localStorage.setItem('hivebot.chatLinkSites.v1',JSON.stringify({direct:false,sites:[]}))""")
    entry=p.locator('.dsb-composer textarea')
    entry.fill(prompt)
    entry.press('Enter')
    cards=p.locator('.hv-post')
    expect(cards).to_have_count(2,timeout=18000)
    expect(cards.first).to_contain_text('@XDevelopers')
    expect(cards.first).to_contain_text('开发者社区动态与产品更新')
    expect(cards.last).not_to_contain_text('@i')
    expect(cards.locator('img,iframe')).to_have_count(0)
    expect(p.get_by_role('link',name='来源',exact=True)).to_have_count(1)
    expect(p.get_by_role('link',name='参考资料',exact=True)).to_have_count(1)
    p.wait_for_timeout(850)
    assert not any('x.com/' in u or 'twitter.com/' in u for u in remote)
    p.screenshot(path=output/'wide.png')
    print('PASS two standalone cards, inline and lookalike host unchanged, no automatic X request')
    btn=cards.first.get_by_role('button')
    btn.focus()
    p.keyboard.press('Enter')
    expect(btn).to_contain_text('已复制' if zh else 'Copied')
    assert p.evaluate('copies')==[url] and p.evaluate('nativeLinks')==[]
    print('PASS keyboard copy preserves query string, no navigation')
    cards.first.get_by_role('link').click()
    if local:
        d=p.get_by_role('alertdialog')
        expect(d).to_be_visible()
        expect(d.locator('#hv-link-destination')).to_have_text(url)
        p.screenshot(path=output/'confirm.png')
        p.keyboard.press('Escape')
        expect(d).to_have_count(0)
        assert not p.evaluate('nativeLinks')
        print('PASS Local 4 external-link confirmation, Esc cancels')
    else:
        assert p.evaluate('nativeLinks')==[url]
        print('PASS native anchor destination, prevented browser handoff in test')
    p.emulate_media(reduced_motion='reduce')
    p.context.new_cdp_session(p).send('Emulation.setDeviceMetricsOverride',dict(width=390,height=850,deviceScaleFactor=1,mobile=False))
    p.wait_for_timeout(850)
    assert cards.evaluate_all("""cards=>cards.every(c=>{
      const r=c.getBoundingClientRect(),b=c.querySelector('button').getBoundingClientRect()
      return c.scrollWidth<=c.clientWidth+1 && r.right<=innerWidth && r.left>=0 &&
        b.right<=r.right && b.left>=r.left && getComputedStyle(c).transitionDuration==='0s'
    })""")
    p.screenshot(path=output/'narrow.png')
    print('PASS 390px card containment and reduced motion')

if local:
    sys.path.insert(0,str(here.parent/'transcript'))
    from desktop import appearance,api,checked,cu,expect,h
    def first(p,root):
        lead=api(p,'state',since=0)['bots'][0]['id']
        api(p,'update-bot',id=lead,name='Lead',model=h.MODEL)
        appearance(p,'Dark')
        if zh:
            p.evaluate("localStorage.setItem('ds-bot:language','zh')")
            p.reload()
            expect(p.locator('html')).to_have_attribute('lang','zh')
            expect(p.locator('.dsb-composer textarea')).to_be_visible()
            p.wait_for_timeout(800)
            print('PASS switched local desktop to Chinese')
        exercise(p,h.OUT)
    cu.Model=Server
    cu.exercise=checked(first)
    cu.restart=checked(lambda p,root: expect(p.locator('.hv-post')).to_have_count(2,timeout=15000))
    cu.main()
    print('PASS Local 4 dark mode and restart')
else:
    sys.path.insert(0,str(here.parents[2]/'integrations/windows-native'))
    from team_smoke import Team,api,execute,expect
    class PostLinks(Team):
        def exercise(self,p,cdp,output):
            lead=api(p,'state',since=0)['bots'][0]['id']
            api(p,'update-bot',id=lead,model='litellm/ui-replay')
            p.wait_for_timeout(900)
            exercise(p,output)
    execute(PostLinks(),Server)
