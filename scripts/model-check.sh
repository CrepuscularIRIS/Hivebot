#!/usr/bin/env bash
# model-check.sh —— 一条命令分清「网关没起来 / key 不对 / 网关上没有这个模型」（p10 第 9 轮，2026-12-08）。
# DS-Bot 在模型出错时只转述网关的原话（实测：网关停 →「Could not reach the model service.」；
# key 错 →「LiteLLM (local) refused this request (400). No connected db.」），新手看不出是哪一种。
# 本脚本不经过 DS-Bot，直接问网关三句：连得上吗、认不认这个 key、有没有这个模型；最后真发一句话。
# 只读：不改任何文件。key 先读环境变量 DSH_LITELLM_API_KEY；环境里没有时读 DS-Bot 自己存的那条（在 DS-Bot 的
#   Settings → Models → LiteLLM (local) 里粘进去的；0.4.7 把它明文放在 <home>/.ds-bot/.credentials.yaml 的 refs 里）。
#   key 经 curl 的标准输入配置传入——不进命令行参数、不打印。
# 用法：DSH_LITELLM_API_KEY=… scripts/model-check.sh [--base-url URL] [--model ID] [--no-chat]
#   不给参数时，从 $DSBOT_HOME/.ds-bot/profiles/ds-bot/cordis.patch.yml 读安装器写入的 baseURL 与 model
#   （DSBOT_HOME 就是启动 DS-Bot 时用的 home，默认 $HOME）。
# 退出码：0 通；2 网关连不上；3 没有 key（环境变量和 DS-Bot 设置里都没有）；4 key 不对；5 网关上没有这个模型；6 试发一句话失败。
set -u
DSBOT_HOME="${DSBOT_HOME:-$HOME}"
PATCH="$DSBOT_HOME/.ds-bot/profiles/ds-bot/cordis.patch.yml"
BASE=""; MODEL=""; CHAT=1
while [ $# -gt 0 ]; do
  case "$1" in
    --base-url) BASE="$2"; shift 2 ;;
    --model)    MODEL="$2"; shift 2 ;;
    --no-chat)  CHAT=0; shift ;;
    -h|--help)  sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "unknown arg: $1" >&2; exit 2 ;;
  esac
done
if [ -z "$BASE" ] && [ -f "$PATCH" ]; then BASE=$(grep -E '^[[:space:]]+baseURL:' "$PATCH" | head -n 1 | sed -E 's/^[[:space:]]+baseURL:[[:space:]]*//'); fi
if [ -z "$MODEL" ] && [ -f "$PATCH" ]; then MODEL=$(grep -E '^[[:space:]]+model:' "$PATCH" | head -n 1 | sed -E 's/^[[:space:]]+model:[[:space:]]*//'); fi
BASE="${BASE:-http://127.0.0.1:4001/v1}"; BASE="${BASE%/}"
MODEL="${MODEL:-glm-5.3-flash}"
KEY="${DSH_LITELLM_API_KEY:-}"; KEY_FROM="环境变量 DSH_LITELLM_API_KEY"
CRED="$DSBOT_HOME/.ds-bot/.credentials.yaml"
if [ -z "$KEY" ]; then
  # DS-Bot 0.4.7 的 refs 有两种写法：一行流式「refs: { DSH_LITELLM_API_KEY: …, … }」（不一定排第一）或多行的块式。只取这一条。
  KEY=$(sed -n -e 's/^[[:space:]]*DSH_LITELLM_API_KEY:[[:space:]]*//p' -e 's/^[^:]*:[[:space:]]*[{].*[{ ,]DSH_LITELLM_API_KEY:[[:space:]]*\([^], }]*\).*$/\1/p' "$CRED" 2>/dev/null | head -n 1)
  [ -n "$KEY" ] && KEY_FROM="DS-Bot 设置里存的那条（读自 $CRED，不打印）"
fi
echo "网关: $BASE   模型: $MODEL"
CODE=$(curl -s -o /dev/null -w '%{http_code}' --max-time 5 "$BASE/models")
if [ "$CODE" = 000 ]; then
  echo "[1/3 网关] 连不上（$BASE）"
  echo "RESULT: 网关没起来，或地址不对。先把网关启动好；地址在 $PATCH 的 baseURL 那一行。"
  exit 2
fi
NO_MODELS=0
case "$CODE" in 404|405) NO_MODELS=1; echo "[1/3 网关] 能连上（http $CODE：这个网关没有 /models 接口，key 与模型改用试发一句话来判断）" ;; 401) echo "[1/3 网关] 能连上（没带 key 时网关回 http 401，正常）" ;; 500) echo "[1/3 网关] 能连上（没带 key 时网关回 http 500——LiteLLM 没配数据库时就这样；key 对不对看下一行）" ;; *) echo "[1/3 网关] 能连上（http $CODE）" ;; esac
if [ -z "$KEY" ]; then
  echo "[2/3 key]   环境变量 DSH_LITELLM_API_KEY 是空的，$CRED 里也没有 DSH_LITELLM_API_KEY"
  echo "RESULT: 没有 key——DS-Bot 还不知道该用哪把 key，首屏不会出现「$MODEL · LiteLLM (local)」这个按钮。两种给法（scripts/dsbot-provision/README.md 第 2 步）：启动后在 DS-Bot 的 Settings → Models → LiteLLM (local) 里粘进 API key；或让 DS-Bot 进程看到环境变量 DSH_LITELLM_API_KEY。"
  exit 3
