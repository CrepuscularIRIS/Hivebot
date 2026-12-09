set -u
export HIVEBOT_REPO=/tmp/bot-wt/r25
W=$HIVEBOT_REPO; G=$W/work/p10-product-polish/evidence/m9-first-run-2026-12-09/scripts/gh.mjs; MP=$W/work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/mp-hands.mjs; P=$W/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts
CDP=9447; S=/tmp/r25/k052
echo '--- 0.4.7 的界面包：Profile updated 出现在哪个组件、什么条件下显示（节选）'
U7=/tmp/bot-demo-047/squashfs-root/resources/app/ui/dist/assets; U9=/tmp/bot-demo-049/squashfs-root/resources/app/ui/dist/assets
for v in 7 9; do eval U=\$U$v; echo "== 0.4$v"; grep -ohE '.{260}Profile updated.{200}' \$U/*.js | head -n 2 | cut -c1-520; done
echo '--- 探针 newbot 的做法（节选）'; grep -n 'Instructions\|duty\|Profile updated\|quietMs' $MP | cut -c1-230 | head -n 14