"""Exercise the native Side App with the exact #126 helper frames before and after rollback."""
from pathlib import Path
from desktop import api,checked,click,cu,expect,h,row,send,fixture,prompt

def panel(p,root,restart=False):
    lead=p.locator(".bt-side").get_by_text("Lead",exact=True)
    if not restart:
        who=api(p,"state",since=0)["bots"][0]["id"]
        api(p,"update-bot",id=who,model=h.MODEL,name="Lead")
        api(p,"create-bot",name="Nova",role="Research",instructions="Reply briefly.",model=h.MODEL)
        p.wait_for_timeout(1550)
        h.choose(p,mode="Light")
        click(p,row(p,"Nova"))
        send(p,prompt)
    else:
        h.choose(p,mode="Dark")
    click(p,lead)
    fixture(p,restart)
    cards=p.locator(".hv-helper")
    expect(cards).to_have_count(3)
    select=cards.first.locator(".hv-helper-select")
    click(p,select)
    detail=p.locator("#helper-panel")
    expect(detail).to_be_visible()
    expect(select).to_have_attribute("aria-controls","helper-panel")
    expect(detail).to_contain_text("Review delivery notes")
    expect(detail).to_contain_text("Ready for delivery.")
    expect(detail.get_by_text("read_file × 2")).to_have_count(1 if restart else 0)
    if not restart:
        click(p,detail.get_by_role("button",name="Tool activity · 2"))
    expect(detail.get_by_text("read_file × 2")).to_be_visible()
    assert "hidden fixture" not in detail.inner_text()
    p.wait_for_timeout(600)
    h.shot(p,"night" if restart else "report")
    print("PASS DS side app, shared report, activity hidden by default" if not restart else "PASS activity preference after restart and rollback")
    click(p,cards.nth(1).locator(".hv-helper-select"))
    expect(detail).to_contain_text("could not finish")
    expect(detail).not_to_contain_text("Ready for delivery.")
    click(p,cards.last.locator(".hv-helper-select"))
    if not restart:
        expect(detail).to_contain_text("Checking the second option.")
        click(p,cards.last.get_by_role("button",name="Stop helper"))
        expect(cards.last.get_by_role("alert")).to_be_visible()
        click(p,cards.last.get_by_role("button",name="Stop helper"))
        p.evaluate("window.confirmEnd()")
    expect(detail).to_have_attribute("data-state","stopped")
    expect(detail).not_to_contain_text("Checking the second option.")
    h.shot(p,"ended" if not restart else "night-ended")
    click(p,cards.last.locator(".hv-helper-select"))
    expect(detail).to_have_count(0)
    click(p,cards.first.locator(".hv-helper-toggle"))
    expect(cards.first).to_contain_text("Ready for delivery.")
    click(p,select)
    expect(detail).to_be_visible()
    click(p,detail.get_by_role("button",name="Close helper panel"))
    expect(detail).to_have_count(0)
    click(p,select)
    expect(detail).to_be_visible()
    click(p,lead)
    expect(detail).to_have_count(0)
    expect(p.get_by_text("Ready for delivery.",exact=True)).to_have_count(0)
    assert not cu.errors,cu.errors
    print("PASS select, switch, stopped, inline, close by button and card, no other DM content")

def previous(p,root):
    click(p,p.locator(".bt-side").get_by_text("Lead",exact=True))
    fixture(p,False)
    expect(p.locator(".hv-helper")).to_have_count(3)
    expect(p.locator(".hv-helper-select")).to_have_count(0)
    click(p,p.locator(".hv-helper-toggle").first)
    expect(p.locator(".hv-helper").first).to_contain_text("Ready for delivery.")
    h.shot(p,"before")
    print("PASS #126 rollback retains DM, inline disclosure and no new panel")

def setup(old):
    desktop,current=h.desktop,h.APP
    previous_app=Path(old).resolve(strict=True)
    assert previous_app!=current
    started=False
    def switch(pw,home,run,**kwargs):
        nonlocal started
        if started:
            h.APP=previous_app
            desktop(pw,home,lambda p:checked(previous)(p,home/"workspace/Hive Desk"),**kwargs)
            h.APP=current
        started=True
        desktop(pw,home,run,**kwargs)
    h.desktop=switch
    cu.exercise=checked(panel)
    cu.restart=checked(lambda p,root:panel(p,root,True))
