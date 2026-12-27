# zellij-reduced

Zellij for Kitty and Ghostty, without the web server or standalone terminal.
Plugins can still make HTTP requests.

[Shortcuts and 0.46 → 0.47 release notes](RELEASE-NOTES.md) · [Latest build](https://github.com/5ur/zellij-reduced/releases/latest)

## Update from dotfiles

```sh
dld update zellij
pls apply zellij
pls check zellij
```

**Running sessions keep their old server.** No need to restart Kitty or Ghostty.

- **Keep Codex running.** Press **Ctrl+O** then **d** to detach. Run `zellij`
  from the outer shell to start a session on the new binary. To return to
  Codex, detach again, find the old session with `zellij ls` and run
  `zellij attach <name>`.
- **Reuse the session name and layout.** Wait for jobs to finish.
  Run `zellij action save-session` inside Zellij. Press **Ctrl+O** then **q**
  and choose **Quit**. This ends the session's jobs. From the outer shell,
  run `zellij attach <name>` to restore the layout with new processes.

## What the patches change

- [Tab bars](patches/0001-remove-bar-label.patch) show the session name without
  the Zellij label in both the default and compact layouts.
- [Session names](patches/0003-session-names.patch) default to `session-<pid>`.
  Zellij adds `-2`, `-3` and so on to avoid live or saved names. Plugins use
  12 hex characters for automatic names, including unnamed layouts.
- [Window titles](patches/0004-terminal-title-marker.patch) start with `󰷟` and a space.
  Kitty, Hammerspoon and Kanata use that prefix and the Neovim (` — `) or Vim
  (` — `) suffix to route shortcuts.
- [Reattaching](patches/0005-refresh-attached-titles.patch) refreshes the title
  for each client so editor shortcuts work immediately in tiled and floating panes.

## Build from upstream

Run `gh workflow run build.yml --ref main` from this repo or choose
**Run workflow** in [GitHub Actions](https://github.com/5ur/zellij-reduced/actions/workflows/build.yml).
Both targets compile on GitHub.

| Platform | Rust target | Archive |
| --- | --- | --- |
| macOS · Apple M5 | `aarch64-apple-darwin` | `zellij-macos-aarch64-m5.tar.gz` |
| Linux · x86-64-v4 | `x86_64-unknown-linux-musl` | `zellij-linux-x86_64-v4.tar.gz` |

Each archive contains just `zellij`. Download `SHA256SUMS` alongside the archive
and run `sha256sum --ignore-missing -c SHA256SUMS` to verify it.

The [workflow](.github/workflows/build.yml) takes one commit from
[upstream main](https://github.com/zellij-org/zellij/commits/main), applies
`patches/*.patch` in filename order and builds the plugins once on Linux.
Both targets share the patched source and plugins.

If a **patch fails**, update it against the commit in the error or append
`.disabled` to its filename. Push the change and start a new build.

If **publishing fails**, choose **Re-run failed jobs**. The workflow restores
a missing tag at the original commit in this repo. It stops if the lookup
fails or the tag points elsewhere.

Run the workflow tests locally with `python3 -B -m unittest discover -s tests -v`.
