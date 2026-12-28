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
ARCHIVED_README = "work/p10-product-polish/README-0.4.7.md"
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
    """0.4.7 的「New…」是圆形图标按钮（只有悬停提示）：侧栏展开时在顶部的工具条上，收成窄条时在窄条底部。"""
    for rel in ("scripts/dsbot-provision/README.md", "docs/product/DEMO-SCRIPT.md"):
        s = text(rel)
        assert "侧栏底部 **New…**" not in s, rel
        # 「顶部」两个字可能带着 Markdown 的加粗星号
        assert re.search(r"侧栏\*{0,2}顶部[^\n]{0,60}New…", s), rel
        assert "它不在侧栏底部" not in s, rel
    t = text("scripts/dsbot-provision/README.md")
    assert "窄条底部的图标里" in t and "窄条顶部" not in t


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
        assert "自动更新" in ln and "不弹" in ln, ln[:60]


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


def _both():
    return [text("scripts/dsbot-provision/README.md"), text("docs/product/DEMO-SCRIPT.md")]


def test_the_docs_say_the_name_box_holds_placeholder_text_not_a_preset_name():
    """名字框是空的、只有灰色的占位文字「New Bot」（0.4.7 留空也能建，create-bot-*.js）。"""
    for rel, s in zip(("scripts/dsbot-provision/README.md", "docs/product/DEMO-SCRIPT.md"), _both()):
        assert "占位文字「New Bot」" in s, rel
        assert "名字框预填" not in s, rel


def test_the_docs_explain_the_group_dialog():
    """建群对话框：第一个点进去的是群管理员；选完第一个成员才出现 Create group chat 按钮。"""
    for s in _both():
        assert "Choose the group admin" in s and "Make admin" in s
        assert "才会出现 **Create group chat** 按钮" in s
        assert re.search(r"先点进去的会成为群管理员|先点进去的是群管理员", s)
    t = text("scripts/dsbot-provision/README.md")
    assert "往下滚才看得到" in t and "直接按回车也能建" in t  # Create 按钮可能在首屏下面
    assert "Add DSH Agent" in t and "**Everyone**" in t  # 菜单里多出来的项要说一声


def test_the_docs_do_not_promise_the_waiting_for_your_answer_label():
    """那个标记只在成员用了「向用户提问」工具时才有；只是打一句话来问的没有。"""
    for s in _both():
        assert "用了「向用户提问」那个工具" in s and "只是打一句话来问" in s
        assert "Waiting for your answer" in s
        assert "侧栏标着「Waiting for your answer」；不用回答" not in s


def test_quitting_without_a_tray_is_done_by_process_id():
    """看不到托盘时：先用不会匹配到自己的 pgrep 看清主进程，再按进程号结束；不再给 pkill。"""
    s = text("scripts/dsbot-provision/README.md")
    assert "pgrep -af 'squashfs-root/dsbo[t]'" in s and "kill -TERM <进程号>" in s
    assert "pkill -TERM" not in s
    assert "不带 `--type=` 的那一个才是主进程" in s  # pgrep 会列出好几个进程


def test_the_health_check_paragraph_quotes_the_lines_a_desktop_install_prints():
    s = text("scripts/dsbot-provision/README.md")
    i = s.index("DS-Bot 运行中执行，期望最后一行")
    para = s[i : s.index("\n\n", i)]
    after = s[s.index("\n\n", i) + 2 :]
    after = after[: after.index("\n\n")]
    for must in ("[4/4 SuperAgent]", "退出码 0", "[更新] Automatic updates 已关", "orchestrator=ready"):
        assert must in para, must
    assert "RESULT: 全链健康" in after and "不是出错" in after


