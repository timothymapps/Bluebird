# Bluebird · v1.0.0

A day and night desktop kit for Ubuntu. Bluebird combines bright terminal colors, stepped pixel art and glassy blues. [Explore the gallery](https://timothymapps.github.io/Bluebird/) · [Download the ZIP](https://github.com/timothymapps/Bluebird/releases/download/v1.0.0/Bluebird-v1.0.0.zip) · [Release notes](https://github.com/timothymapps/Bluebird/releases/tag/v1.0.0)

![Bluebird Night desktop concept](previews/Desktop-Night.png)

The desktop image is a concept with sample conversations. The Files, Chrome and OpenCode previews show the running apps. Your layout, fonts and window decorations will vary.

## Herdr community layout

[See the Herdr recipe and preview](herdr/bluebird/RECIPE.md) · [Browse the ready-to-copy files](herdr/bluebird/)

The standalone layout works without the desktop installer. Copy the layout, pane mod **and both themes** as described in the recipe. The pane header includes the Bluebird pixel bird, so Codex, Claude Code and OpenCode panes share the same status-aware companion. The community folder is on the main branch, separate from the original v1.0.0 archive.

## Try one piece

- **Wallpaper** — open [Lagoon Day](wallpapers/Day.png) or [Lagoon Night](wallpapers/Night.png) and choose Set as Background. The SVG sources are included.
- **Chrome** — keep the chrome folder somewhere permanent. Open `chrome://extensions`, enable Developer mode, choose **Load unpacked**, then select `chrome/Bluebird-Night` or `chrome/Bluebird-Day`. Return Developer mode to its previous state. Each theme contains a manifest and a PNG. Choose the other folder to switch. Use Settings → Appearance to reset. Website content keeps its own styling.
- **JetBrains** — experimental for build 263 and later. Close your projects first. Use Settings → Plugins → gear → Install Plugin from Disk and choose `jetbrains/bluebird.jar`. Select Bluebird Day or Night in Appearance. The archive contains only theme data. Its generator is `jetbrains/jet.py`. Remove it through Plugins. Runtime compatibility still needs testing across IDEs.

## Install on Ubuntu

Extract the ZIP and open a terminal inside the Bluebird folder. To verify the download first, save the .sha256 file beside the ZIP and run `sha256sum -c Bluebird-v1.0.0.sha256`.

Use Python 3.10+ from the extracted folder, as your own user. Select any combination of components. The first command lists destinations without writing. The second installs. The installer refuses to replace existing configuration files.

```sh
python3 bluebird.py preview wallpapers gtk terminal
python3 bluebird.py install wallpapers gtk terminal
```

- **wallpapers** copies both variants into the user backgrounds directory. Select a wallpaper manually or enable the schedule below.
- **gtk** styles GTK 4 and Files, plus GTK 3 with Night initially selected. Reopen apps to refresh. GTK 4 follows system appearance. Some sandboxed apps ignore user styles. Existing gtk.css files are left intact. To merge manually, keep ubuntu/ together and import its gtk4.css from your GTK 4 stylesheet using an absolute file URI. Use day.css or night.css for GTK 3.
- **terminal** adds the Bluebird palette to Ptyxis. Choose it under profile colors, then choose system appearance.
- **opencode** installs the palette and local TUI plugin for OpenCode 1.19.6. Restart the client. If you already have tui.json or tui.jsonc, copy bluebird-temple.json into your OpenCode themes folder. Set the theme field to bluebird-temple and add the absolute file URI of bluebird.tsx to the plugin array in your TUI configuration. Keep provider settings separate. Other major versions may use different theme formats.
- **herdr** builds a layout from your installed Herdr 0.1.21 main layout and installs Bluebird's pane header with the bird companion. Run Herdr once before installing. Switch with `herdr-app do layout.switch --name bluebird`. Use Ctrl+Shift+B to toggle the sidebar. Your terminals and splits stay yours. To reproduce the concept, arrange three panes with a wider center column. If your version has different header code, choose **herdr-colors** alone and select a Bluebird theme in Settings.

```sh
python3 bluebird.py preview opencode herdr
python3 bluebird.py install opencode herdr
```

## Optional GNOME schedule

After installing gtk and wallpapers, run `python3 schedule.py enable`. Requires systemd user services, GNOME, and Python GObject bindings. At 07:00 and 19:00 local time, the timer sets the GNOME color scheme, wallpaper, GTK 3 import and, when available, Ubuntu Dock color, opacity and height. It checks again at login. Chrome's custom themes switch manually. The schedule saves the prior desktop settings. To turn it off and restore those settings, run `python3 schedule.py disable`.

## Remove

Switch away from Bluebird in Herdr, Ptyxis and any other app using it. Disable the schedule first if enabled. Run `python3 bluebird.py remove` to remove all unmodified installer-managed files. Modified files remain for manual review. If you selected an installed wallpaper manually, choose another before removal. Chrome and JetBrains are managed separately.

## Compatibility and privacy

Built on Ubuntu 26.04 with GNOME 50, Nautilus 50, GTK 4.22 and Chrome 159. The pixel sidebar uses Nautilus CSS selectors that may change. Use DejaVu Sans Mono for the closest match. The kit includes no chat history, credentials, provider setup, shared accounts or agent permissions. The optional OpenCode plugin draws a text logo and prompt accent. The installer uses local files only.

Run `bash test.sh` for a disposable-home smoke test. To include a Herdr layout check, pass the path to an existing Herdr config directory. The test copies two source files and checks the generated header in isolation.

The screenshots illustrate third-party applications and their marks. Bluebird is an independent project. The original project files are awaiting a license selection. Third-party names, logos and application interfaces belong to their respective owners.
