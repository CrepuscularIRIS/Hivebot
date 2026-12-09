#!/usr/bin/env python3
"""soak 的作者判据：每个 soak-<i>.txt 都是 worker 会话里写的，Chief 没有自己动手（2026-12-08 第 10 轮）。

复用 scripts/fresh_boot_evidence.py 的读盘与落盘谓词：_writes_marker() 按模块变量 WS_MARKERS 匹配写入目标，
这里把标记换成 soak-，于是它只认「把内容写到 soak-N.txt」的调用（write/edit 看路径参数，bash/pwsh 只看重定向和 tee 的目标）。
用法：soak-authorship.py <fresh home> <单元数>
退出码：0 = 每个文件都有 worker 写过、Chief 没写；1 = 有文件找不到作者，或 Chief 自己写了。
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("HIVEBOT_REPO") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import fresh_boot_evidence as f  # noqa: E402

f.WS_MARKERS = ("soak-",)


def main(argv):
    fresh, need = argv[1], set(range(1, int(argv[2]) + 1))
    sessions, main_ids = f.load_evidence(fresh)
    by_worker, by_chief = {}, {}
    for key, evs in sessions.items():
        is_main = f._is_main_session(key, main_ids)
        for ev in evs:
            if ev.get("type") != "tool/call" or not f._writes_marker(ev):
                continue
            args = json.dumps(ev.get("data", {}).get("arguments", ""), ensure_ascii=False)
            for n in re.findall(r"soak-(\d+)\.txt", args):
                n = int(n)
                if n not in need:
                    continue
                target = by_chief if is_main else by_worker
                target[n] = target.get(n, 0) + 1
    no_author = sorted(need - set(by_worker))
    print("worker-wrote: {} files".format(len(by_worker)))
    print("chief-wrote: {}".format(sorted(by_chief)) if by_chief else "chief-wrote: none")
    print("no-author: {}".format(no_author) if no_author else "no-author: none")
    if not main_ids:
        print("FAIL: 主 bot 身份没解析到，判不了")
        return 1
    if by_chief:
        print("FAIL: Chief 自己写了结果文件: {}".format(sorted(by_chief)))
        return 1
    if no_author:
        print("FAIL: 这些结果文件在会话记录里找不到写入者: {}".format(no_author))
        return 1
    print("AUTHORSHIP: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
