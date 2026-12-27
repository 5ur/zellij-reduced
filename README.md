# zellij-reduced

[0.46 → 0.47 release notes and shortcuts](RELEASE-NOTES.md) · [Latest build](https://github.com/5ur/zellij-reduced/releases/latest)

Run **Build custom Zellij** in Actions or `gh workflow run build.yml` on
`main`. Both runners build the same [upstream commit](https://github.com/zellij-org/zellij/commits/main).
Update with `dld update zellij`, then run `pls apply zellij` in dotfiles.

| Release asset | Rust target | CPU |
| --- | --- | --- |
| `zellij-linux-x86_64-v4.tar.gz` | `x86_64-unknown-linux-musl` | `x86-64-v4` |
| `zellij-macos-aarch64-m5.tar.gz` | `aarch64-apple-darwin` | `apple-m5` |

Each archive contains one executable named `zellij`. Check the archives with
`sha256sum -c SHA256SUMS`. The release also lists both binary hashes.

## Using the new binary

**Keep Codex running** by pressing **Ctrl+O** then **d** to detach.
Run `zellij` at the outer shell for a fresh session on the new binary.
`zellij ls` lists sessions. `zellij attach <name>` returns to the old server
while it's running. Kitty and Ghostty can stay open.

**Reuse the same name and layout** once your jobs finish. Run
`zellij action save-session`, press **Ctrl+O** then **q** and choose **Quit**.
That ends the session's processes. Run `zellij attach <name>` from the outer
shell to restore the saved layout with new processes.

## What's different

Cargo builds the multiplexer with `--no-default-features --features vendored_curl`.
This keeps plugin HTTP support and leaves out the web server and the standalone
`zellij terminal` window. Kitty and Ghostty still start plain shells.

- [Bars](patches/0001-remove-bar-label.patch) keep the session name and drop
  the permanent Zellij label in both layouts.
- [Automatic names](patches/0003-session-names.patch) use `session-<pid>`,
  then `-2`, `-3`, etc. Upstream still checks live and resurrectable sessions
  and limits the search to 1,000 names. Plugins requesting a random name
  get a fresh 12-digit hex ID, including when saving unnamed layouts.
  Manual names stay untouched.
- [Window titles](patches/0004-terminal-title-marker.patch) start with `󰷟 `
  (including the space). Kitty, Hammerspoon and Kanata use it to route keys.
  The focused pane still supplies the Vim and Neovim suffixes after a rename.
- [Title caching](patches/0005-refresh-attached-titles.patch) keeps one title
  per client. Reattaching to a tiled or floating pane restores shortcuts
  immediately, even when the editor hasn't changed its title.

Only `patches/*.patch` run, in filename order. Rename one to `.patch.disabled`
to skip it. An empty directory gives upstream behavior with the same CLI-only
Cargo flags. A stale patch fails the build and names the upstream revision.

## Build and recovery

Linux applies the patches and runs upstream's `xtask` once for both targets.
The plugin cache matches the upstream revision, compiler, patches and workflow.
Missing or empty assets and changes to the lockfile fail the build. Both
compilers use the same Git archive, with separate Rust caches per target.
The Mac job needs neither Homebrew nor Protobuf.

Retry **Re-run failed jobs** after a publish failure. The run reserves its tag
before compilation and restores a deleted tag at the original build commit.
A failed lookup or a tag pointing elsewhere stops publication.

Run `python3 -B -m unittest discover -s tests -v` locally. The tests exercise
the workflow with disposable Git repositories and fake Cargo and GitHub CLI
commands. Rust stays on the runners.
