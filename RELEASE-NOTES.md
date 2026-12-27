# Zellij 0.46 → 0.47 preview

[What changed](#what-changed) · [Shortcuts](#shortcuts) · [Commands](#commands-inside-zellij) · [Update and restart](README.md#update-from-dotfiles)

[Zellij f9f665b](https://github.com/zellij-org/zellij/commit/f9f665b2fd9246c91a6071ac755ba2aca4de28fe)
reports `0.47.0`, a development build after 0.46.2. The shortcuts use my dotfiles.

## Codex in a floating pane

1. Press **Cmd+F** on macOS or **Alt+F** on Linux. The first floating pane
   opens in the current directory. Run `codex`. Press the same shortcut to
   hide or show this tab's floating panes. Codex keeps running.
2. **Ctrl+O** then **i** opens the inbox across sessions.
   [Codex CLI 0.164+](https://zellij.dev/documentation/inbox-integrations.html)
   reports questions, approval requests, completed tasks and failures automatically.
3. Select a live preview. **Alt+Enter** lets you reply there. Press it again
   to return to the inbox. **Enter** from the inbox jumps to the pane.
4. To skip the inbox, press **Ctrl+O** then **n** for the next alert.
   **Ctrl+O** then **Tab** returns to the last session.

## Shortcuts

Press and release the mode shortcut, then press the key in the table.

| After Ctrl+P | Panes |
| --- | --- |
| w | Show or hide floating panes |
| a | Add a floating pane |
| e | Switch between floating and tiled |
| i | Pin or unpin a floating pane |
| s | Add a pane to the stack |
| Shift+S | Switch stack titles between horizontal and vertical |
| z | Toggle pane borders |
| Shift+Z | Toggle the tab and status bars |
| Shift+F | Toggle fullscreen without bars or borders |
| v | Toggle alerts when a command finishes or goes quiet |
| g | Toggle alerts for new output |
| u | Mute or unmute the pane |

| After Ctrl+T | Tabs |
| --- | --- |
| Space or Shift+Space | Next or previous layout |
| u | Mute or unmute the tab |
| x | Unbound to prevent accidental closes |

Right-click for actions. Drag tabs to reorder them. **Ctrl+drag** inside a pane
draws a floating pane. Mouse bindings and pane borders are configurable.

| After Ctrl+O | Sessions |
| --- | --- |
| i | Open the inbox |
| n | Jump to the next pane that needs attention |
| Tab | Return to the last session |
| w | Open the session manager. Type to search, → to expand, Tab for the inbox |
| r | Rename the session. Enter saves, Esc cancels |
| ← or → | Go back or forward through session history |
| `]` or `[` | Focus the host or guest in nested sessions |
| f | Toggle host fullscreen |
| u | Mute or unmute the session |
| c | Open settings and the theme editor |
| t | Open DevTools |
| l | Manage layouts |
| p | Manage plugins |
| a | Open About |
| d | Detach and leave jobs running |
| q | Ask before quitting and stopping the session's jobs |

**Ctrl+G** toggles locked mode. **Ctrl+Q** passes through to the active app,
including Neovim.

| After Ctrl+S | Zsh scrollback |
| --- | --- |
| `[` or `]` | Jump to the previous or next prompt. Alt+wheel also works on both platforms |
| c | Copy the last command's output |
| m | Select the command at the current scroll position and its output |
| y | Copy the selection |
| e | Open the scrollback in the editor |

## What changed

- [**0.46.0**](https://zellij.dev/news/terminal-inbox-session-previews/) added the inbox,
  live previews, session history, settings, popups, named layouts and horizontal
  stacks. You can hide both bars. Scrolling is faster, memory use is lower
  and Zellij handles Unicode and Kitty images better.
- [**0.46.1**](https://github.com/zellij-org/zellij/releases/tag/v0.46.1) added JSON events
  and an option to skip setup. The inbox opens even when empty, actions work
  after a session rename and new panes respect `--cwd`.
- [**0.46.2**](https://github.com/zellij-org/zellij/releases/tag/v0.46.2) fixed a freeze
  when resizing a pane while reading scrollback. It also fixed path detection,
  bracketed paste, pinned panes and working directories in restored sessions.
  Theme edits preserve colours and a broken theme file no longer blocks reloads.
- [**0.47 preview**](https://github.com/zellij-org/zellij/pull/6052) adds DevTools.
  Press **Ctrl+O** then **t**. Use **2** for plugin errors and traces, **3** for
  memory or **4** for threads and clients. The [remote inbox](https://github.com/zellij-org/zellij/pull/6035)
  needs a Zellij web server on the other machine. The local inbox works on its own.

This build omits the standalone terminal, tray and web sharing. My config
skips setup, tips and release popups. For permanent changes, edit
`misc/zellij/config.kdl.tmpl` in dotfiles and run `pls apply zellij`.

## Commands inside Zellij

| Task | Command |
| --- | --- |
| Start Codex in a floating pane | `zellij run --floating -- codex` |
| Get an alert when a build finishes or goes quiet | `zellij run --floating --notify -- make` |
| Put two floating panes side by side | `zellij action apply-floating-swap-layout spread` |
| Show each tab's layout | `zellij action list-tabs --layout` |
| List pane IDs, commands, directories and alerts | `zellij action list-panes -a -j` |
| Stream [JSON events](https://zellij.dev/documentation/zellij-events.html) until Ctrl+C | `zellij events --type pane_opened pane_focused` |
| Show a popup without taking focus | `zellij prompt notify "Done" --timeout 5s` |
| Use the Codex picker when restoring this pane | `zellij action set-resurrect-command -- codex resume` |
| Clear the restore command | `zellij action set-resurrect-command --clear` |
| Check memory and plugin errors | `zellij action dump-diagnostics --sections memory,plugin_errors` |

Replace `spread` with `staggered` for the default layout or `enlarged`
for bigger panes. `zellij prompt` also supports choices, input and forms.
Add `-j` to `dump-diagnostics` for JSON.

<details>
<summary>Custom bindings and plugins</summary>

- A `Run` binding can use `background true`. The command gets the source pane ID in `ZELLIJ_ORIGIN_PANE_ID`.
- Plugins can add settings, clickable links and popups. Shared plugins track which client pressed a key. Failed commands now return errors without crashing the plugin.
- Zellij can run as a library. When updating plugins, replace `Text::new` with `Text::from` and pass `Text` to `NestedListItem::new`. Built-in UI components replace `zellij-tile-utils`.

</details>

[Full upstream changelog](https://github.com/zellij-org/zellij/blob/f9f665b2fd9246c91a6071ac755ba2aca4de28fe/CHANGELOG.md)
