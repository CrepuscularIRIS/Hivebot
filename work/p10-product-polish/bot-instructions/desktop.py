"""Fresh Linux profile, native DS-Bot controls, DSH and private loopback."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skip-image"))
from images_check import api, checked, click, cu, expect, h, row, send, record, sample
from inbox import menu

first_rule = "Use only the reference BLUE-871."
second_rule = "Use only the reference GREEN-490."
third_rule = "Use only the reference GOLD-603."
unsaved = "Unsaved draft PINK-234"
description = "Illustration desk · 展示简介 🧭"
all_rules = [first_rule, second_rule, third_rule, unsaved]
seen = []
target = None
look = None
sent = False
old_app = Path(sys.argv[3]).resolve(strict=True)
desktop, current = h.desktop, h.APP


def decide(body):
    if body.get("tools"):
        effective = []
        for msg in body["messages"]:
            content = msg["content"]
            parts = [content] if isinstance(content, str) else [c.get("text", "") for c in content]
            for text in parts:
                assert unsaved not in text
                if "# Your identity" in text:
                    assert description not in text
                if "# Your identity" not in text:
                    continue
                reminder = "<system-reminder>" in text and "replaces the earlier instructions from bot-identity." in text
                if msg["role"] in ("system", "developer") or reminder:
                    effective.append([r for r in all_rules if r in text.split("# Your identity")[-1]])
        assert effective
        seen.append(effective[-1])
    return record(body)


def ask(p, prompt, rule):
    expected = "Nova" if prompt == "Initial request" else "Iris"
    expect(p.locator(".bt-pill")).to_contain_text(expected)
    start = len(seen)
    send(p, prompt)
    print("Active rules", prompt, seen[start:])
    assert seen[start:] == [[rule]]


def profile(p):
    return next(b for b in api(p, "state", since=0)["bots"] if b["id"] == target)


def detail(p):
    return api(p, "bot-instructions", id=target, action="read")


def field(p):
    return p.locator('.hv-instructions textarea[aria-label="Instructions"]')


def press(p, label):
    button = p.locator(".hv-instructions").get_by_role("button", name=label, exact=True)
    expect(button).to_be_enabled()
    click(p, button)


def stored(p, rule, count):
    expect(field(p)).to_be_enabled()
    expect(field(p)).to_have_value(rule)
    data = detail(p)
    assert data["instructions"] == rule and len(data["versions"]) == count, (rule, count, data)
    assert profile(p)["instructions"] == rule


def close_settings(p):
    h.close(p)
    if p.locator(".bt-settings-nav").is_visible():
        h.close(p)


def first(p, root):
    global target, look, sent
    lead = api(p, "state", since=0)["bots"][0]["id"]
    api(p, "update-bot", id=lead, name="Lead", model=h.MODEL)
    api(p, "create-bot", name="Nova", role="Research", instructions=first_rule, model=h.MODEL)
    p.wait_for_timeout(1250)
    target = next(b["id"] for b in api(p, "state", since=0)["bots"] if b["name"] == "Nova")
    h.choose(p, mode="Light")
    click(p, row(p, "Nova"))
    ask(p, "Initial request", first_rule)
    menu(p, "Nova", "Edit Bot")
    stored(p, first_rule, 0)
    name = p.locator('.bt-bs-input[aria-label="Name"]')
    name.fill("Discarded")
    name.press("Escape")
    expect(name).to_have_value("Nova")
    name.fill("Iris")
    name.press("Enter")
    expect(row(p, "Iris")).to_have_count(1)
    role = p.locator('.bt-bs-input[aria-label="Label"]')
    role.fill("Design")
    role.press("Enter")
    avatar = p.get_by_role("button", name="Edit Bot avatar", exact=True)
    click(p, avatar)
    click(p, p.locator('.bt-shape[aria-pressed=false]').first)
    look = profile(p).get("avatar")
    assert look and profile(p)["role"] == "Design"
    click(p, p.locator(".bt-avedit").get_by_role("tab", name="Upload"))
    p.locator(".bt-avedit input[type=file]").set_input_files(sample("fixture.png", (20, 98, 177)))
    remove = p.locator(".bt-avedit").get_by_role("button", name="Remove photo", exact=True)
    expect(remove).to_be_visible()
    assert profile(p)["avatar"]["image"]
    h.shot(p, "photo")
    click(p, remove)
    expect(remove).not_to_be_visible()
    assert profile(p)["avatar"] == look
    print("PASS native avatar shape, temporary PNG upload, remove and return to shape")
    if avatar.get_attribute("aria-expanded") == "true":
        click(p, avatar)
    summary = p.locator('.bt-bs-input[aria-label="Description"]')
    summary.fill(unsaved)
    summary.press("Escape")
    expect(summary).to_have_value("")
    summary.fill(description)
    summary.press("Tab")
    p.wait_for_timeout(700)
    assert profile(p)["description"] == description
    summary.scroll_into_view_if_needed()
    h.shot(p, "profile")
    field(p).fill(unsaved)
    field(p).press("Escape")
    stored(p, first_rule, 0)
    field(p).fill(second_rule)
    press(p, "Save")
    stored(p, second_rule, 1)
    press(p, "Instruction history")
    expect(p.locator(".hv-instructions pre[aria-label]")).to_contain_text("- " + second_rule)
    expect(p.locator(".hv-instructions pre[aria-label]")).to_contain_text("+ " + first_rule)
    h.shot(p, "diff")
    click(p, p.locator(".hv-instructions summary"))
    expect(p.locator(".hv-instructions details pre")).to_have_text(first_rule)
    print("PASS Escape cancelled name and instruction drafts, profile saved, exact restore diff")
    close_settings(p)
    click(p, p.locator(".bt-pill"))
    expect(p.locator(".hv-profile-description")).to_have_text(description)
    h.shot(p, "details")
    h.close(p)
    print("PASS description cancel, save and details; no change to instructions")
    ask(p, "After editing", second_rule)
    menu(p, "Iris", "Edit Bot")
    field(p).fill(unsaved)
    field(p).evaluate("node => node.scrollIntoView({block:'center'})")
    before = detail(p)
    api(p, "update-bot", id=target, instructions=third_rule)
    try:
        api(p, "bot-instructions", id=target, action="edit", expected=before["instructions"],
            head=before["versions"][0]["id"], instructions=unsaved)
    except ValueError as exc:
        assert "bot/instruction-conflict" in str(exc)
        print("PASS live service rejects stale editor with bot/instruction-conflict")
    else:
        raise AssertionError("stale write accepted")
    expect(p.locator(".hv-instructions [role=alert]")).to_be_visible()
    expect(field(p)).to_have_value(unsaved)
    assert detail(p)["instructions"] == third_rule
    p.locator(".hv-instructions").scroll_into_view_if_needed()
    h.shot(p, "conflict")
    press(p, "Reload")
    stored(p, third_rule, 2)
    press(p, "Instruction history")
    press(p, "Older")
    press(p, "Restore")
    stored(p, first_rule, 3)
    press(p, "Undo restore")
    stored(p, third_rule, 4)
    print("PASS concurrent native edit kept draft, reload, older restore, undo")
    close_settings(p)
    ask(p, "After undo", third_rule)
    assert detail(p)["versions"][0]["instructions"] == first_rule
    assert api(p, "bot-instructions", id=lead, action="read")["versions"] == []
    assert "hiveInstructions" not in str(api(p, "state", since=0))
    assert not cu.errors, cu.errors
    h.choose(p, mode="Dark")
    sent = True


def select_iris(p):
    expect(row(p, "Iris")).to_be_visible()
    p.wait_for_timeout(1850)
    click(p, row(p, "Iris"))
    expect(p.locator(".bt-pill")).to_contain_text("Iris")


def previous(p, root):
    select_iris(p)
    ask(p, "On previous build", third_rule)
    menu(p, "Iris", "Edit Bot")
    expect(p.locator(".hv-instructions")).to_have_count(0)
    native = p.locator('textarea[aria-label="Instructions"]')
    expect(native).to_have_value(third_rule)
    native.scroll_into_view_if_needed()
    h.shot(p, "previous")
    print("PASS #128 reads profile and active prompt in same HOME")


def history_limit(p):
    api(p, "create-bot", name="Archive", role="Testing", instructions="v0", model=h.MODEL)
    target_id = next(b["id"] for b in api(p, "state", since=0)["bots"] if b["name"] == "Archive")
    view = api(p, "bot-instructions", id=target_id, action="read")
    for n in range(1, 23):
        view = api(p, "bot-instructions", id=target_id, action="edit", instructions="v" + str(n),
                   expected=view["instructions"], head=view["versions"][0]["id"] if n > 1 else None)
        if n == 1:
            discarded = view["versions"][0]["id"]
    assert [r["instructions"] for r in view["versions"]] == ["v" + str(n) for n in range(21, 1, -1)]
    for invalid in (discarded, detail(p)["versions"][0]["id"]):
        try:
            api(p, "bot-instructions", id=target_id, action="restore", versionId=invalid,
                expected=view["instructions"], head=view["versions"][0]["id"])
        except ValueError as exc:
            assert "bot/instruction-conflict" in str(exc)
        else:
            raise AssertionError("unknown or foreign version restored")
    assert view == api(p, "bot-instructions", id=target_id, action="read")
    print("PASS installed service: 22 edits retain 20 versions, stale and cross-Bot restore rejected")


def again(p, root):
    select_iris(p)
    profile_now = profile(p)
    assert profile_now["description"] == description
    assert profile_now["avatar"] == look and profile_now["role"] == "Design"
    menu(p, "Iris", "Edit Bot")
    stored(p, third_rule, 4)
    press(p, "Instruction history")
    press(p, "Restore")
    stored(p, first_rule, 5)
    h.shot(p, "restored")
    close_settings(p)
    ask(p, "Restored after restart", first_rule)
    sid = profile(p)["sessionId"]
    api(p, "new-part", botId=target, sessionId=sid, manual=True, clean=True)
    p.wait_for_timeout(1500)
    assert profile(p)["sessionId"] != sid
    ask(p, "New conversation", first_rule)
    history_limit(p)
    assert not cu.errors, cu.errors
    print("PASS restart, profile and history, restored rule in existing and new part, no renderer errors")


def launch(pw, home, run, **kwargs):
    if sent:
        assert current != old_app and home.name.startswith("hive-agent-")
        h.APP = old_app
        try:
            desktop(pw, home, lambda p: checked(previous)(p, home / "workspace/Hive Desk"), **kwargs)
        finally:
            h.APP = current
    desktop(pw, home, run, **kwargs)


if __name__ == "__main__":
    h.desktop = launch
    cu.decide = decide
    cu.exercise = checked(first)
    cu.restart = checked(again)
    cu.main()
