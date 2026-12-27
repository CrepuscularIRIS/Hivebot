"""DS-Bot, native groups and model dispatch on private displays. No vendor traffic."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skip-image"))
from images_check import api, checked, click, cu, expect, h, row, send, record, sample

desktop = h.desktop
routes = {"Hive Plan":"kimi-k3.1-pro", "Hive Code":"deepseek-v4.1-flash", "Hive Build":"glm-5.4",
          "Hive Desk":"hy4-flash", "Hive Expert":"minimax-m4"}
seen = []
installed = False
missing = "missing" in sys.argv[3:]


def fixture(pw, home, run, **kw):
    if not installed:
        cfg = home / ".ds-bot/profiles/ds-bot/cordis.patch.yml"
        text = cfg.read_text()
        assert "http://127.0.0.1:" in text and home.name.startswith("hive-agent-")
        anchor = "            input: [text, image]\n"
        assert text.count(anchor) == 1
        models = "".join(f"          - id: {m}\n            contextWindow: 1000000\n            input: [text, image]\n"
                         for k,m in routes.items() if not (missing and k == "Hive Desk"))
        url = text.split("baseURL: ",1)[1].splitlines()[0]
        # Use the real catalog IDs but override the entire provider with a loopback fixture.
        provider = f"""      opencode-go:
        apiKeyEnv: DSH_LITELLM_API_KEY
        api: openai-completions
        baseURL: {url}
        displayName: OpenCode Go replay
        models:
"""
        cfg.write_text(text.replace(anchor,anchor+provider+models))
    desktop(pw,home,run,**kw)


def decide(body):
    if body.get("tools"):
        seen.append(body.get("model"))
    return record(body)


def panel(p):
    h.prefs(p,"Models")
    box = p.locator(".hv-team-routing")
    if not box.count():
        p.get_by_text("Bot models",exact=True).first.click()
    expect(box).to_have_count(1)
    click(p,box.locator("summary"))
    btn = box.get_by_role("button",name="Create Hive Dev")
    box.evaluate("e=>e.scrollIntoView({block:'center'})")
    p.wait_for_timeout(400)
    return box, btn


def verify(p):
    s = api(p,"state",since=0)
    assert len(s["bots"])==6 and len(s["rooms"])==1
    by = {b["name"]:b for b in s["bots"]}
    assert by["Chief"]["id"] == s["mainBotId"]
    for name,model in routes.items():
        assert by[name]["model"] == "opencode-go/"+model
        assert by[name].get("permission") != "danger-full-access"
    room = s["rooms"][0]
    assert room["name"]=="Hive Dev" and room["admin"]==by["Hive Plan"]["id"]
    assert set(room["members"]) == {by[n]["id"] for n in routes}
    assert s["computer"]["enabled"] is False
    assert room["notice"].startswith("[DS Bot Dev]\nPstack Flow v1 ·")
    print("PASS five exact bindings, Kimi group admin, Chief unchanged, native Pstack notice")


def first(p, root):
    global installed
    h.choose(p,mode="Light")
    box,btn=panel(p)
    print(box.inner_text()[:600])
    if missing:
        expect(btn).to_be_disabled()
        h.shot(p,"missing")
        assert len(api(p,"state",since=0)["bots"])==1
        print("PASS unavailable HY blocked before creation")
        installed=True
        return
    expect(btn).to_be_enabled()
    h.shot(p,"routes")
    start=len(seen)
    click(p,btn)
    try:
        expect(box).to_contain_text("Created Hive Dev",timeout=30000)
    except Exception:
        print("Team:",[b["name"] for b in api(p,"state",since=0)["bots"]])
        raise
    h.shot(p,"created")
    verify(p)
    assert seen[start:]==[],seen[start:]
    print("PASS no setup greetings")
    h.close(p)
    installed=True


def again(p,root):
    if missing:
        assert len(api(p,"state",since=0)["bots"])==1
        return
    verify(p)
    box,btn=panel(p)
    expect(btn).to_be_disabled()
    print("Restored:",box.inner_text()[-150:].strip())
    expect(box).to_contain_text("Hive Dev already exists")
    h.close(p)
    click(p,row(p,"Hive Dev"))
    start=len(seen)
    send(p,"group planning check")
    assert seen[start:]==[routes["Hive Plan"]], seen[start:]
    print("PASS group request first reaches Kimi")
    for name,model in routes.items():
        click(p,row(p,name))
        start=len(seen)
        image = name == "Hive Desk"
        imgs,_ = send(p,"routing check "+name, [sample("screen.png",(78,120,235))] if image else [])
        if image:
            assert len(imgs) == 1
            print("PASS HY received one synthetic PNG")
        assert seen[start:]==[model],seen[start:]
        print("PASS loopback",name,model)
    assert not cu.errors,cu.errors
    h.shot(p,"restored")


if __name__ == "__main__":
    h.desktop=fixture
    cu.decide=decide
    cu.exercise=checked(first)
    cu.restart=checked(again)
    cu.main()
