import io
NL = chr(10)
p = '/tmp/r38-run/docs-r38o.py'
s = io.open(p, encoding='utf-8').read()
old = 'RV_OLD = ' + chr(34) + '| reviews/ | recheck-6.md、recheck6-prompt.md、recheck-6-out/scope-mut.txt（第六次复核：结论、任务书、它试的三种绕法的记录） |' + chr(34)
assert s.count(old) == 1, s.count(old)
new = 'RV_OLD = ' + chr(34) + '| reviews/ | recheck-6.md（第六次复核的结论）、recheck6-prompt.md（实际发出的任务书）、recheck-6-out/scope-mut.txt（它试的三种绕法的记录） |' + chr(34) + '      # 生成脚本 mk27readme.py 原有的那一行'
s = s.replace(old, new)
old = 'RV_NEW = ' + chr(34) + '| reviews/ | recheck-6.md、recheck6-prompt.md、recheck-6-out/scope-mut.txt（第六次复核：结论、任务书、它试的三种绕法的记录）；recheck-7.md（第七次复核）；recheck-8.md（第八次复核，另一位审查者）；recheck-9.md（第九次复核） |' + chr(34)
assert s.count(old) == 1, s.count(old)
new = 'RV_NEW = ' + chr(34) + '| reviews/ | recheck-6.md（第六次复核的结论）、recheck6-prompt.md（实际发出的任务书）、recheck-6-out/scope-mut.txt（它试的三种绕法的记录）；recheck-7.md（第七次复核）；recheck-8.md（第八次复核，另一位审查者）；recheck-9.md（第九次复核） |' + chr(34)
s = s.replace(old, new)
# 干净产物里「## 只读审查」下面只有「### 合并前的最后一次（第六次复核）」一个小节；「### 合并后」小节由本脚本加。生成脚本产物里有没有「### 合并后」？没有。断言放宽。
old = 'assert ' + chr(34) + '### 合并前' + chr(34) + ' in r27 and r27.count(NL + ' + chr(34) + '## 没做的' + chr(34) + ' + NL) == 1'
assert s.count(old) == 1, s.count(old)
io.open(p, 'w', encoding='utf-8').write(s)
compile(s, p, 'exec')
print('ok')