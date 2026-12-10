#!/usr/bin/env python3
"""第 33 轮（真新手照文档走，证据 m19）：新用户照着现在的文档会走错的几处，钉住改好之后的写法。

每条都对应 newcomer-1 报告里的一个卡点：教程第 1 步的顺序（卡点 2）、「New…」在哪（卡点 1）、
健康检查在桌面安装上的输出（卡点 3）、更新框和自动更新（卡点 8）、「142 秒」含不含下载（卡点 10）、
model-check 的一句输出少空格（卡点 7）。
"""
import http.server
import os
import re
import subprocess
import threading
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TUTORIAL = REPO / "scripts" / "dsbot-provision" / "README.md"
DEMO = REPO / "docs" / "product" / "DEMO-SCRIPT.md"
FENCE = chr(96) * 3


def text(rel):
    return (REPO / rel).read_text(encoding="utf-8")


def code_blocks(s):
    return re.findall(FENCE + r"sh\n(.*?)" + FENCE, s, flags=re.S)


def test_the_tutorial_turns_off_auto_updates_before_the_first_launch_in_its_own_code_block():
    """教程第 1 步的第一个代码块里，关自动更新要排在首启命令前面（只看教程、从上往下做的人也先关）。"""
    s = text("scripts/dsbot-provision/README.md")
    step1 = s[s.index("### 1. 首启 DS-Bot 一次") : s.index("### 2. ")]
    first = code_blocks(step1)[0]
    off = first.find("auto-update.sh off")
    launch = first.find('"$APPIMAGE"')
    assert off >= 0, "第 1 步的第一个代码块里没有 auto-update.sh off"
    assert launch >= 0 and off < launch, "关自动更新要写在首启命令前面"


def test_the_docs_put_the_new_button_where_the_interface_renders_it():
    """0.4.7 的「New…」是侧栏顶部的圆形图标按钮（只有悬停提示），不在侧栏底部。"""
    for rel in ("scripts/dsbot-provision/README.md", "docs/product/DEMO-SCRIPT.md"):
        s = text(rel)
        assert "侧栏底部 **New…**" not in s, rel
        # 「顶部」两个字可能带着 Markdown 的加粗星号
        assert re.search(r"侧栏\*{0,2}顶部[^\n]{0,60}New…", s), rel


def test_the_tutorial_describes_the_health_check_output_of_a_desktop_install():
    """桌面安装拿不到 token：面板那一步跳过、没有 [5/5 权限] 行、末行带「绑定一致性未核对」。"""
    s = text("scripts/dsbot-provision/README.md")
    i = s.index("DS-Bot 运行中执行，期望最后一行")
    para = s[i : s.index("\n\n", i)]
    assert "拿不到 token" in para
    assert "[3/4 面板] 跳过" in para and "绑定一致性未核对" in para
    assert "[5/5 权限]" not in para


def test_every_mention_of_the_047_update_dialog_says_it_stays_away_when_auto_updates_are_off():
    s = text("scripts/dsbot-provision/README.md")
    lines = [
        ln
        for ln in s.splitlines()
        if "is out" in ln and ("每次启动" in ln or "This version can't update itself" in ln)
    ]
    assert len(lines) >= 2
    for ln in lines:
        assert "自动更新" in ln, ln[:60]


def test_the_timed_walk_says_it_excludes_the_download():
    s = text("scripts/dsbot-provision/README.md")
    lines = [ln for ln in s.splitlines() if "142 秒" in ln]
    assert lines
    for ln in lines:
        assert "不含下载" in ln, ln[:60]


class _Gateway(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.headers.get("Authorization") == "Bearer good-key":
            body = b'{"data":[{"id":"m1"}]}'
            self.send_response(200)
        else:
            body = b"{}"
            self.send_response(401)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def test_model_check_names_the_key_source_with_a_space(tmp_path):
    """key 存在 DS-Bot 设置里时，那行输出是「用的是 DS-Bot 设置里存的那条」（原来少一个空格）。"""
    home = tmp_path / "home"
    cred = home / ".ds-bot" / ".credentials.yaml"
    cred.parent.mkdir(parents=True)
    cred.write_text("refs: { DSH_LITELLM_API_KEY: good-key }\n", encoding="utf-8")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Gateway)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        env = {k: v for k, v in os.environ.items() if k != "DSH_LITELLM_API_KEY"}
        p = subprocess.run(
            [
                "bash",
                str(REPO / "scripts" / "model-check.sh"),
                "--base-url",
                "http://127.0.0.1:%d/v1" % srv.server_address[1],
                "--model",
                "m1",
                "--no-chat",
            ],
            env=dict(env, DSBOT_HOME=str(home)),
            capture_output=True,
            text=True,
            timeout=60,
        )
    finally:
        srv.shutdown()
        srv.server_close()
    out = p.stdout
    assert p.returncode == 0, out + p.stderr
    line = [ln for ln in out.splitlines() if ln.startswith("[2/3 key]") and "用的是" in ln]
    assert len(line) == 1, out
    assert re.search(r"用的是 DS-Bot 设置里存的那条", line[0]), line[0]
    assert "good-key" not in out + p.stderr
