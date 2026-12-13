export default {
  id: "bluebird-temple-ui",
  async tui(api) {
    const t = () => api.theme.current
    api.slots.register({
      slots: {
        home_logo() {
          return <box alignItems="center">
            <text fg={t().secondary}>{"  ▀▄     ▄██▀█▄    "}</text>
            <text fg={t().secondary}>{"  ▀██▄▄▄██████"}<span style={{fg:t().warning}}>{"▀▀ "}</span></text>
            <text fg={t().secondary}>{"    ▀██████▀      "}</text>
            <text fg={t().primary}>{"      ▀  ▀        "}</text>
            <text fg={t().primary}>{"╔══════════════════════════╗"}</text>
            <text fg={t().primary}>{"║ "}<span style={{fg:t().text}}>{" O P E N "}</span><span style={{fg:t().secondary}}>{"C O D E "}</span>{" ░▒▓██  " }{"║"}</text>
            <text fg={t().primary}>{"╚══════════════════════════╝"}</text>
          </box>
        },
        session_prompt_right() { return <text fg={t().primary}>{"░▒▓"}</text> },
      }
    })
  }
}
