# Release Notes -- v0.34.1

> Released: 2026-12-29

`pycodekg snapshot save` now recognizes an unchanged graph. Tools, search
results and the graph format are unchanged.

## What changed

**Unchanged snapshots are skipped.** With kgmodule-utils 0.41 or later, saving
a snapshot of an unchanged graph is meant to write nothing. PyCodeKG compared
the number of saved snapshots along with the graph, so every save looked like
a change and added an entry. That number is no longer compared.

**A clear message.** When nothing changed, `pycodekg snapshot save` says that
nothing was saved.

## Upgrading

```
uv tool upgrade pycode-kg
```

Existing graphs need no rebuild, and saved snapshots stay as they are.

---

_Full changelog: [CHANGELOG.md](CHANGELOG.md)_
