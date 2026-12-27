"""Replay the Page Kit question via DS-Bot. Only the model is scripted."""
import importlib.util
from pathlib import Path
import time
import sys

spec = importlib.util.spec_from_file_location(
    "cards", Path(__file__).resolve().parents[1] / "chat-pages" / "replay.py"
)
cards = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cards)
stop = "stop" in sys.argv[3:]
cu, h, expect, click = cards.cu, cards.h, cards.expect, cards.click
press, dialog, stage = cards.press, cards.dialog, cards.stage
original = cards.respond
cards.question = "Which release day was approved?"
source = (
    'const App = () => <Page title="Plan"><Text>Release on Friday. Total 43.</Text>'
    '<Button label="Check release day" onClick={() => askBot("Which release day was approved?")} />'
    "</Page>;\nexport default App;\n"
)
answer = "The approved release day is Friday."


def respond(body):
    if body["messages"][-1].get("tool_call_id") in cards.pending:
        key = body["messages"][-1]["tool_call_id"]
        if cards.pending[key] == "quote":
            assert "Total 43" in str(body["messages"][-1]["content"])
            cards.pending.pop(key)
            stage.append("quote")
            print("PASS DSH read the referenced page after consent")
            time.sleep(2)
            return None, answer + " [" + cards.title + "](page:" + cards.ids["pageId"] + ")"
    op, data = original(body)
    if op == "edit":
        data["source"] = source
    if op == "quote":
        assert stage == ["create", "list", "read", "edit"]
    return op, data


def first(p, root):
    card = cards.setup(p, root)
    click(p, card)
    ask = dialog(p).locator(".hv-ask")
    press(p, "Check release day")
    expect(ask).to_contain_text(cards.chat)
    expect(ask).to_contain_text(cards.question)
    expect(ask).to_contain_text("memory")
    h.shot(p, "consent")
    press(p, "Cancel")
    expect(ask).to_contain_text("Check release day")
    assert "quote" not in stage
    print("PASS preview identified chat and question, cancel before dispatch")
    press(p, "Check release day")
    press(p, "Send to chat")
    expect(ask).to_contain_text("Waiting for the bot")
    h.shot(p, "working")
    if stop:
        press(p, "Stop waiting")
        expect(ask).to_have_text("Check release day")
        print("PASS dismissed the wait without cancelling the chat")
    else:
        expect(ask.locator("p")).to_be_visible(timeout=28000)
        expect(ask).to_contain_text(answer, timeout=3000)
        assert "page:" not in ask.inner_text()
        h.shot(p, "answer")
        press(p, "Done")
    press(p, "Close")
    expect(p.locator("[data-bt-message-role=response]").filter(has_text=answer)).to_have_count(1, timeout=26000)
    cards.drain(p)
    expect(card).to_have_count(1)
    old = p.locator(".hv-page-later")
    expect(old).to_have_count(1)
    expect(old).to_contain_text("Updated below")
    click(p, old)
    expect(card).to_be_focused()
    assert stage == ["create", "list", "read", "edit", "quote"]
    expect(p.locator("[data-bt-message-role=prompt]").filter(has_text=cards.question)).to_have_count(1)
    h.shot(p, "newest")
    print("PASS one user question, matched reply, old card points to newest", cards.chat)


def again(p, root):
    click(p, cards.row(p, cards.chat))
    expect(p.locator(".hv-page-later")).to_have_count(1, timeout=12000)
    card = p.locator(".hv-page-card")
    expect(card).to_have_count(1)
    click(p, card)
    expect(dialog(p).locator(".hv-ask")).to_have_text("Check release day")
    expect(dialog(p)).not_to_contain_text(answer)
    press(p, "Close")
    cards.drain(p)
    print("PASS restart restored cards without persisting page answer or resending")


cards.respond = respond
cu.Model = cards.Model
cu.exercise = cards.checked(first)
cu.restart = cards.checked(again)
cu.main()
