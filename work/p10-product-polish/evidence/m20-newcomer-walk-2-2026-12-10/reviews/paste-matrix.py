#!/usr/bin/env python3
'''粘贴实验矩阵：一行 / 两行 × 括号粘贴 / 逐键到达 × 照说明（先回车再给 key）/ 不照说明（没回车就粘 key）。
每例用单独的 HISTFILE，结束后数那个文件里有没有 key。KEY 是假值。'''
import os, pty, select, time, shutil
D = chr(36); B = chr(27) + '[200~'; E = chr(27) + '[201~'; NL = chr(10); CR = chr(13)
W = '/tmp/r34-run/paste-m'; shutil.rmtree(W, ignore_errors=True)
os.makedirs(W + '/scripts'); open(W + '/scripts/model-check.sh', 'w').write('#!/usr/bin/env bash\necho "STUB model-check: key len=' + D + '{#DSH_LITELLM_API_KEY}"\n'); os.chmod(W + '/scripts/model-check.sh', 0o755)
K = 'DSH_LITELLM_API_KEY'; KEY = 'DUMMY-KEY-abcdef0123456789'
F1 = 'read -rs ' + K + '; export ' + K + '; scripts/model-check.sh'
F2 = 'read -rs ' + K + '; export ' + K + NL + 'scripts/model-check.sh'
SHOW = 'echo "AFTER=' + D + '{#' + K + '}"' + NL
def clean(s):
    s = s.replace(B, '<PASTE>').replace(E, '</PASTE>').replace(CR, '<CR>')
    for c in (chr(27) + '[?2004h', chr(27) + '[?2004l', chr(27) + '[K', chr(27) + '[C', chr(27) + '[G', chr(27) + '[7m', chr(27) + '[27m', chr(27) + '[A', chr(27) + '[200~', chr(0)):
        s = s.replace(c, '')
    return s
def run(name, steps):
    hist = W + '/hist-' + name
    env = dict(os.environ, TERM='xterm-256color', HISTFILE=hist, HISTSIZE='1000', HISTFILESIZE='1000')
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
    drain(0.8); log = []
    for label, data, t in steps:
        n = len(out); os.write(fd, data); drain(t); log.append((label, clean(out[n:].decode('utf-8', 'replace'))))
    n = len(out); os.write(fd, b'exit\n'); 
    try: drain(0.6); os.close(fd)
    except OSError: pass
    os.waitpid(pid, 0)
    h = open(hist, errors='replace').read().splitlines() if os.path.exists(hist) else []
    leak = sum(1 for l in h if KEY in l); hascmd = sum(1 for l in h if 'read -rs' in l)
    print('=== ' + name + ' ｜ 历史文件 ' + str(len(h)) + ' 行，含 key 的 ' + str(leak) + ' 行，含 read -rs 的 ' + str(hascmd) + ' 行')
    for label, text in log: print('   [' + label + '] ' + repr(text)[:230])
on = lambda s: (B + s + E).encode(); raw = lambda s: s.encode(); ent = (CR, )
def show(): return ('show', raw(SHOW), 0.8)
onl = lambda f: on(f + NL)
run('K1 一行·括号粘贴·照说明（粘行、回车、再粘 key、回车）', [('paste', onl(F1), 0.8), ('enter', CR.encode(), 0.8), ('key', on(KEY), 0.6), ('enter', CR.encode(), 1.0), show()])
run('K2 一行·括号粘贴·没回车就粘 key', [('paste', onl(F1), 0.8), ('key', on(KEY), 0.6), ('enter', CR.encode(), 1.0), show()])
run('K3 两行·括号粘贴·照说明（粘两行、回车、再粘 key、回车）', [('paste', on(F2), 0.8), ('enter', CR.encode(), 0.8), ('key', on(KEY), 0.6), ('enter', CR.encode(), 1.0), show()])
run('K4 两行·括号粘贴·没回车就粘 key', [('paste', on(F2), 0.8), ('key', on(KEY), 0.6), ('enter', CR.encode(), 1.0), show()])
run('K5 一行·逐键到达·照说明（到换行即执行，再给 key）', [('type', raw(F1 + NL), 0.8), ('key', raw(KEY + NL), 1.0), show()])
run('K6 两行·逐键到达·照说明', [('type', raw(F2 + NL), 0.8), ('key', raw(KEY + NL), 1.0), show()])
