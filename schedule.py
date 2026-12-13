"""Optional GNOME schedule. Use after installing wallpapers and GTK."""
from pathlib import Path
import os,json,subprocess,sys,time
from gi.repository import Gio

home=Path.home()
config=Path(os.getenv('XDG_CONFIG_HOME') or home/'.config')
data=Path(os.getenv('XDG_DATA_HOME') or home/'.local/share')
root=data/'bluebird-suite'
units=config/'systemd/user'
backup=root/'schedule.json'
name='bluebird-suite'
timer=units/(name+'.timer')
service=units/(name+'.service')
script=root/'schedule.py'
gtk=config/'gtk-3.0/gtk.css'

def ctl(*args):
    subprocess.run(['systemctl','--user',*args],check=True)

def prop(mode):
    scheme='default' if mode=='day' else 'prefer-dark'
    settings={'desktop.interface':{'color-scheme':scheme},
              'desktop.background':{'picture-uri':(data/'backgrounds/Bluebird/Day.png').as_uri(),
                                    'picture-uri-dark':(data/'backgrounds/Bluebird/Night.png').as_uri()}}
    if Gio.SettingsSchemaSource.get_default().lookup('org.gnome.shell.extensions.dash-to-dock',True):
        settings['shell.extensions.dash-to-dock']={'extend-height':False,'custom-background-color':True,
            'background-color':'#bce7ff' if mode=='day' else '#102d57','background-opacity':0.76,'transparency-mode':'FIXED'}
    return settings

def css(mode):
    return '@import url("'+(root/'gtk'/(mode+'.css')).as_uri()+'");\n'

def apply(mode):
    values=json.loads(backup.read_text()) if mode=='restore' else prop(mode)
    for schema,keys in values.items():
        if not Gio.SettingsSchemaSource.get_default().lookup('org.gnome.'+schema,True):
            continue
        s=Gio.Settings.new('org.gnome.'+schema)
        for k,v in keys.items():
            if v is None:s.reset(k)
            else:s[k]=v
    Gio.Settings.sync()
    if gtk.is_file() and not gtk.is_symlink() and gtk.read_text() in [css('day'),css('night')]:
        gtk.write_text(css('day' if mode=='day' else 'night'))

if __name__=='__main__':
    action=sys.argv[1:]
    if action==['enable']:
        if not (root/'gtk/night.css').is_file() or not (data/'backgrounds/Bluebird/Night.png').is_file():
            sys.exit('Install gtk and wallpapers first.')
        if any(os.path.lexists(p) for p in [backup,timer,service,script]):
            sys.exit('Existing schedule found. Disable it before reinstalling.')
        values={}
        for schema,keys in prop('day').items():
            s=Gio.Settings.new('org.gnome.'+schema)
            values[schema]={k:v.unpack() if (v:=s.get_user_value(k)) is not None else None for k in keys}
        backup.write_text(json.dumps(values))
        units.mkdir(parents=True,exist_ok=True)
        script.write_bytes(Path(__file__).read_bytes())
        service.write_text('[Unit]\nDescription=Bluebird desktop colors\n[Service]\nType=oneshot\nExecStart=/usr/bin/python3 "%s" switch\n'%str(script).replace('%','%%').replace('"','\\"'))
        timer.write_text('[Unit]\nDescription=Bluebird local day and night\nPartOf=graphical-session.target\n[Timer]\nOnActiveSec=2s\nOnCalendar=*-*-* 07,19:00:00\nAccuracySec=1s\nPersistent=true\nOnTimezoneChange=true\n[Install]\nWantedBy=graphical-session.target\n')
        ctl('daemon-reload')
        ctl('enable','--now',timer.name)
        ctl('start',service.name)
    elif action==['switch']:
        apply('day' if 7<=time.localtime().tm_hour<19 else 'night')
    elif action==['disable'] and backup.exists():
        ctl('disable','--now',timer.name)
        ctl('stop',service.name)
        apply('restore')
        for file in [service,timer,script,backup]:file.unlink(missing_ok=True)
        ctl('daemon-reload')
    else:sys.exit('Use enable or disable with an installed schedule.')