def test_the_tutorial_says_how_long_the_newcomer_took_and_from_when():
    s = text("scripts/dsbot-provision/README.md")
    line = [ln for ln in s.splitlines() if "2026-12-10（第三次" in ln]
    assert len(line) == 1
    for must in ("从开始做算起", "10 分 43 秒", "14 分 20 秒", "17 分 42 秒", "记成 K-061"):
        assert must in line[0], must
    assert "从下载 AppImage 开始算" not in line[0]
    assert "约 140 MB" in s
    # 第二个新人提的：示例不把 key 写进命令行；「第 8 步」说明在本页后面；记账面板走完主路径多半是 0 条；
    # 解包会刷屏；给下载命令；开头的实测记录标明可以跳过
    assert 'DSH_LITELLM_API_KEY="<你的 key>"' not in s
    assert "read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY" in s
    assert "（在本页后面的第 8 步）" in s and "多半还是 0 条" in s
    # 只读审查 R1：这句就在 5b 的末尾，不能再写「下面的第 5b 步」
    assert "走完上面这四步，那里多半还是 0 条" in s and "走完下面的第 5b 步" not in s
    assert '--appimage-extract > /dev/null' in s
    assert "curl -L -o DS-Bot-0.4.7-linux-x86_64.AppImage" in s and "给维护者看的" in s
    assert "10 个卡点（11 条建议）" in line[0]
    pos = [line[0].index(x) for x in ("10 分 43 秒", "14 分 20 秒", "17 分 42 秒")]
    assert pos == sorted(pos), pos  # 装好 → 健康检查 → 主路径，用时递增
    for rel in ("docs/product/ACCEPTANCE.md", "work/p10-product-polish/PLAN.md"):
        rows = [ln for ln in text(rel).splitlines() if "17 分 42 秒" in ln]
        assert rows, rel
        for ln in rows:  # 别处转述这三个用时，起点也要写对
            assert "从开始" in ln and "从下载" not in ln, (rel, ln[:60])


def test_root_readme_routes_windows_users_to_the_matching_launcher_and_guide():
    s = text("README.md")
    for kit, launcher, guide in (
        ("Native", "Hivebot-Native.cmd", "windows-native"),
        ("Local", "Install-Hivebot.cmd", "windows-local"),
    ):
        package = f"downloads/Hivebot-Windows-{kit}.zip"
        tutorial = f"work/p10-product-polish/{guide}/START-HERE.md"
        assert any(all(item in row for item in (package, launcher, tutorial))
                   for row in s.splitlines() if row.startswith("|"))
        for path in (launcher, package, tutorial):
            assert (REPO / path).is_file(), path
    assert ARCHIVED_README in s
    assert "scripts/dsbot-provision/" not in s
    assert "DS-Bot-0.4.7" not in s


def test_archived_readme_keeps_the_newcomer_intro_and_separates_maintainer_links():
    s = text(ARCHIVED_README)
    assert "给第一次来的人" in s and "给维护者" in s
    assert "从开始做算起" in s and "3 分多钟" not in s
    assert "大约 15 分钟" in s and "约 3 分钟" in s


def test_the_publish_tree_readme_also_turns_auto_updates_off_before_the_first_launch():
    """旧课程存档与 scripts/publish-hivebot.sh 使用的 0.4.7 发布树都保留原版安全检查。"""
    for rel in (ARCHIVED_README, "docs-public/README.md"):
        s = text(rel)
        block = s[s.index("## 一键开始") :]
        block = code_blocks_any(block)[0]
        off = block.find("auto-update.sh off")
        assert off >= 0, rel
        assert off < block.find('"$APPIMAGE"'), rel
        step2 = [ln for ln in block.splitlines() if ln.lstrip().startswith("# ②")]  # ② 的给法是粘进设置，不是只给环境变量
        assert len(step2) == 1, rel
        assert "Settings" in step2[0] and "粘进去" in step2[0], (rel, step2[0][:80])
        assert "libfuse.so.2" in block and "排障表第一行" in block, rel  # 干净的 Ubuntu 24.04 直接运行必然失败，要就地指路
        assert "改用解包目录里的 AppRun 启动" in block and "解包后再跑" not in block, rel  # 再跑同一行还是同样的错，不能含糊
        assert "（再跑这一行还是同样的错）" in block, rel  # 复核的变异 C1：这半句也没人守
        assert "RESULT: SuperAgent 就绪（绑定一致性未核对）" in block, rel  # 末行的原文（带括号）
        assert "教程第 5b 步" in block, rel  # 装完还要走一遍主路径

