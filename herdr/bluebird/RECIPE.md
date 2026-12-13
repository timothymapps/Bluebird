# Bluebird

A Herdr workspace inspired by TempleOS and Frutiger Aero. A cobalt header and a bright outline mark the active terminal. Each pane shows its address beside the program name, so you can tell two sessions of the same agent apart. Switch between a warm ivory desktop and a midnight blue one without rearranging your terminals.

![Bluebird](preview.png)

## What you see

A 46 px tab strip spans the workspace. Below it the current tab fills the window with resizable panes, 8 px gaps and rounded 11 px corners by default. The left sidebar starts hidden. Open it for spaces and agents, with a search area on top and a 32 px footer. It starts at 268 px wide and can collapse to a rail. The optional right panel is 368 px wide and switches between files and changes.

Each 38 px header shows the Bluebird pixel bird, program icon when available, pane name, a small terminal address badge, the directory and optional Git branch, then focus or status. The bird uses the Bluebird theme accent and gently bobs while idle, flaps while its terminal is working, and lifts when blocked or done. Header text is 14 px, badges 12 px. Use Ubuntu Sans for the interface with the system fallback, and keep the user's terminal font. Leave 8 px above and below terminal text, 10 px on each side, and use 1.05 line height.

Night uses #081838 behind text, #dceaff for text, #102d57 around the panes and #7df9ff for focus. Day uses #fffef6, #102d5b, #cceaff and #123ec4 respectively. The focused header fades from #337ef1 to #103daf. Unfocused headers fade from #284f80 to #15335a at night or white to #c4def7 by day. The selected pane has a 2 px outline when split. Other panes have a light 3.5% veil.

## How it behaves

- Click a header to focus its pane. The focused header reads **Focused**. A working agent has a spinner, a blocked agent shows **Needs you**, and a finished agent has a dot. An idle agent has no extra marker. In unfocused headers, the state name appears when available. Plain shells can have no reported status.
- Hover over a header to reveal split right, split down, zoom or restore, and close. These buttons act on that pane. Closing a pane ends its terminal. Zoom shows the pane count and a clickable way back.
- With the default Linux bindings, Ctrl+Shift+B toggles the sidebar and Ctrl+Shift+Z toggles pane zoom. Drag dividers to resize. Existing shortcuts and tab arrangements stay in place.
- The light and dark variants follow Herdr's appearance setting. No timer or additional desktop software is required.

## Built from

Start from Herdr's main layout. The root row contains the hidden sidebar column and the work column. The sidebar uses the shipped sheet-side mod with top, spaces, agents and foot roles. The work column contains sheet-tabs, a work-body row and a bottom margin. Inside work-body, put the sheet between two 8 px margins. The sheet holds the active tab block and a hidden panel with a stack of shipped files and changes blocks using the bare setting.

Use bluebird-pane as the per-pane header. Read the pane ID from props(), look up the live pane in panes(), use theme() and home() for colors and paths, and render a gradient with GPUI's PathBuilder and Background. The 16×8 pixel bird uses the OpenCode home glyph silhouette and adapts to the current theme accent. Native `loop()` animation follows the live pane status. Use the live terminal address for the badge. Use run() with pane.focus, pane.split, pane.zoom and pane.close. The header uses the bundled pane and workspace-chrome SVGs and Herdr's program icons. It does not run external programs, access the network or read user documents.

The preview shows three terminals with staged output. The pixel landscape, file tree and palette are sample terminal content. The layout does not start processes, install artwork or impose a specific pane count.

## Watch out

This build targets herdr-app 0.1.21. Read the files first. Copy layouts/bluebird.json, mods/bluebird-pane/ **and both JSON files under themes/** into the matching folders under the Herdr app home. Keep the stock mods installed. Resolve name conflicts before copying and update references together. Keep the existing workspace and key bindings. Short headers may truncate the directory or branch. Existing layout overrides can change the sidebar, pane gaps or theme.

The layout and header adapt Herdr's main layout and sheet-pane with a different palette, spacing, focus treatment and status badges. See LICENSE-HERDR for the upstream Apache 2.0 license.

## Done when

1. Run `herdr-app check ~/.config/herdr-app/mods/bluebird-pane` and `herdr-app do layout.switch --name bluebird`. Confirm `herdr-app status` reports no errors.
2. Split a test pane right, then split the right pane down to reproduce the preview geometry. Check that the badges match the addresses in `hc ls --table`.
3. Move focus, zoom, restore and toggle the sidebar. The highlight moves and the same terminals remain open.
4. Check both appearances. Confirm the background changes from ivory to midnight and that status markers remain legible. Switch back to the previous layout to leave Bluebird.
