"""Real desktop task chips. Only setup, network faults and model replies are fixtures."""
from pathlib import Path
import io
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "inbox"))
from inbox import api, checked, click, cu, expect, h, row

dark = "dark" in sys.argv[3:]
attachment = "attachment" in sys.argv[3:]
requests, jobs = [], {}
text = "Keep this sentence in the chat."
prompt = "Write a short summary of the weekly checks."
title = "Weekly summary"


class Model(h.Replay):
    def do_POST(self):
        payload = self.rfile.read(int(self.headers["Content-Length"]))
        self.rfile = io.BytesIO(payload)
        h.REPLIES = ["Summary received." if prompt.encode() in payload else
                     "Message received." if text.encode() in payload else "Local replay ready."]
        super().do_POST()


def records(p, job):
    return api(p, "hive-routine", action="history", id=job["id"], sessionId=job["sessionId"])["records"]


def button(p, name):
    control = p.get_by_role("button", name=name, exact=True).first
    expect(control).to_be_visible(timeout=13000)
    click(p, control)


def first(p, root):
    h.choose(p, mode="Dark" if dark else "Light")
    lead = api(p, "state", since=0)["bots"][0]["id"]
    api(p, "update-bot", id=lead, name="Lead", model=h.MODEL)
    api(p, "create-bot", name="Nova", role="Design", instructions="Be brief.", model=h.MODEL)
    p.wait_for_timeout(1400)
    nova = next(b["id"] for b in api(p, "state", since=0)["bots"] if b["name"] == "Nova")
    for name, target in [("Lead",lead), ("Nova",nova)]:
        tasks = api(p, "schedule-create", title=title, prompt=prompt, target=target,
                    when=dict(kind="daily", time="00:15", timeZone="UTC"))["tasks"]
        jobs[name] = next(t for t in tasks if t.get("botId") == target and t["title"] == title)
    click(p, p.locator(".bt-side").get_by_text("Lead",exact=True).first)
    field = p.locator(".dsb-composer textarea")
    menu = p.get_by_role("option").filter(has_text=title)
    chips = p.locator(".dsb-quote-chip")
    review = p.get_by_role("dialog",name="Run scheduled tasks once?")
    def search(query):
        field.fill(query)
        field.press("End")
    def pick(name):
        click(p, menu.filter(has_text=name))
        expect(chips.filter(has_text=name)).to_be_visible()
    print("Host list", [(r["bot"],r["name"]) for r in api(p,"hive-routine",action="mention-list",chat=lead)["rows"]])
    if "group" in sys.argv[3:]:
        api(p,"create-bot",name="小林",role="Writer",instructions="Be brief.",model=h.MODEL)
        p.wait_for_timeout(1200)
        bots=api(p,"state",since=0)["bots"]
        api(p,"create-room",name="Launch",members=[b["id"] for b in bots],admin=lead,
            greet=False,workDir=str(root))
        click(p,row(p,"Launch").first)
        field.fill("请@")
        ime=p.context.new_cdp_session(p)
        ime.send("Input.imeSetComposition",dict(text="xiao",selectionStart=4,selectionEnd=4))
        expect(field).to_have_value("请@xiao")
        ime.send("Input.insertText",dict(text="小"))
        ime.detach()
        expect(p.locator(".dsb-cmenu-title")).to_have_text(["小林"])
        # DS-Bot ignores menu keys for 50 ms after IME commit.
        h.shot(p,"ime")
        field.press("Tab")
        expect(field).to_have_value("请@小林 ")
        p.keyboard.insert_text("@wee")
        expect(menu).to_have_count(2)
        pick("Nova")
        expect(field).to_have_value("请@小林 ")
        p.keyboard.insert_text("核对一遍。")
        h.shot(p,"group")
        field.press("Enter")
        expect(review).to_contain_text("Nova")
        task=jobs["Nova"]
        api(p,"hive-routine",action="edit",sessionId=task["sessionId"],id=task["id"],
            updatedAt=task["updatedAt"],title="Updated weekly summary")
        button(p,"Run tasks and send message")
        expect(p.locator(".dsb-composer-error")).to_contain_text("select them again")
        expect(field).to_have_value("请@小林 核对一遍。")
        expect(chips).to_have_count(0)
        assert not any(records(p,j) for j in jobs.values())
        assert not api(p,"state",since=0)["rooms"][0].get("memberSessions")
        h.shot(p,"changed")
        print("PASS group Chinese IME, member Tab, task picker, changed task prevented both sends, draft preserved")
        assert not cu.errors
        return
    search("@WEe")
    expect(menu).to_have_count(2,timeout=13000)
    h.shot(p,"choices")
    pick("Nova")
    expect(field).to_have_value("")
    field.press("Backspace")
    expect(chips).to_have_count(0)
    print("PASS two owners distinguished, case-insensitive prefix and Backspace remove")
    search("@wee")
    pick("Nova")
    search("@wee")
    expect(menu).to_have_count(1)
    pick("Lead")
    h.shot(p,"chips")
    field.press("Enter")
    expect(review).to_contain_text("Nova")
    expect(review).to_contain_text("Lead")
    h.shot(p,"batch")
    button(p,"Cancel")
    expect(chips).to_have_count(2)
    if not dark:
        button(p,"Remove Lead · "+title)
    assert not any(records(p,j) for j in jobs.values())
    print("PASS duplicate option suppressed, task-only Enter reviews both, cancel keeps picks, no deliveries")
    if attachment:
        p.locator('.dsb-composer input[type=file]').set_input_files(
            dict(name="agenda.txt",mimeType="text/plain",buffer=b"local agenda"))
        expect(p.locator(".dsb-attach-rail")).to_contain_text("agenda.txt")
        expect(p.locator(".dsb-send")).to_be_enabled()
        h.shot(p,"file")
    elif not dark:
        field.fill(text)
    click(p,p.locator(".dsb-send"))
    expect(review).to_contain_text(prompt)
    h.shot(p,"review")
    def observe(request):
        if request.method=="POST" and request.url.endswith("/api/bot"):
            data=request.post_data_json.get("payload") or {}
            if data.get("action")=="mention-run":
                requests.append(data)
    p.on("request",observe)
    def lose(route):
        data=route.request.post_data_json if route.request.method=="POST" else {}
        if (data.get("payload") or {}).get("action")=="mention-run":
            response=route.fetch()
            assert response.json()["value"]=={"state":"delivered","sent":1}
            route.abort("connectionclosed")
        else:
            route.continue_()
    action="Run tasks" if dark else "Run tasks and send message"
    if not dark:
        p.route("**/api/bot",lose)
    button(p,action)
    if not dark:
        expect(review).to_contain_text("Try again",timeout=14000)
        h.shot(p,"retry")
        assert len(records(p,jobs["Nova"]))==1
        p.unroute("**/api/bot",lose)
        button(p,"Try again")
        assert len(requests)==2 and requests[0]==requests[1]
        print("PASS lost post-delivery receipt, retry reused the identical request")
    expect(review).to_have_count(0,timeout=14000)
    expect(chips).to_have_count(0)
    expect(field).to_have_value("")
    expect(p.locator(".dsb-composer-notice")).to_contain_text("2/2" if dark else "1/1")
    h.shot(p,"accepted")
    if dark:
        expect(p.locator("[data-bt-message-role=response]").filter(has_text="Summary received.")).to_have_count(1,timeout=15000)
    expect(p.locator("[data-bt-message-role=prompt]")).to_have_count(0 if dark else 1)
    if attachment:
        expect(p.locator("[data-bt-message-role=prompt]")).to_contain_text("agenda.txt")
        expect(p.locator("[data-bt-message-role=prompt]")).not_to_contain_text(title)
        expect(p.locator(".dsb-attach-rail")).to_have_count(0)
        h.shot(p,"sent-file")
    elif not dark:
        expect(p.locator("[data-bt-message-role=prompt] .bt-ubody")).to_have_text(text)
        expect(p.locator("[data-bt-message-role=response]").filter(has_text="Message received.")).to_be_visible(timeout=15000)
    print("PASS", "task only, no fabricated chat message" if dark else
          "one attachment and no task text in original chat" if attachment else
          "one clean message in original chat, no task text")
    click(p,row(p,"Nova").first)
    expect(p.locator("[data-bt-message-role=response]").filter(has_text="Summary received.")).to_have_count(1,timeout=14000)
    h.shot(p,"result")
    assert len(records(p,jobs["Nova"]))==1 and len(records(p,jobs["Lead"]))==int(dark)
    print("PASS exactly one DSH delivery per selected bot, response visible")
    assert not cu.errors


def again(p, root):
    if "group" in sys.argv[3:]:
        click(p,row(p,"Launch").first)
        expect(p.locator(".dsb-composer textarea")).to_have_value("请@小林 核对一遍。")
        assert not any(records(p,j) for j in jobs.values())
        print("PASS restart retains original group draft, no deliveries")
        return
    result=api(p,"hive-routine",**requests[0])
    assert result=={"sent":2 if dark else 1,"state":"delivered"}
    assert len(records(p,jobs["Nova"]))==1 and len(records(p,jobs["Lead"]))==int(dark)
    for job in jobs.values():
        current=next(t for t in api(p,"schedules")["tasks"] if t["id"]==job["id"])
        assert job["scheduledAt"]==current["scheduledAt"]
    print("PASS restart replays acknowledgement without repeating either task, both schedules preserved")
    assert not cu.errors


if __name__=="__main__":
    cu.Model=Model
    cu.exercise=checked(first)
    cu.restart=checked(again)
    cu.main()