def code_blocks_any(s):
    return re.findall(FENCE + r"(?:sh|bash)\n(.*?)" + FENCE, s, flags=re.S)


def block_after(s, marker):
    i = s.index(marker)
    return code_blocks_any(s[i:])[0]


def test_the_key_examples_stay_on_one_line_so_a_pasted_block_cannot_leak_the_key():
    """第二个新人提的第 1 条，加上只读审查和复核之后的粘贴实验（m20 的 reviews/paste-matrix.txt）：命令
    还没回车就把 key 粘进去，一行、两行都会把 key 留在命令行上、被当成命令执行；内容一个键一个键地送到
    终端时，两行还会让 read 把第二行当成 key。所以两处给 key 的示例都只许一行，旁边的说明要把顺序和原因写对。"""
    s = text("scripts/dsbot-provision/README.md")
    step8 = block_after(s, "### 8. ")
    method_b = block_after(s, "方法 B —— ")
    for block, head in (
        (step8, "read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY; scripts/model-check.sh"),
        (method_b, "read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY"),
    ):
        lines = [ln for ln in block.splitlines() if ln.strip()]
        assert len(lines) == 1, lines  # 只有一行：内容逐键到达时不会把第二行当成 key
        assert lines[0].startswith(head), lines[0][:80]
        assert not re.search(r"read -r(?!s)", block), block  # 去掉 -s 会回显
        assert not re.search(r"DSH_LITELLM_API_KEY=\S", block), block  # 别的把 key 写进命令行的写法
    assert "key 不进 shell 历史" in step8
    # 复核 M1、M3：围着示例的说明要写对原因（漏 key 是因为没回车就粘 key，不是因为两行），这些句子也要守住
    s8 = s[s.index("### 8. "):]
    note8 = s8[s8.index("不要拆成两行"):]
    note8 = note8[: note8.index("\n\n")]
    for must in ("命令还没回车就把 key 粘进去", "一行、两行都一样", "一个键一个键地送到终端", "进 shell 历史", "bash 5.2.21",
                 "别的终端和 bash 版本没有试"):  # 最后一眼的变异 D2：没试过的要写明没试
        assert must in note8, must
    para_b = s[s.index("方法 B —— "):]
    para_b = para_b[: para_b.index("\n\n")]
    for must in ("并**回车**，等光标换到下一行", "再粘 key、再回车", "回车后被当成命令执行", "顺序不能反", "一行、两行都一样", "进 shell 历史"):
        assert must in para_b, must
    assert "缺 FUSE 的机器改用解包目录里的 `AppRun`，见排障表第一行" in s  # 复核的变异 C8
    i = s.index(step8.splitlines()[0])
    assert s[:i].rstrip("\n").endswith("```bash"), s[max(0, i - 40):i]  # 复核的变异 C18：这一块的标记是 bash（read -s 不是 POSIX）
    for stale in ("整块粘两行时", "拆开的两行整块粘进来时", "整块粘贴也不会把 key 亮在屏幕上"):
        assert stale not in s, stale
    # 复核 M5：方法 A 仍把 key 写在命令行里，不能标「推荐」，要说明会进 shell 历史（K-062）
    method_a = [ln for ln in s.splitlines() if ln.startswith("方法 A —— ")]
    assert len(method_a) == 1 and "推荐" not in method_a[0] and "shell 历史" in method_a[0], method_a
    k062 = [ln for ln in text("docs/product/KNOWN-ISSUES.md").splitlines() if ln.startswith("| K-062 |")]
    assert len(k062) == 1 and "方法 A" in k062[0] and k062[0].count("shell 历史") == 2, k062  # 待办要落在清单上，不只落在日志里；两处各守各的（最后一眼的变异 D5）


