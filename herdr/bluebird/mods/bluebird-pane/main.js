// Adapted from Herdr sheet-pane 0.1.21 (Apache-2.0). Bluebird adds gradients, status labels and terminal addresses.
import { View, div, svg, image, Background, PathBuilder } from "gpui-kit";
import { h_flex, v_flex } from "gpui-base";
import { panes, props, run, theme, home } from "herdr";

function icon(p, size, color) {
  if (!p?.icon) return null;
  return p.tint ? svg(p.icon).size(size).flex_none().text_color(color) : image(p.icon).w(size).h(size).flex_none();
}

function folder(cwd) {
  if (!cwd) return "";
  const h = home();
  return cwd === h ? "~" : cwd.startsWith(h + "/") ? "~" + cwd.slice(h.length) : cwd;
}

function programInk(theme, background) {
  const rgb = [1, 3, 5].map(i => parseInt(background.slice(i, i + 2), 16));
  const linear = channel => {
    const srgb = channel / 255;
    return srgb <= 0.04045 ? srgb / 12.92 : ((srgb + 0.055) / 1.055) ** 2.4;
  };
  const light = 0.2126 * linear(rgb[0]) + 0.7152 * linear(rgb[1]) + 0.0722 * linear(rgb[2]);
  const black = (light + 0.05) / 0.05;
  const white = 1.05 / (light + 0.05);
  const ink = black >= white ? 0 : 255;
  const mix = weight => "#" + rgb.map(channel =>
    Math.round(channel + (ink - channel) * weight).toString(16).padStart(2, "0")
  ).join("");
  const foreground = mix(1);
  return {
    ...theme, foreground, muted: foreground, dim: mix(0.78), hover: mix(0.12),
    accent: foreground, working: foreground, blocked: foreground, done: foreground,
  };
}

// Bluebird bird: a 16x8 pixel bird from the OpenCode glyph (opencode/bluebird.tsx), with a white eye.
// Motion is native loop() only: no timers, no network. Status drives the motion (see birdMotion).
const BIRD_PX = 2;
// b = body, k = beak, w = eye, f = feet, . = empty
const BIRD_BASE = [
  "..b.......bbbb..",
  "...b.....bbb.bb.",
  "..bbb...bbbwbbkk",
  "...bbbbbbbbbbb..",
  "....########....",
  ".....######.....",
  "......f..f......",
  "................",
];
// Wing down: the wingtip drops for the lower stroke of the flap.
const BIRD_FLAP = [
  "................",
  "..b.....bbb.bb..",
  "..bbb...bbbwbbkk",
  "...bbbbbbbbbbb..",
  "....########....",
  ".....######.....",
  "......f..f......",
  "................",
];
const BIRD_BEAK = "#b8702a";
const BIRD_EYE = "#ffffff";

// working: wingbeat. blocked: raised one pixel, waiting for the person. done: raised two pixels.
// Everything else (idle, shells, no status): slow bob.
function birdMotion(status) {
  if (status === "working") return "flap";
  if (status === "blocked") return "lift";
  if (status === "done") return "hop";
  return "bob";
}

function birdPixel(ch, body) {
  const cell = div().w(BIRD_PX).h(BIRD_PX);
  if (ch === ".") return cell;
  return cell.bg(ch === "k" ? BIRD_BEAK : ch === "w" ? BIRD_EYE : body);
}

function birdFrame(rows, body) {
  return v_flex().gap(0).children(
    rows.map((row) => h_flex().gap(0).children([...row].map((ch) => birdPixel(ch, body))))
  );
}

function bird(status, body) {
  const width = 16 * BIRD_PX;
  const height = 8 * BIRD_PX;
  const motion = birdMotion(status);
  if (motion === "flap") {
    return div().flex_none().relative().w(width).h(height).children([
      div().absolute().top(0).left(0).loop("opacity", { from: 1, to: 0, period: 500 }).child(birdFrame(BIRD_BASE, body)),
      div().absolute().top(0).left(0).loop("opacity", { from: 0, to: 1, period: 500 }).child(birdFrame(BIRD_FLAP, body)),
    ]);
  }
  if (motion === "bob") {
    return div().flex_none().relative().w(width).h(height).child(
      div().absolute().top(0).left(0).loop("top", { from: 0, to: BIRD_PX / 2, period: 2400 }).child(birdFrame(BIRD_BASE, body))
    );
  }
  const offset = motion === "lift" ? -BIRD_PX / 2 : -BIRD_PX;
  return div().flex_none().relative().w(width).h(height).child(
    div().absolute().top(offset).left(0).child(birdFrame(BIRD_BASE, body))
  );
}

