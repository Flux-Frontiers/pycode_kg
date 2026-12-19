# Release Notes -- v0.32.0

> Released: 2026-12-19

PyCodeKG now ships as a Claude Code plugin. Installing it from the
`flux-frontiers` marketplace gives Claude Code the `pycodekg` MCP server and
the PyCodeKG skills in one step, with no `.mcp.json` to edit. The plugin runs
the globally installed `pycodekg` tool and never installs Python itself.

## What changed

**The plugin.** `plugin/` holds the plugin's manifest, its MCP config, a
small wrapper that starts the global `pycodekg` (and refuses a project
virtualenv's copy), the `pycodekg` and `pycodekg-thorough-analysis` skills,
and a reference of all 20 MCP tools. Everything but the skills is generated
from the live server by `pycodekg mcp --write-plugin plugin`, and a test
fails when the committed files drift from what the server would generate,
so the plugin always matches the tools it serves.

**Skills in one place.** The skills that used to be copied into
`.claude/skills` now live once, in `plugin/skills/`; general-purpose and
other modules' skills were removed from this repo.

**Dependencies.** pycode-kg now requires kgmodule-utils 0.37.0 or later,
which provides the plugin generator. The lock was refreshed to current
releases.

## Upgrading

Install or upgrade the tool globally with `uv tool install pycode-kg`, then
in Claude Code:

```
/plugin marketplace add Flux-Frontiers/KGRAG
/plugin install pycodekg@flux-frontiers
```

Turn on auto-update for the marketplace in `/plugin`. If a project's
`.mcp.json` also defines a `pycodekg` server, remove that entry, or Claude
Code starts the server twice. Existing graphs need no rebuild.

---

_Full changelog: [CHANGELOG.md](CHANGELOG.md)_
