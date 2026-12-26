"""Small offline desktop app used inside the separate X display. Runs inside bubblewrap."""
import calendar
import datetime
import json
import os
import shutil
import subprocess
import tempfile
import time
import tkinter as tk
from pathlib import Path

ROOT=Path('/work')
DB=ROOT/'board.json'
FONT='Noto Sans CJK SC'
INK='#212322'
MUTED='#686d6a'
BG='#f6f7f5'
WHITE='#ffffff'
GREEN='#237456'
COLUMNS=('待办','进行中','已完成')
COLORS=('#996426','#355eb0',GREEN)

def program(name):
    extra=Path('/optional/bin')/name
    return str(extra) if extra.is_file() else shutil.which(name)

def write_atomic(file, text):
    with tempfile.NamedTemporaryFile('w',dir=ROOT,delete=False) as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name,file)

def markdown(data):
    lines=['# Hive Desk','']
    for i, title in enumerate(COLUMNS):
        lines += ['## '+title,'']
        for task in data['tasks']:
            if task['state']==i:
                lines.append(('- [x] ' if i==2 else '- [ ] ')+task['title']+
                             (' · '+task['date'] if task['date'] else ''))
        lines.append('')
    return '\n'.join(lines+['## 笔记','',data['note'],''])

def label(parent,text,x,y,size=15,color=INK,bold=False,width=None):
    widget=tk.Label(parent,text=text,anchor='w',font=(FONT,-size,'bold' if bold else 'normal'),
                    bg=parent['bg'],fg=color,padx=0,pady=0)
    widget.place(x=x,y=y,width=width)
    return widget

def button(parent,title,x,y,w,command,primary=False,h=36):
    bg=INK if primary else '#eaedea'
    b=tk.Button(parent,text=title,command=command,font=(FONT,-14,'bold'),bd=0,highlightthickness=0,
                cursor='hand2',bg=bg,fg=WHITE if primary else INK,activebackground='#dbece3',activeforeground=GREEN)
    b.place(x=x,y=y,width=w,height=h)
    b.bind('<Enter>',lambda e:b.configure(bg=GREEN if primary else '#dde5de'))
    b.bind('<Leave>',lambda e:b.configure(bg=bg))
    return b