fi
case "$KEY_FROM" in DS-Bot*) KEY_SP=" " ;; *) KEY_SP="" ;; esac   # 后面跟英文时中间留一个空格，跟中文不留
echo "[2/3 key]   用的是${KEY_SP}$KEY_FROM"
KEY_WRONG="RESULT: key 不对。核对 DSH_LITELLM_API_KEY 的值（多空格、带引号、没复制全都会这样）；改完要重启 DS-Bot 才读到新值。"
# 带 key 的请求都这样发：配置从标准输入给，ps 里看不到 key。$1 路径  $2 超时秒  $3 可选请求头  $4 可选请求体
ask() { printf 'header = "Authorization: Bearer %s"\n' "$KEY" | curl -s -m "$2" --config - ${3:+-H "$3"} ${4:+-d "$4"} -w '\n%{http_code}' "$BASE$1"; }
split() { CODE=${1##*$'\n'}; JSON=${1%$'\n'*}; }
if [ "$NO_MODELS" = 0 ]; then
  split "$(ask /models 8)"
  case "$CODE" in
    200) echo "[2/3 key]   网关认这个 key" ;;
    401|403)
      echo "[2/3 key]   网关拒绝了这个 key（http $CODE）"; echo "$KEY_WRONG"; exit 4 ;;
    *)
      if printf '%s' "$JSON" | grep -q 'No connected db'; then
        echo "[2/3 key]   网关回了「No connected db.」（http $CODE）——LiteLLM 没配数据库时，对不认识的 key 就回这一句"
        echo "RESULT: key 不对。DS-Bot 界面上的「refused this request (400). No connected db.」说的就是这个：核对 DSH_LITELLM_API_KEY 的值，改完重启 DS-Bot。"
      else
        echo "[2/3 key]   网关回了一句原话（http $CODE）：$(printf '%s' "$JSON" | cut -c1-160)"
        echo "RESULT: 网关拒绝了带 key 的请求，原因看上面这句原话。"
      fi
      exit 4 ;;
  esac
  IDS=$(printf '%s' "$JSON" | grep -oE '"id"[[:space:]]*:[[:space:]]*"[^"]+"' | cut -d'"' -f4 | sort -u)
  if ! printf '%s\n' "$IDS" | grep -qx -- "$MODEL"; then
    echo "[3/3 模型] 网关的模型列表里没有「$MODEL」"
    echo "RESULT: 网关上没有这个模型。现有：$(printf '%s\n' "$IDS" | head -n 12 | tr '\n' ' ')"
    exit 5
  fi
  echo "[3/3 模型] 列表里有「$MODEL」"
fi
if [ "$CHAT" = 1 ]; then
  T0=$(date +%s%N)
  split "$(ask /chat/completions 90 'content-type: application/json' "{\"model\":\"$MODEL\",\"messages\":[{\"role\":\"user\",\"content\":\"Reply with the single word OK.\"}],\"max_tokens\":8}")"
  MS=$(( ($(date +%s%N) - T0) / 1000000 ))
  if [ "$CODE" = 200 ] && printf '%s' "$JSON" | grep -q '"content"'; then
    echo "[试发一句] 网关回了内容（http 200，$MS 毫秒）"
  else
    case "$CODE" in
      401|403) echo "[试发一句] 网关拒绝了这个 key（http $CODE）"; echo "$KEY_WRONG"; exit 4 ;;
      400) if printf '%s' "$JSON" | grep -q 'No connected db'; then echo "[试发一句] 网关回了「No connected db.」（http 400）"; echo "RESULT: key 不对（LiteLLM 没配数据库时，对不认识的 key 就回这一句）。核对 DSH_LITELLM_API_KEY 的值，改完重启 DS-Bot。"; exit 4; fi ;;
    esac
    echo "[试发一句] 失败：http $CODE $(printf '%s' "$JSON" | cut -c1-160)"
    if [ "$NO_MODELS" = 1 ]; then echo "RESULT: 网关认不认这个 key、有没有这个模型，从这句原话看（这个网关没有 /models 接口）。"; else echo "RESULT: 网关认 key、也列了这个模型，但真发一句话失败——多半是模型上游的问题（额度、下线、名字变了）。"; fi
    exit 6
  fi
fi
echo "RESULT: 模型链路通（$BASE，$MODEL）"