export default class Pane extends View {
  init() { this.hovered = false; }

  button(t, id, icon, command, args) {
    return div()
      .id(id)
      .p(3)
      .rounded(4)
      .text_color(t.dim)
      .hover((s) => s.bg(t.hover).text_color(t.foreground))
      .on_click((_e, cx) => {
        cx.stop_propagation();
        run(command, args);
      })
      .child(svg(`mods/pane/${icon}.svg`).size(14));
  }

  render() {
    const pane = props()?.pane;
    const all = panes();
    const p = all.find(p => p.pane === pane);
    if (!p) return div();
    const base = theme();
    const background = p.focused ? "#1753bc" : null;
    const night = base.background.toLowerCase().startsWith("#081838");
    const shades = p.focused ? ["#337ef1","#103daf"] : night ? ["#284f80","#15335a"] : ["#ffffff","#c4def7"];
    const rect = PathBuilder.fill().move_to("0%", "0%").line_to("100%", "0%").line_to("100%", "100%").line_to("0%", "100%").close().build();
    const t = background ? programInk(base, background) : base;
    // A program that sets no title leaves the terminal's address ("t16"): that isn't a name.
    const title = p.title && p.title !== p.terminal && !/^t\d+$/.test(p.title) ? p.title : null;
    const name = p.name || ((p.program?.agent || p.program?.shell) && p.program.name) || title || p.program?.name || "terminal";
    const pic = icon(p.program, 14, p.focused ? t.foreground : t.dim);
    const st = p.status;
    return h_flex()
      .id(`pane-head-${pane}`)
      .size_full()
      .px(14)
      .gap(8)
      .items_center()
      .relative().child(globalThis.window.paint_path(rect, Background.linear_gradient(180, shades[0], shades[1])).absolute().top(0).left(0).size_full())
      .text_size(14)
      .on_hover((hovered, cx) => { this.hovered = hovered; cx.notify(); })
      .on_click(() => run("pane.focus", { pane }))
      .child(bird(st, p.focused ? t.foreground : base.accent))
      .when(Boolean(pic), (el) => el.child(div().flex_none().opacity(p.focused || background ? 1 : 0.6).child(pic)))
      .child(div().flex_none().truncate().max_w(260).font_medium().text_color(p.focused ? t.foreground : t.muted).child(name))
      .when(Boolean(p.terminal), el => el.child(div().flex_none().rounded(5).px(5).bg(p.focused ? "#092e87" : t.chrome).text_color(p.focused ? "#ffffff" : t.foreground).text_size(12).child(p.terminal)))
      .when(p.zoomed, el => el.child(h_flex().id(`ph-zoomed-${pane}`).flex_none().h(20).px(7).gap(5).items_center().rounded(6)
        .bg(t.accent + "24").text_size(11).font_medium().text_color(t.accent).cursor_pointer()
        .hover(s => s.bg(t.accent + "38")).tooltip("Show all panes")
        .on_click((_e, cx) => { cx.stop_propagation(); run("pane.zoom", { pane }); })
        .child(svg("mods/pane/unzoom.svg").size(12))
        .child(`Zoomed · ${all.filter(o => o.tab === p.tab).length} panes`)))
      .child(div().flex_1().truncate().text_color(t.dim).child(p.branch ? `${folder(p.cwd)} · ${p.branch}` : folder(p.cwd)))
      .when(!this.hovered && !p.zoomed && st !== "blocked", el => el.child(div().text_size(12).text_color(p.focused ? "#ffffff" : t.muted).child(p.focused ? "Focused" : st ? st[0].toUpperCase()+st.slice(1) : "")))
      .when(st === "working", el => el.child(svg("mods/workspace-chrome/spinner.svg").size(12).flex_none().text_color(t.working).spin(900)))
      .when(st === "blocked", el => el.child(div().flex_none().px(6).h(18).flex().items_center().rounded(5).bg(t.blocked + "26").text_size(10.5).font_semibold().text_color(t.blocked).child("Needs you")))
      .when(st === "done", el => el.child(div().size(7).flex_none().rounded(4).bg(t.done)))
      .when(this.hovered, el => el
        .child(this.button(t, `ph-r-${pane}`, "split-right", "pane.split", { direction: "right", pane }))
        .child(this.button(t, `ph-d-${pane}`, "split-down", "pane.split", { direction: "down", pane }))
        .child(this.button(t, `ph-z-${pane}`, p.zoomed ? "unzoom" : "zoom", "pane.zoom", { pane }))
        .child(this.button(t, `ph-x-${pane}`, "close", "pane.close", { pane })));
  }
}
