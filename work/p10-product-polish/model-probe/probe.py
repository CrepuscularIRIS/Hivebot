"""Use only the disposable application and a loopback compatibility endpoint."""
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import expect, sync_playwright

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root / 'quiet-replay'), str(root / 'grok-ui')]
from guard import verify

verify()
import replay as h

calls = []
response_cases = ("missing-id", "cut-short", None)


use_responses = sys.argv[3:] == ['--responses']
if sys.argv[3:] and not use_responses:
    raise ValueError('Expected optional --responses')
endpoint = '/v1/responses' if use_responses else '/v1/chat/completions'


def responses_data(model, call, stream, fault):
    response = dict(id='resp_test', object='response', model=model, status='in_progress', output=[])
    events = [dict(type='response.created', response=response)]
    if call:
        item = dict(type='function_call', id='fc_test', call_id='call_test', name='noop', arguments='')
        if fault == 'missing-id':
            del item['call_id']
        args = '{"value":"ok"}'
        chunks = [dict(type='response.function_call_arguments.delta', delta=s)
                  for s in [args[:5], args[5:]]]
        chunks.append(dict(type='response.function_call_arguments.done', arguments=args))
        complete = dict(item, arguments=args, status='completed')
    else:
        item = dict(type='message', id='msg_test', role='assistant', content=[])
        part = dict(type='output_text', text='Hi', annotations=[])
        chunks = [dict(type='response.content_part.added', part=dict(part, text=''), content_index=0),
                  dict(type='response.output_text.delta', delta='Hi', content_index=0),
                  dict(type='response.output_text.done', text='Hi', content_index=0),
                  dict(type='response.content_part.done', part=part, content_index=0)]
        complete = dict(item, content=[part], status='completed')
    events.append(dict(type='response.output_item.added', output_index=0, item=dict(item, status='in_progress')))
    events.extend(dict(chunk, output_index=0, item_id=item['id']) for chunk in chunks)
    events.append(dict(type='response.output_item.done', output_index=0, item=complete))
    final = dict(response, status='completed', output=[complete])
    events.append(dict(type='response.completed', response=final))
    if fault == 'cut-short':
        events = events[:-3]  # Stop after argument deltas, before any close or completion.
    if not stream:
        return json.dumps(final).encode()
    return ''.join(f"event: {event['type']}\ndata: {json.dumps(dict(event, sequence_number=i))}\n\n"
                   for i, event in enumerate(events)).encode()


