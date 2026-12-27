"""Private Electron replay. Start through inbox/replay.sh only."""
from pathlib import Path
import json
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"transcript"))
from desktop import appearance, checked, click, cu, expect, h

mode=sys.argv[3]

def stats(cmd="stats"):
    server.stdin.write(cmd+"\n")
    server.stdin.flush()
    data=json.loads(server.stdout.readline())
    print(cmd,data)
    return data

def button(d,name):
    return d.get_by_role("button",name=name,exact=True)

def settings(p):
    h.prefs(p,"General")
    p.wait_for_timeout(1000)
    return button(p,"Open team questions")

def dialog(p):
    entry=settings(p)
    entry.scroll_into_view_if_needed()
    p.wait_for_timeout(300)
    click(p,entry)
    d=p.locator(".hv-team-dialog")
    expect(d).to_be_visible()
    return d

def login(d,user="owner",wrong=False):
    d.get_by_label("Rakazo server").fill(origin)
    button(d,"Continue").click()
    d.get_by_label("Email").fill(user+"@example.test")
    d.get_by_label("Password").fill("fixture-invalid" if wrong else info["password"])
    button(d,"Sign in").click()
    if wrong:
        expect(d.get_by_role("alert")).to_contain_text("Sign-in failed")
    else:
        expect(d.get_by_label("Conversation link")).to_be_visible()

def visit(d,space="dev",base=None):
    d.get_by_label("Conversation link").fill((base or origin)+"/app/c/release?space="+space)
    button(d,"Open questions").click()

def chinese(p):
    h.prefs(p,"General")
    row=p.locator(".bt-set-row").filter(has=p.get_by_text("Language",exact=True))
    p.wait_for_timeout(1050)
    click(p,row.locator(".bt-set-control button").first)
    click(p,p.get_by_text("简体中文",exact=True).last)
    expect(p.locator(".bt-settings-nav")).to_contain_text("通用")
    p.wait_for_timeout(500)

