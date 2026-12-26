# Release Notes -- v0.34.0

> Released: 2026-12-26

The `pycodekg` plugin now installs in Codex as well as Claude Code, from the
same marketplace. The tools, search results and graph format are unchanged.

## What changed

**Codex plugin.** The plugin brings the same twenty MCP tools and two skills
to Codex, and runs the globally installed `pycodekg`:

```
uv tool install pycode-kg
codex plugin marketplace add Flux-Frontiers/KGRAG
codex plugin add pycodekg@flux-frontiers
```

Codex passes an MCP server only the environment variables its plugin names.
This one names `PYCODEKG_REPO`, `KG_EMBED_DEVICE` and `KGRAG_MODEL_DIR`.

**Newer SDK.** PyCodeKG requires `kgmodule-utils` 0.40.0 or later, which
generates the Codex files.

## Upgrading

```
uv tool upgrade pycode-kg
```

Existing graphs need no rebuild. If a project's `.codex/config.toml` has an
`[mcp_servers.pycodekg]` entry, remove it when you install the plugin: it
takes precedence over the plugin's server.

---

_Full changelog: [CHANGELOG.md](CHANGELOG.md)_
