"""Play real local speech on a disposable Linux desktop. No paid service."""

from pathlib import Path
import sys
from threading import Lock
from time import monotonic

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "inbox"))
from inbox import api, checked, click, cu, expect, h, menu, row, tab

missing = sys.argv[3:] == ["missing"]
group = sys.argv[3:] == ["group"]
dark = sys.argv[3:] == ["dark"]
question = "Read this."
answer = (
    "Please read only these words. The rest stays here. "
    "Take a moment to review the changes to the document before tomorrow morning."
)
saved = None


class Meter(h.Replay):
    active = 0
    finished = 0
    last = 0
    lock = Lock()

    def do_POST(self):
        with Meter.lock:
            Meter.active += 1
        try:
            super().do_POST()
            with Meter.lock:
                Meter.finished += 1
        finally:
            with Meter.lock:
                Meter.active -= 1
                Meter.last = monotonic()


def drain(p):
    # Wait for the loopback model to finish background work as well as the
    # displayed reply. Browser.close() during an SSE write must fail this check.
    for _ in range(250):
        with Meter.lock:
            if Meter.active == 0 and monotonic() - Meter.last > 4:
                assert Meter.finished == h.Replay.calls
                print(
                    "PASS all loopback responses finished before exit", Meter.finished
                )
                return
        p.wait_for_timeout(100)
    raise AssertionError("model still busy")


def probe(p):
    # Record events around actual Chromium playback, with no substitute audio.
    p.evaluate("""()=>{
      window.playEvents=[]
      const pause=HTMLMediaElement.prototype.pause
      HTMLMediaElement.prototype.pause=function(...args){
        playEvents.push(["stop",this.currentTime,this.duration])
        return pause.apply(this,args)
      }
      const play=HTMLMediaElement.prototype.play
      HTMLMediaElement.prototype.play=function(...args){
        for(const event of ['playing','pause','ended','error'])this.addEventListener(event,
          ()=>playEvents.push([event,this.currentTime,this.duration]),{once:true})
        return play.apply(this,args)
      }
    }""")


def send(p):
    field = p.locator(".dsb-composer textarea")
    answers = p.locator('[data-bt-message-role="response"][data-bt-message-id]')
    before = answers.count()
    field.fill(question)
    field.press("Enter")
    expect(answers).to_have_count(before + 1, timeout=16000)
    expect(answers.last.locator(".bt-bubble")).to_have_text(answer, timeout=16000)
    p.wait_for_timeout(850)


def bubble(p):
    return p.locator(".bt-bubble").last


def select(p):
    text = bubble(p)
    box = text.bounding_box()
    p.mouse.move(box["x"] + 11, box["y"] + 18)
    p.mouse.down()
    p.mouse.move(box["x"] + 113, box["y"] + 18, steps=24)
    p.mouse.up()
    expect(p.locator(".bt-selection-quote")).to_be_visible()
    value = p.evaluate("getSelection().toString().trim()")
    assert value.startswith("Please") and len(value) < len(answer)
    return value


def speak(p):
    bubble(p).hover()
    click(p, p.get_by_label("More message actions", exact=True).last)
    panel = p.get_by_role("menu", name="Message actions")
    h.shot(p, "menu")
    click(p, panel.get_by_text("Read aloud", exact=True))


def playing(p):
    for _ in range(50):
        if p.evaluate("playEvents.some(([ev,t,d])=>ev==='playing' && d>0)"):
            break
        p.wait_for_timeout(100)
    else:
        raise AssertionError(p.evaluate("playEvents"))
    expect(p.locator(".hv-speaking")).to_be_visible()
    expect(p.locator(".hv-speech-stop")).to_be_visible()


