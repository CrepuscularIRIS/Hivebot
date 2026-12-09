#!/usr/bin/env python3
# fallback_session_timeline.py —— 列出一个 home 里每个会话目录的创建时间、它属于哪个 Bot（取 DS-Bot 的 bot/state.json），
#   并标出插件自建的兜底会话比 Chief 的会话早多少秒。用法：python3 fallback_session_timeline.py <标题> <试验目录> <判据行> [<标题> <试验目录> <判据行> …]
#   判据行 = 对同一个试验目录跑 scripts/fresh_boot_evidence.py --fallback-residue 的输出（脚本不替你跑，原样贴进来）。

import json, os, glob, datetime, subprocess

def show(title, trial, note):
    print(title)
    print()
    state = json.load(open(os.path.join(trial, 'home-fresh', '.ds-bot', 'bot', 'state.json')))
    names = {b['id']: b.get('name') for b in state['bots']} if isinstance(state['bots'], list) else {k: v.get('name') for k, v in state['bots'].items()}
    rows = []
    for d in glob.glob(os.path.join(trial, 'home-fresh', '.ds-bot', 'sessions', '*', '*')):
        stamp = subprocess.check_output(['stat', '-c', '%w', d], text=True).strip()[:23]
        b = datetime.datetime.strptime(stamp, '%Y-%m-%d %H:%M:%S.%f')
        rows.append((b, os.path.basename(d), names.get(os.path.basename(d), '（不在 DS-Bot 的 Bot 登记里：插件自建）'), d))
    rows.sort()
    chief_dir = [r for r in rows if r[2] == 'Chief'][0]
    for b, name, whose, d in rows:
        line = '  %s  %-44s %s' % (b.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3], name, whose)
        if name.startswith('orchestrator-'):
            line += '  ← 比 Chief 的会话早 %.3f 秒' % (chief_dir[0] - b).total_seconds()
        print(line)
    sizes = {os.path.basename(f): os.path.getsize(f) for r in rows if r[1].startswith('orchestrator-') for f in glob.glob(os.path.join(r[3], '*'))}
    if sizes:
        print('  插件兜底会话目录里的文件（字节）：', sizes)
    print(note)
    print()

show('## 1. 2026-12-09 01:18–01:20 那次空 home 回归留下的 home（旧插件；第 13、14 轮的图形界面判据也跑在它上面）', '/tmp/dsbot-trial',
     "  判据：fallback-residue=fail paths=[sessions/--tmp-dsbot-trial-sa-state-fresh--/orchestrator-16d4eddf906d827346e482784dd78f7b; storages/workspace.json: workspace /tmp/dsbot-trial/sa-state-fresh]")
show('## 2. 2026-12-09 03:43–03:45 fresh-boot 对照（/tmp/r17-before-trial，旧插件 main 3f8b263c；完整输出见 fresh-boot-before-fix-047.txt）', '/tmp/r17-before-trial',
     "  判据：fallback-residue=fail paths=[sessions/--tmp-r17-before-trial-sa-state-fresh--/orchestrator-21ee1bb74638444d6482016399707442; storages/workspace.json: workspace /tmp/r17-before-trial/sa-state-fresh]")
show('## 3. 2026-12-09 03:45–03:46 fresh-boot 带修复（/tmp/r17-trial，032614d9；完整输出见 fresh-boot-after-fix-047.txt）', '/tmp/r17-trial',
     '  判据：fallback-residue=ok paths=[]')
print()
print('读法：旧插件那两次，orchestrator-… 目录都比 Chief 的会话早（约 1.7 秒 / 0.2 秒）。引擎起来约 0.3 秒插件就初始化完了，DS-Bot 那时还没建 Chief；')
print('      修复后只有 Chief 和它建的 worker 两个会话，没有 orchestrator-…，工作区登记里也没有指向插件状态目录的那条。')
