#!/usr/bin/env python3
'''复核者最后一眼的粘贴实验：bash 5.2.21 + 伪终端；每例单独的 HISTFILE（H-145）。KEY 是假值。'''
import os, pty, select, time, shutil, re
W = '/tmp/r34-review/paste4'; shutil.rmtree(W, ignore_errors=True)
os.makedirs(W + '/scripts')
open(W + '/scripts/model-check.sh', 'w').write('#!/usr/bin/env bash\nn=' + chr(36) + '{#DSH_LITELLM_API_KEY}\nif [ "' + chr(36) + 'DSH_LITELLM_API_KEY" = "scripts/model-check.sh" ]; then v=YES; else v=no; fi\necho "STUB model-check: key len=' + chr(36) + 'n key_is_the_second_line=' + chr(36) + 'v"\n')
os.chmod(W + '/scripts/model-check.sh', 0o755)
D = chr(36); B = chr(27) + '[200~'; E = chr(27) + '[201~'; NL = chr(10); CR = chr(13)
MON = chr(27) + '[?2004h'; MOFF = chr(27) + '[?2004l'
K = 'DSH_LITELLM_API_KEY'; KEY = 'DUMMY-KEY-abcdef0123456789'
S8 = 'read -rs ' + K + '; export ' + K + '; scripts/model-check.sh   # 整行粘进来、回车；光标停住（不回显）后再粘 key、回车：key 不进 shell 历史'
MB = 'read -rs ' + K + '; export ' + K
TWO = MB + NL + 'scripts/model-check.sh   # 拆成两行的旧写法（对照）'
SHOW = 'echo "AFTER=' + D + '{#' + K + '}"' + NL
on = lambda s: (B + s + E).encode(); raw = lambda s: s.encode(); ent = ('enter', CR.encode(), 0.8)
def show(): return ('show', raw(SHOW), 0.8)
def run(name, steps):
    hist = W + '/hist-' + name.split()[0]
    env = dict(TERM='xterm-256color', HISTFILE=hist, HISTSIZE='1000', HISTFILESIZE='1000')
    pid, fd = pty.fork()
    if pid == 0:
        os.environ.update(env); os.chdir(W); os.execvp('bash', ['bash', '--noprofile', '--norc', '-i'])
    out = b''
    def drain(t):
        nonlocal out
        end = time.time() + t
        while time.time() < end:
            r, _, _ = select.select([fd], [], [], 0.2)
            if r:
                try: out += os.read(fd, 65536)
                except OSError: return
    drain(0.8); marks = []
    for label, data, t in steps:
        marks.append((label, len(out))); os.write(fd, data); drain(t)
    marks.append(('end', len(out)))
    os.write(fd, b'exit\n')
    try: drain(0.6); os.close(fd)
    except OSError: pass
    os.waitpid(pid, 0)
    t = out.decode('utf-8', 'replace')
    stubs = re.findall(r'STUB model-check: key len=(\d+) key_is_the_second_line=(\w+)', t)
    nf = t.count('command not found'); nosuch = t.count('No such file')
    after = re.findall(r'AFTER=(\d+)', t)
    h = open(hist, errors='replace').read().splitlines() if os.path.exists(hist) else []
    leak = sum(1 for l in h if KEY in l); hc = sum(1 for l in h if 'read -rs' in l)
    # 在 read 等待的那一步里，bash 有没有把括号粘贴关掉（真实终端只在开着时才给粘贴内容加标记）
    seg = ''
    for (la, a), (lb, b) in zip(marks, marks[1:]):
        if la == 'enter':
            seg = t[a:b]; break
    tr = open(W + '/trace-' + name.split()[0] + '.txt', 'w')
    for (la, a), (lb, b) in zip(marks, marks[1:]):
        x = t[a:b].replace(MON, '<BP-ON>').replace(MOFF, '<BP-OFF>').replace(B, '<PASTE>').replace(E, '</PASTE>').replace(CR, '<CR>')
        tr.write('[' + la + '] ' + repr(x) + chr(10))
    tr.close()
    print('=== ' + name)
    print('   桩脚本的读数 ' + str(stubs) + '；command not found ' + str(nf) + ' 次；No such file ' + str(nosuch) + ' 次；AFTER=' + str(after))
    print('   历史文件 ' + str(len(h)) + ' 行，含 key 的 ' + str(leak) + ' 行，含 read -rs 的 ' + str(hc) + ' 行')
    for l in h: print('   历史: ' + (l if KEY not in l else l.replace(KEY, '<KEY>')))
    return t, seg
t, seg = run('P1 第 8 步单行·括号粘贴·照说明（粘行、回车、key 当击键输入、回车）', [('paste', on(S8 + NL), 0.8), ent, ('key', raw(KEY + NL), 1.0), show()])
print('   回车之后 bash 发出的括号粘贴开关：开 ' + str(seg.count(MON)) + ' 次，关 ' + str(seg.count(MOFF)) + ' 次')
t, seg = run('P2 第 8 步单行·括号粘贴·照说明，但 key 也按括号粘贴送（终端若还开着会这样）', [('paste', on(S8 + NL), 0.8), ent, ('key', on(KEY), 0.6), ent, show()])
print('   回车之后：开 ' + str(seg.count(MON)) + ' 次，关 ' + str(seg.count(MOFF)) + ' 次')
run('P3 方法 B 单行·括号粘贴·照说明', [('paste', on(MB + NL), 0.8), ent, ('key', raw(KEY + NL), 1.0), show()])
run('P4 两行·内容逐键到达·后面紧跟 key', [('type', raw(TWO + NL), 0.8), ('key', raw(KEY + NL), 1.2), show()])
run('P5 第 8 步单行·内容逐键到达·后面紧跟 key', [('type', raw(S8 + NL), 0.8), ('key', raw(KEY + NL), 1.2), show()])
run('P6 第 8 步单行·括号粘贴·没回车就粘 key', [('paste', on(S8 + NL), 0.8), ('key', on(KEY), 0.6), ('enter', CR.encode(), 1.2), show()])
run('P7 方法 B 单行·括号粘贴·没回车就粘 key', [('paste', on(MB + NL), 0.8), ('key', on(KEY), 0.6), ('enter', CR.encode(), 1.2), show()])
run('P8 两行·括号粘贴·照说明（粘两行、回车、再给 key）', [('paste', on(TWO), 0.8), ent, ('key', raw(KEY + NL), 1.0), show()])
print('bash: ' + os.popen('bash --version').read().splitlines()[0])
