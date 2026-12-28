#!/bin/bash
set -euo pipefail
umask 077
export PATH=/usr/bin:/bin LANG=C.UTF-8
die(){ echo "Hivebot: $*" >&2; exit 1; }
mode=${1:-install}
unset HIVE_OPEN_LINK
if [[ "$mode" == link ]]; then
  [[ $# -le 2 ]] || die 'Expected one local Hivebot link.'
  if [[ $# == 2 ]]; then
    link=$2
  else
    read -r -p 'Paste a local Hivebot link: ' link || die 'No link entered.'
  fi
  [[ ${#link} -le 384 && "$link" =~ ^hivebot://(preview|team)/app[[:graph:]]+$ ]] || die 'Invalid local Hivebot link.'
  mode=start
  if [[ ${BASH_REMATCH[1]} == preview ]]; then mode=preview; fi
  export HIVE_OPEN_LINK="$link"
fi
case "$mode" in install|start|preview|keys|rollback|update|doctor) ;; *) die 'Unknown action';; esac
[[ $EUID != 0 && $(uname -m) == x86_64 && -d /mnt/wslg && -n ${DISPLAY:-} ]] ||
  die 'Use a regular user in Ubuntu-24.04 on Windows 11 x64, WSL2 with GUI support.'
kit=$(cd "$(dirname "$0")/../.." && pwd)
root="$HOME/.local/share/hivebot-win"
mkdir -p "$root/releases"
cd "$root"
[[ ! -L .lock && ( ! -e .lock || -f .lock ) ]] || die 'Unsafe installation lock.'
exec 9<>.lock
[[ -f /proc/self/fd/9 && $(stat -Lc '%u:%h' /proc/self/fd/9) == "$EUID:1" ]] || die 'Unsafe installation lock.'
if [[ -n ${HIVE_OPEN_LINK:-} ]]; then
  target=team
  if [[ "$mode" == preview ]]; then target=preview; fi
  [[ -f "$target/.hive-ready" ]] || die 'Install and open this profile first.'
fi
if ! flock -n 9; then
  result=0
  python3 -IB "$kit/integrations/windows/wake.py" "$mode" || result=$?
  case "$result" in
    0) flock -n 9 || die 'Another launch won the lock.' ;;
    20) echo 'Opened the running Hivebot window.'; exit 0 ;;
    *) die 'Finish pending links, close the other profile or wait for startup or shutdown to finish.' ;;
  esac
fi
if [[ "$mode" == start || "$mode" == preview ]]; then
  echo starting >/proc/self/fd/9
else
  echo busy >/proc/self/fd/9
fi
scratch=
partial=
cleanup(){
  if [[ -n "$scratch" ]]; then rm -rf -- "$scratch"; fi
  if [[ -n "$partial" && -d "$partial" && ! -f "$partial/.hive-ready" ]]; then
    mv -T "$partial" "incomplete-$(date +%s)-$$"
  fi
}
trap cleanup EXIT
activate(){
  [[ -x "$1/launch/run.sh" ]] || die 'Incomplete release'
  if [[ -L current ]]; then ln -sfn "$(readlink current)" previous; fi
  ln -s "$1" "switch-$$"
  mv -Tf "switch-$$" current
}
if [[ "$mode" == rollback ]]; then
  [[ -L previous ]] || die 'No previous release. Current installation unchanged.'
  activate "$(readlink previous)"
  echo 'Application rolled back. Team data unchanged.'
  exit 0
fi
check_runtime(){
  python3 -IB "$kit/integrations/rakazo/runtime_check.py" "$1" --windows
}
check_navigation(){
  python3 -IB "$kit/integrations/windows/navigation.py" "$1"
}
check_pstack_node(){
  # DSH's private /dev hides executables staged in /dev/shm. A successful
  # /usr/bin/true test alone cannot tell us whether run_code can start Node.
  local binary version
  binary=$(realpath -e "$1/resources/primary-runtime/dependencies/node/bin/node") ||
    die 'Pstack Node missing. Reinstall the full kit.'
  version=$(bwrap --unshare-all --clearenv --ro-bind /usr /usr --symlink usr/lib /lib \
    --symlink usr/lib64 /lib64 --ro-bind "$binary" "$binary" --dev /dev --proc /proc \
    --chdir / "$binary" --version) ||
    die 'Pstack Node cannot start inside the sandbox. Use a normal Ubuntu home, outside /dev. Keep approvals enabled.'
  [[ "$version" == v24.24.0 ]] || die 'Pstack Node mismatch. Reinstall the full kit.'
  echo "Pstack sandbox: Node $version"
}
has_desktop_wm(){
  [[ -x /usr/bin/fluxbox || -x current/hive-deps/bin/fluxbox ]]
}
# The version tuple and sidebar may be identical across two different kits.
identity="$kit/integrations/windows/SOURCE.sha256"
same_source(){
  local release
  release=$(readlink current) || return 1
  [[ "$release" =~ ^releases/build\.[A-Za-z0-9]+$ && -f "$release.sha256" ]] &&
    cmp -s "$identity" "$release.sha256"
}
if [[ "$mode" == install || "$mode" == update || "$mode" == doctor ]]; then
  [[ -f "$identity" && $(wc -c <"$identity") == 65 && $(cat "$identity") =~ ^[a-f0-9]{64}$ ]] ||
    die 'Invalid Hivebot kit identity. Extract a fresh copy of the complete ZIP.'
fi
rebuild=no
if [[ "$mode" == install || "$mode" == update ]]; then
  if [[ ! -x current/launch/run.sh || "$mode" == update ]] || ! same_source || ! check_runtime current >/dev/null 2>&1 || ! check_navigation current >/dev/null 2>&1; then
    rebuild=yes
    if [[ -x current/launch/run.sh ]]; then
      echo 'Updating the desktop. Existing team, keys and preview will be kept.'
    fi
    echo '[1/4] Ubuntu packages. sudo may ask for the Ubuntu password.'
    sudo apt-get update
    sudo apt-get install -y git curl ca-certificates patch util-linux bubblewrap xvfb xauth xdotool \
      x11-utils python3-tk python3-pil python3-gi python3-yaml gir1.2-gtk-3.0 adwaita-icon-theme \
      fonts-noto-cjk locales xterm fluxbox ffmpeg nodejs npm libnss3 libgbm1 libasound2t64 \
      libgtk-3-0t64 libxss1 libnotify4 libsecret-1-0 libxtst6 libxkbcommon0
    sudo locale-gen zh_CN.UTF-8
  elif ! has_desktop_wm; then
    echo 'Repairing Hive Desk foreground input. No application rebuild required.'
    sudo apt-get update
    sudo apt-get install -y fluxbox
    has_desktop_wm || die 'Fluxbox unavailable after repair.'
  fi
fi
echo '[2/4] WSLg, private screen, namespace and sandbox checks'
xdpyinfo >/dev/null || die 'WSLg display unavailable.'
unshare -Ur true || die 'User namespaces unavailable. Do not disable the sandbox.'
bwrap --unshare-all --ro-bind /usr /usr --symlink usr/lib /lib --symlink usr/lib64 /lib64 /usr/bin/true ||
  die 'bubblewrap cannot create an isolated desktop.'
xvfb-run -a 9>&- /bin/bash -c 'xdpyinfo >/dev/null && test -S "/tmp/.X11-unix/X${DISPLAY#:}"' ||
  die 'Private Xvfb socket unavailable. Check WSLg and /tmp/.X11-unix.'
if [[ "$mode" == doctor ]]; then
  [[ -x current/launch/run.sh ]] || die 'No release yet.'
  check_runtime current
  check_navigation current
  check_pstack_node current
  if same_source; then
    echo "Source matches kit: $(cut -c1-12 "$identity")"
  else
    echo 'Source differs from this kit or predates tracking. Run Install-Hivebot.cmd to update.'
  fi
  has_desktop_wm || die 'Hive Desk cannot confirm foreground input without Fluxbox. Run Install-Hivebot.cmd to repair it.'
  echo 'Hive Desk: Fluxbox found (foreground input still requires approval).'
  if [[ -f team/.hive-ready ]]; then echo 'Default profile: Team'; else echo 'Default profile: Preview'; fi
  cat current/resources/app/hive-engine.json
  echo; echo 'PASS desktop prerequisites (no model requests)'
  exit 0
fi
if [[ "$rebuild" == yes ]]; then
  echo '[3/4] Fetching DS-Bot and building locally. See ~/.local/share/hivebot-win/build.log'
  scratch=$(mktemp -d "$root/build.XXXXXXXX")
  # WSL mounts the ZIP contents from NTFS. Run package installs on the Linux filesystem.

  if ! env -i PATH="$PATH" LANG=C.UTF-8 HOME="$HOME" TMPDIR=/tmp \
      /bin/bash "$kit/integrations/windows/build.sh" "$scratch" >build.log 2>&1; then
    tail -20 build.log >&2
    die 'Build failed. Fix the problem and retry. The active release was not replaced.'
  fi
  check_runtime "$scratch/app"
  check_navigation "$scratch/app"
  check_pstack_node "$scratch/app"
  release="releases/${scratch##*/}"
  mv -T "$scratch/app" "$release"
  cp --no-clobber "$identity" "$release.sha256"
  cmp -s "$identity" "$release.sha256" || die 'Unable to record the new release source.'
  activate "$release"
  rm -rf -- "$scratch"
  scratch=
fi
[[ -x current/launch/run.sh ]] || die 'Run Install-Hivebot.cmd first.'
if [[ "$rebuild" == no ]]; then check_runtime current; fi
if [[ "$mode" == update ]]; then
  echo 'Updated application. Start again to use the existing profile.'
  exit 0
fi
if [[ "$rebuild" == no && "$mode" != keys ]]; then
  has_desktop_wm || echo 'Hive Desk foreground input needs Fluxbox. Run Install-Hivebot.cmd to repair it.' >&2
  if [[ -n ${HIVE_OPEN_LINK:-} ]]; then
    check_navigation current || die 'Run Install-Hivebot.cmd to enable links.'
  else
    check_navigation current || echo 'Launching the previous version. Install-Hivebot.cmd upgrades it.'
  fi
fi
if [[ "$mode" == install && ! -f team/.hive-ready ]]; then
  [[ ! -e team && ! -L team ]] || die 'Preserve the incomplete team folder before retrying.'
  echo '[4/4] P = preview without keys (default), T = configure Pstack with your own keys'
  read -r -p 'Choose P or T: ' answer
  case "$answer" in
    T|t)
      partial=team
      python3 -IB "$kit/integrations/windows/seed.py" "$root/current" "$root/team"
      partial=
      ;;
    P|p|'') mode=preview ;;
    *) die 'Cancelled. No profile was created.' ;;
  esac
fi
if [[ "$mode" == start && ! -f team/.hive-ready ]]; then mode=preview; fi
if [[ "$mode" == preview && ! -f preview/.hive-ready ]]; then
  [[ ! -e preview && ! -L preview ]] || die 'Preserve the incomplete preview folder before retrying.'
  partial=preview
  python3 -IB "$kit/integrations/windows/seed.py" "$root/current" "$root/preview" preview
  partial=
fi
if [[ "$mode" == keys && ! -f team/.hive-ready ]]; then die 'Run Install-Hivebot.cmd and choose T first.'; fi
if [[ "$mode" == preview ]]; then
  echo 'desktop preview' >/proc/self/fd/9
elif [[ "$mode" != keys ]]; then
  echo 'desktop team' >/proc/self/fd/9
fi
/bin/bash "$root/current/launch/run.sh" "$mode"
