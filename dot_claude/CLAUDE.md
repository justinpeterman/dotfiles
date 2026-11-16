# Development environment

## Node & package managers — mise
- Manager: `mise` (Homebrew, shared Brewfile). Replaces the old fnm + Corepack setup.
- One tool-version manager across personal development, CI, and servers. No system-wide Node install (no Homebrew/nvm node).
- Exception: `~/.config/mise/config.toml` pins a mise-global `node` — global `npm:` backend tools (e.g. `claude-auto-retry`) ship shims that `exec node`, so they break with `exec: node: not found` when nothing is pinned. Per-repo `mise.toml` pins still take precedence; the global pin is only the fallback for tools installed outside any project.
- Each repo pins its exact runtimes (Node, pnpm, etc.) in `mise.toml`; run `mise install` inside a project to provision them. `mise activate` is hooked in `.zshrc`, so runtimes resolve automatically in an interactive shell (or via `mise exec` non-interactively).
- Preferred package manager remains `pnpm` over `npm`/`yarn` for new project work — pin it per-repo in `mise.toml`. Use `npm` only when (a) the project already uses it and switching is out of scope, or (b) publishing a library where downstream installs assume npm.

## Java — jenv
- Manager: `jenv`
- Default: `21` → `/Users/jpeterman/.jenv/versions/21/bin/java`
- Also installed: `21.0`, `21.0.11`, `openjdk64-21.0.11`, `system`
- Use `jenv local <version>` per project; `JAVA_HOME` is managed by jenv (enable the `export` plugin if a tool needs it).
- Build tool: `gradle` (Homebrew, shared Brewfile).

## Python — pyenv
- Manager: `pyenv`
- Installed: `system`, `3.14.4`
- Global default: `system` (system `python3` is Homebrew `python@3.15`, 3.15.2, at `/opt/homebrew/bin/python3`)
- Bare `python` (no 3) is not on PATH — use `python3`.
- Switch the pyenv-managed version per project with `pyenv local 3.14.4`, or set it globally with `pyenv global 3.14.4`.

# Shell & other tooling
- Env: `direnv` auto-loads `.envrc` per directory (hooked in `.zshrc`, composes with mise).
- GitHub: `gh` CLI installed (shared Brewfile).
- Interactive shell aliases `cat`→`bat`, `ls`/`ll`/`la`→`eza`; use `rg` (ripgrep) for search and `z` (zoxide) for smart `cd`. A bare `cat`/`ls` in an interactive shell is not GNU `cat`/`ls`.

# Machine profiles (chezmoi `machine_type`)
Both machine types run macOS. The shared `Brewfile` always applies; then `Brewfile.personal` or `Brewfile.server` layers on based on `machine_type` in `~/.config/chezmoi/chezmoi.toml`.

- **Shared** (both): mise, uv (Alpaca MCP runtime), pyenv, jenv/openjdk@21/gradle, gh, direnv, ripgrep/eza/bat/zoxide, starship, VS Code, Codex, Claude app, Claude Code, 1Password.
- **Personal only**: WebStorm, Xcode + CocoaPods (iOS/mobile dev), Tailscale GUI app, `mas`. Mobile/iOS work only exists here.
- **Server only**: a macOS box provisioned for always-on services — `cloudflared`, `webhook`, `logrotate`, and the open-source `tailscale`/`tailscaled` system daemon (starts before login / at boot). Still macOS with a display, just the server toolset.

`mise` is the single runtime manager across all three (personal, CI, servers).

# Editing these dotfiles (chezmoi)
Two clones of `git@github.com:justinpeterman/dotfiles.git` exist: **`~/workspace/dotfiles` is the canonical editing clone** (source of truth), and `~/.local/share/chezmoi` is the operational clone that `chezmoi apply` reads from.

**Always edit dotfiles in `~/workspace/dotfiles` first**, using chezmoi source names (`dot_*`, `*.tmpl`, `executable_*`, `run_onchange_*`). Then commit + push to `main`, and run `chezmoi update` (git pull + apply) to sync `~/.local/share/chezmoi`. **Never** edit `~/.local/share/chezmoi` directly, and don't use `chezmoi edit`/`chezmoi add` — they write to the operational clone and split its history from the canonical repo. If a change ever lands in the operational clone by mistake, relocate it to `~/workspace/dotfiles`, then `git checkout`/`rm` the stray edit in `~/.local/share/chezmoi` and re-pull.

## `~/.claude/settings.json` is app-owned, except the plugin manifest

`dot_claude/modify_settings.json` (a chezmoi modify-template) seeds `~/.claude/settings.json` from `.chezmoitemplates/claude-settings-baseline.json` only when the file doesn't exist (new machine). After that, it only merges its plugin manifest — `extraKnownMarketplaces` (with `autoUpdate: true`) and `enabledPlugins` — into the live file on every apply, leaving every other key alone. Claude Code, `/config`, and other tools (e.g. iTerm's `cc-status` hooks) write to the file freely, and the live file is the source of truth for everything else. Don't sync drift back into the baseline; only update it when a default should change for future new machines, and change existing machines live.

- **Adding a Claude plugin:** add its marketplace and `name@marketplace` id to the manifest in `modify_settings.json`. Claude Code clones declared marketplaces and installs enabled plugins in the background at the next session start — no `claude plugin install` needed.
- **Removing one:** set it to `false` in the manifest; the merge never deletes keys.
- **Codex** has no declarative equivalent (`~/.codex/config.toml` is app-owned), so its marketplaces, plugins, and MCP servers stay in `run_onchange_after_codex-plugins.sh.tmpl`.
- **Loose skills** cherry-picked from repos that aren't installed as plugins go through `npx skills` (see `run_onchange_after_z-privacy-policy-skill.sh.tmpl`).

# Codex review gate
The Codex Companion plugin's stop-time review gate (`/codex:setup --enable-review-gate`) is a per-workspace toggle stored in plugin state, not a global setting. Until every workspace has it enabled natively, proactively hold yourself to the same standard everywhere: before ending a turn that made code changes, run `/codex:review` (or otherwise get a Codex review) and address anything it flags, the same way the hook would block on.
