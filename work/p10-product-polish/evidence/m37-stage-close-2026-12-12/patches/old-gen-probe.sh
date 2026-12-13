#!/usr/bin/env bash
# K-086：规矩之前写的页（m23 到 m28）的 README 生成脚本，现在在干净检出里只比对跑一遍，看还跑不跑得起来。
# 第 45 轮。跑不起来的页，README 没法经脚本重出，缺的 /tmp 目录只记在文档守卫的 KNOWN_GAPS 表里。
# 用法：old-gen-probe.sh <检出>      只读（不带 --write）。
set -u
CO="$1"; E="$CO/work/p10-product-polish/evidence"
cd "$CO" || exit 2
for p in m23-post-merge-regression-2026-12-11/patches/mk23.py \
         m24-criteria-residue-2026-12-11/patches/mk24.py m24-criteria-residue-2026-12-11/patches/mk25.py \
         m25-post-merge-regression-2026-12-11/patches/mk25.py m25-post-merge-regression-2026-12-11/patches/mk25readme.py \
         m26-clone-source-2026-12-11/patches/mk26.py m26-clone-source-2026-12-11/patches/mk26readme.py \
         m27-post-merge-regression-2026-12-11/patches/mk27.py m27-post-merge-regression-2026-12-11/patches/mk27readme.py \
         m28-post-merge-71-2026-12-12/patches/mk28.py; do
  out=$(timeout 120 python3 -B "$E/$p" . 2>&1); rc=$?
  echo "$(basename "$p") rc=$rc | $(printf '%s\n' "$out" | tail -n 1 | cut -c1-170)"
done
echo "检出有没有被改动：[$(git status --porcelain -- "$E" | grep -v 'm20-\|m29-\|m30-\|m32-\|m33-\|m34-' | tr '\n' ' ')]"
