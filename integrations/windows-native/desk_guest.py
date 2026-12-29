"""Desktop running entirely inside a per-member Linux namespace."""
import json
import os
from pathlib import Path
import subprocess
import sys
import stat
import tempfile
import fcntl
from urllib.parse import unquote, urlsplit


def workspace_file(uri,work=Path('/work')):
    """Resolve typed addresses and link targets under this seat's work folder."""
    try:
        parsed=urlsplit(uri)
        if parsed.scheme!='file' or parsed.netloc:
            return None
        path=Path(unquote(parsed.path,errors='strict'))
        if not path.is_absolute():
            return None
        resolved=path.resolve(strict=True)
        if resolved.is_relative_to(work) and (resolved.is_file() or resolved.is_dir()):
            return resolved
    except (OSError,RuntimeError,ValueError):
        pass
    return None


def window():
    import gi
    gi.require_version('Gtk','3.0')
    gi.require_version('Gdk','3.0')
    gi.require_version('Vte','2.91')
    gi.require_version('WebKit2','4.1')
    from gi.repository import Gtk,Gdk,Vte,WebKit2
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
    root='file:///work/'
    url=Gtk.Entry(text=root)
    web=WebKit2.WebView()
    nav=Gtk.Box(spacing=4)
    warning=Gtk.Label(label='Open an existing local file or folder under /work.')
    warning.set_no_show_all(True)
    def navigate(uri):
        if workspace_file(uri) is None:
            warning.show()
            return
        warning.hide()
        web.grab_focus()
        web.load_uri(uri)
    def visit(*_):
        navigate(url.get_text())
    def allowed(view,decision,kind):
        if kind==WebKit2.PolicyDecisionType.NEW_WINDOW_ACTION:
            decision.ignore()
            return True
        if kind==WebKit2.PolicyDecisionType.NAVIGATION_ACTION:
            uri=decision.get_navigation_action().get_request().get_uri()
            if workspace_file(uri) is None:
                warning.show()
                decision.ignore()
                return True
            warning.hide()
        return False
    def switch(_,page,index):
        win.set_title('Hive Desk Terminal' if index==1 else 'Hive Desk')
        if index!=2:return
        # The guest can be running long before a member first opens Browser.
        # Refresh directories after other members save, but keep documents open.
        uri=web.get_uri()
        if not uri:navigate(root)
        elif (folder:=workspace_file(uri)) and folder.is_dir():web.reload()
    web.connect('decide-policy',allowed)
    def update_url(view,_):
        if not url.has_focus():url.set_text(view.get_uri() or root)
    web.connect('notify::uri',update_url)
    for label,fn in [('Workspace',lambda _:navigate(root)),('Back',lambda _:web.go_back()),
                     ('Reload',lambda _:web.reload())]:
        button=Gtk.Button(label=label)
        button.connect('clicked',fn)
        nav.pack_start(button,False,False,0)
    url.connect('activate',visit)
    nav.pack_start(url,True,True,0)
    browser.pack_start(nav,False,False,0)
    browser.pack_start(warning,False,False,0)
    browser.pack_start(web,True,True,0)
    tab(browser,'Browser')
    tab(Gtk.Label(label='Offline desktop   ·   /work   ·   960 × 600\n\n'
                  'Ctrl+B   Browser      Ctrl+L   Location\n'
                  'Ctrl+N   Notes          Ctrl+S   Save note\n'
                  'Terminal keeps its own shortcuts.'),'About')
    def shortcut(_,event):
        current=tabs.get_current_page()
        if current==1 or event.state & Gtk.accelerator_get_default_mod_mask()!=Gdk.ModifierType.CONTROL_MASK:
            return False
        if event.keyval==Gdk.KEY_b:
            tabs.set_current_page(2)
            web.grab_focus()
        elif event.keyval==Gdk.KEY_l and current==2:
            url.grab_focus()
            url.select_region(0,-1)
        elif event.keyval==Gdk.KEY_n:
            tabs.set_current_page(0)
            note.grab_focus()
        elif event.keyval==Gdk.KEY_s and current==0:
            save()
        else:
            return False
        return True
    win.connect('key-press-event',shortcut)
    tabs.connect('switch-page',switch)
    win.show_all()
    note.grab_focus()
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
