#!/usr/bin/env python3
"""从作者会话记录里解出来的 b56 块（/tmp/r43-run/decompress-b56.txt）里摘出「Unterminated template」那一次失败：送出去的那一次、报的错、
紧接着作者的一段、重送的那一次和它的输出，以及前后最近的时刻标签（H-265 的「何时」靠它核的）。只读那个文件，写 tpl-failure-b56.txt。
用法：extract-tpl-failure.py"""
import io, os, re, sys
assert ("用法：" + os.path.basename(__file__)) in __doc__, ("用法行里的脚本名和文件对不上", os.path.basename(__file__))
SRC = "/tmp/r43-run/decompress-b56.txt"; DST = "/tmp/r43-run/tpl-failure-b56.txt"
s = io.open(SRC, encoding="utf-8").read(); NL = chr(10)
ERR = "Error: code run failed (exception): Unterminated template"
assert s.count(ERR) == 1, s.count(ERR)
p = s.index(ERR)
HEAD = re.compile(r"\[(?:tool|assistant|user)[^\]]{0,40}\]")
H = [(m.start(), m.end(), m.group(0)) for m in HEAD.finditer(s)]
i = max(k for k, h in enumerate(H) if h[1] <= p)          # 报错那一段的头
assert H[i][2] == "[tool • run_code]" and s[H[i][1]:H[i][1] + 1] == NL, (H[i][2], s[H[i][1]:H[i][1] + 5])
assert H[i - 1][2] == "[assistant • run_code]" and H[i + 1][2] == "[assistant]" and H[i + 2][2] == "[assistant • run_code]" and H[i + 3][2] == "[tool • run_code]", [h[2] for h in H[i - 1:i + 4]]
def call_desc(k):
    b = s[H[k][1]:H[k + 1][0]]
    m = re.search(r'"description":"([^"]*)"', b); assert m, b[:80]
    return m.group(1)
def block(k):      # 第 k 段的正文（头那一行之后到下一段之前），去掉首尾空行
    return s[H[k][1]:H[k + 1][0]].strip(NL)
BAD = call_desc(i - 1)
assert BAD == "Apply sixth-commit changes to page builder", BAD
KIND = [h[2] for h in H[i:i + 7]]
assert KIND == ["[tool • run_code]", "[assistant]", "[assistant • run_code]", "[tool • run_code]", "[assistant]", "[assistant • run_code]", "[tool • run_code]"], KIND
assert call_desc(i + 2) == "Apply sixth-commit page builder edits (part 1)" and call_desc(i + 5) == "Apply sixth-commit page builder edits (part 2)", (call_desc(i + 2), call_desc(i + 5))
RES = block(i); assert RES.startswith(ERR), RES[:80]
assert "Unterminated template" in block(i + 1) and "|" not in block(i + 1) and "|" not in block(i + 4), block(i + 1)[:60]
assert block(i + 3).replace(NL, " ").startswith("mk34 第一段改好，共 5 处") and block(i + 6).replace(NL, " ").startswith("mk34 第二段改好，共 7 处 mk34 语法 OK"), (block(i + 3)[:40], block(i + 6)[:40])
TAG = re.compile(r'time="(2026-12-12 \d\d:\d\d:\d\d)"')
tags = [(m.start(), m.group(1)) for m in TAG.finditer(s)]
before = [t for pos, t in tags if pos < p][-1]; after = [t for pos, t in tags if pos > p][0]
assert before == "2026-12-12 14:08:36" and after == "2026-12-12 14:18:43", (before, after)
others = [o for o in re.findall(r"Error: code run failed \([^)]*\): ([A-Za-z]+)", s) if o != "Unterminated"]      # 这一块里别的报错（只取异常的名字）
first_tag, last_tag = tags[0][1], tags[-1][1]
L = ["作者会话记录里的一次失败（摘录）",
     "来源：" + SRC + "——作者自己的会话记录里解出来的 b56 块（覆盖 " + first_tag + " 到 " + last_tag + "，" + str(len(s.encode("utf-8"))) + " 字节）；原件没有入库。",
     "摘法：patches/extract-tpl-failure.py（第一次出现「Unterminated template」的那一段报错，加上它前后紧挨着的几段；说明那一项之外的代码不收）。",
     "这一段前后最近的时刻标签：前 " + before + "，后 " + after + "（标签是消息的收录时刻；第六个提交是 14:19:58，PR #77 合并是 14:21:10）。",
     "这一块里「Unterminated template」的失败一共 " + str(s.count(ERR)) + " 次" + ("；另外的报错只有 " + "、".join(others) + "（和这件事无关）" if others else "") + "。",
     "",
     "[assistant • run_code]（送出去的那一次；只留说明这一项）",
     '"description":"' + BAD + '"',
     "",
     "[tool • run_code]（送出去之后立刻报的错）",
     RES,
     "",
     "[assistant]（紧接着作者的一段，原文照录）",
     block(i + 1),
     "",
     ]
for k in range(i + 2, i + 7, 3):      # 重送的那两次：说明那一项、紧跟着作者的一段、那一次的输出
    L += ["[assistant • run_code]（重送的那一次；只留说明这一项）",
          '"description":"' + call_desc(k) + '"',
          "",
          "[tool • run_code]（那一次的输出）",
          block(k + 1),
          ""]
    if k + 2 < i + 6:
        L += ["[assistant]（紧接着作者的一段，原文照录）", block(k + 2), ""]
io.open(DST, "w", encoding="utf-8").write(NL.join(L))
print("摘录写了：" + DST + "，" + str(len(L)) + " 行；前 " + before[-8:] + "，后 " + after[-8:] + "；这一块里报错 " + str(s.count(ERR) + len(others)) + " 次")
