"""Run via quiet-replay/run.sh. Replay late answers during real Hive Desk approvals."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"agent-cu"))
import agent
from agent import api,h

shot=h.shot
ids={}
def capture(page,name):
    if name in ("denial","approval","restart"):
        state=api(page,"state",since=0)
        active=list(state["computerLive"]["asks"].values())
        assert len(active)==1
        current=active[0]
        owners={b["id"]:b["name"] for b in state["bots"]}
        assert owners[current["botId"]]==("Lead" if name=="denial" else "Scout")
        assert current["id"] not in ids.values()
        if ids:
            for previous in ids.values():
                # In this disposable profile the earlier request is closed.
                assert api(page,"computer-app-answer",id=previous,answer="once") is False
            assert [item["id"] for item in api(page,"state",since=0)["computerLive"]["asks"].values()]==[current["id"]]
            print("PASS",name,len(ids),"old decisions refused, current request still waiting")
        ids[name]=current["id"]
    shot(page,name)

h.shot=capture
agent.main()
assert len(ids)==3
