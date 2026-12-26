"""Local-only demonstration. Never provide real project data or credentials."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from datetime import datetime, timezone
import json

state=dict(status=200,batch=[],polls=0,turns=0,errors=[])
source="Build events"
name="Build finished"
extension="io.modelcontextprotocol/events"


def batch(*items):
    state["batch"]=[dict(eventId=key,name="build",timestamp=datetime.now(timezone.utc).isoformat(),
                         data=dict(status=status,token="DO-NOT-FORWARD",code=key)) for key,status in items]


class Events(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def do_GET(self):
        self.send_response(405)
        self.end_headers()

    def do_POST(self):
        if self.path!="/mcp" or self.headers.get("Origin") is not None:
            self.send_error(403)
            return
        length=int(self.headers.get("Content-Length","0"))
        if not (0<length<=65536):
            self.send_error(413)
            return
        data=json.loads(self.rfile.read(length))
        method=data["method"]
        if method in ("server/discover","tools/list","events/list","events/poll"):
            print("Local MCP",method)
        params=data.get("params",{})
        if "id" not in data:
            self.send_response(202)
            self.end_headers()
            return
        info=dict(name="build-events",version="1.0.0")
        caps={"tools":{},"extensions":{extension:{}}}
        rpc=dict(jsonrpc="2.0",id=data["id"])
        if method=="initialize":
            rpc["result"]=dict(protocolVersion=params["protocolVersion"],capabilities=caps,serverInfo=info)
        elif method=="server/discover":
            rpc["result"]=dict(resultType="complete",supportedVersions=["2026-07-28"],
                               capabilities=caps,serverInfo=info)
        elif method=="tools/list":
            rpc["result"]=dict(resultType="complete",tools=[],ttlMs=1000,cacheScope="private")
        elif method=="events/list":
            rpc["result"]=dict(resultType="complete",events=[
                dict(name="build",title=name,delivery=["poll"],inputSchema=dict(type="object",
                    properties=dict(project=dict(type="string",title="Project")),required=["project"]))])
        elif method=="events/poll":
            if params.get("arguments")!={"project":"hive"}:
                state["errors"].append("wrong arguments")
                self.send_error(400)
                return
            if state["status"]!=200:
                self.send_response(state["status"])
                self.end_headers()
                return
            if state["polls"] and params.get("cursor") is None:
                state["errors"].append("lost cursor")
            state["polls"]+=1
            rpc["result"]=dict(resultType="complete",events=state["batch"],hasMore=False,cursor="next")
        else:
            rpc["error"]=dict(code=-32601,message="Unknown method")
        body=json.dumps(rpc).encode()
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)



if __name__=="__main__":
    with ThreadingHTTPServer(("127.0.0.1",0),Events) as server:
        Thread(target=server.serve_forever,daemon=True).start()
        print("本机演示服务 http://127.0.0.1:%d/mcp"%server.server_port,flush=True)
        print("启用后输入 pass 或 fail 产生事件，repeat 保留原事件，off 模拟 503，on 恢复，q 退出。")
        count=0
        try:
            while True:
                word=input("> ").strip()
                if word=="q":
                    break
                if word in ("pass","fail"):
                    count+=1
                    batch(("demo-%d"%count,"passed" if word=="pass" else "failed"))
                    print("事件",count,state["batch"][0]["data"]["status"])
                elif word=="repeat":
                    print("保留原事件编号")
                elif word in ("off","on"):
                    state["status"]=503 if word=="off" else 200
                    print("HTTP",state["status"])
        except (EOFError,KeyboardInterrupt):
            pass
        finally:
            server.shutdown()
