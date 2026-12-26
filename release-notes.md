# Release Notes -- v0.33.0

> Released: 2026-12-26

Search finds more of the code a question needs. `query` and `pack` now follow
calls into other files, start from more matches, and can search the source
text itself for an error message, a config key or an identifier.

## What changed

**Calls are followed across files.** Expansion used to stop where a call left
its file, so the default search never reached a file it had not already
matched. It now continues to the definition. Callers in other files are still
left to `callers()`.

**15 starting matches instead of 8.** `query` and `pack` use the new default in
Python, on the command line, over MCP and in the app. On 46 ContextBench tasks
`pack` found more of the needed files, along with more unneeded code.
`query_ranked` still starts from 8.

**Best match first over MCP.** The MCP tools `query` and `pack` list the
matches first, best first, then what expansion added, as Python and the
command line already did. On 106 ContextBench tasks the first needed file
ranked higher and `pack` answers were 16% smaller.

**Keyword search, opt-in.** `query` and `pack` take `channels` (`--channels` on
the command line). `dense`, the default, searches by meaning as before.
`lexical` matches words in the source code and never loads the embedding
model. `hybrid` combines the two.

**Installation docs.** The quick-start installs `pycodekg` as a global tool
with `uv tool install pycode-kg`, the copy the Claude Code plugin runs.

## Upgrading

```
uv tool upgrade pycode-kg
```

Existing graphs open and answer without a rebuild. Keyword search needs one:
run `pycodekg build` or `pycodekg update` in each repo. Until then `lexical`
asks for a rebuild and `hybrid` searches as `dense`.

To keep the old behavior, pass `k=8`, and over MCP `rerank_mode="hybrid"`.

---

_Full changelog: [CHANGELOG.md](CHANGELOG.md)_
