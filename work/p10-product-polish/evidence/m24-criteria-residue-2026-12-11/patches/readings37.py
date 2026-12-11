#!/usr/bin/env python3
"""第 37 轮的重跑读数：从 soak.out / soak.json / demo.out 里取，文档里写的数都从这里来（不手抄）。"""
import json, re, statistics
from pathlib import Path

R = Path("/tmp/r37-run/rerun2")
soak = (R / "soak.out").read_text(encoding="utf-8", errors="replace")
demo = (R / "demo.out").read_text(encoding="utf-8", errors="replace")
driver = (R / "driver.out").read_text(encoding="utf-8")
data = json.loads(Path("/tmp/bot-r37-soak/soak-out/soak.json").read_text(encoding="utf-8"))
units = data["units_detail"]   # units 是个数（20），逐个的记录在 units_detail
normal = [u for u in units if u.get("kind") == "normal"]
inter = [u for u in units if u.get("kind") != "normal"]
file_s = sorted(float(u["fileMs"]) / 1000 for u in normal)
total_s = sorted(float(u["totalMs"]) / 1000 for u in normal)
out = {
    "n": len(units), "ok": sum(1 for u in units if u.get("ok")),
    "file_min": file_s[0], "file_max": file_s[-1], "file_med": statistics.median(file_s),
    "total_min": total_s[0], "total_max": total_s[-1], "total_med": statistics.median(total_s),
    "interrupted": re.findall(r"(正常退出|崩溃) （单元 (\d+)，worker 开工后 ([\d.]+) 秒）", soak),
    "resumed": re.findall(r"单元 (\d+)/20（(?:graceful-stop|crash)）：OK — 结果文件 ([\d.]+) 秒(.*)", soak),
    "keys": sorted(units[0].keys()),
}
for pat, name in ((r"总耗时 ([^；]+)；", "secs"), (r"正常单元耗时中位数 ([^（]+)（前 6 个 ([^，]+)，后 6 个 ([^）]+)）", "meds"),
                  (r"暖场：Chief ([\d.]+) 秒 回了 PONG", "warm")):
    m = re.findall(pat, soak)
    assert len(m) == 1, (pat, len(m))
    out[name] = m[0]
per = re.findall(r"TIMES \[(\d)\] 首启并退出=[\d.]+ 安装=[\d.]+ 选模型到开场=[\d.]+ 健康与模型检查=[\d.]+ 主路径=([\d.]+) 撤销=[\d.]+ 撤销后启动=[\d.]+ 这一遍合计=([\d.]+)", demo)
out["demo"] = per
out["demo_whole"] = re.findall(r"从开始到结束 ([\d.]+) 秒", demo)
out["load"] = re.findall(r"负载 ([\d.]+)", driver)
out["repo"] = re.findall(r"被测提交 (\w+)", driver)
for k, v in out.items():
    print(k, "=", v)
