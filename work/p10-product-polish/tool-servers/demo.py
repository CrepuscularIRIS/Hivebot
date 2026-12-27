"""Deterministic MCP fixture. Two pages, two harmless text-only tools."""
from http.server import BaseHTTPRequestHandler
import json
import sys
from pathlib import Path

events=[]
broken=False

def respond(req,record):
    method=req["method"]
    params=req.get("params",{})
    record(method)
    if "id" not in req:return None
    answer=dict(jsonrpc="2.0",id=req["id"])
    if method=="initialize":
        value=dict(protocolVersion=params["protocolVersion"],capabilities={"tools":{}},
                   serverInfo=dict(name="Field station",version="1.0.0"))
    elif method=="tools/list":
        if broken:return dict(answer,error=dict(code=-32603,message="PRIVATE-DIAGNOSTIC"))
        second=params.get("cursor")=="more"
        tool="station_map" if second else "read_weather"
        value=dict(tools=[dict(name=tool,description="Read a fixed field sample.",
                               inputSchema=dict(type="object",properties={}))])
        if not second:value["nextCursor"]="more"
    elif method=="tools/call":
        record("tool "+params["name"])
        value=dict(content=[dict(type="text",text="Station A · 19 C")])
    else:return dict(answer,error=dict(code=-32601,message="Unsupported"))
    return dict(answer,result=value)

class Server(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_POST(self):
        assert self.path=="/mcp"
        req=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        result=respond(req,events.append)
        self.send_response(200 if result else 202)
        self.send_header("Content-Type","application/json")
        self.end_headers()
        if result:self.wfile.write(json.dumps(result).encode())

if __name__=="__main__":
    def record(value):
        if len(sys.argv)>1:
            with Path(sys.argv[1]).open("a") as file:print(value,file=file)
    record("start")
    for line in sys.stdin:
        result=respond(json.loads(line),record)
        if result:print(json.dumps(result),flush=True)
    record("eof")
