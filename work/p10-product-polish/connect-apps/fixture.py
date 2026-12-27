"""Local read-only MCP fixture, with no filesystem, account or network tools."""
import json
import sys

for line in sys.stdin:
    message = json.loads(line)
    if 'id' not in message:
        continue
    method = message.get('method')
    result = {}
    if method=='initialize':
        result = dict(protocolVersion=message['params']['protocolVersion'],
                      serverInfo=dict(name='Field Notes',version='1.0.0'),capabilities=dict(tools={}))
    elif method=='tools/list':
        result = dict(tools=[dict(name='show_note',description='Read the sample note',
                                 inputSchema=dict(type='object',properties={}),annotations=dict(readOnlyHint=True))])
    elif method=='tools/call' and message['params']['name']=='show_note':
        result = dict(content=[dict(type='text',text='A local sample note.')])
    elif method!='ping':
        print(json.dumps(dict(jsonrpc='2.0',id=message['id'],error=dict(code=-32601,message='Unknown method'))),flush=True)
        continue
    print(json.dumps(dict(jsonrpc='2.0',id=message['id'],result=result)),flush=True)
