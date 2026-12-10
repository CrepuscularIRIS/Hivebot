set -eu
N=/tmp/r34-newcomer
# 干净的 Ubuntu 桌面上没有 node / pnpm：这台机器的系统目录里碰巧有 node，用同名的小桩挡掉
mkdir -p $N/nobin
for c in node nodejs npm npx pnpm corepack yarn; do printf '#!/bin/sh\necho "%s: command not found" >&2\nexit 127\n' "$c" > $N/nobin/$c; chmod +x $N/nobin/$c; done
sed -i 's#PATH=/usr/bin:/bin:"$N/bin"#PATH="$N/nobin":/usr/bin:/bin:"$N/bin"#' $N/bin/dt
grep -c 'nobin' $N/bin/dt
