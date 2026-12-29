"""Desktop running entirely inside a per-member Linux namespace."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stat
import tempfile
import fcntl


def window():
    import gi
    gi.require_version('Gtk','3.0')
    gi.require_version('Vte','2.91')
    gi.require_version('WebKit2','4.1')
    from gi.repository import Gtk,Vte,WebKit2
    win=Gtk.Window(title='Hive Desk')
    win.set_decorated(False)
    win.move(0,0)
    win.set_default_size(960,600)
    win.connect('destroy',Gtk.main_quit)
    tabs=Gtk.Notebook()
    win.add(tabs)
    def tab(widget,label):
        tabs.append_page(widget,Gtk.Label(label=label))
    # Each member has its own HOME. Only /work is shared in team mode.
    page=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=6,margin=14)
    row=Gtk.Box(spacing=12)
    path=Path('/work/notes.txt')
    note=Gtk.TextView(wrap_mode=Gtk.WrapMode.WORD_CHAR,top_margin=15,left_margin=15,right_margin=15)
    status=Gtk.Label(label=str(path))
    original=None
    def contents():
        try:
            fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
        except FileNotFoundError:
            return None
        with os.fdopen(fd,'r',encoding='utf8') as source:
            if not stat.S_ISREG(os.fstat(fd).st_mode):raise ValueError()
            text=source.read(65537)
            if len(text)>65536:raise ValueError()
            return text
    def read(*_):
        nonlocal original
        try:
            original=contents()
            note.get_buffer().set_text(original or '')
            status.set_text(str(path))
        except (OSError,ValueError):
            status.set_text('Unable to open notes.txt')
    def save(*_):
        nonlocal original
        buf=note.get_buffer()
        try:
            data=buf.get_text(*buf.get_bounds(),True)
            if len(data)>65536:raise ValueError()
            lock=os.open('/work',os.O_RDONLY|os.O_DIRECTORY)
            try:
                fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
                if contents()!=original:
                    status.set_text('Updated elsewhere. Copy your text, then reload.')
                    return
                with tempfile.NamedTemporaryFile(dir='/work',mode='w',encoding='utf8',delete=False) as tmp:
                    tmp.write(data)
                os.replace(tmp.name,path)
                original=data
            finally:
                os.close(lock)
            status.set_text('Saved to /work/notes.txt')
        except (OSError,ValueError):
            status.set_text('Could not save notes')
    for title,fn in [('Save',save),('Reload',read)]:
        button=Gtk.Button(label=title)
        button.connect('clicked',fn)
        row.pack_start(button,False,False,0)
    row.pack_start(status,False,False,0)
    page.pack_start(row,False,False,0)
    scroll=Gtk.ScrolledWindow()
    scroll.add(note)
    page.pack_start(scroll,True,True,0)
    read()
    tab(page,'Notes')
    terminal=Vte.Terminal()
    terminal.spawn_async(Vte.PtyFlags.DEFAULT,'/work',['/bin/bash','--noprofile','--norc'],None,
                         0,None,None,-1,None,None,None)
    tab(terminal,'Terminal')
    browser=Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
    url=Gtk.Entry(text='file:///work/')
    web=WebKit2.WebView()
    def visit(*_):
        text=url.get_text()
        if text.startswith('file:///work/'):web.load_uri(text)
    url.connect('activate',visit)
    browser.pack_start(url,False,False,0)
    browser.pack_start(web,True,True,0)
    tab(browser,'Browser')
    tab(Gtk.Label(label='Offline desktop   ·   /work   ·   960 × 600'),'About')
    tabs.connect('switch-page',lambda _,page,index: win.set_title('Hive Desk Terminal' if index==1 else 'Hive Desk'))
    win.show_all()
    note.grab_focus()
    visit()
    Gtk.main()

if __name__=='__main__':
    if len(sys.argv)>1:
        window()
    else:
        ui=subprocess.Popen([sys.executable,'-IB','/desk/guest.py','window'],
                            stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL)
        try:
            wid=subprocess.check_output(['xdotool','search','--sync','--onlyvisible','--pid',str(ui.pid),
                                         '--name','^Hive Desk$'],timeout=12).splitlines()[0]
            subprocess.run(['xdotool','windowfocus',wid],check=True,timeout=3)
            print(json.dumps(dict(ready=True)),flush=True)
            # Share the bounded input language and PNG capture of the existing Hive Desk.
            import runpy
            runpy.run_path('/desk/screen.py',run_name='__main__')
        finally:
            ui.terminate()
