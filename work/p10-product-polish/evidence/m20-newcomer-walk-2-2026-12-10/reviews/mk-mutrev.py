'''把只读审查者的 17 项变异按返修后的原文改锚点（其余不动），在 /tmp/bot-wt/r34 上跑。'''
import re
from pathlib import Path
src = Path('/tmp/r34-review/mutate-mine.py').read_text(encoding='utf-8')
S = 'read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY'
R8 = 'read -r DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY'
new = {
 'B3': "    ('B3 发布树 README 缺 FUSE 那半句指到排障表最后一行', RP, '照教程排障表第一行解包，之后改用解包目录里的 AppRun 启动', '照教程排障表最后一行解包，之后改用解包目录里的 AppRun 启动', '?'),",
 'B5': "    ('B5 教程第 8 步示例去掉 -s（会回显 key）', T, '" + S + "; scripts/model-check.sh', '" + R8 + "; scripts/model-check.sh', '?'),",
 'B6': "    ('B6 教程第 8 步示例换成另一种把 key 写进命令行的写法', T, '" + S + "; scripts/model-check.sh', 'export DSH_LITELLM_API_KEY=sk-FAKE0123456789; scripts/model-check.sh', '?'),",
 'B7': "    ('B7 教程第 2 步方法 B 去掉 -s', T, '" + S + "' + chr(10), '" + R8 + "' + chr(10), '?'),",
 'B8': "    ('B8 教程第 8 步删掉「key 不进 shell 历史」那句注释', T, '：key 不进 shell 历史', '', '?'),",
 'B15': "    ('B15 ACCEPTANCE AC-1 行「26 分 08 秒」写成「20 分 08 秒」', AC, '主路径拿到结果 26 分 08 秒，其中约 8 分钟耗在作者的界面操作工具上', '主路径拿到结果 20 分 08 秒，其中约 8 分钟耗在作者的界面操作工具上', '?'),",
}
out, hit = [], set()
for ln in src.split('\n'):
    m = re.match(r"    \('(B\d+) ", ln)
    if m and m.group(1) in new:
        out.append(new[m.group(1)]); hit.add(m.group(1))
    else:
        out.append(ln)
assert hit == set(new), hit
s = '\n'.join(out)
old = "R = '/tmp/bot-wt/r34-review'"; assert s.count(old) == 1
s = s.replace(old, "R = '/tmp/bot-wt/r34'")
a = '审查者自己的变异检查（PR #64）：只动 /tmp/bot-wt/r34-review 里的文件'; assert s.count(a) == 1
s = s.replace(a, '审查者的 17 项变异（PR #64），作者按返修后的原文改了 B3、B5 到 B8、B15 的锚点后在 /tmp/bot-wt/r34 上重跑；只动这个目录里的文件')
Path('/tmp/r34-run/mutate-reviewer-b.py').write_text(s, encoding='utf-8')
print('written', len(s), sorted(hit))
