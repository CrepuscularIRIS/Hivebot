#!/bin/bash
# Inputs are an unpacked Hivebot kit and a disposable build directory on ext4.
set -euo pipefail
umask 077
kit=$(cd "$(dirname "$0")/../.." && pwd)
adapter="$kit/integrations/rakazo"
win="$kit/integrations/windows"
cd "$1"
file=DS-Bot-0.4.15-linux-amd64.deb
digest=f491f52119960e719da7f2721decb9ef169a64b684504bde5f4ad152b6224828
if [[ -f "$kit/$file" ]]; then
  cp "$kit/$file" "$file"
else
  curl -fLS --retry 3 --proto '=https' --proto-redir '=https' \
    "https://github.com/Fei-Craft/DS-Bot/releases/download/v0.4.15/$file" -o "$file"
fi
echo "$digest  $file" | sha256sum -c -
dpkg-deb -x "$file" deb
bases=(deb/opt/*/dsbot)
[[ ${#bases[@]} == 1 && -x ${bases[0]} ]] || { echo 'Unexpected DS-Bot desktop layout'; exit 1; }
base=$(dirname "$(realpath "${bases[0]}")")
# A user-extracted helper has no root owner. Electron must use its namespace sandbox.
if [[ -f "$base/chrome-sandbox" ]]; then mv "$base/chrome-sandbox" "$base/chrome-sandbox.unconfigured"; fi
git clone --depth=1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git source
npm install --prefix "$PWD/tools" --ignore-scripts --no-audit --no-fund --save-exact \
  node-linux-x64@24.24.0 npm@11.16.0
export PATH="$PWD/tools/node_modules/node-linux-x64/bin:$PWD/tools/node_modules/.bin:$PATH"
echo "33a44002e9325102d5c6b62ded489d780fa5de598991538bc3c83187718ce48f  $(command -v node)" | sha256sum -c -
DSBOT_APP="$base" node "$win/wish/dsbot/enable-flow.mjs"
python3 -B "$adapter/build.py" --engine03 source "$base" stage
python3 -B "$adapter/wish/prepare.py" --fresh "$base" stage "$win/wish" app
node "$adapter/wish/check-routes.mjs" "$PWD/app"
mkdir app/launch
cp "$adapter/wish/"{live.py,start.sh} "$win/"{keys.py,run.sh} app/launch/
cp "$win/wish/LICENSE" app/launch/Poteto-LICENSE
chmod 700 app/launch/{start,run}.sh
