import os, pty, sys, time, select
D = '$'
B = chr(27) + '[200~'; E = chr(27) + '[201~'
NL = chr(10); CR = chr(13)
L2a = 'read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY   # paste'
L2b = 'scripts/model-check.sh'
L1 = 'read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY; scripts/model-check.sh   # paste'
KEY = 'DUMMY-KEY-abcdef0123456789'
def session(steps):
    pid, fd = pty.fork()
    if pid == 0:
        os.environ['TERM'] = 'xterm-256color'
        os.chdir('/tmp/r34-review/paste')
        os.execvp('bash', ['bash', '--noprofile', '--norc', '-i'])
    out = b''
    def drain(t):
        nonlocal out
        end = time.time() + t
        while time.time() < end:
            r, _, _ = select.select([fd], [], [], 0.2)
            if r:
                try: out += os.read(fd, 65536)
                except OSError: return
    drain(0.8)
    for data, t in steps:
        os.write(fd, data); drain(t)
    os.write(fd, b'echo "AFTER len=' + D.encode() + b'{#DSH_LITELLM_API_KEY}"' + b'\n'); drain(0.6)
    os.write(fd, b'history 3\n'); drain(0.6)
    os.write(fd, b'exit\n'); drain(0.5)
    try: os.close(fd)
    except OSError: pass
    os.waitpid(pid, 0)
    return out.decode('utf-8', 'replace')
def show(name, t):
    s = t
    for c in (chr(27) + '[?2004h', chr(27) + '[?2004l', chr(27) + '[K', chr(27) + '[200~', chr(27) + '[201~', chr(27) + '[C', chr(27) + '[A', chr(27) + '[7m', chr(27) + '[27m'):
        s = s.replace(c, '')
    s = s.replace(CR, '')
    print('=== ' + name)
    for l in s.split(NL):
        if not l.strip(): continue
        print('   ' + l[:150])
on = lambda text: (B + text + E).encode()
raw = lambda text: text.encode()
# Ubuntu 默认（括号粘贴开着）：整块粘贴 -> 回车 -> 粘 key -> 回车
show('S6 单行写法，括号粘贴开着：整行粘进来，回车，再粘 key、回车', session([(on(L1 + NL), 1.0), (CR.encode(), 1.0), (raw(KEY + NL), 1.5)]))
show('S7 两行写法，括号粘贴开着：整块粘进来，回车，再粘 key、回车', session([(on(L2a + NL + L2b + NL), 1.0), (CR.encode(), 1.0), (raw(KEY + NL), 1.5)]))
