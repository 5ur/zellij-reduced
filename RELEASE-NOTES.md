# Zellij 0.46 → 0.47 · Kitty and Ghostty

[Upstream f9f665b](https://github.com/zellij-org/zellij/commit/f9f665b2fd9246c91a6071ac755ba2aca4de28fe) reports `0.47.0` as a development version. [0.46.2](https://github.com/zellij-org/zellij/releases/tag/v0.46.2) was stable at the time.

## Codex in a float

1. **Cmd+F** on Mac or **Alt+F** on Linux shows this tab's floats. The first opens in the current directory. Run `codex` and hit the same shortcut to hide it. It keeps running.
2. **Ctrl+O** then **i** opens the inbox across sessions. [Codex CLI 0.164+](https://zellij.dev/documentation/inbox-integrations.html) reports questions, approvals, completion and failures automatically via OSC 7501.
3. Pick a live preview. **Alt+Enter** lets you type a reply there. Press it again to stop. **Enter** jumps into the pane.
4. **Ctrl+O** then **n** jumps to the next pane that needs you. **Ctrl+O** then **Tab** returns to the last session.

For a long build, press **Ctrl+P** then **v** in its pane before hiding it.
The inbox reports completion or a lull in output. Quiet alone doesn't mean success. Repeat to stop watching.

## Keys with the applied config

| Press and release | Then pick one |
| --- | --- |
| Ctrl+P | `w` show/hide floats · `a` add another · `e` float or tile this pane · `i` pin |
| Ctrl+P | `s` add to stack · `Shift+s` switch stack titles between horizontal and vertical |
| Ctrl+P | `Shift+z` hide both bars · `Shift+f` fullscreen without UI. Repeat to restore |
| Ctrl+P | `g` ignore routine output alerts · `u` mute this pane |
| Ctrl+T | `u` mute tab · `Space` next layout · `Shift+Space` previous layout |
| Ctrl+O | `u` mute session · `r` rename (Enter saves, Esc cancels) · `←` / `→` session history |
| Ctrl+O | `w` session manager. Type to search, → expands tabs and panes, Tab opens the inbox |
| Ctrl+O | `]` focus host · `[` focus guest · `f` toggle host fullscreen in nested sessions |
| Ctrl+O | `c` settings and theme editor · `l` layouts · `p` plugins · `a` About |
| Ctrl+S | `[` / `]` jump between Zsh prompts · `m` select the command here |
| Ctrl+S | `c` copy last output · `y` copy selection · `e` edit scrollback |

**Ctrl+G** locks or unlocks Zellij. **Ctrl+Q** goes to the app, including Neovim.
**Ctrl+O** then **d** detaches, **q** asks before quitting. **Ctrl+T** then **x** stays unbound.

## What changed

- **[0.46.0](https://zellij.dev/news/terminal-inbox-session-previews/)** brought the inbox, live previews, session history, settings, popups, named layouts, horizontal stacks and hideable bars. It also improved scrolling, Unicode, Kitty images and memory use.
- **[0.46.1](https://github.com/zellij-org/zellij/releases/tag/v0.46.1)** added JSON events and a switch to skip setup. The inbox opens even when empty, actions survive renames and new panes respect `--cwd`.
- **[0.46.2](https://github.com/zellij-org/zellij/releases/tag/v0.46.2)** fixed scrollback freezes on resize, clickable paths, pastes, restored directories, pinned panes and plugin failures. Theme edits keep colours. Reloads recover after a broken theme file.
- **[0.47 preview](https://github.com/zellij-org/zellij/pull/6052)** adds **Ctrl+O** then **t** for DevTools. Try **2** for plugin errors and traces, **3** for memory or **4** for threads and clients.

Right-click for actions, drag tabs to reorder, Ctrl+drag inside a pane to draw a float. Alt+wheel jumps between prompts on both platforms.
Mouse bindings and pane borders are configurable. Keep permanent edits in dotfiles.

<details>
<summary>For custom bindings and plugins</summary>

- A `Run` binding can use `background true` and gets the source pane in `ZELLIJ_ORIGIN_PANE_ID`.
- Plugins can add settings, clickable links and popups. Shared plugins keep track of which client pressed a key.
- Upstream added a library build. For source upgrades, use `Text::from` and pass `Text` to `NestedListItem::new`. The built-in UI components replace `zellij-tile-utils`.

</details>

## Useful commands inside Zellij

| Command | What it does |
| --- | --- |
| `zellij run --floating --notify -- codex` | Start a new watched float directly |
| `zellij action apply-floating-swap-layout spread` | Put two floats side by side. Use `staggered` to go back or `enlarged` for big floats |
| `zellij action list-tabs --layout` | Check each tab's active layout |
| `zellij action list-panes -a -j` | Inspect pane IDs, commands, working directories and attention state |
| `zellij events --type pane_opened pane_focused` | Stream [JSON events](https://zellij.dev/documentation/zellij-events.html) until Ctrl+C |
| `zellij prompt notify "Done" --timeout 5s` | Show a popup without taking focus. `zellij prompt` also supports choices, input and forms |
| `zellij action set-resurrect-command -- codex resume` | Open the Codex picker on resurrection. Use `--clear` to remove the override |
| `zellij action dump-diagnostics --sections memory,plugin_errors` | Print a focused report. Add `-j` for JSON |

## What this build keeps and skips

- Sessions use `session-<pid>`. Unnamed layouts get a short hex ID. Existing files and manual names stay as they are.
- The bars drop the logo. The `󰷟 ` title prefix and Vim/Neovim suffixes keep shortcuts working after a rename, tab switch or reattach.
- Setup, tips and release popups stay off. The default preset supplies the keys above, with a few overrides from `pls apply zellij`.
- No standalone `zellij terminal`, `-T` window title, tray, web server, web sharing or remote web attach. The [remote inbox](https://github.com/zellij-org/zellij/pull/6035) needs another machine with a web server. The local inbox works on its own.

[Build and update](README.md) · [Full upstream changelog](https://github.com/zellij-org/zellij/blob/f9f665b2fd9246c91a6071ac755ba2aca4de28fe/CHANGELOG.md)
