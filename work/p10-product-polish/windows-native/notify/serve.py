import dbus,dbus.service,dbus.mainloop.glib,sys
from gi.repository import GLib
from pathlib import Path
dbus.mainloop.glib.DBusGMainLoop(set_as_default=True)
root=Path(sys.argv[2]).resolve(strict=True)
if root.parent!=Path('/tmp') or not root.name.startswith('hive-alert-') or not sys.argv[1].startswith('unix:path='+str(root)+'/dbus,'):
    raise SystemExit('Expected the temporary socket created by run.py')
bus = dbus.bus.BusConnection(sys.argv[1])
key = 'org.freedesktop.Notifications'
class Probe(dbus.service.Object):
    count=0
    @dbus.service.method(key, in_signature='', out_signature='as')
    def GetCapabilities(self):
        return ['body','actions','persistence']
    @dbus.service.method(key, in_signature='', out_signature='ssss')
    def GetServerInformation(self):
        return ('hivebot','local','1.0','1.2')
    @dbus.service.method(key, in_signature='susssasa{sv}i', out_signature='u')
    def Notify(self,app,rid,icon,title,body,actions,hints,timeout):
        self.count+=1
        print('NOTICE',self.count,str(title),str(body),','.join(actions),flush=True)
        return self.count
    @dbus.service.signal(key, signature='us')
    def ActionInvoked(self,id,action):pass
    @dbus.service.signal(key, signature='uu')
    def NotificationClosed(self,id,reason):pass
    @dbus.service.method(key, in_signature='u', out_signature='')
    def CloseNotification(self,id):
        print('CLOSED',id,flush=True)
        self.NotificationClosed(id,3)
name=dbus.service.BusName(key,bus)
probe=Probe(name,'/org/freedesktop/Notifications')
def tick():
    f=Path(sys.argv[2])/'click'
    if f.exists():
        mid=int(f.read_text())
        f.unlink()
        print('CLICK',mid,flush=True)
        probe.ActionInvoked(mid,'default')
    return True
GLib.timeout_add(80,tick)
print('READY',flush=True)
GLib.MainLoop().run()
