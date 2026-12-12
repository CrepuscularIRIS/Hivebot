#!/usr/bin/env python3
"""把第一遍回测的收尾重放一遍：按入库的两份驱动（patches/post-merge-77-first.sh、patches/post-merge-77.sh）和当时的两条改动命令，
回答 first/driver.out 第 9 行那一句（command not found）是怎么出来的。只读审查（review44-1）的 N1 说按这两份重放出不来，这个脚本是作者的答复。
做法：把驱动里会动真文件的每一行换成等长的空操作（每一行的字节数不变，所以读出位置和当时一样是 3792），收尾那几行留着；
第 43 行（调用 accept-run.sh 的那一行）换成假的：第一次等 2 秒、退出码 0，第二次立刻以退出码 2 被拒（照 accept-run.sh 拒第二次调用的样子）。
收尾几行里带路径的几个变量指向一个临时目录；补长度的空格都补在行首（不进输出）。
趁第 43 行在跑的时候改脚本，三种情形各跑一遍：
  A 原地重写成「中间那一版」：头注释里带着笔误 a8f2bca，比入库的第二版少 1 个字节——当时是先 cp -p 另存第一版，再用 Python 的 open(..., "w") 写回同一个文件；
  B 原地重写成入库的第二版（笔误已经补成 a8f2b8ca）；
  C 写好第二版再 mv 盖上来（换文件）。
当时的第二条命令是 sed -i 补笔误：sed -i 是换文件，正在跑的 bash 手里还是 A 那一版。
用法：exp-rewrite-driver.py <第一版驱动> <第二版驱动> <输出文件>"""
import io, os, subprocess, sys, tempfile, time
A, B_, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
v1, v2 = io.open(A, encoding="utf-8").read(), io.open(B_, encoding="utf-8").read()
def nb(s): return len(s.encode("utf-8"))
def one(ls, pre):
    x = [l for l in ls if l.startswith(pre)]; assert len(x) == 1, (pre, len(x)); return x[0]
# 1) 当时的第一条命令里的三处替换（原样；新写的头注释里带着笔误 a8f2bca）
E = [
 ('#   全量 pytest、model_check、三个文档守卫、入库的核对脚本 verify-r35.sh、m1 到 m34 的清单；最后按新人走的路把入库的验收清单整遍重跑一遍（m2 的判据脚本在这一笔里改了）。',
  '#   全量 pytest、model_check、三个文档守卫、入库的核对脚本 verify-r36.sh、m1 到 m34 的清单；最后按新人走的路把入库的验收清单整遍重跑一遍（m2 的判据脚本在这一笔里改了）。\n'
  '#   第一版（post-merge-77-first.sh，14:21 起跑的那一遍用的）调的是 verify-r35.sh——那是第五个提交的核对脚本，只适用于 a8f2bca；在合并提交上它比的是 133 行 51 个文件，对不上，整遍的裁决是 FAIL。\n'
  '#   第五、六个提交把核对脚本换成 verify-r36.sh 之后驱动没有跟着改，是作者的错（幻觉日志 H-266）；这一版只改了这一处。'),
 ('bash $M34/patches/verify-r35.sh . "$RUN/verify"; echo "verify-r35 rc=$?"; }', 'bash $M34/patches/verify-r36.sh . "$RUN/verify"; echo "verify-r36 rc=$?"; }'),
 ('[ "$VRC" = "verify-r35 rc=0" ]', '[ "$VRC" = "verify-r36 rc=0" ]'),
]
v2a = v1
for o, n in E:
    assert v2a.count(o) == 1, o[:30]; v2a = v2a.replace(o, n)
assert v2 == v2a.replace("a8f2bca", "a8f2b8ca") and v2.count("a8f2b8ca") == 1, "入库的第二版不只是补了笔误"
X = nb(v1[:v1.index("\n", v1.index("ACCEPT_CLONE_URL=")) + 1])            # 第 43 行之后的读出位置（字节）
assert X == 3792 and v2a.encode("utf-8")[X:].startswith(b' "$VRC"') and v2.encode("utf-8")[X:].startswith(b'[ "$VRC"'), X
# 2) 把会动真文件的行换成等长的空操作
D = tempfile.mkdtemp(prefix="rwd", dir="/tmp"); os.makedirs(D + "/out")
V1L = v1.split("\n")
def pad(new, old):                       # new 前面补空格到和 old 一样长（按字节）；补在行首，不进输出
    n = nb(new); assert n <= nb(old), (new, n, nb(old)); return " " * (nb(old) - n) + new
R = {}
def rule(old, new):
    assert old + "\n" in v1 and old not in R, old[:40]; R[old] = pad(new, old)
