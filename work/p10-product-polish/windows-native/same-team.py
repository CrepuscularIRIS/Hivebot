"""20 sequential assignments in one temporary Hive Lab. Only loopback providers."""
from pathlib import Path
import json
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'integrations/windows-native'))
from project_smoke import Project, Routes, api, execute

class Continuous(Project):
    current=None
    observed=False
    reviews=0

    @property
    def reviewed(self):
        return self.observed if '--burst' in sys.argv else self.reviews>0

    @reviewed.setter
    def reviewed(self,value):
        if value:
            self.reviews+=1
            print('REVIEW proposed',self.reviews,flush=True)

    def reply(self,req):
        if not self.current or not req.get('tools'):return
        history=json.dumps(req['messages'],ensure_ascii=False)
        nonce,member=self.current
        if nonce not in history or 'Pstack · 当前可派成员' not in history:return
        last=req['messages'][-1]
        if last.get('role')=='tool' and ('Called '+member+' in "Hive Lab"') in str(last.get('content')):
            self.receipts.append(nonce)
        if nonce in self.sent or 'run_code' not in {t['function']['name'] for t in req['tools']}:return
        self.sent.add(nonce)
        args=json.dumps(dict(to=member,goal='Verify '+nonce))
        return 'run_code',dict(description='Assign '+nonce,code='return await tools.delegate_work('+args+')')

    def exercise(self,p,cdp,output):
        def state():return api(p,'state',since=0)
        start=state()
        ids={b['name']:b['id'] for b in start['bots']}
        assert len(ids)==7
        room=start['rooms'][0]['id']
        self.receipts=[]
        api(p,'memory-add',roomId=room,scope='group',topic='Reports',text=self.memo)
        p.locator('.bt-row').filter(has_text='Hive Lab').first.click()
        entry=p.locator('.dsb-composer textarea')
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=activity]').click()
        used=set()
        for i in range(20):
            begin=time.monotonic()
            name=['Plan','Build 1','Desktop','Expert','Verify'][i%5]
            tag='Fixture-%02d'%(i+1)
            self.current=(tag,name)
            entry.fill(tag+' · Verify this item with '+name+'. '+(self.preference if i==0 else ''))
            entry.press('Enter')
            while time.monotonic()-begin<45:
                p.wait_for_timeout(200)
                s=state()
                assert not s['computer']['enabled'] and {b['name']:b['id'] for b in s['bots']}==ids
                recent=[r for r in s['work'].get('delegations',{}).get(room,[])
                        if r['status']=='done' and isinstance(r.get('resultSeq'),int) and r['resultSeq'] not in used]
                if recent and tag in self.receipts:
                    assert len(recent)==1 and recent[0]['botId']==ids[name] and self.receipts.count(tag)==1
                    used.add(recent[0]['resultSeq'])
                    break
            else:raise AssertionError((tag,len(used),len(self.sent),len(self.receipts)))
            assert self.memo in json.dumps(api(p,'memory-view',roomId=room))
            if i==0 and '--burst' not in sys.argv:
                for _ in range(160):
                    if self.preference in json.dumps(api(p,'memory-view',roomId=room)):break
                    p.wait_for_timeout(180)
                else:raise AssertionError('No automatic review of first turn')
                print('PASS initial automatic review committed before next request',flush=True)
            self.observed=self.preference in json.dumps(api(p,'memory-view',roomId=room))
            if '--burst' not in sys.argv:assert self.observed
            print('PASS',tag,name,'unique result',len(used),'memory present',flush=True)
            p.wait_for_timeout(450)
        assert len(self.seen)==5 and len(self.receipts)==len(self.sent)==20
        p.screenshot(path=output/'continuous.png')
        for _ in range(110):
            if self.preference in json.dumps(api(p,'memory-view',roomId=room)):break
            p.wait_for_timeout(200)
        else:raise AssertionError('No automatic review')
        assert self.preference not in json.dumps(api(p,'memory-view',botId=start['mainBotId']))
        print('PASS 20 assignments, 20 distinct results, five loopback routes and isolated memory',flush=True)

if __name__=='__main__':execute(Continuous(),Routes)
