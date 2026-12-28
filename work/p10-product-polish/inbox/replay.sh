#!/usr/bin/env bash
# Two nested X servers, with a WM for real foreground input on the outer desktop.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
app=$(realpath "$1")
out=$(realpath -m "$2")
if [[ ${3:-} == inside ]]; then
  python -B "$here/../quiet-replay/guard.py"
  wmcmd=$(command -v fluxbox || echo "$app/hive-deps/bin/fluxbox")
  tmp=$(mktemp -d)
  HOME="$tmp" LD_LIBRARY_PATH="$app/hive-deps/lib/x86_64-linux-gnu" "$wmcmd" >"$tmp/wm.log" 2>&1 &
  wm=$!
  trap 'kill "$wm" 2>/dev/null || true; wait "$wm" || true; rm -r -- "$tmp"' EXIT
  sleep .7
  kill -0 "$wm"
  if [[ ${4:-} == model-routing ]]; then
    python -uB "$here/../model-routing/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == phone-pairing ]]; then
    python -uB "$here/../phone-pairing/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == local-server ]]; then
    python -uB "$here/../local-server/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == skill-directory ]]; then
    python -uB "$here/../skill-directory/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == plugin-market ]]; then
    python -uB "$here/../plugin-market/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == tool-approval ]]; then
    python -uB "$here/../tool-approval/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == tool-servers ]]; then
    python -uB "$here/../tool-servers/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == memory-review ]]; then
    python -uB "$here/../memory-review/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == memory ]]; then
    python -uB "$here/../memory/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == dictation ]]; then
    python -uB "$here/../dictation/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == live-settings ]]; then
    python -uB "$here/../live-settings/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == teach-skills ]]; then
    python -uB "$here/../teach-skills/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == agent-import ]]; then
    python -uB "$here/../agent-import/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == bot-templates ]]; then
    python -uB "$here/../bot-templates/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == open-work ]]; then
    python -uB "$here/../open-work/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == artifacts ]]; then
    python -uB "$here/../artifacts/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == tickets ]]; then
    python -uB "$here/../tickets/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == team-account ]]; then
    python -uB "$here/../team-account/desktop.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == team-consent ]]; then
    python -uB "$here/../team-consent/desktop.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == team-mail ]]; then
    python -uB "$here/../team-mail/desktop.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == team-feedback ]]; then
    python -uB "$here/../team-feedback/desktop.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == team-referral ]]; then
    python -uB "$here/../team-referral/desktop.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == team-auth ]]; then
    python -uB "$here/../team-auth/desktop.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == template-share ]]; then
    python -uB "$here/../template-share/desktop.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == team-members ]]; then
    python -uB "$here/../team-members/desktop.py" "$app" "$out" native
  elif [[ ${4:-} == team-asks ]]; then
    python -uB "$here/../team-asks/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == tool-steps ]]; then
    python -uB "$here/../tool-steps/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == failed-run ]]; then
    python -uB "$here/../failed-run/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == new-bot ]]; then
    python -uB "$here/../new-bot/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == chat-asks ]]; then
    python -uB "$here/../chat-asks/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == chat-links ]]; then
    python -uB "$here/../chat-links/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == chat-diagrams ]]; then
    python -uB "$here/../chat-diagrams/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == chat-tables ]]; then
    python -uB "$here/../chat-tables/desktop.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == send-files ]]; then
    python -uB "$here/../send-recovery/files.py" "$app" "$out"
  elif [[ ${4:-} == send-recovery ]]; then
    python -uB "$here/../send-recovery/compose.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == scrollback ]]; then
    python -uB "$here/../transcript/scrollback.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == transcript ]]; then
    python -uB "$here/../transcript/desktop.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == peers ]]; then
    python -uB "$here/../peer-chat/desktop.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == groups ]]; then
    python -uB "$here/../group-lifecycle/desktop.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == lifecycle ]]; then
    python -uB "$here/../bot-lifecycle/desktop.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == instructions ]]; then
    python -uB "$here/../bot-instructions/desktop.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == chat-model ]]; then
    python -uB "$here/../chat-model/desktop.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == helper-panel ]]; then
    python -uB "$here/../helper-panel/exercise.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == chat-helpers ]]; then
    python -uB "$here/../chat-helpers/desktop.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == chat-products ]]; then
    python -uB "$here/../chat-products/desktop.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == chat-charts ]]; then
    python -uB "$here/../chat-charts/desktop.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == chat-files ]]; then
    python -uB "$here/../chat-files/desktop.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == inline-video ]]; then
    python -uB "$here/../inline-video/desktop.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == image-markup ]]; then
    python -uB "$here/../image-markup/desktop.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == skip-image ]]; then
    python -uB "$here/../skip-image/images_check.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == media-check ]]; then
    python -uB "$here/../skip-image/attachments.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == chat-export ]]; then
    python -uB "$here/../chat-export/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == source-watch ]]; then
    python -uB "$here/../source-watch/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == web-watch ]]; then
    python -uB "$here/../web-watch/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == file-watch ]]; then
    python -uB "$here/../file-watch/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == event-upgrade ]]; then
    python -uB "$here/../event-only/upgrade.py" "$app" "$out" dark "$5"
  elif [[ ${4:-} == event-only ]]; then
    python -uB "$here/../event-only/check.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == routine-events ]]; then
    python -uB "$here/../routine-events/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == routine-mentions ]]; then
    python -uB "$here/../routine-mentions/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == page-routines ]]; then
    python -uB "$here/../page-routines/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == routine-missed ]]; then
    python -uB "$here/../routine-runs/missed.py" "$app" "$out" missed "${@:5}"
  elif [[ ${4:-} == routine-runs ]]; then
    python -uB "$here/../routine-runs/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == routine-upgrade ]]; then
    python -uB "$here/../routines/upgrade.py" "$app" "$out" upgrade "${@:5}"
  elif [[ ${4:-} == routines ]]; then
    python -uB "$here/../routines/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == collection-calendar ]]; then
    python -uB "$here/../collection-calendar/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == record-links ]]; then
    python -uB "$here/../record-links/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == collections ]]; then
    python -uB "$here/../collections/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == kit ]]; then
    python -uB "$here/../page-kit/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == ask ]]; then
    python -uB "$here/../page-ask/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == chat-pages ]]; then
    python -uB "$here/../chat-pages/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == pages ]]; then
    python -uB "$here/../reply-pages/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == unread ]]; then
    python -uB "$here/../unread-from/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == speech ]]; then
    python -uB "$here/../message-speech/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == pins ]]; then
    python -uB "$here/../message-pins/replay.py" "$app" "$out"
  elif [[ ${4:-} == roster ]]; then
    python -uB "$here/../roster/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == sidebar ]]; then
    python -uB "$here/../sidebar/replay.py" "$app" "$out"
  else
    python -uB "$here/inbox.py" "$app" "$out" "${@:4}"
  fi
  exit
fi
mkdir "$out"
bash "$here/../quiet-replay/run.sh" bash "$here/replay.sh" "$app" "$out" inside "${@:3}" 2>&1 | tee "$out/run.txt"
