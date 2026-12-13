"""Bluebird • local, opt-in installer for Linux."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

src = Path(__file__).resolve().parent
home = Path.home()
config = Path(os.getenv('XDG_CONFIG_HOME') or home/'.config')
data = Path(os.getenv('XDG_DATA_HOME') or home/'.local/share')
state = data/'bluebird-suite'
record = state/'installed.json'
files = {}


def add(path, content):
    files[path] = content.encode() if isinstance(content, str) else content


def bundle(folder, target):
    for f in sorted((src/folder).iterdir()):
        if f.is_file():
            add(target/f.name, f.read_bytes())


def herdr():
    base = config/'herdr-app'
    bundle('herdr', base/'themes')
    layout = json.loads((base/'layouts/main.json').read_text())
    layout.update(theme={'light': 'bluebird-day', 'dark': 'bluebird-night'},
                  ui_font='Ubuntu Sans', terminal_padding=[8, 10], terminal_line_height=1.05)
    layout['options']['pane_gaps']['default'] = '8'
    def visit(n):
        if n['id'] == 'sidebar':
            n['hidden'] = True
        if n['id'] == 'sheet-left-margin':
            n['hidden'] = False
        if n['id'] == 'main':
            pane = n['content']['pane']
            pane.update(veil=0.035, focus={'color':'accent','width':2})
            pane['header'].update(height=38,program_background=False,content={'mod':'bluebird-pane'})
        for child in n.get('children', []):
            visit(child)
    visit(layout)
    js = (base/'mods/sheet-pane/main.js').read_text()
    changes = {
        'View, div, svg, image }': 'View, div, svg, image, Background, PathBuilder }',
        'const background = p.program_background;': '''const background = p.focused ? "#1753bc" : null;
    const night = base.background.toLowerCase().startsWith("#081838");
    const shades = p.focused ? ["#337ef1","#103daf"] : night ? ["#284f80","#15335a"] : ["#ffffff","#c4def7"];
    const rect = PathBuilder.fill().move_to("0%", "0%").line_to("100%", "0%").line_to("100%", "100%").line_to("0%", "100%").close().build();''',
        '.when(!background, el => el.bg(t.background))': '.relative().child(globalThis.window.paint_path(rect, Background.linear_gradient(180, shades[0], shades[1])).absolute().top(0).left(0).size_full())',
        '.text_size(12.5)': '.text_size(14)',
        '.child(name))': '''.child(name))
      .child(div().flex_none().rounded(5).px(5).bg(p.focused ? "#092e87" : t.chrome).text_color(p.focused ? "#ffffff" : t.foreground).text_size(12).child(p.terminal))''',
        '.when(st === "working",': '''.when(!this.hovered && !p.zoomed && st !== "blocked", el => el.child(div().text_size(12).text_color(p.focused ? "#ffffff" : t.muted).child(p.focused ? "Focused" : st || "")))
      .when(st === "working",'''
    }
    for old,new in changes.items():
        if js.count(old) != 1:
            raise SystemExit('Herdr header differs from 0.1.21. Install the colors with herdr-colors instead.')
        js = js.replace(old,new)
    add(base/'mods/bluebird-pane/main.js',js)
    add(base/'mods/bluebird-pane/mod.json','{"place":"none","title":"Bluebird pane"}')
    add(base/'layouts/bluebird.json',json.dumps(layout, indent=2))


def plan(parts):
    if 'wallpapers' in parts:
        bundle('wallpapers',data/'backgrounds/Bluebird')
    if 'gtk' in parts:
        bundle('ubuntu',state/'gtk')
        for version, name in [('4','gtk4'),('3','night')]:
            url = (state/'gtk'/(name+'.css')).as_uri()
            add(config/f'gtk-{version}.0/gtk.css',f'@import url("{url}");\n')
    if 'terminal' in parts:
        add(data/'org.gnome.Ptyxis/palettes/Bluebird.palette',(src/'ubuntu/Bluebird.palette').read_bytes())
    if 'opencode' in parts:
        folder = config/'opencode'
        if (folder/'tui.jsonc').exists():
            raise SystemExit('Existing tui.jsonc detected. See manual setup in README.md.')
        add(folder/'themes/bluebird-temple.json',(src/'opencode/bluebird-temple.json').read_bytes())
        add(state/'bluebird.tsx',(src/'opencode/bluebird.tsx').read_bytes())
        add(folder/'tui.json',json.dumps({'theme':'bluebird-temple','plugin':[(state/'bluebird.tsx').as_uri()]},indent=2))
    if 'herdr-colors' in parts:
        bundle('herdr',config/'herdr-app/themes')
    if 'herdr' in parts:
        herdr()


def digest(content):
    return hashlib.sha256(content).hexdigest()


def remove():
    if (state/"schedule.json").exists(): raise SystemExit("Run python3 schedule.py disable first.")
    if not record.is_file():
        raise SystemExit('No Bluebird installation record found.')
    saved = json.loads(record.read_text())
    for name, key in list(saved.items())[::-1]:
        p = Path(name)
        if not (p.is_relative_to(config) or p.is_relative_to(data)) or '..' in p.parts:
            raise SystemExit('Unexpected path in install record')
        if p.is_symlink() or (p.exists() and (not p.is_file() or digest(p.read_bytes()) != key)):
            print('Keeping modified file',p)
            continue
        p.unlink(missing_ok=True)
        del saved[name]
    if saved:
        record.write_text(json.dumps(saved,indent=2))
    else:
        record.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['preview','install','remove'])
    parser.add_argument('parts',nargs='*')
    args=parser.parse_args()
    if args.action=='remove':
        if args.parts:
            parser.error('remove takes no components')
        return remove()
    if not args.parts or set(args.parts)-{'gtk','wallpapers','terminal','opencode','herdr','herdr-colors'}:
        parser.error('Choose one or more of gtk wallpapers terminal opencode herdr herdr-colors')
    plan(args.parts)
    saved=json.loads(record.read_text()) if record.exists() else {}
    conflicts=[]
    for path,content in files.items():
        if path.is_symlink() or path.exists():
            if path.is_file() and not path.is_symlink() and saved.get(str(path))==digest(content)==digest(path.read_bytes()):
                continue
            conflicts.append(str(path))
        else:
            print('Create',path)
    if conflicts:
        raise SystemExit('Existing files left untouched. See README.md.\n'+'\n'.join(conflicts))
    if args.action=='install':
        state.mkdir(parents=True,exist_ok=True)
        for path,content in files.items():
            if str(path) in saved and path.exists():
                continue
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:
                f.write(content)
            saved[str(path)]=digest(content)
            tmp=record.with_suffix('.tmp')
            tmp.write_text(json.dumps(saved,indent=2))
            tmp.replace(record)
        print('Installed. See README.md for activation steps.')


if __name__=='__main__':
    main()
