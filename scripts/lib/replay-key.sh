# Source from replay scripts that support DSBOT_KEYFILE. Never source a credential file as shell code.
# A caller-selected file overrides the environment, e.g. when exercising a rejected test key.
load_replay_key() {
  if [ -n "${DSBOT_KEYFILE:-}" ]; then
    DSH_LITELLM_API_KEY=$(python3 - "$DSBOT_KEYFILE" <<'PY'
import sys
from pathlib import Path

for line in Path(sys.argv[1]).read_text().splitlines():
    name, sep, value = line.partition("=")
    if sep and name.strip() in {"DSH_LITELLM_API_KEY", "LITELLM_MASTER_KEY"}:
        print(value.strip().strip("\"'"), end="")
        break
PY
    ) || return 3
  fi
  if [ -z "${DSH_LITELLM_API_KEY:-}" ]; then
    echo '请先在自己的终端隐藏输入并导出 DSH_LITELLM_API_KEY。' >&2
    return 3
  fi
  export DSH_LITELLM_API_KEY
}
