#!/bin/bash
set -eu
cd "$(dirname "$0")"
base=$(mktemp -d)
export HOME="$base/Guest User"
export XDG_CONFIG_HOME="$HOME/.config" XDG_DATA_HOME="$HOME/.local/share"
args='gtk wallpapers opencode terminal herdr-colors'
if [[ -n "${1:-}" ]]; then
  mkdir -p "$XDG_CONFIG_HOME/herdr-app/"{layouts,mods/sheet-pane}
  cp "$1/layouts/main.json" "$XDG_CONFIG_HOME/herdr-app/layouts/"
  cp "$1/mods/sheet-pane/main.js" "$XDG_CONFIG_HOME/herdr-app/mods/sheet-pane/"
  args="$args herdr"
fi
python3 bluebird.py preview $args >/dev/null
test ! -e "$XDG_DATA_HOME/bluebird-suite"
python3 bluebird.py install $args >/dev/null
python3 bluebird.py install $args >/dev/null
if [[ -n "${1:-}" ]]; then herdr-app check "$XDG_CONFIG_HOME/herdr-app/mods/bluebird-pane"; fi
python3 - <<'PY'
import json,os,pathlib
p=pathlib.Path(os.environ["XDG_CONFIG_HOME"])
for f in p.rglob('*.json'): json.loads(f.read_text())
try:import gi
except ImportError:pass
else:
 gi.require_version('Gtk','4.0')
 from gi.repository import Gtk
 provider=Gtk.CssProvider()
 errors=[]
 provider.connect('parsing-error',lambda p,s,e:errors.append(str(e)))
 provider.load_from_path(str(p/'gtk-4.0/gtk.css'))
 assert not errors,errors
PY
echo 'edited' >> "$XDG_CONFIG_HOME/opencode/tui.json"
python3 bluebird.py remove
grep -q edited "$XDG_CONFIG_HOME/opencode/tui.json"
test ! -f "$XDG_CONFIG_HOME/gtk-4.0/gtk.css"
if python3 bluebird.py install opencode wallpapers 2>/dev/null; then exit 1; fi
test ! -f "$XDG_DATA_HOME/backgrounds/Bluebird/Night.png"
echo 'Safe install, repeat install, uninstall and conflict tests passed'