def first(p,root):
    if mode=="zh":
        appearance(p,"Dark")
        chinese(p)
        button(p,"打开团队待答").click()
        d=p.locator(".hv-team-dialog")
        d.get_by_label("Rakazo 服务地址").fill(origin)
        button(d,"继续").click()
        d.get_by_label("邮箱").fill("owner@example.test")
        d.get_by_label("密码").fill(info["password"])
        button(d,"登录").click()
        d.get_by_label("会话链接").fill(origin+"/app/c/release?space=dev")
        button(d,"查看问题").click()
        expect(d.locator(".hv-team-card")).to_have_count(4)
        p.emulate_media(reduced_motion="reduce")
        p.set_viewport_size({"width":390,"height":844})
        p.wait_for_timeout(800)
        d.get_by_text("Install",exact=True).click()
        button(d,"刷新").click()
        expect(d.get_by_text("提交",exact=True).first).to_be_enabled()
        size=d.locator(".hv-team-body").evaluate("e=>[e.clientWidth,e.scrollWidth]")
        assert size[0]==size[1] and size[1]<=390,size
        h.shot(p,"narrow")
        button(d,"退出登录").click()
        expect(d.get_by_label("Rakazo 服务地址")).to_be_visible()
        print("PASS Chinese dark, reduced motion, manual refresh preserves selection",size)
        return
    d=dialog(p)
    assert stats()["login"]==0
    if mode=="guard":
        login(d,wrong=True)
        expect(d.get_by_label("Rakazo server")).to_have_value(origin)
        login(d,"visitor")
        visit(d)
        expect(d.get_by_role("alert")).to_contain_text("unavailable")
        assert stats()["denied"]==1
        h.shot(p,"denied")
        button(d,"Sign out").click()
        login(d)
        visit(d,base="http://127.0.0.1:1")
        expect(d.get_by_role("alert")).to_contain_text("from this server")
        visit(d,"other")
        expect(d.get_by_role("alert")).to_contain_text("unavailable")
        p.keyboard.press("Escape")
        expect(d).to_have_count(0)
        p.wait_for_timeout(700)
        s=stats()
        assert s["denied"]==2 and s["sessions"]==s["answers"]==s["asks"]==0
        print("PASS wrong password, other user, foreign host, wrong space and close")
        return
    login(d)
    visit(d)
    expect(d.get_by_text("Release team",exact=True)).to_be_visible()
    cards=d.locator(".hv-team-card")
    expect(cards).to_have_count(4)
    assert "PRIVATE-" not in d.inner_text() and "HISTORY-" not in d.inner_text()
    h.shot(p,"questions")
    def pick(name):
        cards.locator("button.bt-q-opt").filter(has_text=name).click()
    if mode=="stale":
        pick("Install")
        stats("replace")
        button(cards.first,"Submit").click()
        expect(d.get_by_role("alert")).to_contain_text("changed")
        assert stats()["answers"]==0
        h.shot(p,"stale")
        button(d,"Refresh").click()
        expect(d.get_by_text("Revised checks?",exact=True)).to_be_visible()
        stats("expire")
        button(d,"Refresh").click()
        expect(d.get_by_role("alert")).to_contain_text("expired")
        expect(d.get_by_label("Rakazo server")).to_be_visible()
        assert stats()["answers"]==0
        print("PASS stale question rejected before write, refresh, expiry")
        return
    cards.nth(2).locator("input,textarea").first.fill("QA")
    pick("Install")
    pick("Restart")
    cards.first.locator("button.bt-q-opt").filter(has_text="Something else").click()
    cards.first.locator("input,textarea").first.fill("Rollback")
    h.shot(p,"selected")
    button(cards.first,"Submit").click()
    expect(cards).to_have_count(3)
    pick("Linux")
    expect(cards).to_have_count(2)
    expect(cards.first.locator("input,textarea").first).to_have_value("QA")
    button(cards.first,"Submit").click()
    expect(cards).to_have_count(1)
    h.shot(p,"protected")
    button(d,"Decline secret request").click()
    expect(d.get_by_role("status")).to_contain_text("Nothing")
    h.shot(p,"empty")
    button(d,"Sign out").click()
    expect(d.get_by_label("Rakazo server")).to_be_visible()
    expect(d.get_by_role("alert")).to_have_count(0)
    s=stats()
    assert s["sessions"]==0 and s["answers"]==4 and s["logout"]==1
    print("PASS multi+custom, single, text, decline only, empty queue and logout")

def again(p,root):
    before=stats()
    if mode=="zh":
        assert before["sessions"]==0 and not cu.errors
        print("PASS signed out")
        return
    d=dialog(p)
    expect(d.get_by_label("Rakazo server")).to_have_value("")
    assert stats()==before and not cu.errors
    h.shot(p,"restart")
    print("PASS restart without stored account or connection")

def previous(p,root):
    expect(settings(p)).to_have_count(0)
    h.shot(p,"rollback")
    print("PASS rollback to preceding settings")

def rollback(pw,home,run,**kwargs):
    desktop(pw,home,run,**kwargs)
    if h.OUT.joinpath("restart.png").is_file():
        current=h.APP
        assert old!=current and home.name.startswith("hive-agent-")
        h.APP=old
        try:
            desktop(pw,home,lambda p:checked(previous)(p,home/"workspace/Hive Desk"),**kwargs)
        finally:
            h.APP=current

if mode=="main" and len(sys.argv)>6:
    old=Path(sys.argv[6]).resolve(strict=True)
    desktop=h.desktop
    h.desktop=rollback
cu.exercise=checked(first)
cu.restart=checked(again)
with subprocess.Popen(["node",str(Path(__file__).with_name("server.mjs")),*sys.argv[4:6]],
                      stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as server:
    try:
        info=json.loads(server.stdout.readline())
        origin=info["origin"]
        cu.main()
    finally:
        server.stdin.close()