try:
    rule('M="$1"; RUN=/tmp/r43-run/postmerge77; mkdir -p "$RUN"', 'M="$1"; RUN=' + D + '/out; mkdir -p "$RUN"')
    rule('cd /home/lingxufeng/bot || exit 2', 'cd ' + D + ' || exit 2')
    rule('W=/tmp/bot-wt/r42pm77', 'W=' + D + '/w')
    rule('git worktree remove --force "$W" 2>/dev/null', 'mkdir -p "$W"')
    for l in ('git worktree add --detach "$W" "$M" > /dev/null 2>&1 || { echo "开不出干净检出" >&2; exit 2; }',
              '[ "$(git -C "$W" rev-parse --short=8 HEAD)" = "$M" ] || { echo "检出不在 $M 上" >&2; exit 2; }',
              '[ -z "$(git -C "$W" status --porcelain)" ] || { echo "检出不干净" >&2; exit 2; }',
              '[ -z "$(git status --porcelain)" ] || OK=0'):
        rule(l, ':')
    rule(one(V1L, 'echo "scripts/ app/'), 'PRC="pytest rc=0"; MRC="model_check rc=0"; GRC="guards rc=0"; VRC="verify-r35 rc=1"; OK=1; ARC=0; SRC=11')      # 打印改动统计的那一行：换成收尾要用到的变量（VRC 是第一版核对脚本留下的那一行）
    a0 = [i for i, l in enumerate(V1L) if l.startswith('{ echo "# 合并提交')][0]; a1 = V1L.index("OK=1")
    for l in V1L[a0:a1 + 1]:                                                            # 从第一段跑测试的括号组到 OK=1：跑测试的那些段和三个汇总行
        if l: rule(l, ':')
    L43 = one(V1L, "ACCEPT_CLONE_URL="); assert V1L.index(L43) == 42 and L43.endswith("; ARC=$?")
    R[L43] = pad('if [ -e "$RUN/r" ]; then (exit 2); else touch "$RUN/r"; sleep 2; fi', L43[:-len("; ARC=$?")]) + "; ARC=$?"
    L44 = one(V1L, 'echo "验收清单：rc=$ARC'); R[L44] = pad('echo "验收清单：rc=$ARC"', L44)
    rule('[ "$ARC" = 0 ] && [ -z "$(git status --porcelain)" ] || OK=0', '[ "$ARC" = 0 ] || OK=0')
    L46 = [l for l in V1L if l.startswith('echo "检出是否干净：[')][-1]                 # 同样文字有两行（第 37 行在换掉的范围内、第 46 行留着），取后面那一行
    R46 = pad('echo "检出是否干净 负载 $(L) $(date +%T)"', L46)                         # 去掉里面的 git status（临时目录不是仓库），长度不变
    def neut(text, k46):                                                               # k46：保留下标在那里的那一行（按文字分不出两行）
        ls = text.split("\n"); out = [R46 if i == k46 else R.get(l, l) for i, l in enumerate(ls)]
        t = "\n".join(out); assert nb(t) == nb(text), (nb(t), nb(text)); return t
    t1, t2a, t2 = neut(v1, 45), neut(v2a, 47), neut(v2, 47)
    def case(name, newtext, how):
        S = D + "/a.sh"
        if os.path.exists(D + "/out/r"): os.remove(D + "/out/r")
        io.open(S, "w", encoding="utf-8").write(t1)
        p = subprocess.Popen(["bash", S, "x"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        time.sleep(0.5); i0 = os.stat(S).st_ino
        if how == "inplace": io.open(S, "w", encoding="utf-8").write(newtext)
        else:
            io.open(S + ".new", "w", encoding="utf-8").write(newtext); os.replace(S + ".new", S)
        out, _ = p.communicate()
        return name, p.returncode, out.decode("utf-8"), (i0, os.stat(S).st_ino)
    res = [case("A", t2a, "inplace"), case("B", t2, "inplace"), case("C", t2, "mv")]
    with io.open(OUT, "w", encoding="utf-8") as f:
        f.write("# 重放 %s：第一遍回测驱动的收尾。三种情形各跑一遍；每一行开头的「  |  」后面是脚本的输出原样。\n" % time.strftime("%F %T"))
        f.write("# 第一版 %d 字节；中间那一版（原地重写、带笔误 a8f2bca）%d 字节；入库的第二版 %d 字节（= 中间那一版把笔误补成 a8f2b8ca）。第 43 行之后的读出位置 %d。\n" % (nb(v1), nb(v2a), nb(v2), X))
        f.write("# 从读出位置起，中间那一版里是 %r；入库的第二版里是 %r。\n" % (v2a.encode("utf-8")[X:X + 14].decode("utf-8"), v2.encode("utf-8")[X:X + 14].decode("utf-8")))
        for name, rc, out, ino in res:
            f.write("## 情形 %s（inode 改前 %d、改后 %d）；脚本自己的退出码 %d\n" % (name, ino[0], ino[1], rc))
            for l in out.rstrip("\n").split("\n"): f.write("  |  " + l + "\n")
        f.write("# 读法：情形 A 的六行和 first/driver.out 第 8 到 13 行一一对应（第 9 行「line 44: verify-r35 rc=1: command not found」就在这里出来）；\n")
        f.write("#   情形 B 少了那一句报错（读出位置落在 [ 上，那一整行被悄悄执行）；情形 C 收尾只有一遍、rc=0——换文件不受影响。\n")
        f.write("#   情形 C 的裁决仍是 FAIL，是因为 VRC 的值照第一遍的（verify-r35 rc=1，原因一），和读乱无关。\n")
    print(io.open(OUT, encoding="utf-8").read())
finally:
    for f in os.listdir(D):
        fp = D + "/" + f
        if os.path.isdir(fp):
            for g in os.listdir(fp): os.remove(fp + "/" + g)
            os.rmdir(fp)
        else: os.remove(fp)
    os.rmdir(D)