class Desk:
    def __init__(self,root):
        self.root=root
        root.title('Hive Desk')
        root.geometry('960x600+0+0')
        root.configure(bg=BG)
        root.protocol('WM_DELETE_WINDOW',lambda:None)
        root.bind('<Control-s>',lambda e:self.export())
        root.bind('<Escape>',lambda e:self.show(self.page))
        root.bind('<Control-n>',lambda e:self.edit())
        self.today=datetime.date.today()
        self.month=self.today.replace(day=1)
        self.offset=[0,0,0]
        if DB.exists():
            self.data=json.loads(DB.read_text())
        else:
            self.data={'tasks':[], 'note':''}
            self.save()
        self.page=0
        self.footer=label(root,'',24,540,14,MUTED,width=590)
        self.show(0)
        root.after(350,root.focus_force)
        self.terminal=None

    def save(self):
        write_atomic(DB,json.dumps(self.data,ensure_ascii=False,indent=2)+'\n')

    def status(self,text):
        self.footer.configure(text=text,fg=GREEN)

    def export(self):
        self.save()
        with tempfile.NamedTemporaryFile('w',prefix='Hive-',suffix='.md',dir=ROOT,delete=False) as out:
            out.write(markdown(self.data))
        self.status('已导出   Hive Desk / '+Path(out.name).name)

    def show(self,page):
        self.page=page
        for item in self.root.winfo_children():
            if item!=self.footer:item.destroy()
        label(self.root,'Hive Desk',24,18,23,INK,True)
        for index,name in enumerate(['看板','笔记','日历']):
            button(self.root,name,201+index*86,16,78,lambda i=index:self.show(i),index==page)
        if program('xterm') and program('fluxbox'):
            button(self.root,'终端',714,16,80,self.open_terminal)
        button(self.root,'＋ 新建任务',804,16,132,lambda:self.edit(),True)
        self.footer.configure(text='本机保存   /   Hive Desk      ·      Ctrl + N  新建      Ctrl + S  导出',fg=MUTED)
        button(self.root,'导出 Markdown',768,531,168,self.export,True,40)
        [self.board,self.note,self.dates][page]()

    def open_terminal(self):
        if not self.terminal or self.terminal.poll() is not None:
            self.terminal=subprocess.Popen([program('xterm'),'-geometry','80x22+80+60','-bg','#172124',
               '-fg','#edfcf6','-fa','DejaVu Sans Mono','-fs','12','-title','Hive Desk Terminal',
               '-e','/bin/bash','--noprofile','--norc'])

    def board(self):
        items=self.data['tasks']
        done=sum(i['state']==2 for i in items)
        label(self.root,'任务进度',24,86,21,INK,True)
        label(self.root,f'{done} / {len(items)}',134,90,16,MUTED)
        bar=tk.Frame(self.root,bg='#dfe5e0')
        bar.place(x=205,y=102,width=731,height=6)
        tk.Frame(bar,bg=GREEN).place(relwidth=done/max(len(items),1),relheight=1)
        for col,name in enumerate(COLUMNS):
            tasks=[t for t in items if t['state']==col]
            x=24+309*col
            frame=tk.Frame(self.root,bg='#e9ede9')
            frame.place(x=x,y=145,width=294,height=373)
            label(frame,f'●   {name}    {len(tasks)}',14,12,16,COLORS[col],True)
            start=max(0,min(self.offset[col],len(tasks)-3))
            self.offset[col]=start
            if len(tasks)>3:
                def shift(by,i=col):
                    self.offset[i]+=by
                    self.show(0)
                button(frame,'↑',202,6,34,lambda f=shift:f(-1))
                button(frame,'↓',242,6,34,lambda f=shift:f(1))
            if not tasks:
                button(frame,'＋  添加任务',10,52,274,lambda i=col:self.edit(state=i),False,58)
            for j,item in enumerate(tasks[start:start+3]):
                card=tk.Frame(frame,bg=WHITE)
                card.place(x=10,y=51+j*105,width=274,height=96)
                title=label(card,item['title'],13,11,16,INK,True,246)
                title.configure(cursor='hand2')
                title.bind('<Button-1>',lambda e,t=item:self.edit(t))
                label(card,item['date'] or '未设日期',13,57,13,MUTED)
                button(card,'编辑',117,48,56,lambda t=item:self.edit(t))
                button(card,['开始 →','完成 ✓','重开'][col],180,48,82,lambda t=item:self.move(t),col!=2)

    def move(self,item):
        item['state']=(item['state']+1)%3
        self.save()
        self.show(0)

    def edit(self,item=None,state=0,date=''):
        if getattr(self,'editor',None) and self.editor.winfo_exists():
            return
        panel=tk.Frame(self.root,bg=WHITE,highlightbackground='#cbd2cd',highlightthickness=1)
        self.editor=panel
        panel.place(x=216,y=131,width=528,height=323)
        label(panel,'编辑任务' if item else '新建任务',26,20,21,INK,True)
        fields=[]
        for idx,key in enumerate(['title','date']):
            label(panel,['任务名称','截止日期   ·   YYYY-MM-DD，可留空'][idx],26,66+idx*81,14,MUTED)
            field=tk.Entry(panel,font=(FONT,-17),fg=INK,bg=BG,bd=0,highlightthickness=1,highlightcolor=GREEN)
            field.place(x=26,y=92+idx*81,width=474,height=41)
            field.insert(0,item[key] if item else (date if idx else ''))
            fields.append(field)
        error=label(panel,'',26,220,13,'#ad4229')
        def submit(event=None):
            title,due=(f.get().strip() for f in fields)
            if not title or len(title)>180:
                return error.configure(text='请输入 1 到 180 个字符')
            try:
                if due:due=datetime.date.fromisoformat(due).isoformat()
            except ValueError:return error.configure(text='日期无效')
            if item:item.update(title=title,date=due)
            else:
                self.data['tasks'].insert(0,dict(title=title,date=due,state=state))
                self.offset[state]=0
            self.save()
            self.show(self.page if self.page==2 else 0)
        for field in fields:field.bind('<Return>',submit)
        fields[0].focus_force()
        if item:
            def remove():
                if delete['text']=='删除':
                    delete.configure(text='确认删除')
                    return
                self.data['tasks']=[t for t in self.data['tasks'] if t is not item]
                self.save()
                self.show(self.page)
            delete=button(panel,'删除',26,260,108,remove)
        button(panel,'取消',272,260,108,panel.destroy)
        button(panel,'保存',392,260,108,submit,True)

    def note(self):
        label(self.root,'工作笔记',24,85,21,INK,True)
        field=tk.Text(self.root,font=(FONT,-17),bd=0,wrap='word',undo=True,bg=WHITE,fg=INK,padx=20,pady=16)
        field.place(x=24,y=134,width=912,height=382)
        field.insert('1.0',self.data['note'])
        field.edit_modified(False)
        def change(event):
            if field.edit_modified():
                self.data['note']=field.get('1.0','end-1c')
                field.edit_modified(False)
                self.save()
                self.status('笔记已保存')
        field.bind('<<Modified>>',change)
        field.focus_force()

    def dates(self):
        def change(delta):
            self.month=(self.month+datetime.timedelta(days=delta)).replace(day=1)
            self.show(2)
        label(self.root,self.month.strftime('%Y / %m'),24,77,22,INK,True)
        button(self.root,'上月',760,76,85,lambda:change(-1))
        button(self.root,'下月',851,76,85,lambda:change(32))
        for i,name in enumerate('一二三四五六日'):label(self.root,'周'+name,26+i*131,122,14,MUTED)
        for j,week in enumerate(calendar.Calendar().monthdatescalendar(self.month.year,self.month.month)):
            for i,day in enumerate(week):
                if day.month!=self.month.month:continue
                due=day.isoformat()
                items=[t for t in self.data['tasks'] if t['date']==due]
                title=str(day.day)+('  ·  '+str(len(items))+' 项' if items else '')
                def choose(group=items,date=due):
                    if not group:return self.edit(date=date)
                    panel=tk.Frame(self.root,bg=WHITE)
                    panel.place(x=174,y=134,width=610,height=388)
                    label(panel,date,20,16,19,INK,True)
                    box=tk.Listbox(panel,font=(FONT,-16),bd=0)
                    box.place(x=20,y=64,width=570,height=256)
                    for t in group:box.insert('end',COLUMNS[t['state']]+'   '+t['title'])
                    box.bind('<Double-Button-1>',lambda e:self.edit(group[box.curselection()[0]]) if box.curselection() else None)
                    button(panel,'返回',20,334,96,panel.destroy)
                    button(panel,'新建',488,334,102,lambda:self.edit(date=date),True)
                button(self.root,title,24+i*131,153+j*61,126,choose,bool(items),56)

if __name__=='__main__':
    if program('fluxbox'):
        config=Path.home()/'.fluxbox'
        config.mkdir(exist_ok=True)
        (config/'init').write_text('session.screen0.toolbar.visible: false\n')
        subprocess.Popen([program('fluxbox'),'-rc',str(config/'init')],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        time.sleep(.45)
    root=tk.Tk()
    if not program('fluxbox'):root.overrideredirect(True)
    desk=Desk(root)
    root.mainloop()
