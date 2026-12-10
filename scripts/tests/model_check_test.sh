#!/usr/bin/env bash
# model_check_test.sh —— scripts/model-check.sh 的用例：假网关按 key 给不同回答，看脚本能不能说对原因。
# 用法：bash scripts/tests/model_check_test.sh    （只用 curl 和 PATH 上的 node；不起 DS-Bot，不碰真实网关和真实 home）
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$HERE/../.." && pwd)"
CHECK="$REPO/scripts/model-check.sh"
TMP=$(mktemp -d /tmp/bot-modelcheck-XXXXXX)
export DSBOT_HOME="$TMP/no-home"   # 任何用例都不去读真实 home 里 DS-Bot 的凭据文件（<DSBOT_HOME>/.ds-bot/.credentials.yaml）
# 第二个假网关用 PORT+1，所以挑一个「自己和下一个端口此刻都空着」的（复核时撞上过一次 PORT+1 被占，两条用例偶发失败）
PORT=$(python3 -c 'import socket
while True:
    s=socket.socket(); s.bind(("127.0.0.1",0)); p=s.getsockname()[1]; s.close()
    try:
        t=socket.socket(); t.bind(("127.0.0.1",p+1)); t.close(); print(p); break
    except OSError:
        pass')
PORT2=$((PORT + 1))
cat > "$TMP/gateway.mjs" <<'JS'
import http from 'node:http'
// 假网关：按 Authorization 头区分 key。没带 key → 401；Bearer good → 正常；Bearer bad-db → 400「No connected db.」；别的 → 401。
const [port, noModels] = process.argv.slice(2)
http.createServer((req, res) => {
  const auth = req.headers.authorization || ''
  const send = (code, body) => { res.writeHead(code, { 'content-type': 'application/json' }); res.end(body) }
  if (req.url.endsWith('/models')) {
    if (noModels === 'nomodels') return send(404, '{"error":"no such endpoint"}')
    if (!auth) return send(401, '{"error":{"message":"Authentication Error, no auth"}}')
    if (auth === 'Bearer good') return send(200, '{"object":"list","data":[{"id":"m-ok"},{"id":"m-two"}]}')
    if (auth === 'Bearer bad-db') return send(400, '{"error":{"message":"No connected db.","type":"no_db_connection"}}')
    return send(401, '{"error":{"message":"Invalid token"}}')
  }
  if (req.url.endsWith('/chat/completions')) {
    req.resume()
    if (auth === 'Bearer good') return send(200, '{"choices":[{"message":{"role":"assistant","content":"OK"}}]}')
    return send(401, '{"error":{"message":"Invalid token"}}')
  }
  send(404, '{}')
}).listen(Number(port), '127.0.0.1', () => console.log('listening'))
JS
node "$TMP/gateway.mjs" "$PORT" > "$TMP/gw.log" 2>&1 & GW1=$!
node "$TMP/gateway.mjs" "$PORT2" nomodels > "$TMP/gw2.log" 2>&1 & GW2=$!
for _ in $(seq 1 20); do grep -q listening "$TMP/gw.log" && grep -q listening "$TMP/gw2.log" && break; sleep 0.3; done
B="http://127.0.0.1:$PORT/v1"; B2="http://127.0.0.1:$PORT2/v1"
PASS=0; FAIL=0
# run <名字> <期望退出码> <必须出现的文字> <命令…>；key 的值不得出现在输出里。
run() {
  local name="$1" want="$2" must="$3"; shift 3
  local out rc
  out=$("$@" 2>&1); rc=$?
  if [ "$rc" = "$want" ] && printf '%s' "$out" | grep -q -- "$must" && ! printf '%s' "$out" | grep -qE 'bad-db|Bearer good'; then
    PASS=$((PASS + 1)); echo "ok   $name（rc=$rc）"
  else
    FAIL=$((FAIL + 1)); echo "FAIL $name：rc=$rc（应为 $want），应含「$must」"; printf '%s\n' "$out" | sed 's/^/       | /' | cut -c1-170
  fi
}
DEAD="http://127.0.0.1:$((PORT + 7))/v1"
run "网关连不上 → 2" 2 "网关没起来" env DSH_LITELLM_API_KEY=good "$CHECK" --base-url "$DEAD" --no-chat
run "没有 key → 3" 3 "没有 key" env -u DSH_LITELLM_API_KEY "$CHECK" --base-url "$B" --no-chat
# 环境里没有 key 时，读 DS-Bot 设置里存的那条（<DSBOT_HOME>/.ds-bot/.credentials.yaml 的 refs；0.4.7 是明文）：
# 一行流式写法（排第一、不排第一）和多行的块式写法都要认；存的是别家的 key 不算；环境变量优先于设置里存的。
mkdir -p "$TMP/home/.ds-bot"
printf '%s\n' 'version: 1' 'records: {}' 'refs: { DSH_LITELLM_API_KEY: good, DEEPSEEK_API_KEY: x }' > "$TMP/home/.ds-bot/.credentials.yaml"
run "环境里没有 key、DS-Bot 设置里存了（流式，排第一）→ 0" 0 "用的是 DS-Bot 设置里存的那条" env -u DSH_LITELLM_API_KEY DSBOT_HOME="$TMP/home" "$CHECK" --base-url "$B" --model m-ok
printf '%s\n' 'version: 1' 'records: {}' 'refs: { DEEPSEEK_API_KEY: x, DSH_LITELLM_API_KEY: good }' > "$TMP/home/.ds-bot/.credentials.yaml"
run "DS-Bot 设置里存的 key（流式，不排第一）→ 0" 0 "模型链路通" env -u DSH_LITELLM_API_KEY DSBOT_HOME="$TMP/home" "$CHECK" --base-url "$B" --model m-two
printf '%s\n' 'version: 1' 'records: {}' 'refs:' '  DEEPSEEK_API_KEY: x' '  DSH_LITELLM_API_KEY: bad-db' > "$TMP/home/.ds-bot/.credentials.yaml"
run "DS-Bot 设置里存的 key 不对（块式）→ 4" 4 "key 不对" env -u DSH_LITELLM_API_KEY DSBOT_HOME="$TMP/home" "$CHECK" --base-url "$B" --no-chat
printf '%s\n' 'version: 1' 'records: {}' 'refs: { DEEPSEEK_API_KEY: good }' > "$TMP/home/.ds-bot/.credentials.yaml"
run "DS-Bot 设置里存的是别家的 key → 3" 3 "没有 key" env -u DSH_LITELLM_API_KEY DSBOT_HOME="$TMP/home" "$CHECK" --base-url "$B" --no-chat
printf '%s\n' 'version: 1' 'records: {}' 'refs: { DSH_LITELLM_API_KEY: bad-db }' > "$TMP/home/.ds-bot/.credentials.yaml"
run "环境变量里的 key 优先于设置里存的 → 0" 0 "用的是环境变量 DSH_LITELLM_API_KEY" env DSH_LITELLM_API_KEY=good "$CHECK" --base-url "$B" --model m-ok --no-chat
run "key 错（网关回 No connected db.）→ 4" 4 "key 不对" env DSH_LITELLM_API_KEY=bad-db "$CHECK" --base-url "$B"
run "key 错（网关回 401）→ 4" 4 "拒绝了这个 key（http 401）" env DSH_LITELLM_API_KEY=nope "$CHECK" --base-url "$B" --no-chat
run "网关上没有这个模型 → 5" 5 "现有：m-ok m-two" env DSH_LITELLM_API_KEY=good "$CHECK" --base-url "$B" --model nope --no-chat
run "全通（含试发一句）→ 0" 0 "模型链路通" env DSH_LITELLM_API_KEY=good "$CHECK" --base-url "$B" --model m-two
run "--no-chat 不试发 → 0" 0 "列表里有「m-ok」" env DSH_LITELLM_API_KEY=good "$CHECK" --base-url "$B" --model m-ok --no-chat
# 不给参数：从 <DSBOT_HOME>/.ds-bot/profiles/ds-bot/cordis.patch.yml 读安装器写的 baseURL 与 model
mkdir -p "$TMP/home/.ds-bot/profiles/ds-bot"
printf '%s\n' 'providers:' '  - id: litellm' '    api:' '      baseURL: '"$B" '    models:' '      - id: m-two' 'agent-default-model:' '  provider: litellm' '  model: m-two' > "$TMP/home/.ds-bot/profiles/ds-bot/cordis.patch.yml"
out=$(env DSBOT_HOME="$TMP/home" DSH_LITELLM_API_KEY=good "$CHECK" 2>&1); rc=$?
if [ "$rc" = 0 ] && printf '%s' "$out" | grep -q "模型: m-two" && printf '%s' "$out" | grep -q "网关: $B"; then PASS=$((PASS + 1)); echo "ok   不给参数时读 profile 里的地址与模型（rc=0）"; else FAIL=$((FAIL + 1)); echo "FAIL 不给参数时读 profile：rc=$rc"; printf '%s\n' "$out" | cut -c1-170; fi
# 网关没有 /models 接口：靠试发一句话判断
run "没有 /models 的网关：key 对 → 0" 0 "没有 /models 接口" env DSH_LITELLM_API_KEY=good "$CHECK" --base-url "$B2" --model m-two
out=$(env DSH_LITELLM_API_KEY=nope "$CHECK" --base-url "$B2" --model m-two --no-chat 2>&1); rc=$?
if [ "$rc" = 0 ] && printf '%s' "$out" | grep -q "没有 /models 接口"; then PASS=$((PASS + 1)); echo "ok   没有 /models 的网关加 --no-chat：只报能连上（rc=0）"; else FAIL=$((FAIL + 1)); echo "FAIL 没有 /models 加 --no-chat：rc=$rc"; printf '%s\n' "$out" | cut -c1-170; fi
kill "$GW1" "$GW2" 2>/dev/null; wait "$GW1" "$GW2" 2>/dev/null; rm -rf "$TMP"
echo "pass=$PASS fail=$FAIL"; [ "$FAIL" = 0 ]
