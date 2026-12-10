# Release Notes -- v0.31.0

> Released: 2026-12-10

`PyCodeKG` takes `embedder=`. A caller that serves several knowledge graphs,
such as kg-rag, can hand it the embedder it already holds, so one model serves
them all and PyCodeKG loads none of its own. Without the argument nothing
changes: the default model loads on first use.

## What changed

**One embedder for many KGs.** The constructor passes `embedder=` on to
`KGModule`, which kgmodule-utils 0.35.0 added. A new test on a real store
checks that a query uses the embedder it was given and that no second model
loads. kg-rag 0.24.0 passes its own tests against this release whichever way
it hands over the embedder.

**Dependencies.** The kgmodule-utils floor is 0.35.0. `sentence-transformers`
is capped below 6: the lock had drifted to 6.0.1 and is back on 5.7.0, the
version the rest of the fleet runs. The lock moves filelock to 4.4.2, which
closes its open security advisories.

**Smaller changes.** The README shows a paper banner in GitHub's light mode,
and the `new-kg-module` skill no longer scaffolds a package adapter, since
kg-rag owns the adapters. A hook test no longer touches the repository it
runs in.

## Upgrading

Nothing to do. Existing stores open and answer as before, and code that
constructs `PyCodeKG` without `embedder=` behaves as it did.

---

_Full changelog: [CHANGELOG.md](CHANGELOG.md)_
