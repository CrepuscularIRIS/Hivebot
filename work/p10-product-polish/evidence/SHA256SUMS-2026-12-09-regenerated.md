# 证据目录 SHA256SUMS 的重新生成记录（2026-12-09，第 24 轮）

`work/p10-product-polish/evidence/` 下每个证据目录都有一份 `SHA256SUMS`，在本目录里 `sha256sum -c SHA256SUMS` 应当全部通过。2026-12-09 加了单测（`scripts/tests/evidence_checksums_test.py`：路径必须相对、在本目录校验通过、没有漏登记的文件）一查，21 份里有 9 份不准，按下表重新生成。其余 12 份一直是对的。

| 目录 | 原来哪里不对 | 原因 | 这次 |
|---|---|---|---|
| `m10-auto-update-trap-2026-12-09` | 清单里是绝对路径（`/tmp/bot-wt/r24/…`），合并后 7 条都打不开 | 生成清单时用了 worktree 的绝对路径；入库前的「7 条全过」是在 worktree 里跑的 | 改成相对路径；7 个文件的摘要没变 |
| `m1-clean-install-2026-12-09` | `scripts/ac1-lib.sh` 校验不过 | 第 21 轮判据迁移改了这个脚本（cb6fb250），清单没跟着更新 | 21 条 |
| `m1-main-path-2026-12-09` | `scripts/main-path-walk.sh` 校验不过 | 同上 | 14 条 |
| `m1-version-gate-2026-12-08` | `scripts/version-gate-check.sh` 校验不过 | 同上 | 16 条 |
| `m3-crash-recovery-2026-12-08` | `scripts/crash-recovery-check.sh`、`scripts/gui-up.sh` 校验不过 | 同上 | 34 条 |
| `m2-idle-look-2026-12-08` | 漏登记 `scripts/gui-up.sh`、`scripts/close-browser.mjs`（指向 m3-crash-recovery 的符号链接） | 第 12 轮（3ae6bfbc）加的，清单没更新 | 33 条（符号链接按它指向的文件算） |
| `m3-a4-flake-2026-12-08` | 清单里的 `runs/hunt.log` 不存在 | 生成清单时目录里有一份没入库的本地日志（证据目录不留 `*.log`） | 28 条 |
| `m3-soak-20-2026-12-08` | 清单里的 `soak.log` 不存在 | 同上 | 16 条 |
| `m3-startup-convergence-2026-12-08` | 漏登记 `README.md` | README 是清单生成之后才加的（130eae3b） | 23 条 |

新旧清单逐个比过：除上表列出的文件外，没有别的内容变化。旧的清单在 git 历史里（提交 51cbbea7 及之前）。

记在 `docs/product/AI-HALLUCINATION-LOG.md` 的 H-57、H-58。