def first(p, root):
    global saved
    lead = api(p, "state", since=0)["bots"][0]["id"]
    api(p, "update-bot", id=lead, model=h.MODEL, name="Lead")
    api(
        p,
        "create-bot",
        name="Nova",
        role="Design",
        instructions="Reply.",
        model=h.MODEL,
    )
    p.wait_for_timeout(1350)
    h.choose(p, mode="Dark" if dark else "Light")
    if group:
        bots = api(p, "state", since=0)["bots"]
        api(
            p,
            "create-room",
            name="Launch",
            members=[b["id"] for b in bots],
            admin=lead,
            greet=False,
            workDir=str(root),
        )
        row(p, "Launch").click()
        probe(p)
        field = p.locator(".dsb-composer textarea")
        field.fill("Review the release.")
        field.press("Enter")
        expect(bubble(p)).to_have_text(zh, timeout=16000)
        expect(p.locator('[data-bt-message-id^="line:"]')).to_have_count(
            1, timeout=14000
        )
        assert not p.evaluate("playEvents")
        speak(p)
        playing(p)
        h.shot(p, "group")
        expect(p.locator(".hv-speaking")).to_have_count(0, timeout=22000)
        events = p.evaluate("playEvents")
        print("group", events)
        assert sum(name == "ended" and t > 0 for name, t, d in events) == 2
        assert not any(name == "error" for name, t, d in events)
        print(
            "PASS group Chinese manual read played two complete clips in order and cleared both stop controls"
        )
        expect(p.locator(".hv-speech-stop")).to_have_count(0)
        assert not cu.errors
        return
    row(p, "Nova").click()
    expect(bubble(p)).to_have_text("Welcome.")
    probe(p)
    send(p)
    assert not p.evaluate("playEvents")
    print("PASS speech off by default")
    if missing:
        speak(p)
        expect(p.locator(".bt-toast-text")).to_contain_text("Cannot play local speech")
        expect(p.locator(".hv-speaking")).to_have_count(0)
        h.shot(p, "missing")
        click(p, p.get_by_text("Voice settings", exact=True))
        expect(p.get_by_text("Read replies aloud", exact=True).first).to_be_visible()
        h.shot(p, "settings")
        assert not p.evaluate("playEvents")
        print(
            "PASS missing offline engine, no sound, speaker released, opened native voice settings"
        )
        return
    saved = select(p)
    h.shot(p, "selection")
    p.keyboard.press("Control+l")
    pill = p.locator(".dsb-quote-pill")
    expect(pill).to_have_attribute("title", saved)
    h.shot(p, "quote")
    p.locator(".dsb-quote-x").click()
    p.keyboard.press("Control+l")
    expect(pill).to_have_count(0)
    assert select(p) == saved
    click(p, p.locator(".bt-selection-actions").get_by_text("Save", exact=True))
    expect(p.locator(".bt-selection-actions")).to_have_count(0)
    print(
        "PASS real drag selection -> Ctrl+L exact quote, remove, no stale shortcut, save excerpt"
    )
    speak(p)
    playing(p)
    h.shot(p, "speaking")
    click(p, p.locator(".hv-speech-stop"))
    expect(p.locator(".hv-speaking")).to_have_count(0)
    print("manual", p.evaluate("playEvents"))
    assert p.evaluate("playEvents.some(([ev,t])=>ev==='stop' && t>0)")
    p.evaluate("playEvents=[]")
    speak(p)
    playing(p)
    p.locator(".bt-side .bt-tile").filter(has_text="Lead").click()
    expect(p.locator(".hv-speaking")).to_have_count(0)
    assert p.evaluate("playEvents.some(([ev])=>ev==='stop')")
    print("PASS manual stop and chat switch stopped playback")
    row(p, "Nova").click()
    p.evaluate("playEvents=[]")
    click(p, row(p, "Nova").first, "right")
    panel = p.locator(".bt-menu").filter(has_text="Mark as Unread")
    h.shot(p, "option")
    click(p, panel.get_by_text("Read new replies aloud locally", exact=True))
    p.wait_for_timeout(550)
    assert not p.evaluate("playEvents")
    send(p)
    playing(p)
    h.shot(p, "automatic")
    click(p, p.locator(".hv-speaking"))
    expect(p.locator(".hv-speaking")).to_have_count(0)
    print(
        "PASS enabled for Nova, old replies silent, new settled reply read and stopped"
    )
    drain(p)
    assert not cu.errors


def again(p, root):
    if missing or group:
        return
    probe(p)
    row(p, "Nova").click()
    expect(bubble(p)).to_contain_text("Please read")
    p.wait_for_timeout(900)
    assert not p.evaluate("playEvents")
    menu(p, "Nova", "Turn off automatic reading")
    send(p)
    assert not p.evaluate("playEvents")
    tab(p, "Computer")
    p.locator(".hv-clips summary").click()
    expect(p.locator(".hv-excerpt")).to_have_text(saved)
    p.locator(".hv-clips").get_by_text("Draft", exact=True).scroll_into_view_if_needed()
    h.shot(p, "saved")
    click(p, p.locator(".hv-clips").get_by_text("Draft", exact=True))
    expect(p.locator(".dsb-composer textarea")).to_have_value(saved + "\n\n")
    click(p, p.locator(".hv-clips").get_by_text("Remove", exact=True))
    expect(p.locator(".hv-excerpt")).to_have_count(0)
    print(
        "PASS restart no replay, per-Bot setting persisted, disabled new read, excerpt recovered, drafted and removed"
    )
    drain(p)
    assert not p.evaluate("playEvents")
    assert not cu.errors


zh = "第一条测试消息。第二条消息朗读结束。"
h.REPLIES[:] = ["First note.", "Welcome.", zh if group else answer]
cu.Model = Meter
cu.exercise = checked(first)
cu.restart = checked(again)
cu.main()
