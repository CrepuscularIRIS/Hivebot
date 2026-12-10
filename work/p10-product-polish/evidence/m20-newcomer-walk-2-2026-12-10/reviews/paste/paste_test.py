import os, pty, sys, time, select
D = '$'
B = chr(27) + '[200~'; E = chr(27) + '[201~'
NL = chr(10); CR = chr(13)
L1 = 'read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY   # paste'
L2 = 'scripts/model-check.sh'
KEY = 'DUMMY-KEY-abcdef0123456789'
def session(bp, steps):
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
    os.write(fd, ("bind 'set enable-bracketed-paste %s'" % bp).encode() + b'\n'); drain(0.5)
    for data, t in steps:
        os.write(fd, data); drain(t)
    os.write(fd, b'echo "AFTER len=' + D.encode() + b'{#DSH_LITELLM_API_KEY}"' + b'\n'); drain(0.6)
    os.write(fd, b'history 2\n'); drain(0.6)
    os.write(fd, b'exit\n'); drain(0.5)
    try: os.close(fd)
    except OSError: pass
    os.waitpid(pid, 0)
    return out.decode('utf-8', 'replace')
def show(name, t):
    s = t
    for c in (chr(27) + '[?2004h', chr(27) + '[?2004l', chr(27) + '[K', chr(27) + '[200~', chr(27) + '[201~', chr(27) + '[C'):
        s = s.replace(c, '')
    s = s.replace(chr(27) + '[?2004h', '')
    s = s.replace(chr(27), '<ESC>')
    s = s.replace(CR, '')
    print('=== ' + name)
    for l in s.split(NL):
        l = l.replace('bind ', 'bind ').strip()
        if not l or l.startswith("bind 'set enable") : continue
        print('   ' + l[:175])
on = lambda text: (B + text + E).encode()
raw = lambda text: text.encode()
paste = lambda text: (B + text + E).encode()
KEYN = KEY + chr(10)
show('R1 bracketed paste ON (Ubuntu default): paste WHOLE 2-line block, then paste key, Enter; nothing happens, user presses Enter again',
     session('on', [(on(L1 + NL + L2 + NL), 1.0), (paste(KEY) + CR.encode(), 1.5), (b'', 0.5), (CR.encode(), 1.2)]))
show('R2 bracketed paste ON: paste WHOLE block, press Enter, then type key + Enter',
     session('on', [(on(L1 + NL + L2 + NL), 1.0), (CR.encode(), 1.0), (raw(KEYN), 1.5)]))
show('R3 paste arrives as keystrokes (bracketed paste off / paste-as-keystrokes): WHOLE block, then key + Enter',
     session('off', [(raw(L1 + NL + L2 + NL), 1.0), (raw(KEYN), 1.5)]))
