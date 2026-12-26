"""Reproduce Rakazo's distinct equal-metadata picks and edit before retry on DS-Bot."""
from compose import setup,chat,h,expect,checked,cu,Model,btn

message="Read these field notes."
edited="Read and compare the two field notes."
def first(p,root):
    setup(p)
    uploads=[]
    staged=[]
    sends=[]
    def observe(req):
        if req.url.endswith("/api/bot/upload") and req.method=="POST":
            uploads.append((req.post_data_buffer,req.headers.get("x-upload-idempotency-key")))
    def result(response):
        if response.url.endswith("/api/bot/upload") and response.status==200:
            staged.append(response)
    def send(route):
        data=route.request.post_data_json
        if data["endpoint"]!="send":return route.continue_()
        sends.append(data["payload"])
        if len(sends)==1:
            return route.fulfill(json={"ok":False,"error":{"code":"bot/refused","message":"Not accepted. Check your draft."}})
        route.continue_()
    p.on("request",observe)
    p.on("response",result)
    p.route("**/api/bot",send)
    field=p.locator(".dsb-composer textarea")
    meta=[]
    for content in ["first","other"]:
        meta.append(p.locator(".dsb-composer input[type=file]").first.evaluate("""(input,text)=>{
          const f=new File([text],"same.txt",{type:'text/plain',lastModified:1234567890000})
          const dt=new DataTransfer()
          dt.items.add(f)
          input.files=dt.files
          input.dispatchEvent(new Event('change',{bubbles:true}))
          return [f.name,f.size,f.lastModified]
        }""",content))
        for _ in range(80):
            if len(staged)>=len(meta):break
            p.wait_for_timeout(100)
    print("upload",meta,len(uploads),len(staged))
    assert meta[0]==meta[1]
    assert [data for data,_ in uploads]==[b"first",b"other"]
    assert all(key for _,key in uploads) and len(set(key for _,key in uploads))==2
    original=[r.json()["value"]["id"] for r in staged]
    assert len(set(original))==2
    field.fill(message)
    expect(p.locator(".dsb-send")).to_be_enabled()
    h.shot(p,"two-files")
    field.press("Enter")
    expect(field).to_have_value(message)
    expect(p.locator(".dsb-composer-error")).to_be_visible()
    h.shot(p,"refused")
    expect(p.locator("[data-bt-message-role=prompt]")).to_have_count(0)
    field.fill(edited)
    field.press("Enter")
    prompts=p.locator("[data-bt-message-role=prompt]")
    expect(prompts.filter(has_text=edited)).to_have_count(1,timeout=14000)
    assert len(sends)==2 and sends[0]["requestId"]!=sends[1]["requestId"]
    assert sends[0]["files"]==sends[1]["files"]==original and len(uploads)==2
    expect(field).to_have_value("")
    expect(btn(p,"Retry send")).to_have_count(0)
    h.shot(p,"accepted")
    assert not cu.errors,cu.errors
    print("PASS distinct equal metadata, first and other bytes verified, edited retry used both original staged IDs once")

def again(p,root):
    chat(p,"Lead")
    prompts=p.locator("[data-bt-message-role=prompt]")
    expect(prompts).to_have_count(1,timeout=14000)
    expect(prompts).to_contain_text(edited)
    expect(prompts).not_to_contain_text(message)
    assert not cu.errors,cu.errors
    print("PASS only the edited prompt after restart")

if __name__=="__main__":
    cu.Model=Model
    cu.exercise=checked(first)
    cu.restart=checked(again)
    cu.main()