class Compatibility(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        model = body.get('model')
        token = self.headers.get('Authorization')
        identity = {'Bearer offline-fixture': 'original', 'Bearer rejected-test-value': 'rejected'}.get(token, 'unexpected')
        tools = [item['name'] if use_responses else item['function']['name'] for item in body.get('tools', [])]
        if tools:
            assert body.get('stream') is True
            assert self.path == endpoint
            assert ('input' if use_responses else 'messages') in body
            ceiling = body.get('max_output_tokens') if use_responses else body.get('max_tokens', body.get('max_completion_tokens'))
            assert ceiling == 1024
        calls.append((self.path, model, identity, tuple(tools)))
        print('Probe received', calls[-1])
        if identity == 'original':
            status, result = 200, {'model': model, 'choices': [{'index': 0, 'message': {'role': 'assistant', 'content': 'Hi'}, 'finish_reason': 'stop'}]}
        else:
            status, result = 401, {'error': {'message': 'Invalid API key rejected-test-value'}}
        data = json.dumps(result).encode()
        stream = status == 200 and body.get('stream')
        if self.path == "/v1/responses" and status == 200:
            case = len(calls) - 5
            fault = response_cases[case] if 0 <= case < len(response_cases) else None
            data = responses_data(model, tools and model == "probe-second", stream, fault)
        elif stream:
            result['choices'][0]['delta'] = result['choices'][0].pop('message')
            chunks = [result]
            if tools and model == 'probe-second':
                call = {'index': 0, 'id': 'call1', 'type': 'function', 'function': {'name': 'noop', 'arguments': '{"value":"ok"}'}}
                chunks = [
                    {'model': model, 'choices': [{'index': 0, 'delta': {'role': 'assistant', 'tool_calls': [call]}, 'finish_reason': None}]},
                    {'model': model, 'choices': [{'index': 0, 'delta': {}, 'finish_reason': 'tool_calls'}]},
                ]
            data = (''.join('data: ' + json.dumps(chunk) + '\n\n' for chunk in chunks) + 'data: [DONE]\n\n').encode()
        self.send_response(status)
        self.send_header('Content-Type', 'text/event-stream' if stream else 'application/json')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def test(p, restarted=False):
    h.prefs(p, "Models")
    p.locator('.bt-pv-row-name').filter(has_text='Local replay').click()
    selected = p.locator('.bt-pv-model[data-flip="probe-second"]')
    button = selected.get_by_title("Test tool calling", exact=True)
    expect(button).to_have_count(1)
    field = p.locator('input[aria-label="API key"]')
    if not restarted:
        p.locator(".bt-pv-sec-actions").get_by_role("button", name="Test", exact=True).click()
        expect(p.locator('.bt-pv-model[data-flip="probe-first"] .bt-pv-test-badge')).to_have_attribute('data-state', 'ok')
        expect(selected.locator('.bt-pv-test-badge')).to_have_count(0)
        assert calls == [(endpoint, 'probe-first', 'original', ())]
        field.fill('rejected-test-value')
        selected.hover()
        selected.get_by_title("Test model", exact=True).click()
        error = selected.get_by_role("alert")
        expect(error).to_be_visible()
        assert 'rejected-test-value' not in error.inner_text()
        print('PASS error sanitized', error.inner_text())
        assert calls[-1] == (endpoint, 'probe-second', 'rejected', ())
        h.shot(p, 'unauthorized')
        return
    selected.hover()
    button.click()
    expect(selected.locator('.bt-pv-test-badge')).to_have_attribute('data-state', 'ok')
    assert calls[-1] == (endpoint, 'probe-second', 'original', ('noop',))
    expect(selected.locator('.bt-pv-test-badge')).to_have_text('Tool call')
    first = p.locator('.bt-pv-model[data-flip="probe-first"]')
    first.hover()
    first.get_by_title('Test tool calling', exact=True).click()
    expect(first.locator('.bt-pv-test-badge')).to_have_text('Reply only')
    expect(selected.locator('.bt-pv-test-badge')).to_have_text('Tool call')
    assert calls[-1] == (endpoint, 'probe-first', 'original', ('noop',))
    assert len(calls) == 4
    p.mouse.move(30, 100)
    h.shot(p, 'recovered')
    print("PASS original credentials after restart, selected model only, tool call and reply only distinguished, four requests")
    if not use_responses:
        return
    badge = selected.locator('.bt-pv-test-badge')
    for count, fault in enumerate(response_cases, 5):
        selected.hover()
        button.click()
        if fault == 'missing-id':
            expect(badge).to_have_text('Reply only')
            h.shot(p, 'missing-id')
        elif fault == 'cut-short':
            expect(selected.get_by_role('alert')).to_be_visible()
            expect(badge).to_have_text('Failed')
            h.shot(p, 'incomplete')
        else:
            expect(badge).to_have_text('Tool call')
            expect(selected.get_by_role('alert')).to_have_count(0)
        expect(first.locator('.bt-pv-test-badge')).to_have_text('Reply only')
        assert calls[-1] == (endpoint, 'probe-second', 'original', ('noop',))
        assert len(calls) == count
        print('PASS Responses', fault or 'explicit retry', 'requests', count)


with TemporaryDirectory(prefix='compat-') as tmp, sync_playwright() as pw, ThreadingHTTPServer(('127.0.0.1', 0), Compatibility) as server:
    home = Path(tmp)
    for d in ('tmp', 'run'):
        (home / d).mkdir(mode=0o700)
    Thread(target=server.serve_forever, daemon=True).start()
    h.desktop(pw, home, lambda p: print('Fresh isolated team'))
    patch = home / '.ds-bot/profiles/ds-bot/cordis.patch.yml'
    patch.write_text(f"""- id: llm-pi-ai
  config:
    providers:
      litellm:
        apiKeyEnv: DSH_LITELLM_API_KEY
        api: {"openai-responses" if use_responses else "openai-completions"}
        baseURL: http://127.0.0.1:{server.server_port}/v1
        displayName: Local replay
        models:
          - id: probe-first
            contextWindow: 1000000
            input: [text]
          - id: probe-second
            contextWindow: 1000000
            input: [text]
""")
    h.desktop(pw, home, test)
    assert b"rejected-test-value" not in patch.read_bytes()
    h.desktop(pw, home, lambda p: test(p, True))
    assert b"rejected-test-value" not in patch.read_bytes()
    server.shutdown()
