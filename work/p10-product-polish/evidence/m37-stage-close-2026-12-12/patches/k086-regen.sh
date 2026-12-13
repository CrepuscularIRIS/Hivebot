#!/usr/bin/env bash
# K-086（第 45 轮）：五个经各自的 mk 脚本重出的页现在还重得出一样；六个改过的页的清单是准的；
# 清单重出的方法先在没动过的 m31 上验（重出来要和原来的一样）。只读：mk 脚本不带 --write，m31 的清单重出到临时文件里比，不动它。
# 要 /tmp/r39-run、/tmp/r42-run、/tmp/r43-run 在（这五页的原件在那下面；它们是规矩之前写的页，没有回退）；
# 那五份生成脚本还要读 /tmp/r39-review3、/tmp/r38-run、/tmp/r41-run（m37 的 3b 节，只读审查 review46-1 的 B2）。
# 用法：k086-regen.sh <检出>      检出里有没提交的改动也行（提交之前在施工的检出里跑）；这个脚本自己不改检出。
set -u
R="$1"; E="$R/work/p10-product-polish/evidence"; cd "$R" || exit 2
ok=1
BEFORE="$(git status --porcelain)"      # 这个脚本不改检出：跑完和跑之前的改动清单比
for p in m29-post-merge-72-2026-12-12/patches/mk29.py m30-clone-failure-2026-12-12/patches/mk30.py m32-post-merge-75-2026-12-12/patches/mk32.py \
         m33-post-merge-76-2026-12-12/patches/mk33.py m34-k083-2026-12-12/patches/mk34.py; do
  out=$(timeout 180 python3 -B "$E/$p" . 2>&1 | tail -n 1)
  echo "$(basename "$p") 只比对：$out"
  case "$out" in "这一页和重出来的一样（"*) ;; *) ok=0 ;; esac
done
for d in m20-newcomer-walk-2-2026-12-10 m29-post-merge-72-2026-12-12 m30-clone-failure-2026-12-12 m32-post-merge-75-2026-12-12 \
         m33-post-merge-76-2026-12-12 m34-k083-2026-12-12; do
  if (cd "$E/$d" && sha256sum -c --quiet SHA256SUMS); then echo "$d 清单校验：rc=0"; else echo "$d 清单校验：rc=1"; ok=0; fi
done
S=$(mktemp /tmp/k086-sums.XXXXXX)
python3 - "$E/m31-post-merge-74-2026-12-12" "$S" <<'PYEOF'
import hashlib, os, sys
d, out = sys.argv[1], []
for root, _, files in os.walk(d):
    for f in files:
        p = os.path.join(root, f)
        if f == "SHA256SUMS" or "__pycache__" in root or f.endswith(".pyc"):
            continue
        out.append("%s  ./%s" % (hashlib.sha256(open(p, "rb").read()).hexdigest(), os.path.normpath(os.path.relpath(p, d))))
out.sort(key=lambda l: l.split("  ./", 1)[1])
open(sys.argv[2], "w", encoding="utf-8").write("\n".join(out) + "\n")
PYEOF
if cmp -s "$S" "$E/m31-post-merge-74-2026-12-12/SHA256SUMS"; then echo "m31 的清单用同一个方法重出来：一样"; else echo "m31 的清单用同一个方法重出来：不一样"; ok=0; fi
rm -f "$S"
if [ "$(git status --porcelain)" = "$BEFORE" ]; then echo "这个脚本没有改动检出"; else echo "这个脚本改动了检出"; git status --porcelain; ok=0; fi
if [ "$ok" = 1 ]; then echo "REGEN RESULT: PASS"; else echo "REGEN RESULT: FAIL"; fi
[ "$ok" = 1 ]
