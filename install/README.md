# install/

Everything `gigabite install` (`install.sh` on macOS) copies onto the machine. Nothing
here is imported by the `gigabite` package at runtime; the installer reads it from the
checkout, which is why Windows installs gigabite editable. If you want to know what changed on your machine after
installing, this is the list; `gigabite uninstall` (`../uninstall.sh` on macOS) takes each
row back off again. `~` is your user folder: `C:\Users\<you>` on Windows, `/Users/<you>`
on a Mac.

| Directory | Installs to | What it is |
|---|---|---|
| `claude-commands/` | `~/.claude/commands/` | `/search`, `/swarm` (the protocol for building with several agents) and `/core-setup`. `__GIGABITE_BIN__` is replaced with the launcher's absolute path at install time (`gigabite.exe` on Windows). |
| `hooks/` | `~/.claude/gigabite/` | The Claude Code hooks, registered in `~/.claude/settings.json`: `gg-recall.sh` (`UserPromptSubmit`, ambient recall), `gg-refresh.sh` (`SessionStart`, refreshes the index in the background; log: `~/Knowledge/.gigabite/refresh.log`. In the first session after a first install it also shows a one-time notice of what the install made) and, only with `--strict-agents` (see below), `gg-agent-model.sh` (`PreToolUse` on `Agent\|Task`, refuses an agent spawn that names no model) and `gg-delegate.sh` (`PreToolUse` on the search, read, edit and spawn tools; blocks the third exploring Grep/Glob/Read in a row once and tells Claude to delegate the sweep). All four scripts are copied; only the registered ones run. macOS only: on Windows the same hooks are registered as `gigabite.exe` with `args` `["hook", "recall"]` and so on, and nothing is copied here. |
| `scaffold/` | `~/.core/`, `~/Knowledge/`, `~/.claude/CLAUDE.md` | `core.md` (copied only if absent), the knowledge-base README, and the router block kept between markers in `~/.claude/CLAUDE.md`. |
| `launchd/` | `~/Library/LaunchAgents/` | The optional Granola pull (11:00 and 18:00, weekdays). It's installed by `gigabite integrations`, only if you enable it. |
| `scripts/` | nothing (you run it) | `claude-ai-safari-export.js`, pasted into the claude.ai browser console to export your chats. |

## Optional: strict agents

Two extra hooks enforce one way of working with subagents: every agent spawn names its
model, and the third search or read in a row is handed to a subagent. They are off by
default, because they would surprise someone trying gigabite for the first time.

    gigabite install --strict-agents       (./install.sh --strict-agents on macOS)
    gigabite install --no-strict-agents    takes them out again

With the hooks, the router block in `~/.claude/CLAUDE.md` gains the two matching rules;
without them, neither rule is written. The choice is kept in
`~/Knowledge/.gigabite/install.json`, so a later `gigabite install` with no flag keeps it.
An install from before the flag existed that already has the hooks keeps them.
`gigabite check` only expects them when they were chosen. Uninstall removes all four
hooks either way. The bootstrap one-liners take no flags: run the command above after.

`~/Knowledge/README.md` is the one file refreshed on every run, because it's instructions,
not content. The old copy is moved to `~/Knowledge/.gigabite/originals/` first. Neither
script touches your notes or an existing `core.md`.

When editing here:

- **Templates only, never real content.** No client names, people, prices or internal
  details. These files are the easiest place to leak them, because they look like notes.
- **The installer copies files by name.** Rename or retire a file and update
  `gigabite/installer.py` too, both its install and its uninstall half, including their lists of stale commands. Otherwise the old copy
  is stranded on users' machines.
