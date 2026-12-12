import io
NL = chr(10)
Q = chr(34)
# mk27readme2.py：run/ 那一行把 shots/ 下的文本数进去（第九次复核不阻塞 3 的后半个）
p = '/tmp/r38-run/mk27readme2.py'
s = io.open(p, encoding='utf-8').read()
if 'shots/ 下的文本输出' not in s:
    old = 'demo/（演示每一步的输出和截图：文件 %d 个、其中截图 %d 张） |' + Q + ' % (cntf(' + Q + 'out' + Q + '), cnt(' + Q + 'shots' + Q + '), cntf(' + Q + 'clean-install-walk/steps' + Q + '), cnt(' + Q + 'clean-install-walk' + Q + '), cntf(' + Q + 'demo' + Q + '), cnt(' + Q + 'demo' + Q + ')))'
    assert s.count(old) == 1, ('run row', s.count(old))
    new = 'demo/（演示每一步的输出和截图：文件 %d 个、其中截图 %d 张）、shots/ 里的文本输出 %d 个（那一节上面只数了截图） |' + Q + ' % (cntf(' + Q + 'out' + Q + '), cnt(' + Q + 'shots' + Q + '), cntf(' + Q + 'clean-install-walk/steps' + Q + '), cnt(' + Q + 'clean-install-walk' + Q + '), cntf(' + Q + 'demo' + Q + '), cnt(' + Q + 'demo' + Q + '), cntf(' + Q + 'shots' + Q + ') - cnt(' + Q + 'shots' + Q + ')))'
    s = s.replace(old, new)
    io.open(p, 'w', encoding='utf-8').write(s)
compile(s, p, 'exec')
print('ok')