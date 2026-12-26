"""Match the pinned Rakazo composer preview scenario on a private DS-Bot desktop."""
import base64
import re
import sys
from images_check import a, b, api, row, checked, click, cu, expect, h, log, record


def media(p, root):
    lead=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=lead,model=h.MODEL,name="Lead")
    api(p,"create-bot",name="Nova",role="Research",instructions="Reply briefly.",model=h.MODEL)
    p.wait_for_timeout(1600)
    click(p,row(p,"Nova"))
    folder = root.parents[1] / "Downloads"
    folder.mkdir(exist_ok=True)
    p.context.browser.new_browser_cdp_session().send("Browser.setDownloadBehavior", {"behavior":"default"})
    field = p.locator(".dsb-composer textarea")
    rail = p.locator(".dsb-attach-rail")
    name = "blue-and-gold.png"
    image = base64.b64decode(p.evaluate("""() => {
      const c=document.createElement('canvas')
      c.width=600;c.height=1200
      const ctx=c.getContext('2d')
      ctx.fillStyle='#2563eb';ctx.fillRect(0,0,600,1200)
      ctx.fillStyle='#fbbf24';ctx.beginPath();ctx.arc(300,600,180,0,Math.PI*2);ctx.fill()
      return c.toDataURL().split(',')[1]
    }"""))
    p.locator(".dsb-composer input[type=file]").set_input_files(dict(name=name,mimeType="image/png",buffer=image))
    chip = rail.get_by_role("button",name=name,exact=True)
    expect(chip.locator("img")).to_have_js_property("naturalHeight",1200)
    h.shot(p,"chip")
    p.evaluate("""()=>{window.foci=[];document.addEventListener('focusin',e=>window.foci.push(e.target.tagName+'.'+e.target.className),true)}""")
    click(p,chip)
    full = p.locator(".dsb-lightbox-img")
    expect(full).to_have_js_property("naturalHeight",1200)
    expect(full).to_be_in_viewport(ratio=0.99)
    h.shot(p,"preview")
    p.keyboard.press("Escape")
    expect(full).to_have_count(0)
    p.wait_for_timeout(300)
    print("focus",p.evaluate("()=>[window.foci,document.activeElement.className]"))
    if "baseline" not in sys.argv[3:]:
        expect(chip).to_be_focused()
    print("PASS 600x1200 preview in viewport, Escape closes. Focus returned:",chip.evaluate("e=>document.activeElement===e"))
    click(p,chip)
    click(p,p.locator(".dsb-lightbox-save"))
    save = p.get_by_role("button",name="Save",exact=True)
    expect(save).to_be_visible(timeout=10000)
    inputs = [f for f in p.locator("input").all() if f.is_visible()]
    path = next(f for f in inputs if f.input_value().startswith("/"))
    if path.input_value()!=str(folder):
        path.fill(str(folder))
        click(p,p.get_by_role("button",name="Go",exact=True))
    expect(path).to_have_value(str(folder))
    h.shot(p,"image-save")
    click(p,save)
    expect(save).not_to_be_visible()
    for _ in range(80):
        if (folder/name).exists() and (folder/name).read_bytes()==image:break
        p.wait_for_timeout(100)
    assert (folder/name).read_bytes()==image,[f.name for f in folder.iterdir()]
    print("PASS original PNG saved byte for byte")
    p.keyboard.press("Escape")

    def remove(filename):
        button = rail.get_by_role("button",name="Remove "+filename,exact=True)
        button.locator("..").hover()
        click(p,button)
        expect(button).to_have_count(0)

    remove(name)
    for kind, f in [("paste",a),("drop",b)]:
        field.evaluate("""(e,[kind,bytes,name])=>{
            const d=new DataTransfer()
            d.items.add(new File([new Uint8Array(bytes)],name,{type:'image/png'}))
            const opt={bubbles:true,cancelable:true}
            e.dispatchEvent(kind==='paste'?new ClipboardEvent(kind,{...opt,clipboardData:d}):
              new DragEvent(kind,{...opt,dataTransfer:d}))
        }""",[kind,list(f["buffer"]),f["name"]])
        expect(rail.get_by_role("button",name=f["name"],exact=True)).to_be_visible()
        remove(f["name"])
        print("PASS synthetic",kind,"and remove")
    field.evaluate("""e=>{
        const d=new DataTransfer()
        d.items.add(new File([new Uint8Array(17*1024*1024)],'large.png',{type:'image/png'}))
        e.dispatchEvent(new DragEvent('drop',{bubbles:true,cancelable:true,dataTransfer:d}))
    }""")
    expect(p.get_by_text(re.compile("too large|limit|exceed|16 MB",re.I)).first).to_be_visible()
    h.shot(p,"limit")
    print("PASS 17 MiB rejected")
    assert not any(images for images,_ in log) and not cu.errors


def again(p,root):
    expect(p.locator(".dsb-attach-rail")).to_have_count(0)
    assert not any(images for images,_ in log) and not cu.errors
    print("PASS no unsent attachment after restart, no image sent to model")


if __name__=="__main__":
    cu.decide=record
    cu.exercise=checked(media)
    cu.restart=checked(again)
    cu.main()
