import os, pty, select, time
D = chr(36); B = chr(27) + '[200~'; E = chr(27) + '[201~'; NL = chr(10); CR = chr(13)
MON = chr(27) + '[?2004h'; MOFF = chr(27) + '[?2004l'
K = 'DSH_LITELLM_API_KEY'; KEY = 'DUMMY-KEY-abcdef0123456789'
S8 = 'read -rs ' + K + '; export ' + K + '; scripts/model-check.sh'
pid, fd = pty.fork()
if pid == 0:
    os.environ.update(TERM='xterm-256color', HISTFILE='/tmp/r34-review/paste4/hist-mini', HISTSIZE='1000')
    os.chdir('/tmp/r34-review/paste4'); os.execvp('bash', ['bash', '--noprofile', '--norc', '-i'])
out = b''
def drain(t):
    global out
    got = b''; end = time.time() + t
    while time.time() < end:
        r, _, _ = select.select([fd], [], [], 0.2)
        if r:
            try: got += os.read(fd, 65536)
            except OSError: break
    out += got; return got
a = drain(0.8)
os.write(fd, (B + S8 + NL + E).encode()); b = drain(0.8)
os.write(fd, CR.encode()); c = drain(0.8)          # 命令开始执行，read 在等
os.write(fd, KEY.encode()); d = drain(0.3)          # 只给 key、不给换行：read 还在等
os.write(fd, NL.encode()); e = drain(0.8)
os.write(fd, b'exit\n')
try: drain(0.5); os.close(fd)
except OSError: pass
os.waitpid(pid, 0)
for name, x in (('启动后到提示符', a), ('粘入整行后', b), ('回车之后（read 等待中）', c), ('送 key 未换行', d), ('换行之后', e)):
    print('%s：括号粘贴 开 %d 次 / 关 %d 次' % (name, x.count(MON.encode()), x.count(MOFF.encode())))
print('最后的读数：', [l for l in e.decode('utf-8', 'replace').splitlines() if 'STUB' in l])