def test_the_second_walk_is_pinned_by_its_numbers_and_its_unverified_steps():
    """第二个「新人」那一遍（证据 m20）新写的数和没验证到的事，别处转述时不能走样。"""
    rec = [ln for ln in text("scripts/dsbot-provision/README.md").splitlines() if "2026-12-10（第四次" in ln]
    assert len(rec) == 1
    for must in ("从开始做算", "14 分 49 秒", "26 分 08 秒", "约 8 分钟"):
        assert must in rec[0], must
    for must in ("排障表第一行", "AppRun"):  # 复核的变异 C3：没走成之后怎么启动，也要写
        assert must in rec[0], must
    assert "（插件只监听 Chief 自己的对话）" in text("scripts/dsbot-provision/README.md")  # 「记账 0 条是预期」的依据
    # 只读审查 R4：直接运行 AppImage 这条路这一遍没走成；作者之外走过两次
    assert "唯一没走成的命令是第 1 步 ① 的直接运行 AppImage" in rec[0]
    ac = text("docs/product/ACCEPTANCE.md")
    assert "作者之外只走过两次" in ac and "作者之外只走过这一次" not in ac
    assert "两个新人那两遍都是按进程号结束进程" in ac and "新人那一遍是按进程号" not in ac  # 最后一眼的变异 D12
    assert "（第 4、10 条只改了一部分）" in ac  # 最后一眼的变异 D10：「都改了」要说清有两处只改了一部分
    rn = text("docs-public/RELEASE-NOTES.md")
    rn_sec = rn[rn.index("## 2026-12-10 · 第二个没见过这个项目的人"):]  # 第 34 轮那一节（以后上面还会插进新的节，所以按标题找）
    rn_sec = rn_sec.split(chr(10) + "## ", 1)[0]
    assert "（有的只改了一部分）" in rn_sec  # 最后一眼的变异 D9
    plan = text("work/p10-product-polish/PLAN.md")
    assert "只有子代理走过两次" in plan and "只有子代理走过一次" not in plan
    ac = text("docs/product/ACCEPTANCE.md")
    row = [ln for ln in ac.splitlines() if ln.startswith("| AC-1 ") and "26 分 08 秒" in ln]
    assert len(row) == 1
    for must in ("14 分 49 秒", "26 分 08 秒", "没有验证到「在设置里粘 key」"):
        assert must in row[0], must
    para = [ln for ln in ac.splitlines() if "子代理 newcomer-2" in ln]
    assert len(para) == 1
    for must in ("26 分 08 秒", "没有验证到「在设置里粘 key」"):
        assert must in para[0], must
    rn = text("docs-public/RELEASE-NOTES.md").split("## 2026-12-10 · 第二个")[1]
    assert "14 分 49 秒" in rn.split("\n## ")[0] and "26 分 08 秒" in rn.split("\n## ")[0]
    # 复核 M1、M4：「没走成」的更正本身也要守住；新人走的是教程第 1 步的 ①，不是一键块
    for must in ("没走成", "直接运行 AppImage", "教程第 1 步 ①"):
        assert must in row[0], must
    assert "唯一没走成的命令是第 1 步 ① 的直接运行 AppImage" in para[0]
    top = text("docs-public/RELEASE-NOTES.md").split("## 2026-12-10 · 第二个")[1].split("\n## ")[0]
    assert "直接运行 AppImage" in top and ("没走成" in top or "没有走成" in top), top[:200]
    # 两句各守各的：删掉任何一句都要红（A69 存活过一次；复核的变异 C12）
    for must in ("唯一失败过的命令是教程第 1 步 ① 的直接运行 AppImage", "直接运行 AppImage 这条路这一遍也没有走成"):
        assert must in top, must
    for stale in ("整块粘贴也不会", "一键块 ① 直接运行"):
        assert stale not in top, stale
    for name in ("scripts/dsbot-provision/README.md", "docs/product/ACCEPTANCE.md", "work/LOG.md"):
        assert "一键块 ① 直接运行" not in text(name), name
    assert "它们读文档、点界面都靠工具" in ac
