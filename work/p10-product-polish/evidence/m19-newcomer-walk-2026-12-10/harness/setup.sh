set -u
N=/tmp/r33-newcomer
chmod +x $N/bin/dt $N/bin/ui
mkdir -p $N/home $N/xdg; chmod 700 $N/xdg
umask 077; grep -E '^LITELLM_MASTER_KEY=' /home/lingxufeng/bot/app/ui/.env | head -n 1 | cut -d= -f2- | tr -d '\r"' > $N/key.txt; umask 022
echo "key file: $(stat -c '%a %s bytes' $N/key.txt)"
rm -rf $N/smoke-home $N/smoke-xdg $N/smoke-app.out $N/smoke-shot1.png $N/smoke.sh $N/env-check.sh
echo '--- clean terminal check'; dt 'echo HOME=$HOME PATH=$PATH DISPLAY=$DISPLAY PWD=$PWD; command -v node pnpm git curl python3 sha256sum | tr "\n" " "; echo; command -v dt ui | tr "\n" " "; echo' | cut -c1-300
echo '--- release url'; curl -sIL -m 15 https://github.com/Fei-Craft/DS-Bot/releases/download/v0.4.7/DS-Bot-0.4.7-linux-x86_64.AppImage | grep -i '^HTTP\|^content-length' | tr '\n' ' '; echo
echo '--- xvfb'; pgrep -a -x Xvfb | cut -c1-80
ls -la $N | cut -c1-100
