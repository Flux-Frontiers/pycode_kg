# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Note: older entries preserve the API names used at that release (for example commit-based snapshot parameters) and may differ from current key/tree-hash terminology.

## [Unreleased]

### Changed

- The `pycodekg` and `pycodekg-thorough-analysis` Claude Code skills moved
  to `plugin/skills/`. `.claude/skills/<name>` is now a symlink to each,
  `scripts/install-skill.sh` copies or downloads `pycodekg` from the new
  path, and `/sync-mcp-docs` edits and stages the files there.

### Removed

- The `skill-creator` and `documentation-lookup` skills in
  `.claude/skills`. They are general-purpose skills, not part of pycode-kg.
- The copies of the `kgrag`, `kgrag-usage` and `new-kg-module` Claude Code
  skills in `.claude/skills`, and their packaged `.skill` archives. The
  skills now live in KGRAG at `plugin/skills/`.
- The copy of the `dockg` Claude Code skill in `.claude/skills/dockg`. The
  skill now lives in doc_kg at `plugin/skills/dockg/SKILL.md`.

## [0.31.0] - 2026-12-10

### Added

- **`PyCodeKG` takes `embedder=`.** A caller that serves several KGs passes
  the embedder it already holds, and `PyCodeKG` loads no model of its own.
  Without it, nothing changes: the default model loads on first use. kg-rag
  can now hand its shared embedder to the constructor.
- **A paper banner and logo for GitHub's light mode.** The README shows the
  dark banner in dark mode and the paper one in light mode.

### Changed

- **Requires kgmodule-utils 0.35.0**, whose `KGModule` takes `embedder=`.
- **`sentence-transformers` is capped below 6.** The lock had moved to 6.0.1;
  it is back on 5.7.0, the version the rest of the fleet runs.
- **The lock moves filelock from 4.2.6 to 4.4.2**, which closes its open
  security advisories.
- **The `new-kg-module` skill no longer scaffolds a package adapter.** kg-rag
  owns the adapters for every KG.

### Fixed

- **The hook test no longer touches the repo it runs in.** A commit from a
  linked worktree runs its hooks with `GIT_DIR` set, so the test's `git init`
  re-initialized the real repository and set `core.bare = true`. The test now
  clears git's environment first.

## [0.30.0] - 2026-11-24

### Fixed

- **`pack()` no longer serves a source file edited since the build.**
  `pycodekg build`, `update` and `build-sqlite` write the graph store
  directly, so they now call `GraphStore.record_sources()` after symbol
  resolution. `pack()` then omits the snippets of any file whose bytes changed
  since the build, with a warning to rebuild, and `PyCodeKG.stale_sources()`
  lists changed and missing files. Stores built before this have no hashes and
  pack as before; rebuild to turn the check on. Requires kgmodule-utils
  0.32.0 (fleet sweep item 97).
- **README images show on PyPI.** The README's images used repository-relative
  paths, which PyPI cannot resolve, so its project page showed broken images.
  They now use absolute `raw.githubusercontent.com` URLs pinned to `main`.

### Changed

- **The logo is redrawn in Art Techno.** The brain is replaced by the call
  tree: a module die contains two classes, each contains two functions, and
  one copper call edge crosses between the classes. `scripts/build_logo.py`
  draws the square mark, a 64 px icon and a banner as SVG and writes every PNG
  size, `favicon.ico`, `assets/logo-md-256x256.png`, `docs/logo.png` and
  `src/logo.png`; sizes of 64 px and below come from the icon. The README
  header shows the banner. This replaces the fleet baseline mark that #66
  put in place of the brain; its SVGs stay in `assets/logos/`.

- **Dependencies.** The kgmodule-utils floor is 0.32.0 and the lock is on
  0.32.0, written with Poetry 2.4.3. `tests/test_lock_markers.py` fails if the
  lock would install two versions of a package on Linux, macOS or Windows,
  the Poetry 2.5 marker regression that broke torch in other fleet CI.

### Removed

- **Logo files nothing references.** The fleet baseline SVGs from #66
  (`assets/logos/pycode_kg-banner.svg`, `pycode_kg-mark.svg` and
  `flux-frontiers-icon.svg`) and `article/logo.png`, which neither the paper's
  LaTeX source nor its Medium draft uses.

## [0.29.3] - 2026-11-02

### Security

- **The `viz3d` and `all` extras floor quiltwright at 0.17.0**, the first
  quiltwright release that floors Pillow at 13.0.0, so neither extra can
  pull Pillow 12.3.0 and its 41 advisories in through it. The lock moves
  quiltwright to 0.17.0.

## [0.29.2] - 2026-11-01

### Security

- **Lock refreshed to clear 56 Dependabot alerts** (6 critical). Pillow
  12.3.0 -> 13.0.0, which needed Streamlit 1.63.0 -> 1.66.1 (1.63 capped
  Pillow below 13); certifi 2026.10.23, filelock 4.2.6, setuptools 84.2.1,
  virtualenv 21.15.2. `pyproject.toml` ranges are unchanged.

## [0.29.1] - 2026-11-01

### Fixed

- **Local variables no longer resolve to definitions.** The data-flow
  visitor's per-scope variable and attribute nodes (`kind="symbol"`) now
  carry `{"scope_local": true}` in their metadata, and kgmodule-utils skips
  them in `resolve_symbols()`. Before, a local named `context` got a
  `RESOLVES_TO` edge to every definition named `context`: 84% of those
  edges on ansible, and an 18 GB graph for a 7,920-file checkout.
- **`kgmodule-utils` floor raised to `>=0.29.1`**, the release that reads
  the flag and also leaves ambiguous names unresolved. Against 0.29.0 the
  flag is written and ignored.

## [0.29.0] - 2026-10-26

### Changed

- **The MCP server is built on the fleet's shared base, `kg_utils.mcp`.**
  Step 1, the pilot, of `kgrag_priv/docs/MCP_CENTRALIZATION_PLAN.md` (sweep
  item 93). **Breaking for agents and configs:** four tools take the fleet's
  canonical names, the same on every KG server, with no aliases (decided by
  EGS 2026-10-25): `graph_stats` is `stats`, `query_codebase` is `query`,
  `pack_snippets` is `pack`, and `get_node(include_edges=True)` is
  `get_node` followed by the new `neighbors(node_id, rels, direction,
  limit)`. The server now has 20 tools: the five canonical ones first, then
  PyCodeKG's 15, unchanged apart from how they reach the graph.
- **`stats` returns the fleet's stats shape**, from kgmodule-utils
  0.29.0's `KGModule.stats()`: `{"kind": "code", "nodes": {"total",
  "by_kind"}, "edges": {"total", "by_rel"}}` plus PyCodeKG's own measures
  (`meaningful_nodes`, the vector backend) as extras. The flat
  `total_nodes` / `node_counts` keys are gone from `PyCodeKG.stats()`; the
  store's `stats()` and snapshots keep them, and the thorough analysis
  flattens the shape for its report. The snapshot freshness check reads
  `nodes.total`.
- **`query` and `pack` keep PyCodeKG's richer search:** hybrid reranking by
  default, the per-module cap, `paths`, `include_symbols`, edge provenance
  and `missing_lineno_policy`. Two changes: `rels` takes a list
  (`["CALLS"]`) instead of a comma-separated string, and `query` returns
  structured JSON only, so its `format="markdown"` option is gone. `stats`
  and `get_node` return JSON rather than Markdown, with the same content.
- **`pycodekg mcp` is the fleet's standard command:** `--repo`, `--db`,
  `--vectors`, `--model`, `--transport stdio|streamable-http`, `--host`,
  `--port`, and `--manifest`, which prints the tool list as JSON without
  opening the graph (about 0.6 s). `--transport sse` is gone; it is
  deprecated in the MCP specification. `pycodekg-mcp` is kept for Claude
  Desktop and Copilot configs and is now the same command. Registering it
  does not import `mcp`, so other `pycodekg` commands start as before.
- **The server opens the graph per session and closes it after**, instead of
  holding a module-level instance, and refuses a repository with no graph
  instead of serving it empty. Under stdio, stray output from a tool or a C
  library goes to stderr and can no longer corrupt the protocol stream.
- **The instructions are generated** from a short hand-written preamble and
  each tool's docstring, so they cannot drift from the tools. CLAUDE.md's
  instruction-sync rule now says so.
- `scripts/exercise_runner.py` runs the tools through a small session shim,
  and the docs, skills, Copilot instructions and Claude permissions use the
  new names. `docs/MCP-CONSOLIDATION-PLAN.md` and
  `docs/UNIFIED-MCP-IMPLEMENTATION-PLAN.md` are marked superseded.

**Needs `kgmodule-utils` 0.29.0:** the floor is
`kgmodule-utils[semantic,viz3d,mcp]>=0.29.0`, and its `[mcp]` extra replaces
the direct `mcp` pin.

## [0.28.2] - 2026-10-15

### Fixed

- **Web route handlers are no longer reported as dead code.** A function
  decorated with `@app.get`, `@router.post`, `@app.middleware`,
  `@app.route` and the other route-registration decorators of FastAPI,
  Starlette and Flask is called by the framework's router, so the graph never
  holds a CALLS edge to it. The orphan scan now treats these as entry points,
  including multi-line decorators and handlers nested in an app factory. On
  `satprint` this removes 4 of 13 dead-code candidates, all false, and lifts
  the grade from C (74.6) to B (77.0). Pydantic models used only as
  annotations, and calls at module scope, are still missed. `kgrag_priv`
  sweep item 76.

### Changed

- **Fleet floors raised and relocked:** `kgmodule-utils>=0.27.0` (core and the
  viz3d extras; was 0.23.0, locked at 0.24.0) and `quiltwright>=0.16.0` (the
  lock held 0.15.1, below the `viz3d-qt` floor kgmodule-utils 0.27.0 sets).
  Sweep item 46.

## [0.28.1] - 2026-09-23

### Fixed

- **Analysis no longer aborts on a graph with no vector index.**
  `pycodekg build-sqlite` writes `graph.sqlite` and no `vectors.sqlite`, by
  design, and the fan-out and concern-based ranking phases seed on a semantic
  query. Their `VectorStoreNotFoundError` escaped the analyzer, so `analyze`,
  `snapshot save`, `init` and the MCP `analyze_repo` tool exited with a
  traceback, no report and no snapshot, discarding the phases that had already
  run. Each phase now runs under a guard, matching `tscode_kg`: a phase that
  raises is recorded in `phase_failures` and skipped, the rest run, and the
  report opens with an *Incomplete Analysis* section naming the skipped phases
  and the command that builds the index. `phase_failures` is also in the dict
  `run_analysis()` returns. `kgrag_priv` sweep item 23.

### Changed

- **Relocked to kgmodule-utils 0.24.0 and quiltwright 0.15.1.** Declared floors
  are unchanged. `kgrag_priv` sweep item 46.

## [0.28.0] - 2026-09-20

### Added

- **`pycodekg-mcp` closes the graph on shutdown** via `FastMCP(lifespan=...)`,
  the pattern `genealogy_kg` set and `kgrag_priv`'s `FLEET_STANDARDS.md`
  records (sweep item 5). One hook covers both the stdio and SSE transports.
  Verified through `mcp.shared.memory`'s in-process transport, which drives a
  real lifespan cycle rather than a mocked `close`.
- **A test for the pre-commit hook template**, which had none.

### Changed

- **`PyCodeKG.query()` and `pack()` now reject bad arguments** -- an empty
  query, `k` outside 1-100, `hop` outside 0-5 or `max_nodes` outside 1-500
  raises `ValueError` naming the parameter. Nothing changed in this repo for
  it: `PyCodeKG` inherits both methods from `KGModule`, and kgmodule-utils
  0.23.0 checks them in the base class. The floor moves to `>=0.23.0` in both
  places it is declared. `hop=0` and `pack(max_nodes=None)` stay valid.
- **The hook `pycodekg install-hooks` writes resolves `pycodekg` from `PATH`
  first**, falling back to `.venv/bin/pycodekg` only if that exists, and fails
  with a message naming the fix if neither does. It had hard-wired the venv
  path with `|| exit 1`. Re-run `pycodekg install-hooks --force` in any repo
  to pick this up. `kgrag_priv` sweep item 50, phase 0.
- **`.mcp.json` and `.claude/settings.json` name the tools bare** (`pycodekg`,
  `dockg`) instead of paths into this machine's `.venv`, which also makes
  `.mcp.json` portable.
- **Docs no longer point users at a repo venv for the MCP server.** The
  worked examples in `docs/INSTALLATION.md`, `docs/claude_chat_global_mcp.json`
  and the `dockg` skill say `pycodekg-mcp` / `dockg-mcp` / `dockg` now -- the
  global `uv tool` installs -- and the `setup-pycodekg-mcp` command no longer
  hunts for a venv binary.
- **CHANGELOG `[0.10.0]` and `[0.9.1]` are in date order.** `[0.9.1]`
  (2026-03-17) had sat above `[0.10.0]` (2026-03-14), a string-sort artifact
  recorded as `kgrag_priv` sweep item 26.

### Removed

- **The `kg` Poetry group.** It held `doc-kg`, a tool this repo runs for
  `.mcp.json` but never imports. Under the fleet's "tools are global" rule
  (decided 2026-09-20, `kgrag_priv` sweep item 50) a tool is installed once
  with `uv tool` and is never a dependency of the repo. Twenty of twenty-two
  fleet clones carried their own copy of `dockg` this way, and every copy was
  a lock entry that drifted on each release.

- **Fleet dependency floors raised and relocked** (`kgrag_priv` sweep item 49,
  tier 1): `quiltwright` to `>=0.15.0` in both places it is declared,
  `doc-kg` to `>=0.26.0` in the `kg` maintainer group, and the `ruff` floor
  from `>=0.4.0` to `>=0.15` inside the existing `<0.16` cap. `mcp` moves to
  1.30.0 in the lock.
- **`mcp` floor raised from `>=1.0.0` to `>=1.3.0`**, keeping the `<2` cap
  (`kgrag_priv` sweep item 47). `pycodekg-mcp` passes `instructions=` to
  `FastMCP`, which 1.3.0 is the first release to accept, and
  `mcp.server.fastmcp` does not exist at all below 1.2.0. The lock already
  resolved far above it, so the floor was wrong rather than the environment.

## [0.27.1] - 2026-09-18

### Changed

- **`kgmodule-utils` floor raised to `>=0.22.0`** (was `>=0.20.0`), and
  `quiltwright` to `>=0.14.1` (was `>=0.8.0`) in the `viz3d` and `all` extras.
  0.22.0 makes the Cast button sweep quiltwright's standard 35-degree view
  cone instead of the preset's full cone, which for the 16" landscape is 50 --
  wider than reliably fuses, so hard edges ghosted where a quilt rendered by
  `pycodekg viz3d` itself held. Nothing in this repo changes; the fix arrives
  through `kg_utils.viz3d.qt.cast_scene_to_looking_glass`, which
  `pycode_kg.viz3d` calls.

  The quiltwright pin moves because `kgmodule-utils[viz3d-qt]>=0.22.0`
  requires `quiltwright>=0.14.1` transitively. Poetry would have resolved that
  regardless; declaring it keeps `pyproject.toml` honest about the real floor
  rather than claiming 0.8.0 still works.


## [0.27.0] - 2026-09-08

### Fixed

- **`snapshot save` could read one repo's graph and file it under another
  repo's identity, reporting success either way.** `--repo` decides where the
  snapshot is written, but `--sqlite` defaulted to the relative string
  `.pycodekg/graph.sqlite`, which click resolves against the current working
  directory. The two only agreed when cwd and `--repo` happened to be the same
  place, so running the command from this repo against a `--repo` elsewhere
  read pycode_kg's own graph and wrote it into the other project's snapshots
  directory, keyed and subject-labelled as if it described that project. The
  default now resolves against `--repo`; an explicitly passed `--sqlite` is
  still honoured verbatim. `query` and `explain` share the same option but
  take no `--repo`, so they are unaffected.

### Changed

- **`pycode_kg.snapshots` configures the shared `kg_utils` snapshot manager
  instead of overriding it.** `__init__`, `capture`, and `diff_snapshots` are
  gone, replaced by `kgmodule-utils` 0.20.0 extension points
  (`package_name`, `_domain_metrics()`, `dict_metric_deltas`). The
  `capture()` override's removal renames the docstring-coverage keyword from
  `coverage` to `docstring_coverage`; a `capture_aliases` entry keeps the old
  name working with a warning. Raises the `kgmodule-utils` floor to `>=0.20.0`
  — against 0.19.x the manager reports itself as `kg-utils` and drops
  `module_node_counts` entirely, so this is a hard requirement, not a
  preference.

## [0.26.0] - 2026-09-06

### Fixed

- **A stale graph crashed the dependency-analysis phase instead of degrading.**
  `_has_property_decorator` takes a line number from the graph and the source
  from the file on disk. Those disagree whenever the graph is older than the
  working tree, which is the normal state between an edit and a rebuild, and
  any edit that shortens a module put the index past the end of the list. The
  result was an `IndexError` out of `analyze`, not a wrong answer. The scan
  now treats an out-of-range line number as "no property decorator", so the
  worst case is a node wrongly listed as an orphan in a report that is already
  known to be stale.

### Changed

- **`pycode_kg.snapshots.Snapshot` is now the shared `kg_utils.snapshots.Snapshot`,
  not a subclass.** The subclass replaced `metrics`, `vs_previous` and
  `vs_baseline` with properties returning `SnapshotMetrics` and `SnapshotDelta`.
  Every shared manager method that reads those fields by attribute then needed a
  hand-written copy, and this module carried nine: `capture`, `save_snapshot`,
  `load_snapshot`, `get_previous`, `get_baseline`, `diff_snapshots`,
  `_compute_delta`, `to_dict` and `from_dict`. The `save_snapshot` copy is what
  dropped the key and provenance in 0.25.0, fixed in 0.25.1 by patching the copy
  rather than removing it. Removing the subclass removes the whole class of bug:
  `save_snapshot`, `load_snapshot`, `get_previous`, `get_baseline`,
  `_compute_delta` and the `Snapshot` class itself are all gone, and the shared
  implementations run unmodified.

  A snapshot's `metrics`, `vs_previous` and `vs_baseline` are plain dicts.
  `SnapshotMetrics` and `SnapshotDelta` remain exported as converters for
  callers that want attribute access, along with `metrics_to_dict`,
  `metrics_from_dict`, `delta_to_dict` and `delta_from_dict`. Read a metric as
  `snap.metrics["total_nodes"]`, or as
  `metrics_from_dict(snap.metrics).module_node_counts` when you want the
  converter's defaults for keys a legacy snapshot does not carry.

  `SnapshotManager` keeps only what is genuinely PyCodeKG-specific: the
  `package_name` default, the `capture()` naming the pycode-kg metric fields and
  collecting per-module node counts, `coverage_delta` and
  `critical_issues_delta` in `_compute_delta_from_metrics`, a `diff_snapshots`
  adding `module_node_counts_delta`, `issues_delta` and `timestamp`, and
  `_collect_module_node_counts()`. Snapshot files, manifests, the CLI output and
  the `snapshot_show` / `snapshot_diff` MCP tools are unchanged.

## [0.25.1] - 2026-09-05

### Fixed

- **Saved snapshots lost their key, subject, and tool provenance.** v0.25.0
  keyed snapshots on the release tag in memory, but `SnapshotManager.save_snapshot`
  rebuilt a bare base `Snapshot` before writing and did not copy `snapshot_key`,
  `subject`, `tool`, or `tool_version`. Every file on disk therefore fell back
  to a tree-hash-derived key with empty provenance regardless of what the
  caller passed to `capture()` -- the release's headline fix never actually
  reached disk. The rebuild now copies all four fields, and a round-trip test
  reads the file and manifest back to confirm it.

## [0.25.0] - 2026-09-05

### Changed

- **Snapshots are keyed on a release tag or timestamp, not a git tree hash.**
  Requires `kgmodule-utils>=0.19.0`, where the key scheme changed; the floor
  moves with it. The tree hash was read before `git add` staged the snapshot,
  so it named a tree that was never committed -- 63 of 605 fleet snapshot keys
  resolve.

  `pycodekg snapshot save VERSION` now uses VERSION as the key. Pass it
  explicitly at release time: an omitted VERSION is auto-detected from the
  installed pycode-kg package, which names the measuring tool rather than the
  repo being measured, so it is recorded but never used as a key. Omitting it
  keys on a UTC timestamp, which is correct for a corpus.

- **`Snapshot.to_dict` is no longer overridden.** The override existed because
  the base could not serialize this class's typed property views of `metrics`,
  `vs_previous` and `vs_baseline`; 0.19.0's base reads them out of `__dict__`
  instead. It also hardcoded `"key": self.tree_hash`, so leaving it in place
  would have kept writing tree-hash keys regardless of the SDK.

### Added

- `--subject` on `snapshot save`, and `subject=` on `SnapshotManager.capture()`
  -- what was measured (`repo:pycode-kg`, `corpus:pepys`), recorded separately
  from the tool that measured it.

## [0.24.1] - 2026-08-25

### Added

- **Receiver-aware resolution for dotted call stubs.** A call like
  `plotter.render()` where `plotter` isn't `self`/`cls` and isn't a resolved
  module-level import now carries a `receiver_class` on its `sym:` stub node,
  resolved from the receiver's parameter or local-variable annotation (e.g.
  `plotter: pv.Plotter` -> `"Plotter"`). Handles `X | None` / `Optional[X]`
  annotations by unwrapping to the non-`None` member. Nested function/class
  scopes are excluded from the lookup so an annotation inside a closure
  can't leak into the enclosing function's receiver resolution.

### Changed

- **`analyze`'s console summary renders the node and edge distributions as
  tables instead of raw dict reprs.** `node_counts` and `edge_counts` were
  printed through `str()`, dumping `{'class': 32, 'function': 170, ...}`
  wrapped across the value column. They now print as a side-by-side "Nodes
  by Kind" / "Edges by Relation" breakdown, sorted largest first. Counts
  carry thousands separators and `docstring_coverage` reads as a
  percentage; the per-kind `*_count` scalars, which only repeated what
  `node_counts` already said, are folded into the breakdown. A stat key the
  label map doesn't recognize still prints under its raw name, so a future
  metric can't vanish silently.
- **The report's "Edge Distribution" table now states what it excludes.**
  It iterates a fixed relation list that omits `RESOLVES_TO`, so on this
  repo it summed to 5,485 directly beneath a "Total Edges 6,443" row, with
  958 edges silently unaccounted for. The exclusion is deliberate --
  `RESOLVES_TO` links a `sym:` stub to the definition it resolved to, which
  is the graph's own bookkeeping rather than a relationship between two
  pieces of code -- so the table keeps its shape and the renderer now names
  the excluded count and why beneath it.

### Fixed

- **Thorough analysis's dead-code scan no longer aborts on a single
  unreadable file.** `_declared_export_names()` walked the *entire* repo
  root with a raw `rglob("*.py")`, unfiltered by the `.pycodekg`/`.venv`
  exclusions the graph build itself honors, and its own `_module_source()`/
  `_tests_corpus()` helpers caught `OSError` but not `UnicodeDecodeError`
  (a `ValueError` subclass) when reading files. Running the analysis on
  this repo hit a vendored dependency's deliberately non-UTF-8 test
  fixture under `.venv/`, which crashed the whole "declared exports" scan
  and silently dropped the public-API/orphan-detection phases to a
  near-empty result with only a generic "Dependency analysis incomplete"
  warning naming no file. `_declared_export_names()` now walks via the
  same `iter_python_files()` helper the graph build uses (pruning `.venv`,
  `__pycache__`, etc.), and all three read sites skip an individual
  unreadable/undecodable file with a debug log naming it, rather than
  losing the entire phase.
- **`kgmodule-utils` floor raised to `>=0.18.1`** (from `>=0.18.0`), on both
  the core `[semantic,viz3d]` requirement and the `viz3d` extra's
  `[viz3d-render,viz3d-qt]` one, keeping this repo's one-floor-per-package
  rule. `resolve_symbols()` only began reading the `receiver_class` metadata
  in 0.18.1. Against 0.18.0 the stubs are tagged correctly but the tag is
  silently ignored, so resolution stays on the old untyped trailing-name
  match with no error to say so -- the failure mode is a feature that
  appears installed and does nothing.
- **The release workflow no longer labels this project as KGRAG.** Porting
  the PyPI publish job over from the `kgrag` repo brought two copy-paste
  values with it: the GitHub Release title was changed from
  `PyCodeKG $TAG` to `KGRAG $TAG`, and the publish job's environment URL
  points at `pypi.org/p/kg-rag` -- a different, real package. The title is
  what readers see on the Releases page, and every prior release is titled
  `PyCodeKG vX.Y.Z`; the URL is cosmetic but links the deployment view to
  the wrong project. Both now name this project.
- **`architecture` no longer crashes on a non-UTF-8 README.**
  `_infer_project_title()` read `README.md` with the platform's locale
  encoding and caught only `OSError`, so an undecodable byte escaped as an
  uncaught `UnicodeDecodeError` -- it is the sole exception handler in the
  module, so nothing above it would have caught it either. Now reads UTF-8
  explicitly and falls back to the default title.

## [0.24.0] - 2026-08-25

### Added

- **Unverifiable-override reporting.** A method overriding a class this graph
  can't see (external base, no `mod:` node) has no positive evidence either
  way — the caller may live in the dependency. Deleting such an override
  doesn't raise `NameError`, it silently reverts to base-class behavior, so
  calling it dead is the worse failure mode. These now land in their own
  report section instead of being excused into silence or counted against
  the quality grade.
- **Index-freshness warning in the analysis report header.** The graph
  indexes on-disk files at build time with no recorded build-time commit, so
  a dirty working tree (`git status --porcelain`) is the honest signal
  available that line numbers and edge counts may have drifted since the
  last build.
- **Snapshot History shows documented/total counts beside the coverage
  percentage**, so a coverage drop caused by growth (more nodes, same
  documented count) reads differently from a regression (documented count
  itself fell).
- **The pre-commit hook now gates its index rebuild and metrics snapshot to
  the default branch**, opt-in via `PYCODEKG_SNAPSHOT=1` (default off — see
  Fixed). Feature-branch commits, and the PRs/CI built from them, no longer
  carry generated snapshot files or pay the 60-90s rebuild.

### Changed

- **`kgmodule-utils[semantic,viz3d]` floor raised to `>=0.18.0`** (from
  `>=0.13.1`), and the `viz3d` extra's `kgmodule-utils[viz3d-render]` floor
  unified with it as `kgmodule-utils[viz3d-render,viz3d-qt]>=0.18.0` (from
  `>=0.12.1`) — one floor per package, matching this repo's own rule. Picks
  up, in order: the `repo_root` read-only-property regression reverted
  (0.13.2), `leaf_facing`/`oriented_cluster` promoted into the SDK (0.14.0),
  the `lancedb_dir` → `vectors_path` rename (0.15.0, pulled in by the
  `viz3d-qt` floor), `CastResult` (0.16.0, see below), and a plain currency
  relock (0.18.0).
- **`quiltwright` floor raised to `>=0.8.0`** (from `>=0.4.0`), through
  `0.6.0` (`QuiltSpec.scaled()`), `0.7.0`, and a currency relock.
- **`doc-kg` dev-group floor raised to `>=0.22.0`** (from `>=0.21.2`).
- **The 3-D viewer's "Cast to LG" pipeline now goes through
  `kg_utils.viz3d.qt.cast_scene_to_looking_glass`** instead of a copy of
  gutenberg_kg's pipeline that had drifted into near-identical duplicate
  code (same tile-rounding arithmetic, different variable names). What
  stays local is what this repo actually owns: which nodes are drawn, where
  the file lands, and which button greys out while it renders. Adopts the
  SDK's `CastResult` (a frozen dataclass) in place of the old `(path,
  error)` tuple unpack.
- **`scene3d.py`'s `leaf_facing`/`oriented_cluster` now import from
  `kg_utils.viz3d.organic`** instead of keeping private copies — the SDK
  promoted both, diffed against the originals over 800 randomized cases to
  1e-12.
- **Public API Surface, Structural Importance (SIR), and CodeRank seeding
  now exclude non-package directories.** A provisioning script under
  `runpod/` or `scripts/` is real repo content but not an API-surface or
  importance candidate. The installable package root is detected from
  `pyproject.toml`'s declared name plus a `src/<name>/` or `<name>/`
  directory; an undetermined root disables the filter rather than excluding
  everything.
- **CI's Test job installs the `viz`/`viz3d` extras and runs the full suite
  unfiltered** (465 tests instead of 424 collected/skipped, and no more `-m
  "not integration"` deselect hiding 14 real-embedder/index/pipeline tests
  that run in about four seconds once the model is cached). The embedding
  model is now cached separately (`~/.kgrag/models`, keyed on model name).
- **Pre-commit's `ty` and `pytest` hooks call `.venv/bin/<tool>` directly
  instead of `poetry run`**, so an inherited `VIRTUAL_ENV` from a different
  repo can no longer silently redirect them (this surfaced as `ty`
  "command not found" or numpy import failures that didn't look like
  environment problems).
- **`scripts/install-skill.sh` now runs `pycodekg build`/`update` as one
  atomic step** instead of orchestrating the lower-level
  `build-sqlite`/`build-index` pair with independent `--wipe`-gated
  existence checks — see Fixed for the bug this closes.

### Fixed

- **Fan-in no longer double-counts self-loops.** A property body that reads
  the attribute it backs emits a `CALLS` edge to itself, which was
  inflating fan-in for nodes with zero real callers.
- **The "Key Call Chains" report section is suppressed unless a chain
  clears a depth/count threshold**, so a single depth-3 chain (a graph
  artifact) no longer reads as a testing recommendation.
- **Orphan detection excludes names declared via `__all__` (anywhere) or
  re-exported by a package `__init__.py`.** Zero internal callers is their
  expected state, not evidence of dead code.
- **Bogus stdlib/third-party attribute-call resolutions are pruned from the
  symbol graph.** `kg_utils.store.resolve_symbols()` matches `sym:` stubs by
  last-segment name fallback with no receiver awareness, so
  `subprocess.run(...)` could resolve onto any first-party function named
  `run()`. Two new prunes remove these: one joins a dotted stub's calling
  module back to its `IMPORTS` edges to identify genuinely external roots,
  the other targets `self.`/`cls.` attribute-of-attribute stubs
  (unknown-type receiver, matched by trailing name only).
- **`scripts/install-skill.sh` no longer overwrites the user's global
  `~/.claude/commands/`.** It copied its own `changelog-commit.md` and
  `release.md` — fleet-wide commands, not PyCodeKG-specific — into the
  global directory on every install, silently replacing whatever another
  repo's install (or the user's own edits) had put there.
- **`scripts/install-skill.sh` re-running without `--wipe` now actually
  refreshes a stale graph.** It previously skipped the build entirely
  whenever the output files already existed, so a repeat install was a
  silent no-op — new or changed source never made it into the index unless
  the user knew to pass `--wipe`. It now runs `pycodekg update`
  (incremental) on a repeat install and `pycodekg build` (full wipe) on a
  fresh one or when `--wipe` is requested.
- **The pre-commit hook's `PYCODEKG_SKIP_SNAPSHOT` no longer silently skips
  the quality checks too.** It sat above `pre-commit run`, so a variable
  named "skip snapshot" also skipped ruff, ty, and pytest. The per-commit
  snapshot itself is now opt-in (`PYCODEKG_SNAPSHOT=1`, default off) rather
  than on by default: it recorded `git write-tree` and then staged that
  snapshot into the same commit, so the recorded tree hash could never
  equal the tree it named — an audit found 10.4% of fleet-wide snapshots
  keyed to a tree no commit ever had.
- **Historical snapshot `db_path` values relativized.** Snapshots are
  committed to git; an absolute path published each recording developer's
  home directory and username, and made snapshots from different machines
  diff on nothing but where each keeps their checkout.

## [0.23.1] - 2026-08-15

### Fixed

- **`scripts/analyze_repo.sh` called console scripts that 0.23.0 deleted.**
  The script invoked `pycodekg-build-sqlite`, `pycodekg-build-index` and
  `pycodekg-analyze`, so it died at the first build step on any 0.23.0
  install. It now uses the `pycodekg <subcommand>` form, and its presence
  check no longer looks for the removed alias first.

### Changed

- **`kgmodule-utils[semantic,viz3d]>=0.13.1`**, raised from `>=0.12.1`. 0.13.1
  is the release that stops `SnapshotManager` writing absolute paths into
  snapshot JSON. `pycodekg snapshot save` writes those files into the user's
  own repository, where they get committed — against an older kgmodule-utils
  that means their home directory and username land in version control.
- **`poetry.lock` refreshed** — `charset-normalizer` 3.5.0 → 3.5.1.

## [0.23.0] - 2026-08-15

### Added

- **`docs/SISTER_PROJECTS.md`** — the KGRAG family in one place, all ten
  graphs plus the shared foundations (`kgmodule-utils`, `quiltwright`). The
  README carried a five-item list that had gone stale: GutenbergKG, MemoryKG,
  TSCodeKG and KGRAG itself were missing, and the FTreeKG link pointed at a
  repo name that no longer resolves. The README now links here instead.

### Changed

- **README covers the organic tree and Looking Glass output**, with a short
  section on what the trunk, limbs and leaves each report.

### Removed

- **The per-subcommand console scripts.** `pycodekg-analyze`,
  `pycodekg-build`, `pycodekg-query` and twelve more are gone; use
  `pycodekg <subcommand>`, which every doc already showed. Nothing invoked
  them — not CI, not the docs' own examples, not `.mcp.json`, which calls
  `.venv/bin/pycodekg` with `args: ["mcp", ...]`. They bought a saved space
  while making every new command ask whether it needed an alias, a question
  that had already drifted: four commands never got one.

  **`pycodekg-mcp` stays.** The documented Claude Desktop and Copilot setups
  put that path into users' config files, so removing it would break their
  MCP server on upgrade with a "command not found" that looks like a broken
  install.

### Changed

- **The depth budget comes from `quiltwright.depth_report` instead of a local
  copy — and the numbers change, because the local copy was wrong.**
  `render_quilt` narrows the FOV to 14° and dollies the camera back before it
  sweeps, so a budget measured from the camera as-framed is computed at the
  wrong FOV *and* the wrong focal distance. `quiltwright.depth_report` takes
  the `fov` and `zoom` that will actually be used and models the reframing, so
  the report now describes the render rather than the framing. On this
  repository at `--zoom 1.35` the focal plane reads 137.3 units rather than
  86.7, and nearest-foliage disparity 2.55 px rather than 3.57 — more headroom
  than we thought, not less. The ~38-line helper is deleted; the domain part
  (foliage labels, sky at infinity) is now just arguments.
- **`quiltwright>=0.4.0`, declared plainly.** The
  `; python_version < '3.13'` marker is gone from both the `viz3d` and `all`
  extras. It existed only because quiltwright pinned `requires-python <3.13`
  while this project allows `<3.14`, which made an unmarked declaration
  unresolvable — Poetry rejected the entire resolution rather than skipping
  the package. 0.4.0 widened the ceiling to match and runs CI on 3.12 and
  3.13, so the holographic commands are now available on both interpreters
  instead of degrading to an error on 3.13.

### Added

- **`pycodekg quilt` — the repository as a hologram.** Grows the graph into a
  tree and renders it as a Looking Glass light-field quilt: an off-axis
  multi-view image a lenticular panel fuses into real depth. `--spec` picks
  the device preset, `--orbit N` renders a turntable quilt video instead of a
  still, `--cast` hands the result to Looking Glass Bridge, and `--preview`
  (on by default) also writes the centre view as a flat PNG, because a quilt
  opened in an ordinary viewer is a tiled contact sheet and useless for
  judging whether the tree looks right. Every render prints its disparity
  budget first — the per-view pixel shift at the near and far extremes, which
  is what decides whether a display fuses the views or ghosts them.
- **`pycode_kg.scene3d` — organic tree rendering for a code graph.** Where the
  funnel and allium layouts place nodes on a lattice, this *grows* a skeleton
  toward them by space colonization, so the shape is the data rather than
  decoration: the repository is the trunk, each module a limb on a
  golden-angle spiral, and each class, function and method a crown attractor
  the wood has to reach. Two consequences fall out for free — limb *thickness*
  follows the pipe model, so a fat limb is a module carrying a lot of code,
  and limb *length* is scaled by definition count, so the biggest module
  reaches furthest. Foliage is tinted by node kind, so a mostly purple cluster
  is a class-heavy module and a mostly green one a module of free functions.
  Available as `--layout organic` in `pycodekg viz3d` and in the Qt layout
  selector; picking is off in that mode, because the canopy is a single
  glyphed mesh with no per-node actor to pick.
- **"Cast to LG" button in the 3-D viewer**, matching gutenberg_kg's. Re-composes
  the on-screen scene into an off-screen plotter, copies the window's camera so
  what gets cast is the view being looked at, and hands the quilt to Looking
  Glass Bridge — reporting progress in four steps and surviving a missing
  Bridge with a status message rather than taking the viewer down with it. It
  renders at half the preset's pixel size, rounded down to a multiple of the
  tile grid: the local render is about a second either way, but the real wait
  is Bridge decoding a 33-megapixel PNG, and that scales with area. `pycodekg
  quilt` still writes full resolution for files that get kept.
- **`KGVisualizer.visible_nodes()`** now owns the module- and kind-filter
  logic that `visualize()` held inline, so the renderer and the cast draw from
  one definition of "what is on screen". A cast that recomputed its own node
  set would quietly ignore the module filter and send a different graph to the
  display than the one being looked at.
- **Two details worth recording, since neither is obvious from the geometry.**
  The colonizer only knows the targets it is given, so with attractors only in
  the crown the root bridges to whichever is nearest and the "trunk" comes out
  a stem wandering off at an angle; `CodeTreeLayout.trunk_guides()` seeds the
  axis below the lowest limb so the leader climbs before it branches, and
  those guides are growth targets only — never foliage. And tying crown width
  to trunk *height* rather than to the module count is what keeps the
  silhouette proportional across repositories; sizing limbs from the module
  count alone grew a 60-module repo as a leggy weed.

### Changed

- **`viz3d` extra gains `quiltwright>=0.3.1`, marker-gated to Python <3.13.**
  quiltwright pins `requires-python ">=3.12,<3.13"` while this project allows
  `<3.14`; without the `; python_version < '3.13'` marker Poetry rejects the
  entire resolution rather than skipping the package on 3.13. Mirrored into
  the `all` extra per the hand-copy convention documented there. The growth
  engine needed nothing new — `kgmodule-utils[viz3d-render]` was already a
  `viz3d` dependency, and `grow_tree`/`tree_mesh`/`leaf_glyphs` have lived in
  the shared SDK since kgmodule-utils 0.12.0.
- **`renders/` is git-ignored in full**, matching gutenberg_kg: quilts are
  large binaries that regenerate from the graph.
- **Viewport background is a neutral mid-grey** rather than white-to-lightblue.
  White throws enough light to wash out the node palette and is tiring to sit
  in front of; grey keeps every kind colour distinct. Both backgrounds now
  come from `theme.SCENE_BACKGROUND` / `theme.TREE_BACKGROUND` rather than
  being colour literals in the renderer.
- **The layout selector is its own "Render Mode" group** near the top of the
  control panel, and changing it re-renders immediately instead of waiting for
  a Render Graph click — a control that visibly does nothing reads as broken.

- **Every module docstring now carries `Author:` and `License: Elastic 2.0`.**
  Three files had the licence line and twelve had the author line; the rest
  had neither. Per-file notices matter for this codebase specifically, because
  files travel: `layout3d`'s primitives and the organic tree engine were both
  promoted out of KG repos into `kgmodule-utils`, and a file that arrives
  somewhere new without its licence line arrives with no terms attached.
  Placement follows `snapshots.py` — author, blank line, licence, at the foot
  of the docstring. Eight single-line docstrings were promoted to the
  multi-line form to hold the block; nothing else in the diff is code.
  `Last Revision:` was deliberately **not** propagated. It is a
  hand-maintained mirror of `git log -1`, wrong the moment anyone edits
  without updating it — the existing ones were already stale enough that the
  release workflow carries a step to repair them. Existing occurrences are
  left alone.
- **`visitor.py` has a module docstring.** It was 413 lines of PASS-3
  data-flow extraction with no module-level explanation at all, despite
  ranking seventh by structural importance — and with no docstring there was
  nowhere to put the header either. Records what the pass emits, why property
  accesses are pre-scanned into `CALLS` edges, and that `REL_DEPENDS_ON` is an
  unused placeholder.

### Removed

- **Four tombstone modules deleted** — `pycodekg_query.py`,
  `pycodekg_snippet_packer.py`, `pycodekg_viz.py` and `pycodekg_viz3d.py`.
  Each had been reduced to a single comment redirecting to its CLI
  replacement (`pycodekg query`, `pack`, `viz`, `viz3d`), and nothing in the
  codebase imported any of them. A one-line signpost that no code follows is
  worse than no file: it still shows up in the module list, in the graph, and
  in the architecture docs. Their entries in `README.md` and
  `assets/architecture_description.md` go with them.
- **The LanceDB/sqlite-vec backend-parity test is gone**, along with its
  single-use `_HashEmbedder`. It was a retirement guard from the sqlite-vec
  migration, and since pycode_kg no longer requests
  `kgmodule-utils[semantic]`, lancedb is absent from every default install —
  so it had degraded into a permanent skip that asserted nothing. The suite
  now runs with no skips at all. Coverage of the `lancedb_dir` attribute and
  stats key is unaffected; those tests never needed lancedb installed.

## [0.22.1] - 2026-08-14

### Added

- **`pycode_kg.render` — shared Markdown rendering primitives.** Every surface
  that emits Markdown (MCP tools, Click commands, the thorough-analysis
  report) builds GitHub-flavored tables by hand, and hand-rolled separator
  rows drift — column counts stop matching headers, alignment differs between
  the CLI and MCP rendering of the same data. `md_table()` builds the table
  once, with per-column alignment. The thorough-analysis report adopts it in
  the upcoming analyzer rework; MCP and CLI surfaces migrate as they're
  touched.

### Changed

- **Thorough analysis: orphan detection is exhaustive *and* accurate.** Phase 4
  now scans every function/method/class node via SQL instead of seeding from a
  semantic query — the old sample only surfaced nodes whose docstrings *read*
  like dead code. The exhaustive scan initially exploded the orphan count
  (2 → 31 on this repo, grade B → C) because `_is_special_entry_point` missed
  whole classes of framework dispatch. It now excludes: `visit_*` methods on
  `ast.NodeVisitor` subclasses (getattr dispatch), overrides of the kg_utils
  SDK protocol on classes with external bases (introspected from the
  analyzer's own installed `kg_utils`), classes used only via INHERITS,
  `[project.scripts]` targets, functions called from a module's
  `if __name__ == "__main__":` guard, property-family decorators
  (replacing a hardcoded name list), and functions referenced by bare name in
  their own module (callback/registry values like `resolve_kind=_resolve_kind`
  produce no CALLS edge). Orphans whose names appear in `tests/`
  are split into a separate "prod-orphaned but test-covered" table — usually
  public API consumed downstream — and only true dead-code candidates count
  against the grade. On this repo: 31 flagged → 4 dead + 6 test-covered, each
  exclusion class pinned by a regression test.
- **Thorough analysis: the quality grade is a continuous curve with a printed
  breakdown.** Every component was a step function, so one boundary crossing
  moved the grade a full letter (the B/82 → C/67 swing between two runs a day
  apart). Now: docstrings linear to full marks at 90%, dead code as a *rate*
  of definitions scanned (repo growth is not punished; zero points at 5%),
  −4 pts per high-fan-out orchestrator, −5 per import cycle. The per-component
  breakdown renders under the Executive Summary score and in the JSON export's
  new `quality` block, so a grade change is explainable from the report alone.
  One extra finding shifts the score by points, never a letter.
- **Thorough analysis: report accuracy polish.** Chain tracing no longer
  follows dotted `sym:` stubs ending in builtin container/str method names —
  the graph's RESOLVES_TO pass matches attr calls by last segment, so
  `visited.update(...)` resolved to the `update()` Click command and
  fabricated the report's only "deep call chain" (the builder-side fix is
  tracked in `analysis/analysis_improvement_plan_20260813.md`). Chain steps
  are module-qualified. Modules with no in-repo callers are marked
  "externally driven" instead of reading as worst-coupled. Unchanged snapshot
  rows collapse to an elision note, and every truncated top-N table says
  "Top N of M shown".

- **Dev tooling moved from the `dev` extra to an optional Poetry `dev` group.**
  pytest, ruff, ty, pdoc, pre-commit, pytest-cov and detect-secrets no longer
  appear in published wheel metadata — they were never meant to be
  `pip install pycode-kg[dev]`-able by consumers. Same shape as the existing
  `kg` group: locked and installable, never published, and a bare
  `poetry install` stays core-runtime-only.

  ```bash
  poetry install --with dev   # replaces: poetry install --extras dev
  ```

  CI's three install steps and the INSTALLATION.md developer flow are updated
  to match. pip-only setups can no longer install dev tooling (`pip install
  -e ".[dev]"` is gone) — development now goes through Poetry.
- **The `all` extra is now exactly `viz` + `viz3d`.** Dev tools are out (see
  above), and the list is documented as a deliberate hand-copy: Poetry rejects
  the drift-proof self-referential form (`pycode-kg[viz,viz3d]` — "listed as a
  dependency of itself"), and repeating `kgmodule-utils[viz3d-render]` across
  two extras breaks resolution, which is why bare `pyvista` stands in for that
  extra's payload.

- **Thorough analysis: fan-out counts repo-internal callees only.** Raw
  CALLS-edge counts made every CLI command an "orchestrator": `cmd_init.init`
  scored 43 because `click.echo`, `path.exists` and `dict.get` each counted
  as a callee. Fan-out now counts direct `fn:`/`m:`/`cls:` targets plus
  internally-resolved stubs, skipping builtin-method lookalikes — a linear
  command with progress output is not an orchestrator, and `init` rightly
  drops off the report.
- **Report rendering moved to `pycode_kg.report`.** The ~550 lines of section
  emitters (`render_markdown` plus the `_sym`/`_bar`/`_snapshot_row` helpers)
  now live beside `pycode_kg.render`'s table primitives, duck-typed on the
  analyzer's attributes. `PyCodeKGAnalyzer.to_markdown()` remains as a thin
  delegation so `kg.analyze()` and the MCP `analyze_repo` tool keep their
  API. The analyzer file drops from 3,037 to 2,464 lines and holds only
  analysis phases; renderer and analyzer are testable independently.
- **`kg` group requires doc-kg ≥0.21.2.** Lock refresh also picks up
  kgmodule-utils 0.13.0, trame-vtk 2.11.16, and ty 0.0.72.

### Removed

- **`pycode_kg.analysis.hybrid_rank` deleted** (the two genuine dead-code
  findings from the accurate orphan scan). Nothing imported it anywhere in
  this repo or the fleet, its `db_path="pycodekg.sqlite"` default predates the
  `.pycodekg/` layout, and `ranking/coderank.rank_query_hybrid` is the live
  implementation of the same idea. Its nested `norm()` closure was also the
  source of a phantom fan-in-4 "public API" entry via last-segment name
  collision. The analyzer's `_analyze_coderank_section` no-op — documented as
  "Phase 14" but never invoked (Phase 14 is `_analyze_centrality`) — is gone
  too. The repo now scans clean: zero dead-code candidates, grade A/96.

### Fixed

- **Symbol resolution no longer wires container mutations onto repo
  functions.** The SDK's name-fallback resolution matches `sym:` stubs by
  bare last segment, so every `visited.update(...)`-style dict/set/str method
  call gained a RESOLVES_TO edge onto any repo function sharing the name —
  the `update()` Click command had nine phantom callers, polluting fan-in,
  CodeRank, and call chains. The new `pycode_kg.resolution` module prunes
  dotted stubs ending in builtin method names right after resolution;
  `resolve_symbols_pruned()` replaces `store.resolve_symbols()` at every
  build site (both CLI pipelines and the KGModule post-build hook, whose
  duplicate override in `kg.py` is removed). Receiver-aware resolution
  upstream in kg_utils remains the durable fix. Rebuilt graph verified:
  zero lookalike resolutions remain.
- **starlette could lock at two versions and silently corrupt the venv.**
  streamlit (viz extra) caps starlette at `<1.4.0` while mcp and sse-starlette
  float to any 1.x, so the lock carried both 1.3.1 and 1.6.0 with no
  distinguishing markers — and an install could unpack both wheels over the
  same `starlette/` directory, splicing `applications.py` into a file matching
  neither wheel's RECORD hash. The damage surfaced far from the cause: a
  `SyntaxError` inside starlette while importing `mcp.server.fastmcp`, failing
  five MCP tests and aborting collection of `test_mcp_cold_start.py`. A direct
  `starlette>=0.49.1,<1.4.0` constraint keeps resolution single-valued across
  every extras combination; the lock now carries exactly one starlette entry
  (1.3.1, the only version `pycodekg-mcp` is tested against). Worst case is
  now a loud resolver conflict at lock time instead of a spliced install. Lift
  the ceiling alongside the mcp-2 port or a streamlit cap raise.

## [0.22.0] - 2026-08-11

### Added

- **CI job that verifies the built wheel, not just the source tree.** `lint`,
  `type-check` and `test` all run against `src/` via `pythonpath`, which makes
  them structurally unable to notice a broken artifact: a module the CLI imports
  can be missing from the wheel, or a dependency declared in a form PyPI strips
  from wheel metadata, and every existing job still passes. The new job builds
  the wheel, installs it into a clean virtualenv with no source tree in sight,
  and loads every console-script entry point. `entry_point.load()` imports the
  module and resolves the attribute without calling it, so `pycodekg-mcp` is
  verified rather than started and the job cannot hang. Added fleet-wide after
  ia-kg 0.1.0 shipped to PyPI with green CI and a console script that died on
  import.
- **`[tool.poetry.group.kg]` — optional maintainer tooling.** `.mcp.json` serves
  a `dockg` MCP server from `.venv/bin/dockg`, so that CLI has to exist in this
  repo's environment, but nothing under `src/` imports `doc_kg`. It is now a
  Poetry group rather than a dependency: locked and installable, never written
  into wheel metadata, so `pip install pycode-kg` is unchanged (verified — the
  built wheel's 42 `Requires-Dist` entries contain no `doc-kg`).

  ```bash
  poetry install --with kg   # gets the dockg CLI into .venv/bin
  poetry install             # default — the group is optional, skipped
  ```

  `kg` is the fleet-wide group name so there is one command to remember;
  contents stay per-repo and minimal, covering only what each repo actually
  invokes.

### Changed

- **`pycode_kg.layout3d` is now a thin binding over `kg_utils.viz3d`** (476 → 84
  lines). The 3-D layout engine — `Layout3D`, `LayoutNode`, `LayoutEdge`,
  `AlliumLayout`, `FunnelLayout`, and the Fibonacci point distributions — moved
  to `kgmodule-utils` 0.11.0, where every KG module can reach it. GutenbergKG
  was already importing it from here and paying a full `pycode-kg` dependency
  for five symbols unrelated to parsing Python.
  - **No behaviour change and no import change.** Every name is re-exported, so
    `from pycode_kg.layout3d import ...` keeps working.
  - What stays here is the code-specific part: `FunnelLayout` is now a subclass
    that supplies `zlevels`, `level_sizes`, and `default_level` from
    `pycode_kg.theme`. The shared engine defaults unknown kinds to level 0,
    which for a code graph would drop them into the *module* layer, so the
    subclass pins them to the symbol level — matching `theme.resolve_kind()`,
    which collapses unrecognised kinds to `symbol`.
  - `kgmodule-utils` requirement raised to `[semantic,viz3d]>=0.11.0`. The
    `viz3d` extra is numpy only, which `semantic` already pulls, so this adds
    nothing to the install; it just declares what `layout3d` imports.
- `test_viz3d_sizing` now **measures** the allium head radius from
  `AlliumLayout` instead of restating `base_head_radius + sqrt(n) * 0.4` as a
  literal. The formula lives upstream now, and a hardcoded copy would keep
  passing while describing a head that no longer exists.
- **Dependency refresh (`poetry update`).** 50 locked packages moved, all within
  their declared constraints; `setuptools` 83 → 84 is the only major. Nothing in
  `[project.dependencies]` changed, so installs are unaffected.

### Removed

- `gitpython`, `cachetools`, `gitdb`, `smmap` and `decorator` are no longer in
  the lock. All five were transitive — none is declared here and none is
  imported by `src/` — and they dropped out when Streamlit 1.61 and IPython
  9.16 stopped requiring them.

### Fixed

## [0.21.4] - 2026-08-03

### Added

### Changed

- **`kgmodule-utils` is requested as `[semantic]` again, floor raised to
  `>=0.10.0`.** 0.21.3 dropped the extra because it was the last thing dragging
  `lancedb` into a clean install; kgmodule-utils 0.10.0 moves `lancedb` out into
  its own `[lancedb]` extra, so `[semantic]` is now safe to request. It carries
  `numpy`, `rich`, `sentence-transformers`, `sqlite-vec`, `torch` and
  `transformers` under the same constraints declared here, which removes the
  duplicate pins that had to be kept in step by hand. Verified against a real
  `poetry install --sync`: `lancedb` is still absent from the tree.

### Removed

- **Dropped the direct `transformers>=5.5.0,<6` requirement.** `[semantic]`
  declares the identical constraint and nothing under `src/` imports
  `transformers`, so the direct entry was a second copy of a pin that could
  only drift. The floor established in 0.21.0 is unchanged in effect.
- **Dropped the direct `safetensors>=0.5.0` requirement.** It could never bind:
  `transformers` already requires `safetensors>=0.8.0`, so the floor never
  participated in resolution.

### Fixed

## [0.21.3] - 2026-08-02

### Added

### Changed

- **`sqlite-vec` is now a direct core dependency, pinned `==0.1.9`.** It was
  previously pulled in transitively via `kgmodule-utils[semantic,sqlite-vec]`.
  `kg.py` hard-codes `vector_backend="sqlite-vec"`, so it is a hard runtime
  requirement of every build and query path, not an opt-in backend — declaring
  it here makes that visible in this project's own metadata. Matches the
  arrangement doc-kg adopted in 0.20.0.

### Removed

- **Dropped the `[semantic]` and `[viz]` extras from the `kgmodule-utils`
  requirement.** `sentence-transformers`, `torch` and `transformers` are already
  declared directly, so `[semantic]` contributed only `lancedb`, which nothing
  here imports; `kg_utils.viz` imports `pyvis` lazily, so `[viz]` only forced
  `pyvis` into every bare install when it belongs in this project's own `viz`
  extra. A default install no longer carries `lancedb` or `pyvis`.

### Fixed

- **A bare `pip install pycode-kg` could no longer build or query a vector
  index.** With the `kgmodule-utils` extras narrowed to `[viz]`, `sqlite-vec`
  was absent from the dependency tree entirely and `SqliteVecBackend` raised
  `ImportError` on first connect. The direct `sqlite-vec` pin restores it.
- **`pyvista` in the `all` extra no longer requests the `[jupyter]` sub-extra,**
  matching the `viz3d` extra it mirrors.

## [0.21.2] - 2026-07-29

### Added

### Changed

### Removed

### Fixed

- **The generated pre-commit hook now runs quality checks *before* the KG build,
  not after.** `pycodekg install-hooks` previously emitted a hook that rebuilt
  the index and staged snapshots first, then handed off to `pre-commit run`.
  That ordering caused real damage, not just wasted time.

  `pre-commit run` stashes unstaged changes and restores them afterwards.
  Building first put the build's freshly-rewritten `snapshots/manifest.json`
  inside that stash window. In one repo the restore failed outright — *"patch
  does not apply"* — and aborted a commit whose hooks had all reported success
  up to that point. In another, a staged deletion of a tracked snapshot slipped
  into the commit the same way, silently removing a file from history. Running
  the build after `pre-commit run` has fully finished keeps KG artifacts
  entirely outside the stash cycle.

  Secondary benefit: a full index rebuild costs 60–90s, and there is no longer
  any reason to pay it for a commit that ruff/ty/pytest is about to reject.

  `TREE_HASH` moves with the build. It was captured first, deliberately, "before
  any tool modifies files" — but a hook that rewrites files exits non-zero, so
  the build is never reached in that case. Capturing it after the checks pass
  keys the snapshot to the content actually being committed.

  Snapshots are now staged after `pre-commit run` and therefore not scanned by
  it; `detect-secrets` already excludes `snapshots/` by config, which is why
  that is safe. Noted inline in the hook so the exemption is not rediscovered.

  **Existing installs are not updated automatically** — the hook is a generated
  file in `.git/hooks/`, not something that travels with the package. Re-run
  `pycodekg install-hooks --force` to pick up the new ordering.

- **`.gitignore`: KG artifact rules are `**/`-prefixed and cover `*.db`.** The
  patterns previously matched only a root-level `.pycodekg/`, so nested stores
  were ignored by nothing. `snapshots/` remains tracked at every depth.

## [0.21.1] - 2026-07-29

**Hotfix for 0.21.0**, which was published with an unbounded `mcp>=1.0.0` and
so resolves `mcp` 2.0 on a clean install, crashing `pycodekg-mcp` at import.
Anyone who installed 0.21.0 from PyPI should upgrade.

### Added

- **`tests/test_mcp_server.py`** — import-level regression tests for the MCP
  server. The server builds its `FastMCP` instance and registers all 19 tools
  with module-level decorators, so an incompatible `mcp` release breaks it at
  *import* time and only for people installing from PyPI — a pinned lock file
  keeps every developer working. One test asserts `mcp.server.fastmcp` exists
  directly, so a future break names the incompatibility instead of surfacing as
  an opaque `ImportError`. Ported from `agent_kg`, where the absence of exactly
  this coverage let mcp 2.0 reach PyPI.

### Changed

- **`mcp` is now upper-bounded at `<2`.** mcp 2.0 removed the bundled
  `mcp.server.fastmcp` module — FastMCP was split out into the standalone
  `fastmcp` package — and rebuilt `mcp.server` around new submodules.
  `src/pycode_kg/mcp_server.py` imports `FastMCP` from `mcp`, so the previous
  unbounded `mcp>=1.0.0` let a clean `pip install pycode-kg` resolve 2.x and
  crash `pycodekg-mcp` at import. Verified against a real mcp 2.0 install:
  `mcp.server.fastmcp` raises `ModuleNotFoundError`. Lift this pin only
  alongside a port to the standalone `fastmcp` package.

  Note the low-level `mcp.server.Server` API *does* still import under 2.0, so
  sibling packages break for different reasons — or not at all — depending on
  which API they use.

### Removed

### Fixed

- **The pre-commit hook no longer reaches into the `doc_kg` repository.**
  `install-hooks` generated a hook that, in addition to its own repo, ran
  `dockg build` and `dockg snapshot save` against a sibling checkout guessed at
  `../doc_kg` — and then ran `git add .dockg/snapshots/` **inside that other
  repository**. Three problems, all removed:

  - It *staged* files in a repo the user was not committing to, so unrelated
    snapshot churn would silently ride along on the next `git commit` there.
  - It stamped DocKG's snapshot with PyCodeKG's `--tree-hash` and `--branch`.
    The tree hash is the snapshot's identity, so DocKG's temporal series
    accumulated entries keyed by a foreign repo's tree, on a branch name that
    need not exist in DocKG.
  - The target was a positional guess (`../doc_kg`), so the hook did different
    things depending on checkout layout.

  It was also redundant: DocKG installs its own hook, which snapshots DocKG with
  DocKG's own tree hash when you commit there. The hook now only ever touches
  its own repository. Re-run `pycodekg install-hooks --repo . --force` to pick
  up the change in an existing clone.

## [0.21.0] - 2026-07-28

### Added

### Changed

- **`transformers` unpinned: `>=4.40.0,<4.57` → `>=5.5.0,<6`.** The old cap held
  the stack at 4.56.2, which carries two open high-severity advisories — remote
  code execution (fixed in 5.3.0) and arbitrary code execution in the LightGlue
  model-loading path (fixed in 5.5.0).

  **This is a breaking dependency change** — the old and new ranges are disjoint,
  so an environment holding transformers 4.x can no longer install pycode-kg.

  **Embeddings are unaffected and no re-index is required.** Verified against
  transformers 5.14.1 with the rest of the stack unchanged: vectors are *bitwise
  identical* on `bge-small-en-v1.5`, `bge-large-en-v1.5` and
  `nomic-embed-text-v1.5` (the `trust_remote_code` path), across empty,
  whitespace-only, 3000-character, unicode/emoji and CRLF inputs, and a full
  index rebuild reproduces a byte-identical vector store.

  `huggingface-hub` moves from 0.36.x to 1.x as a consequence (transformers 5
  requires `>=1.5.0,<2.0`), and `typer` arrives as a new transitive dependency.
  Neither is capped here, and `rich` still resolves below its `<15` cap.

- **`kgmodule-utils` floor raised to `>=0.9.0`.** 0.9.0 is the first release
  carrying both the relaxed transformers range and the
  `transformers.utils.logging` embedder fix — transformers 5 dropped the
  `transformers.logging` submodule alias, so the old
  `importlib.import_module("transformers.logging")` raised
  `ModuleNotFoundError`, was silently swallowed, and left log and progress-bar
  suppression disabled during builds and queries.

- **`.vscode/mcp.json` no longer hardcodes an absolute developer path.** It now
  sets `"cwd": "${workspaceFolder}"` with a relative command and `--repo .`,
  letting `--db` and `--vectors` fall back to their `.pycodekg/` defaults —
  which resolve to exactly the paths that were previously spelled out. This
  removes the two values most likely to drift, and makes the tracked config
  usable by any contributor rather than one machine. `cwd` is used rather than
  `${workspaceFolder}` in `command`, because VS Code documents variable
  substitution for `cwd` and sandbox paths but not for the `command` field.

### Removed

- **The `kgdeps` extra, and `doc-kg` from the `dev` and `all` extras.**
  `pip install 'pycode-kg[kgdeps]'` no longer resolves — install the sibling by
  hand instead: `pip install doc-kg`.

  pycode-kg and doc-kg each declared the other in their extras, and Poetry locks
  optional groups too, so once either relaxed its transformers pin no *published*
  sibling could satisfy it and resolution deadlocked — neither could lock until
  the other was released. Nothing under `src/` or `tests/` imports `doc_kg` (only
  a shell string in `cmd_hooks.py` and a comment), so the dependency was purely a
  dev convenience. Removing it breaks the cycle permanently. Manual-install
  instructions replace the extra as a comment in `pyproject.toml`.

### Fixed

- **Finished the v0.20.0 LanceDB → sqlite-vec migration across scripts, IDE
  config, docs, and agent skills.** The library moved to sqlite-vec in 0.20.0,
  but a number of call sites and instructions still referenced the retired
  backend, and nothing type-checks Markdown or JSON so they drifted silently.
  Three were outright broken rather than merely stale:
  - `scripts/exercise_runner.py` passed the removed `lancedb_dir=` keyword to
    `PyCodeKG()`, raising `TypeError` on invocation.
  - `.vscode/mcp.json` passed `--lancedb`, which `pycodekg-mcp` no longer
    accepts — the server exited 2 with `unrecognized arguments`.
  - `.vscode/tasks.json` and `.claude/commands/release.md` invoked
    `pycodekg build-lancedb`, a command that no longer exists.

  The rest were instructions that would teach agents and users the wrong API:
  `pycodekg build-lancedb` → `build-index`, `--lancedb` → `--vectors`,
  `lancedb_dir=` → `vectors_path=`, `LANCEDB_DIR` → `VECTORS_PATH`, and stale
  `all-MiniLM-L6-v2` model defaults corrected to `BAAI/bge-small-en-v1.5`
  across `.claude/skills/pycodekg/`, `.claude/commands/`, `docs/MCP.md`, and
  `docs/Architecture-brief.md` (which also dropped a `table` parameter that no
  longer exists). Every corrected command and example was executed to confirm
  it works.

  The prose sweep then covered `docs/INSTALLATION.md`,
  `docs/Architecture-plain.md`, `docs/Architecture-brief.md`,
  `docs/SNAPSHOTS.md`, `docs/MCP.md`, and `assets/architecture_description.md`
  — artifact paths, layer descriptions, and two dependency lists that still
  named `lancedb 0.29.0+` instead of `kgmodule-utils[…,sqlite-vec,…] 0.8.0+`.
  Three factual corrections came out of it rather than simple renames:
  `build_pycodekg_lancedb` is gone (while `build_pycodekg_sqlite` remains a
  stub); the `SemanticIndex` example omitted the `SqliteVecBackend` the real
  build path constructs; and `SemanticIndex.__init__`'s first parameter is
  *still* named `lancedb_dir`, which is now documented as the leftover it is
  rather than silently renamed.

  Regenerating the pdoc API docs then exposed three stale strings in
  `pycodekg_thorough_analysis.py` — including a public docstring claiming a
  method "Requires the LanceDB vector index" — which were the reason the
  generated HTML kept re-emitting LanceDB text. Comment/docstring only, no
  behaviour change. `docs/pycode_kg.html` is regenerated; its remaining
  LanceDB mentions all come from upstream `kg_utils` symbols
  (`lancedb_dir`, `LanceDBBackend`) that still legitimately exist.

  `article/` is deliberately untouched: its `.tex` and compiled PDF predate
  the 0.20.0 migration and describe the system accurately as of that writing.

- **MCP `list_nodes()` and `find_node()` failed when called first in a fresh
  server session**, returning `"No database store available."`. Both read the
  private lazy `_store` field via `getattr` instead of the `KGModule.store`
  property that creates it on first access, so whichever tool an agent happened
  to call first would fail. All six `getattr(kg, "_store", None)` sites in
  `mcp_server.py` and `explain.py` now use `kg.store`; the remaining four were
  latent, working only because earlier code in their call paths happened to
  touch the store first. Covered by `tests/test_mcp_cold_start.py`.

## [0.20.0] - 2026-07-15

### Changed

- **BREAKING: vector store migrated from LanceDB to sqlite-vec.** PyCodeKG is
  now sqlite-vec-only, via `kg_utils.pipeline.KGModule`'s `VectorBackend` seam
  (`kgmodule-utils[semantic,sqlite-vec]>=0.6.2`, now a core dependency).
  Vectors live in a single `.pycodekg/vectors.sqlite` file; the store is an
  exact scan (recall 1.0). **Migration: run `pycodekg build` once after
  upgrading** — code-KG indexes rebuild in seconds, no conversion step.
  Backend parity was verified on this repo's own 379-node index before the
  switch: identical top-5 results across 8 real queries on both backends,
  plus a committed regression test (`test_lancedb_and_sqlite_vec_agree_on_topk`).
  - `PyCodeKG(repo_root, db_path, vectors_path)` — `lancedb_dir`, `table`,
    and `vector_backend` parameters removed.
  - CLI: `build-lancedb` → **`build-index`** (`pycodekg-build-index` script);
    `--lancedb` → `--vectors` on `build`/`update`/`query`/`pack`/`explain`/
    `analyze`/`mcp`; `--table` and `--vector-backend` removed.
  - MCP server: `--lancedb`/`--vector-backend` → `--vectors`; startup now
    warns when `vectors.sqlite` is missing.
  - Streamlit app: `PYCODEKG_LANCEDB` env → `PYCODEKG_VECTORS`.
- **Linting consolidated on ruff — pylint retired.** The pre-commit pylint
  hook is gone; its checks now run via ruff (`B023` cell-var-from-loop,
  `BLE001` broad-exception-caught, `PLC0415` import-outside-toplevel;
  `undefined-variable` was already covered by `F821`). All
  `# pylint: disable=` comments were converted to the equivalent `# noqa`
  codes, with per-file ignores for `viz3d.py` and `tests/` (deliberate lazy
  imports). The one check without a ruff equivalent, `cyclic-import`, is
  covered by `pycodekg analyze`'s own circular-import detection.
- **`.gitignore` cleaned up** — removed inapplicable GitHub-template
  boilerplate (Django/Flask/Scrapy, PyInstaller, Celery, pipenv/pdm/pixi,
  Spyder/Rope, Pyre/pytype, …), deduplicated `commit.txt`, and fixed the
  copy-pasted DiaryKG section comment.
- **Test suite adapted to the `kgmodule-utils` 0.6.x embedder API** —
  `SentenceTransformerEmbedder` tests now patch `kg_utils.embedder.resolve_device`
  / `resolve_model_path` (pinning the device to CPU so mocked-module contexts
  never touch real torch), index tests run against `SqliteVecBackend`, and the
  obsolete LanceDB table-cache and task-prompt-detection tests were removed.

### Removed

- **pylint** — dropped from the `dev` and `all` extras and from
  `pre-commit`; `[tool.pylint.*]` configuration removed from
  `pyproject.toml`.
- **LanceDB code path and surface.** Deleted the legacy
  `pycode_kg.build_pycodekg_lancedb` shim module, the `pycode-kg[sqlite-vec]`
  extra (sqlite-vec is core now), and all `--lancedb` options. The `lancedb`
  package itself still installs transitively via `kgmodule-utils[semantic]`
  until KG_utils splits its extras; doc_kg retains its LanceDB fallback
  independently.

## [0.19.3] - 2026-06-01

### Changed

- **Migrated type checker from mypy → [ty](https://github.com/astral-sh/ty)** (`^0.0.41`) across `pyproject.toml`, `.pre-commit-config.yaml`, and CI (`poetry run ty check src/`). Resolved the resulting diagnostics:
  - `graph.py`: narrow `nodes`/`edges` properties with `assert ... is not None` instead of `# type: ignore[return-value]`.
  - `viz3d.py` / `snapshots.py`: converted the remaining mypy `# type: ignore[code]` suppressions to ty `# ty: ignore[code]` for third-party false positives (pyvista `functools.wraps` self-binding, PyQt5 `Qt` enum attributes, `param` descriptor declarations, and intentional `closeEvent`/`capture` LSP overrides).
  - `pyproject.toml`: replaced `[tool.mypy]` with `[tool.ty.environment]`/`[tool.ty.rules]` (`unresolved-import = "ignore"` mirrors mypy's `ignore_missing_imports`; `unused-ignore-comment = "ignore"` so the optional-dependency `# ty: ignore` suppressions in `viz3d.py` don't fail the lean CI install, where `param`/`PyQt5`/`pyvista` are absent); bumped the `ruff-pre-commit` hook to `v0.15.13` (`ruff` → `ruff-check`).

- **Migrated infrastructure to `kgmodule-utils>=0.3.0`** — `store.py`, `index.py`, `module/base.py`, `module/types.py`, and `module/extractor.py` now delegate to `kg_utils` instead of carrying duplicate implementations. Net reduction of ~2,660 lines. All public APIs are preserved via re-export shims so existing callers are unaffected.
  - `store.py` (766 → 7 lines): re-exports `GraphStore`, `DEFAULT_RELS`, `ProvMeta` from `kg_utils.store`.
  - `index.py` (575 → 11 lines): re-exports `SemanticIndex`, `Embedder`, `SentenceTransformerEmbedder`, `SeedHit`, `DEFAULT_MODEL`, and helpers from `kg_utils.semantic`.
  - `module/base.py` (720 → 34 lines): thin `KGModule` subclass of `kg_utils.pipeline.KGModule`; retains `.pycodekg` default dir and `resolve_symbols()` post-build hook.
  - `module/types.py` (532 → 31 lines): re-exports `BuildStats`, `QueryResult`, `SnippetPack` from `kg_utils.specs` and pipeline utilities from `kg_utils.pipeline`; keeps `Snippet` dataclass as a backward-compat shim.
  - `module/extractor.py` (276 → 129 lines): `NodeSpec`, `EdgeSpec`, `KGExtractor` now imported from `kg_utils.specs`/`kg_utils.extractor`; `PyCodeKGExtractor` body unchanged.
- **`pyproject.toml`** — bumped `kgmodule-utils` to `[semantic]>=0.3.0`; dropped `lancedb` direct dependency (pulled in transitively); updated `doc-kg` floor to `>=0.15.2`.
- **CLI build commands** — `cmd_build.py` and `cmd_build_full.py` now use `PyCodeKGExtractor` to produce `NodeSpec`/`EdgeSpec` before writing to `GraphStore`, replacing the old `CodeGraph` → raw `Node`/`Edge` path.
- **`pycodekg.py`** — `DEFAULT_MODEL` now imported directly from `kg_utils.semantic` instead of the local `index.py` shim.
- **`cli/cmd_model.py`, `cli/cmd_init.py`** — `_local_model_path` now imported from `kg_utils.semantic`.

### Removed

- **Stray `uv.lock`** — removed an accidental uv-generated lockfile (the project is Poetry-managed; `poetry.lock` is the source of truth) and added `uv.lock` to `.gitignore` to prevent it returning.

### Added

- **`docs/exercises.md` + `scripts/exercise_runner.py`** — guided exercise set and runner script for hands-on PyCodeKG exploration; covers orientation, query, pack, callers, analyze, and snapshot workflows.
- **`docs/case_study_refactor_validation.md`** — case study documenting the refactor validation workflow using PyCodeKG snapshots and structural analysis.
- **Six new metric snapshots** in `.pycodekg/snapshots/` — temporal coverage extended with snapshots from earlier in the v0.19.0 cycle.

### Changed (prior)

- **`README.md` — `pycodekg analyze` section expanded** — replaced the bullet-list summary with the full 15-phase pipeline table (baseline → CodeRank → fan-in/out → dependencies → patterns → coupling → critical paths → public API → docstring coverage → inheritance → insights → snapshots → centrality → concern ranking); added personal origin note and numpy/matplotlib anecdote; added viz3d active-development caveat to the feature table.
- **Announcements updated to v0.19.0** — all three announcement files (`GITHUB.md`, `HACKERNEWS.md`, `REDDIT.md`) now reference the current version, use `pip install pycode-kg` instead of stale git-URL installs, lead with the 15-phase analyze pipeline, and note that `viz3d` is actively in development.
- **Asset files renamed** — `assets/codeKG_arch_*.{png,jpg}` renamed to `assets/PyCodeKG_arch_*` (four files: `_9x16.png`, `_banana.png`, `_square-web.jpg`, `_square.png`) for naming consistency; references updated in `article/pycode_kg.tex` and `article/pycode_kg_medium.md`.

### Fixed

- **`scripts/exercise_runner.py`** — removed unused `snap_keys: list[str] = []` local variable (ruff F841).

## [0.19.0] - 2026-05-02

### Added

- **`src/pycode_kg/explain.py` — shared `render_explain()` presenter** — single source of truth for the Markdown explanation rendered by the `pycodekg explain` CLI and the MCP `explain` tool. Both surfaces previously rendered independently and had drifted: the MCP version used relative thresholds (top-5%/2%) while the CLI used hard-coded `50`/`10`, and only the MCP version had the kind-aware role labels and orchestrator branch. Centralizing prevents future drift; the footer call-to-action is parameterized so MCP shows `pack_snippets()` and CLI shows `pycodekg pack`.
- **`list_nodes(include_symbols=False)` parameter** — `mcp__pycodekg__list_nodes` now excludes `sym:` import-stub nodes by default; pass `include_symbols=True` to restore the previous noisy output. Module docstring and `FastMCP` instructions block updated to match.
- **`tests/test_explain.py`** — six tests covering the presenter: not-found header, class-aware role labels (regression guard for the "Utility function" misclassification), zero-caller orphan branch, protocol-method dunder branch, parameterized footer hint, and standard-section smoke test.
- **`tests/test_module_coupling.py`** — three regression tests for `PyCodeKGAnalyzer._analyze_module_coupling` cohesion calculation: a leaf entry-point module must score ~0, a widely-imported module must score high, and the formula must match the documented `incoming / (incoming + outgoing + 1)`.

### Changed

- **`framework_nodes()` — module-only ranking with corrected key-space join** — the tool advertises "Framework-like Modules" but previously mixed two key spaces in its scoring: `sir_pagerank` rows are keyed by typed node IDs (`mod:...`, `m:...:method`, `fn:...:func`) while `module_connectivity` rows are keyed by bare paths (`src/...`). The accidental union let methods like `GraphStore.con` and functions like `parse_args` appear alongside genuine modules. Now aggregates node-level SIR up to module level via the existing `aggregate_module_scores()`, joins on bare paths, and emits `(mod:<path>, score, <path>)` tuples — guaranteed module-only output. Top-of-list is now `store.py`, `viz3d.py`, `module/base.py`, `snapshots.py`, `visitor.py`, `mcp_server.py`.
- **Concern-based hybrid ranking — decoupled display label from embedding query** — concern entries in `_analyze_concerns` are now `(label, query)` tuples. The "graph traversal node edge" concern previously surfaced 3-D layout `compute()` methods (`FunnelLayout.compute`, `AlliumLayout.compute`, `Layout3D.compute`) because their docstrings happen to say "nodes" / "edges" / "graph"; the embedding query was a pure noun phrase with no verb anchor. The query is now `"graph expansion traverse callers neighbors edges from seeds"` — verb anchors that 3-D layout code does not contain — while the section heading in the report stays the original short label. New top results: `GraphStore.expand`, `PyCodeKGVisitor._add_edge`, `GraphStore.callers_of`, `induce_query_subgraph`, `query_codebase` — actual graph-traversal/expansion code.

### Fixed

- **`explain()` — kind-aware role labels** — a class with N callers was previously labeled a "Utility function" regardless of node kind. The role assessment now branches on `node.get("kind")` to pick a noun (`class` / `module` / `function`) and verb (`Constructed` / `Imported` / `Called`). `GraphStore` (9 callers) now correctly reads as **"Important class: Constructed 9 times (≥9 = top 2% of this codebase)"** instead of "Utility function: Called 9 time(s)…". Both the CLI and MCP surfaces inherit the fix via the new shared presenter.
- **`explain()` — off-by-one in threshold comparisons** — the "High-value" and "Important" branches used `>` instead of `>=`, so a node sitting exactly at the top-5% / top-2% boundary fell through to the "Utility" branch. Now uses `>=`. Surfaced by GPT-5.4's PyCodeKG assessment (2026-05-02).
- **Module cohesion formula was inverted** — `PyCodeKGAnalyzer._analyze_module_coupling` documented `cohesion = incoming / (incoming + outgoing + 1)` ("higher = more internally focused") but the code used `outgoing` in the numerator, which inverted the meaning. A leaf entry-point like `mcp_server.py` (`incoming=0, outgoing=3`) read as `0.75` cohesion when it should read `0.00`. After the fix, the top-cohesion modules in this repo are `cli/main.py` (0.94), `index.py` and `snapshots.py` (0.86), and `store.py` (0.77) — the modules that everything depends on but that do not sprawl outward, which is what cohesion is supposed to measure.
- **Stale `query`/`pack` CLI flags in docs and tasks** — `pycodekg query` and `pycodekg pack` take the query string as a positional `QUERY` argument, not `--q`, and they accept `--k` for top-k, not `--top` (which is a `centrality`-only flag). Five files referenced the old forms: `.claude/commands/setup-pycodekg-mcp.md`, `.claude/skills/pycodekg/references/installation.md`, `.vscode/tasks.json`, `article/pycode_kg_medium.md`, and `docs/pycode_kg_workflow.md`. All updated to match the actual signatures in `cli/cmd_query.py`.

### Removed

- **Duplicated `_explain_node()` from `cli/cmd_explain.py` and the inlined explain-rendering block from `mcp_server.py`** — ~322 lines of duplicated Markdown-rendering and role-classification logic, replaced by single-line delegations into `pycode_kg.explain.render_explain()`.

## [0.18.2] - 2026-05-01

### Added

- **Docstring coverage raised from 91.5% → 96.0%** for non-test functions and methods. Added `:param:`-style docstrings to:
  - `StructuralImportanceRanker.__init__` and four private algorithm steps (`_load_nodes`, `_load_effective_edges`, `_pagerank`, `_assemble_records`) in `src/pycode_kg/analysis/centrality.py` — clarifies the SIR PageRank pipeline for maintainers.
  - `SnapshotManager.__init__` and three load helpers (`load_snapshot`, `get_previous`, `get_baseline`) in `src/pycode_kg/snapshots.py` — public API surface previously had only class-level docs.
  - CLI entry points `main` in `cli/cmd_bridges.py` and `cli/cmd_framework_nodes.py`; `parse_args` and `main` in `ranking/cli_rank.py`.
- **`docs/INSTALLATION.md` — "Verify the build" + ".pycodekg/" gitignore sections** — adds a one-line smoke test (`pycodekg query "module structure"`) right after the build steps, plus the recommended `.gitignore` entry. Both were previously only in `MCP.md`; surfacing them in `INSTALLATION.md` lets the install guide stand alone.

### Changed

- **`docs/MCP.md` reframed as an MCP-specific reference** (966 → 591 lines net; full rewrite of structure). The hodgepodge of install / build / per-agent-config sections (which duplicated `INSTALLATION.md`) was removed; what remains is purely MCP: overview + tool inventory, smoke test, full tool reference, query strategy guide, and MCP-specific troubleshooting. Tool reference grouped by purpose — Discovery & Exploration, Relationships & Analysis, Centrality & Ranking, Snapshots — and **expanded from 11 to all 19 MCP tools**, adding schema entries for `find_node`, `find_definition_at`, `centrality`, `bridge_centrality`, `framework_nodes`, `rank_nodes`, `query_ranked`, and `explain_rank`. A new "When to reach for the ranking tools" table maps situations to the right tool.
- **`docs/CHEATSHEET.md` — tool count corrected to nineteen** — adds the two previously-missing discovery tools (`find_node(name, kind)`, `find_definition_at(file, line)`) to the Core Tools table; updates "Seventeen" → "Nineteen" throughout.
- **`README.md` — Installation now precedes Quick Start** — install the package first, *then* run the example commands; the previous order asked readers to run `pycodekg build` before they had a way to install it. The standalone "MCP Integration" section was collapsed (was overlapping with `docs/MCP.md`); the Features bullet still surfaces the MCP server, and `docs/INSTALLATION.md` and `docs/MCP.md` cover setup and tool reference respectively. Tool count "Seventeen" → "Nineteen".

### Removed

- **`src/pycode_kg/mcp/bridge_tools.py`**, **`src/pycode_kg/mcp/framework_tools.py`**, and the now-empty **`src/pycode_kg/mcp/` directory** — ~37 lines of dead placeholder code (`TODO`/`pass` stubs). Never imported anywhere; the live MCP server uses `analysis/bridge.py` and `analysis/framework_detector.py` directly. Removing them eliminated five misleading missing-docstring entries and pushed coverage from 95.0% to 96.0% without writing any docstrings for code nobody calls.
- **`docs/KGMODULE.md`** — moved to `kgrag/docs/KGMODULE.md` in the consuming KGRAG repo. The KGModule SDK contract is part of the federation layer that adapts implementations into KGRAG; co-locating it with KGRAG keeps the SDK spec next to its consumer rather than next to one specific implementation. The trailing reference to `KGMODULE_SPEC.md` already pointed into the KGRAG tree, so the move makes co-location consistent.
- **`.mcp.json.template`** — superseded by the one-line installer (`scripts/install-skill.sh`) and the `/setup-mcp` slash command, both of which write `.mcp.json` directly with absolute paths resolved at install time. The hand-edited template required users to manually substitute placeholders, a step the installers handle correctly.

## [0.18.1] - 2026-04-29

### Added

- **`.mcp.json.template`** — new template file with placeholder paths for MCP configuration; users copy and fill in absolute paths rather than editing a tracked `.mcp.json`.

### Changed

- **Logo assets — transparent backgrounds** — all PNGs in `assets/logos/` (`logo_16` through `logo_512`, `pycodeKG.PNG`) and `src/logo.png` now have transparent backgrounds (flood-filled from borders); renders cleanly on any background color.
- **`README.md` — logo header + streamlined content** — centered `pycodeKG.PNG` logo added at the top; verbose Python API, schema, storage layout, and contribution checklist sections removed in favour of links to dedicated docs; Zenodo DOI placeholder replaced with the real DOI (`10.5281/zenodo.19834777`); license note clarified to include hosting.
- **`.gitignore`** — `.mcp.json` now properly gitignored (was commented out); comment updated to reference `.mcp.json.template`.
- **`docs/claude_chat_global_mcp.json`** — hardcoded absolute paths replaced with `/absolute/path/to/…` placeholders so the doc is safe to publish.

### Fixed

### Removed

- **`.claude/commands/continue.md`, `.claude/commands/protocol.md`** — old Claude Copilot command files superseded by the skills system.
- **`.mcp.json`** — removed from tracking; replaced by `.mcp.json.template`.
- **`settings.json.template`** — removed stale template.
- **`docs/analysis_v0.{9,11,15,15.1,17.1,17.2}.md`** — stale per-version analysis snapshots removed from the docs tree.
- **`pycodekg_assessment_final.md`** — old assessment document removed from repo root.

## [0.18.0] - 2026-04-28

### Added

- **`FunnelLayout` 3-D layout** — `LayerCakeLayout` renamed to `FunnelLayout`; radius per layer now derived algorithmically as `node_spacing × node_size × √n` so the layout scales correctly across repos of any size without hand-tuning. Orphan nodes lifted to `z=radius` to avoid co-planar overlap with the module layer. CLI option renamed from `cake` → `funnel`.
- **`docs/pycode_kg_funnel.html`** — Exported funnel-layout visualization added to the docs directory.
- **`tests/test_viz3d_timeline.py`** — 20 unit tests covering `load_snapshots_timeline` field-name contract, `display_timeline_summary` format-string rendering, and `create_timeline_figure` smoke tests.
- **`docs/VIZ3D.md`** — New user-facing documentation for the `pycodekg viz3d` 3-D visualizer: layout options, controls, keyboard shortcuts, CLI flags, and PyVista/PyQt5 install notes.
- **Embedder benchmark results** (`analysis/embedder_benchmark_20260428_*.{json,md}`) — Four benchmark runs comparing `BAAI/bge-small-en-v1.5`, MiniLM, MPNet, Nomic, and CodeBERT across hybrid/semantic/legacy rerank modes; updated summary in `analysis/embedder_benchmark_summary.md`.
- **`analysis/pycode_kg_analysis_20260428.md`** — Full architectural analysis snapshot generated via `pycodekg analyze`.

### Changed

- **Type annotations in `bridge.py` and `framework_detector.py`** — `compute_bridge_centrality` and `detect_framework_nodes` now have fully annotated parameters and return types (`list[tuple[str, float]]` and `list[tuple[str, float, str]]` respectively), enabling mypy to check their bodies.
- **`.secrets.baseline` updated** — Regenerated to cover embedded-JS base64 blobs in HTML visualization exports and snapshot JSON files; avoids false-positive secret-detection failures on future commits.
- **`scripts/benchmark_embedders.py` refactored** — Added `CANDIDATE_MODELS` registry with descriptions for all evaluated models; named `--preset` flag (`current`, `diary`, `bge`, `full`) replaces ad-hoc `--models` strings; expanded query suite with five Samuel Pepys diary test cases to validate embedder quality on rich historical prose (intended for DiaryKG evaluation); improved Markdown report with `[pepys]` tags and a note distinguishing PyCodeKG vs DiaryKG query targets.
- **`docs/CodeKG_analysis_v0.9.0.md` renamed** to `docs/analysis_v0.9.0.md` for naming consistency.
- **`.claude/skills/dockg/SKILL.md` updated** — Reflects DocKG's revised CLI (`--update` replaces `--wipe`; default is now a full rebuild), new `semantic-analyze` command, multipass analysis pipeline (`dockg pipeline run/embed/manifold`), updated default embedding model (`BAAI/bge-small-en-v1.5`, 384-d), and pipeline output paths (`.dockg/pipeline/`, `.dockg/cache/`).

### Fixed

- **`viz3d.py` import order (E402)** — `from pycode_kg import __version__` moved above the logging setup block to satisfy ruff's module-level import ordering rule.
- **`viz3d.py` mypy errors** — `Qt.Horizontal` corrected to `Qt.Orientation.Horizontal` (`attr-defined`); `type: ignore` on `plotter.view_vector(…)` extended to `[call-arg, arg-type]` to cover the tuple argument type mismatch.
- **`viz3d_timeline.py` empty-dict guard** — `create_timeline_figure`, `create_3d_timeline_figure`, and `display_timeline_summary` now guard against an empty dict return from `load_snapshots_timeline` (`if not timeline or …`) to avoid `KeyError` when no snapshots exist.
- **`viz3d_timeline.py` f-string format specs** — Invalid compound format specs (`{val:+d:<46}`) replaced with explicit string-first formatting (`{f"{val:+d}":<46}`), eliminating `ValueError` at render time.
- **`test_viz3d_timeline.py` undefined name** — Added missing `import contextlib` so the `contextlib.AbstractContextManager` return-type annotation on `_patch_snapshots` resolves correctly (ruff F821).
- **`test_viz3d_timeline.py` detect-secrets false positives** — Fake commit-hash hex strings annotated with `# pragma: allowlist secret`.

### Removed

## [0.17.2] - 2026-04-27

### Fixed

- **`viz-timeline` snapshot field names** — `viz3d_timeline.py` was reading stale `kg_snapshot`-era manifest keys (`snap["commit"]`, `metrics["nodes"]`, `metrics["edges"]`, `metrics["coverage"]`). Updated to the `kg_utils` field names (`snap["key"]`, `metrics["total_nodes"]`, `metrics["total_edges"]`, `metrics["docstring_coverage"]`). The `viz-timeline` command now loads all snapshots correctly.

## [0.17.1] - 2026-04-27

### Changed

- **`snapshots.py` migrated to `kg_utils.snapshots`** — Imports now come from `kgmodule-utils` (`kg_utils.snapshots`) instead of the old `kg_snapshot` package. The `Snapshot` subclass was simplified to use `__dict__`-based property accessors (matching the `doc_kg` pattern) rather than private `_metrics_raw` backing fields. `SnapshotManager._wrap_snapshot` replaced by a module-level `_rewrap` helper; `save_snapshot` now normalises typed properties to raw dicts before delegating to the base class.
- **`resolve_model_path` and `DEFAULT_MODEL` vendored into `index.py`** — No longer imported from `kg_utils.embed`; the logic is now inlined directly in `index.py` to remove the runtime dependency on the `kg_utils.embed` module. `pycodekg.py` updated to re-export `DEFAULT_MODEL` from `pycode_kg.index`.
- **`kgmodule-utils>=0.2.1` replaces `kg-snapshot>=0.3.0`** — `pyproject.toml` dependency updated to `kgmodule-utils>=0.2.1` (PyPI), which bundles the shared snapshot infrastructure previously split across `kg-snapshot` and the git-sourced `kg-utils`. `0.2.1` includes the `get_baseline` / `get_previous` `KeyError: 'key'` fix for legacy manifest entries.
- **KG snapshots updated** — `.pycodekg/snapshots/` and `.dockg/snapshots/` refreshed to capture metrics at this release.

## [0.17.0] - 2026-04-25

### Added

- **`kg-utils` dependency** — `kg_utils.embed.resolve_model_path` and `DEFAULT_MODEL` are now sourced from the shared `kg-utils` library (git source: `Flux-Frontiers/KG_utils`), unifying model-path resolution logic across all KG projects.
- **`tests/conftest.py`** — `pytest_configure` hook sets `TQDM_DISABLE=1` before any tqdm instance is created, silencing all progress bars across the entire test session.
- **13 new unit tests in `tests/test_index.py`** — Cover all three `SentenceTransformerEmbedder` loading paths (local cache hit, HF `local_files_only`, download fallback), `KGRAG_MODEL_DIR` override, `cwd` fallback, model alias resolution, `TQDM_DISABLE` set/restore behavior (including failure path), `disable_progress_bar()` call verification, and task-prompt detection.

### Changed

- **`_local_model_path` migrated to `kg_utils.embed.resolve_model_path`** — Removed duplicated path-resolution logic in `index.py`; now delegates to the shared utility which handles `KGRAG_MODEL_DIR`, alias expansion (`bge-small` → `BAAI/bge-small-en-v1.5`), and local fallback.
- **`DEFAULT_MODEL` re-exported from `kg_utils.embed`** — `pycodekg.py` re-exports the canonical default model name from `kg_utils` to maintain the public API contract.
- **`disable_progress_bar()` added to `suppress_ingestion_logging()` and `SentenceTransformerEmbedder.__init__`** — Suppresses the "loading weights" tqdm bar emitted by `transformers` during model loading, in addition to the existing verbosity-error log suppression.

## [0.16.1] - 2026-04-25

### Added

- **`workflow_dispatch` trigger in CI** — GitHub Actions workflow can now be triggered manually from the Actions UI.
- **Integration test suite** (`tests/test_integration.py`) — 14 end-to-end tests covering `SentenceTransformerEmbedder`, `SemanticIndex`, and `PyCodeKG` with the real embedding model. Tests are marked `@pytest.mark.integration` and `@pytest.mark.slow`; excluded from CI via `pytest -m "not integration"`.
- **`slow` and `integration` pytest markers** registered in `[tool.pytest.ini_options]` to prevent unknown-mark warnings.

### Changed

- **Pre-commit hook reordered and enhanced** — Ruff now runs before detect-secrets and local hooks; ruff hooks gain `exclude: '^\.claude/'`, `pass_filenames: false`, and `always_run: true` for consistent behaviour. Pylint moved from the upstream PyCQA repo hook to a local `poetry run pylint src/` hook. `poetry-check` hook removed.
- **`cmd_init.py` imports moved to module level** — Lazy function-level imports of `_run_pipeline`, `_PRE_COMMIT_HOOK`, `PyCodeKG`, `PyCodeKGAnalyzer`, `SnapshotManager`, `GraphStore`, and `importlib.metadata` promoted to top-level to resolve pylint `C0415` warnings.
- **CI test step excludes integration tests** — `poetry run pytest` now runs as `poetry run pytest -m "not integration"` to avoid pulling the embedding model in GitHub Actions.

## [0.16.0] - 2026-04-24

### Changed

- **`pyproject.toml` migrated to PEP 621 `[project]` table format** — Replaced `[tool.poetry.dependencies]` with the standard `[project]` metadata block; dependency specs, extras, and classifiers restructured for full PEP 621 compliance and compatibility with modern build tooling.
- **`kg-snapshot` dependency switched from git source to PyPI** — Was `{ git = "https://github.com/Flux-Frontiers/kg_snapshot.git" }`; now `kg-snapshot>=0.3.0`. Required for publishing to PyPI (git-source deps are rejected by the PyPI index).
- **`poetry.lock` regenerated** — Fresh resolution after pyproject.toml restructure and git-dep removal.

### Removed

- **`SNAPSHOT_PRUNE_SUMMARY.md`** — Stale one-off summary file; no longer relevant.
- **`architecture.md`** — Replaced by `assets/architecture_description.md` introduced in v0.15.0.
- **`scripts/rebuild-pycodekg.sh`** — Superseded by `pycodekg build` CLI command.

## [0.15.2] - 2026-04-24

### Fixed

- **`CITATION.cff` Zenodo compatibility** — Replaced `license: "Elastic-2.0"` with `license-url:` (Zenodo's license allowlist does not include `Elastic-2.0`); removed `name-suffix: PhD` which some CFF validators reject; moved PhD credential into `given-names`.

## [0.15.1] - 2026-04-24

### Added

- **`CITATION.cff` enriched with ORCID and release date** — Added `orcid: "https://orcid.org/0009-0009-0891-1507"` and `date-released: "2026-04-24"` to satisfy Zenodo archival requirements and enable DOI minting on tagged releases.
- **`## Citation` section in `README.md`** — Added APA and BibTeX citation blocks, Zenodo DOI badge, and link to `CITATION.cff` so users and downstream projects can cite PyCodeKG correctly.

## [0.15.0] - 2026-04-24

### Added

- **`CITATION.cff` added** (`CITATION.cff`) — Zenodo/software citation metadata for the project; enables "Cite this repository" on GitHub and automatic Zenodo archival on tagged releases.

- **Domain metrics in `GraphStore.stats()`** (`src/pycode_kg/store.py`) — `stats()` now returns `module_count`, `class_count`, `function_count`, `method_count`, `docstring_coverage` (fraction of functions/methods with non-empty docstrings), and `snapshot_count` (entries in the adjacent snapshot manifest). Avoids a redundant SQL round-trip by reusing the already-fetched `node_counts` dict.
- **`graph_stats` MCP tool enriched with domain metrics** (`src/pycode_kg/mcp_server.py`) — Output now includes `Docstring coverage` and `Snapshots` lines when present, giving agents a quick health signal without a separate `analyze` call. Tool description and `FastMCP` instructions block updated to match.
- **Architecture description document** (`assets/architecture_description.md`) — Canonical source-of-truth document describing every layer, component, data flow, and output surface; used to regenerate the architecture diagram without reading source files.
- **`stats()` test suite** (`tests/test_store.py`) — Seven new parametric tests covering kind counts, full/partial/zero docstring coverage, missing manifest, valid manifest, and corrupt manifest; guard against division-by-zero and silent JSON-parse failures.

### Changed

- **Version bumped to 0.15.0** (`pyproject.toml`, `src/pycode_kg/__init__.py`).

- **`find_node(name, kind)` MCP tool** (`src/pycode_kg/mcp_server.py`) — New tool that resolves a function or class name to its stable node ID via case-insensitive SQL search against `name` and `qualname` columns. Sym: stubs excluded. Accepts optional `kind` filter (`function`, `class`, `method`, `module`). Eliminates the need to know a node's full stable ID before calling `explain()` or `callers()`. MCP instructions and recommended workflows updated accordingly.
- **`format` parameter for `query_codebase`** (`src/pycode_kg/mcp_server.py`) — Pass `format='markdown'` to receive a compact ranked Markdown table instead of raw JSON. Default `'json'` unchanged.
- **Task-prompt auto-detection in `SentenceTransformerEmbedder`** (`src/pycode_kg/index.py`) — On load, inspects `model.prompts` dict and stores `_query_prompt` / `_doc_prompt`. When present, `embed_query()` passes `prompt_name='search_query'` and `embed_texts()` passes `prompt_name='search_document'`, enabling correct behaviour for models like `nomic-ai/nomic-embed-text-v1.5` that require task-instruction prefixes.
- **`trust_remote_code=True` on all `SentenceTransformer` instantiation paths** (`src/pycode_kg/index.py`) — Required for `nomic-ai/nomic-embed-text-v1.5` and similar models that ship custom pooling or encoding code.
- **Truncation annotation in `SnippetPack.to_markdown()`** (`src/pycode_kg/module/types.py`) — When a snippet is clipped by `max_lines`, a `*(truncated: showing lines X–Y of A–B)*` notice is emitted before the code block so readers know they are not seeing the full function.
- **Boilerplate exclusion in `detect_framework_nodes`** (`src/pycode_kg/analysis/framework_detector.py`) — `_BOILERPLATE_NAMES` frozenset defines 21 lifecycle/dunder methods (`close`, `__init__`, `__exit__`, etc.) that are filtered out before framework score ranking, preventing teardown boilerplate from outranking genuine architectural hubs.
- **Large-module warning in `PyCodeKGAnalyzer`** (`src/pycode_kg/pycodekg_thorough_analysis.py`) — Modules with more than 30 functions/methods/classes are now flagged as `[WARN]` issues, prompting decomposition into focused submodules.
- **Nomic benchmark runs** (`analysis/embedder_benchmark_20260421_*.md/.json`) — Two runs of `nomic-ai/nomic-embed-text-v1.5`: one without task prompts (41.91s build), one with (8.53s build). Both added to `analysis/` with full JSON + Markdown reports.
- **Analysis report for 2026-04-19** (`analysis/pycode_kg_analysis_20260419.md`) — Full architectural analysis snapshot generated by `pycodekg analyze`; grade A (92/100), 7178 nodes, 92.6% docstring coverage.

### Changed

- **`max_per_module` default raised from 0 to 3** (`src/pycode_kg/mcp_server.py`) — Both `query_codebase` and `pack_snippets` now cap results at 3 nodes per module by default, preventing a single popular module from dominating hop-1 expansion. Pass `max_per_module=0` to restore uncapped behaviour for broad coverage queries. Docstrings updated accordingly.
- **Score normalization in `KGModule.query`** (`src/pycode_kg/module/base.py`) — Composite relevance scores are normalized so the top result always approaches 1.0, making `min_score` thresholds consistent across queries with different embedding distance distributions.
- **`nomic-ai/nomic-embed-text-v1.5` added to benchmark default model list** (`scripts/benchmark_embedders.py`) — Now included in the default `--models` string alongside the existing five candidates.
- **Embedder benchmark summary updated with nomic findings** (`analysis/embedder_benchmark_summary.md`) — Two new runs documented, hybrid score comparison table extended, new finding section added. Verdict: nomic wins NL queries (Q1: 0.922, Q3: 0.964 vs BGE-small's 0.648/0.564) but fails identifier queries (Q2 degenerate, ~0.493 uniform semantic scores) even with task prompts, and builds 7× slower. `BAAI/bge-small-en-v1.5` remains canonical.
- **Analysis and assessment files renamed from CodeKG to PyCodeKG** — `analysis/CodeKG_Assessment.md` → `PyCodeKG_Assessment.md`; assessment protocol and historical assessments renamed from `CodeKG_*` to `PyCodeKG_*` throughout.
- **Stale analysis files removed** (`analysis/`) — Deleted `bug_pre_commit_snapshot_ordering_20260318.md`, `bug_relative_path_defaults_20260317.md`, and eight `code_kg_analysis_2026031*.md` files now superseded by current analysis tooling.

### Fixed

- **`find_definition_at` entry added to MCP module docstring and FastMCP instructions** (`src/pycode_kg/mcp_server.py`) — Tool was implemented but not documented in the module-level Tools list or the instructions block; both updated.
- **`test_ste_init` assertion updated** (`tests/test_index.py`) — Test now expects `trust_remote_code=True` in the `SentenceTransformer` call, matching the updated `SentenceTransformerEmbedder.__init__` signature.

### Changed

- **Article renamed from CodeKG to PyCodeKG throughout** (`article/pycode_kg.tex`, `article/pycode_kg_medium.md`) — Title, author URL, all class and CLI references updated to use the correct `PyCodeKG` / `pycodekg` names, including `PyCodeKGVisitor`, `PyCodeKGExtractor`, and `.pycodekg/` directory paths.
- **Build Pipeline section restructured as multi-pass knowledge compiler** (`article/pycode_kg.tex`) — Section rewritten to articulate that the five enrichment phases (structural extraction → call graph → data flow → symbol resolution → semantic indexing) are semantically ordered by the Python ontology. Each phase is now a named subsection with a motivated role (skeleton, nervous system, metabolic layer, cross-module bridge, cognitive layer). A new framing paragraph distinguishes knowledge compilation from retrieval augmentation.
- **Design Principles expanded to six** (`article/pycode_kg.tex`) — Added sixth principle: *Compilation over retrieval*, explaining why enrichment ordering is determined by semantic dependency rather than implementation convenience.
- **New comparison subsection: Knowledge Compilation vs. Retrieval Augmentation** (`article/pycode_kg.tex`) — Added subsection in the GraphRAG comparison making the compiler analogy explicit: PyCodeKG produces a new artifact rather than searching an existing corpus, analogous to the stages of a language compiler whose output is a queryable structural substrate.
- **Abstract rewritten around knowledge-compiler thesis** (`article/pycode_kg.tex`) — Opens with "PyCodeKG is a knowledge compiler", names all five phases, and replaces "derived" with "compiled" in the Structural KG-RAG characterisation.
- **Architecture figure added** (`article/pycode_kg.tex`, `article/pycode_kg_medium.md`) — `assets/codeKG_arch_banana.png` inserted at the Architecture section with a descriptive caption; `\usepackage{graphicx,float}` added; `[H]` placement pin used; scaled to `0.85\linewidth`.
- **MCP tool list updated** (`article/pycode_kg_medium.md`) — Updated from four to ten tools with accurate descriptions matching the current server implementation.
- **Embedding model corrected** (`article/pycode_kg_medium.md`) — Changed `all-MiniLM-L6-v2` to `BAAI/bge-small-en-v1.5` throughout.
- **GitHub URL corrected** (`article/pycode_kg_medium.md`) — Footer URL updated from `suchanek/pycode_kg` to `Flux-Frontiers/pycode_kg`.
- **README CLI examples simplified** (`README.md`) — Removed redundant explicit `--db`/`--sqlite`/`--lancedb` path arguments from all commands where `.pycodekg/` defaults apply; MCP prerequisites consolidated to single `pycodekg build` call; installation snippet and script alias block updated accordingly.

### Fixed

- **`SentenceTransformerEmbedder` deprecation warning** (`src/pycode_kg/index.py`) — Replaced deprecated `get_sentence_embedding_dimension()` with `get_embedding_dimension()` to silence `FutureWarning` from `sentence-transformers` ≥ 4.x.

## [0.13.0] - 2026-04-07

### Added

- **`_wrap_snapshot` helper on `SnapshotManager`** (`snapshots.py`) — Replaces the duplicated 9-field copy-constructor in `capture` and `load_snapshot` with a single static method, eliminating a fragile pattern that would silently break if the base `Snapshot` added fields.
- **`_as_metrics_dict` helper on `SnapshotManager`** (`snapshots.py`) — Normalises a metrics value to a plain dict whether it arrives as a `SnapshotMetrics` dataclass or already a dict; used by `_compute_delta` and `diff_snapshots` to handle both base and local `Snapshot` instances correctly.
- **Analysis report for 0.12.0** (`analysis/pycode_kg_analysis_20260407.md`) — Full architectural analysis generated by `pycodekg analyze`.

### Changed

- **`Snapshot` subclass cleaned up** (`snapshots.py`) — Replaced `class Snapshot(Snapshot)` shadow-import pattern with `class Snapshot(_BaseSnapshot)`, eliminating the `# type: ignore[no-redef]` hack. All `object.__getattribute__` / `object.__setattr__` low-level bypasses replaced with plain `self._metrics_raw` / `self._vs_previous_raw` / `self._vs_baseline_raw` attribute access. `__init__` collapsed from a triple-store/re-read pattern to three typed assignments followed by one `super().__init__` call.
- **`save_snapshot` restored base dedup logic** (`snapshots.py`) — The previous override silently omitted the base class's refresh-in-place behaviour (when version + metrics are unchanged). The override now includes the full dedup path, accepts the `force` keyword argument, and returns `Path | None` matching the base signature.
- **`datetime` import moved to module top** (`snapshots.py`) — Removed the stray `from datetime import UTC, datetime` inside `save_snapshot`; now imported with the rest of the stdlib at the top of the file.
- **Version bumped to 0.12.0** (`pyproject.toml`, `__init__.py`).
- **VSCode pytest path configured** (`.vscode/settings.json`) — `python.testing.pytestPath` now points to the venv pytest binary for reliable test discovery.
- **`.mcp.json.bak` updated** — MCP server entries corrected to reference `pycodekg` instead of `codekg` and the pycode_kg repo path.

### Fixed

- **Dead `isinstance(…, dict)` branches removed** (`snapshots.py`) — `_compute_delta` and `diff_snapshots` previously checked `isinstance(snap.metrics, dict)` but `Snapshot.metrics` always returns a `SnapshotMetrics` via the property. Replaced with `_as_metrics_dict` which correctly handles both base-class (dict) and local-subclass (dataclass) instances.

### Added

- **`doc-kg`, `ftree-kg`, `agent-kg` in dev group** (`pyproject.toml`) — Sister KG packages moved from optional `kg` extra to the `dev` dependency group, ensuring they are always available in a development environment without extra flags.
- **TestPyPI source declared** (`pyproject.toml`) — Added `[[tool.poetry.source]]` entry for `testpypi` (supplemental priority) so `kg-snapshot` resolves correctly via `poetry lock`.

### Changed

- **`kg-snapshot` pinned from TestPyPI** (`pyproject.toml`) — Switched from a git source reference to `version = ">=0.3.0", source = "testpypi"` now that the package is published there.
- **`kg` extra removed** (`pyproject.toml`) — The `kg` extra is no longer needed; all KG sister packages are now in the dev group.
- **Installation docs updated** (`README.md`) — Development setup instructions and the consumer note now reflect `poetry install --with dev` as the canonical install command, documenting that it includes `doc-kg`, `ftree-kg`, and `agent-kg`.

### Fixed

### Added

- **`snapshot prune` CLI subcommand** (`cli/cmd_snapshot.py`) — New `pycodekg snapshot prune` command wires through `SnapshotManager.prune_snapshots()` from `kg_snapshot`. Removes metric-duplicate interior snapshots, broken manifest entries (JSON file missing on disk), and orphaned JSON files not referenced by the manifest. Baseline (oldest) and latest snapshots are always preserved. Supports `--dry-run` to preview what would be removed. `PruneResult` re-exported from `snapshots.py` and added to `__all__`.
- **Snapshot manifest pruned** (`.pycodekg/snapshots/`) — 57 vestigial snapshot files (56 metric-duplicates + 1 orphaned file) removed by running `pycodekg snapshot prune`.

### Removed

## [0.11.0] - 2026-04-03

### Added

- **`SnapshotManifest` exported from public API** (`__init__.py`) — `SnapshotManifest` is now importable from the top-level `pycode_kg` package and listed in `__all__`.
- **`__all__` re-export list in `snapshots.py`** — Explicit `__all__` added to `snapshots` module so `from pycode_kg.snapshots import X` is unambiguous for all public types.
- **New PyCodeKG snapshots for branches `main` and `claude/poetry-install-setup`** — Five snapshot JSON files added to `.pycodekg/snapshots/` covering versions 0.9.2 and 0.9.3.
- **`doc-kg` and `kg-rag` as direct dependencies** (`pyproject.toml`) — Sister repos `doc-kg` (0.4.1) and `kg-rag` (0.3.3) are now required direct dependencies (previously optional/commented-out), enabling a unified KGRAG install.
- **`ftree-kg` as optional `kg` extra** (`pyproject.toml`) — FTree_kg (0.2.0) added as an optional dependency under the `kg` extra for full multi-KG installs.
- **Architecture analysis report** (`analysis/pycode_kg_analysis_20260320.md`) — Full nine-phase analysis generated by `pycodekg analyze`, covering complexity hotspots, module coupling, call chains, SIR rankings, and CodeRank scores. Re-run after orphan and fan-out fixes: **Grade A — 100/100 (Excellent)**.

### Changed

- **`pycodekg build` always wipes; new `pycodekg update` for incremental upsert** (`cmd_build_full.py`, `pyproject.toml`) — `pycodekg build` now unconditionally clears both SQLite and LanceDB before rebuilding — no `--wipe` flag needed. A new `pycodekg update` command (also available as `pycodekg-update`) performs the incremental upsert path (no wipe). This eliminates the phantom-node footgun where renamed or deleted nodes silently persisted across builds.

- **`pycodekg build` output stripped of Rich markup** (`cmd_build_full.py`) — Removed the `rich.console.Console`, `rich.panel.Panel`, and `rich.table.Table` imports entirely. All build output now uses plain `click.echo`. Replaced the two-call `_step_header` + `_step_ok` pattern with a single `_step_result` per step and a compact `done (Ns)` footer. Output drops from ~15 coloured lines to 5 plain lines. Also factored shared CLI options and pipeline logic into `_common_options` and `_run_pipeline` to avoid duplication between `build` and `update`.

- **`MainWindow.__init__` refactored into focused builder methods** (`viz3d.py`) — Extracted the 260-line inline Qt UI construction into seven focused helpers: `_build_input_params`, `_build_module_filter`, `_build_render_options`, `_build_action_buttons`, `_build_control_panel`, `_build_viewport_panel`, `_setup_mesh_picking`, and `_connect_signals`. Also promoted `_h2`/`_lbl` inner functions to `@staticmethod` class methods. `__init__` fan-out drops from 95 to ~15 unique callees, eliminating the high-fan-out architectural warning (+8 pts to quality score).

- **Upgrade `sentence-transformers` to `^5.2.0`** (`pyproject.toml`) — Previously pinned to `==4.1.0`; now resolves to `5.3.0`. Relaxes the upper bound on `transformers` from `<5.0.0` to `<6.0.0`.
- **Explicit `safetensors = "^0.5.0"` dependency** (`pyproject.toml`) — Added as a direct dependency to prevent silent downgrades; resolves to `0.5.3` replacing the previous `0.7.0` transitive pin.
- **`transformers` constraint updated to `^4.57.6`** (`pyproject.toml`) — Replaces the bare `<5.0.0` upper-bound cap with a proper caret constraint.
- **`kg` extra now contains only `ftree-kg`** (`pyproject.toml`) — `doc-kg` and `kg-rag` moved from optional extra to direct dependencies; `kg` extra reduced to the ftree-kg component.
- **`diff_snapshots` uses dict-based metrics access** (`snapshots.py`) — Replaced typed `SnapshotMetrics` attribute access with `metrics_to_dict()` normalization, making the diff robust to both legacy and current snapshot formats.
- **Removed redundant helper methods from `SnapshotManager`** (`snapshots.py`) — `get_baseline`, `list_snapshots`, `_compute_delta`, `_get_current_tree_hash`, and `_get_current_branch` removed; equivalent logic moved to the KGModule base class.

### Fixed

- **`.gitignore` DS_Store glob** — Changed `.DS_Store` to `**/.DS_Store` so macOS metadata files are excluded at all directory depths, not just the repo root.

- **Orphan false-positive in `_analyze_dependencies`** (`pycodekg_thorough_analysis.py`) — The orphan checker now also checks `ATTR_ACCESS` edges alongside `CALLS` edges. Methods passed as callbacks via bound-method references (e.g. `self._analyze_dependencies` to `_run_phase`) produce `ATTR_ACCESS` edges, not `CALLS` edges, and were previously misclassified as dead code. Eliminating this false positive removes the orphan penalty (+10 pts to quality score). Combined with the `MainWindow` fan-out fix, overall quality grade rises from **B (82/100)** to **A (100/100)**.

### Removed

## [0.9.3] - 2026-03-19

### Added

- PyCodeKG snapshot captured for branch `fix/snapshots`, version `0.9.2` (tree hash: 13ccf5691b60c09a52f3de6558036e676655d13c, timestamp: 2026-03-19T02:28:28). Metrics: 6975 nodes, 6937 edges, docstring coverage 93%, 2 critical issues.
- Monolithic install-hooks command and snapshot-first ordering (`cli.py`, `cmd_hooks.py`): Added `install-hooks` directly to `cli.py` and embedded `_PRE_COMMIT_HOOK` with snapshot-first ordering. No rebuild step; corpus is source-of-truth. Skip env var: `DIARYKG_SKIP_SNAPSHOT`. Install via `diarykg install-hooks --repo . --force`.
- Orchestrating hook for multi-KG snapshot (`src/kg_rag/cli/cmd_hooks.py`): New orchestrator snapshots all registered KGs before quality checks. Order: PyCodeKG, DocKG, FTreeKG, DiaryKG, then `pre-commit run`. Skip env var: `KGRAG_SKIP_SNAPSHOT`. Install via `kgrag install-hooks --repo . --force`.
- Bug and analysis reports: Added `analysis/bug_pre_commit_snapshot_ordering_20260318.md`, `analysis/pycode_kg_analysis_20260319.md`, and `analysis/snapshots_consistency_20260318.md`.

### Changed

- Snapshot ordering and skip env vars: Updated pre-commit hooks to snapshot before quality checks. Documented skip env vars for each tool: `PYCODEKG_SKIP_SNAPSHOT`, `DOCKG_SKIP_SNAPSHOT`, `FTREEKG_SKIP_SNAPSHOT`, `DIARYKG_SKIP_SNAPSHOT`, `KGRAG_SKIP_SNAPSHOT`.
- Dependency update: Updated `poetry.lock` and pinned `transformers>=5.3.0` in `pyproject.toml` to prevent incompatibility with `torch>=2.10.0`.

### Fixed

### Removed

## [0.9.2] - 2026-03-18

### Changed

- **`snapshot save` VERSION argument is now optional** (`cmd_snapshot.py`) — The positional `VERSION` argument is no longer required; it defaults to `""`. When omitted, the version is auto-detected from the installed `pycode-kg` package via `importlib.metadata`.
- **`SnapshotManager.capture` auto-detects version** (`snapshots.py`) — `version` parameter now defaults to `None`. If falsy, `_package_version()` resolves it from `importlib.metadata.version("pycode-kg")`, falling back to `"unknown"` if the package is not installed.
- **`Snapshot.version` is now optional with default `""`** (`snapshots.py`) — Moved `version` field after `metrics` to allow a default value; `from_dict` now calls `setdefault("version", "")` for forward compatibility with snapshots that omit the field.
- **Pre-commit hook no longer extracts version from `pyproject.toml`** (`cmd_hooks.py`) — Removed the `VERSION=$(grep …)` shell line; `pycodekg snapshot save` and `dockg snapshot save` are now invoked without a positional version argument, relying on each tool's own auto-detection. DocKG hook now passes `--tree-hash` for consistency.
- **`transformers>=5.3.0` pinned as a direct dependency** (`pyproject.toml`) — Previously an unpinned transitive dependency of `sentence-transformers`; `poetry lock` could resolve `5.2.0`, which is incompatible with `torch>=2.10.0` and causes a `RuntimeError` in `torch/overrides.py`. The explicit lower bound prevents this silent downgrade.

### Added

- **`poetry-check` pre-commit hook** (`.pre-commit-config.yaml`) — Runs `poetry install --check` before mypy and pytest, failing fast if the installed environment is out of sync with `poetry.lock`. Catches dependency version mismatches (e.g., a `poetry lock` downgrade) before tests run.

## [0.10.0] - 2026-03-14

### Added

- **KGModule SDK** (`src/pycode_kg/module/`) — A base infrastructure layer for building production-grade knowledge graphs for any domain. Implement a single `KGExtractor` class and get SQLite persistence, LanceDB vector indexing, hybrid query, snapshot management, and MCP server automatically. Includes `KGModule` (base class), `KGExtractor` (extraction interface), `NodeSpec`/`EdgeSpec` (declarative schema), and `PyCodeKGExtractor` (Python-specific implementation).
- **KGModule Developer Guide** (`docs/KGMODULE.md`) — Comprehensive guide for building custom knowledge graphs with the new KGModule SDK, including quick-start example and architecture overview.

### Changed

- **PyCodeKG refactored to inherit from KGModule** (`src/pycode_kg/kg.py`) — `PyCodeKG` now inherits from `KGModule` instead of reimplementing all infrastructure. Focuses on Python-specific extraction (CodeGraph / AST parsing) while delegating SQLite, LanceDB, query engine, and snapshot management to the base class. Result types (`BuildStats`, `QueryResult`, `Snippet`, `SnippetPack`) moved to `pycode_kg.module.types` and re-exported from `kg.py` for backwards compatibility.
- **Exports updated** (`src/pycode_kg/__init__.py`) — Added KGModule SDK classes to the public API: `KGModule`, `KGExtractor`, `PyCodeKGExtractor`, `NodeSpec`, `EdgeSpec`. Documentation updated to highlight the new SDK import pattern.

## [0.9.1] - 2026-03-17

### Added

- **`scripts/analyze_repo.sh`** — New shell script to clone any GitHub repo (`owner/repo` or URL), build a PyCodeKG knowledge graph, run thorough analysis, and save the report to `analysis/<repo>_analysis_<YYYYMMDD>.md`. Auto-detects the Python package subdirectory (`<repo>/`, `src/`, or all) and forwards extra flags to `pycodekg-build-sqlite`.
- **Per-phase progress timing in `run_analysis`** (`pycodekg_thorough_analysis.py`) — Each of the 15 analysis phases now prints `▶ Phase N/15: <name>… (Xs)` using a `_run_phase` helper, showing elapsed time per phase after completion.
- **Bug note: relative CLI path defaults** (`analysis/bug_relative_path_defaults_20260317.md`) — Detailed write-up of the systemic `--db`/`--sqlite`/`--lancedb` relative-path default bug across `pycode_kg`, `doc_kg`, and `FTreeKG`, including root cause, failure mode, fix checklist, and recommended helper pattern.

### Fixed

- **`build-sqlite` and `build` write SQLite/LanceDB to wrong directory** (`cmd_build.py`, `cmd_build_full.py`) — `--db` defaulted to the relative path `.pycodekg/graph.sqlite`, resolved against CWD rather than `--repo`. Running `pycodekg build-sqlite --repo /other/repo` would silently overwrite the CWD repo's own graph. Fixed by defaulting `--db` and `--lancedb` to `None` and resolving them against `repo_root` in the function body, consistent with how `build-lancedb` already worked.
- **Infinite recursion in `_compute_depth` on cyclic inheritance graphs** (`pycodekg_thorough_analysis.py`) — Large repos with circular INHERITS edges (introduced via sym: resolution) caused a `RecursionError`. Fixed with a `-1` in-progress sentinel in the memo dict: if a class is encountered during its own recursion, `max(-1, 0)` returns 0 and breaks the cycle.
- **Phase 6 (module coupling) hangs on large repos** (`_analyze_module_coupling`) — Replaced per-module loop (N × 3 SQL round-trips, each a 4-table join through sym:/RESOLVES_TO edges) with two bulk queries: one for all importer/importee pairs, one for all node-kind counts. Phase now runs in O(1) DB round-trips regardless of module count; confirmed on matplotlib (~400 modules). Removed now-unused `rich.progress` imports.
- **"Loading weights" tqdm progress bar suppressed** (`SentenceTransformerEmbedder.__init__`) — Safetensors weight-materialization tqdm bar during `SentenceTransformer` init now suppressed via `TQDM_DISABLE=1` (restored afterward). `hf_logging.set_verbosity_error()` was already present but does not affect tqdm output.
- **`analyze` continues silently with empty report when DB is missing** (`pycodekg_thorough_analysis.py`) — Missing database now prints a clear `ERROR` message and exits early instead of proceeding with 0 nodes and generating a misleading report.

### Changed

- **Richer platform info in analysis report metadata** (`_get_report_metadata`) — Platform line now includes macOS version, architecture, processor family, and hostname in addition to Python version. Enables distinguishing reports generated on different machines.

## [0.9.0] - 2026-03-14

### Added

- **Claude Desktop/Chat MCP integration reference** (`docs/claude_chat_global_mcp.json`) — Example configuration for Claude Chat and Claude Desktop showing proper MCP server setup patterns for future reference.
- **PyCodeKG analysis document** (`analysis/pycode_kg_analysis_20260314.md`) — Current state analysis of codebase metrics and architectural assessment.

### Added (Previous)

- **`explain(node_id, limit=10)` parameter** (`mcp_server.py`) — New `limit` parameter controls the maximum number of callers and callees displayed in the explanation output. Pass `limit=0` to show all callers and callees without truncation (default 10). Updated MCP tool documentation and FastMCP instructions to reflect the new parameter.
- **Per-module node count tracking in snapshots** (`snapshots.py`, `mcp_server.py`) — `SnapshotMetrics` now includes `module_node_counts` field mapping module paths to node counts. `SnapshotManager` accepts optional `db_path` parameter; when provided, `capture()` queries per-module node counts from the SQLite graph. `snapshot_diff()` returns `module_node_counts_delta` showing per-module node count changes between snapshots.
- **PyCodeKG assessment documents** (`assessments/`) — Independent evaluations comparing PyCodeKG's MCP tools against Claude Sonnet 4.6 and GPT-4.1 across all 17 tools, including per-tool ratings, architectural insights, and strengths/weaknesses analysis.
- **Test suite for snapshot functionality** (`tests/test_snapshots.py`) — 128 new lines of comprehensive tests for snapshot capture, retrieval, and comparison operations.

### Changed

- **MCP server configuration documentation** (`docs/MCP.md`) — Added prominent warnings and guidance on the critical requirement that `.mcp.json`, `.vscode/mcp.json`, and `claude_desktop_config.json` must use absolute paths for all commands and arguments. MCP clients do not inherit shell working directory. Added notes that `.mcp.json` should be frozen after setup and regenerated via `/setup-mcp` rather than hand-edited. Enhanced troubleshooting section with explicit path checks.
- **Output cleanup: removed emoji characters** (`app.py`, `architecture.py`, `pycodekg_thorough_analysis.py`, `viz3d_timeline.py`, CLI commands) — Systematically removed emoji (🔥, ⚠️, ✨, ✅, 📄, 📂, 🔨, etc.) from Markdown output, Streamlit UI, and terminal messages. Replaced with text equivalents for better compatibility across tools and platforms. This supports better output handling in non-emoji-aware contexts.
- **Call chain analysis depth increased** (`pycodekg_thorough_analysis.py`) — Analysis now traces up to 6 hops in call chains (previously 3) for more comprehensive detection of complex dependencies across multiple module boundaries.
- **Snapshot analysis concerns refined** (`pycodekg_thorough_analysis.py`) — Removed "error handling exception recovery" from the concerns list to focus on the most impactful analysis categories. Concerns docstring simplified for clarity.
- **`doc-kg` dependency** (`pyproject.toml`) — Replaced local path reference (`../doc_kg`) with git source (`https://github.com/Flux-Frontiers/doc_kg.git`) so CI runners can install it without requiring a sibling checkout.

### Removed

- **Large embedder benchmark JSON files** (`analysis/`) — Removed `embedder_benchmark_20260311_000046.json` and `embedder_benchmark_20260311_005014.json` (7418 lines combined) in favor of summary documentation. Benchmark data is preserved in `analysis/embedder_benchmark_summary.md`.

### Fixed

- **`hybrid_rank.py` syntax error** — Removed orphaned `def rerank_hybrid(...)` stub (no body) that caused a parse error blocking ruff and CI. Replaced inline `lambda` with a proper `def norm()` to satisfy `E731`.
- **Ruff formatting** — Applied `ruff format` across 14 files (`bridge.py`, `centrality.py`, `cmd_bridges.py`, `cmd_build.py`, `cmd_build_full.py`, `cmd_framework_nodes.py`, `pycodekg_thorough_analysis.py`, `mcp_server.py`, `coderank.py`, `snapshots.py`, `store.py`, `cli_rank.py`, `test_coderank.py`, `test_snapshots.py`, `test_centrality.py`).
- **Ruff lint auto-fixes** — Resolved 14 lint errors: unsorted import blocks (`I001`), unused `defaultdict` import (`F401`), `typing` → `collections.abc` upgrades (`UP035`), `timezone.utc` → `datetime.UTC` alias (`UP017`), unused `exc` variable in broad except (`F841`).
- **mypy `src`-layout duplicate module error** — `bridge_tools.py` and `framework_tools.py` used `from src.pycode_kg...` imports; corrected to `from pycode_kg...`. Added `mypy_path = "src"` and `explicit_package_bases = true` to `[tool.mypy]`.
- **mypy type errors** — Fixed pre-existing type errors: annotated `contributors` as `list[dict[str, Any]]` in `centrality.py`; renamed `payload` to `node_payload` in `cmd_centrality.py`; used typed `contained_nodes` variable in `kg.py`.

## [0.8.0] - 2026-03-12

### Added

- **`--exclude-dir` / `[tool.pycodekg].exclude` directory exclusion** (`config.py`, `graph.py`, `pycodekg.py`, `cli/options.py`, `cli/cmd_build.py`, `cli/cmd_build_full.py`, `cli/cmd_analyze.py`, `pycodekg_thorough_analysis.py`) — Complementary counterpart to the existing `--include-dir` allowlist. A new `exclude_option` reusable Click decorator adds `--exclude-dir DIR` (repeatable) to `build-sqlite`, `build`, and `analyze` commands. Excluded directory names are pruned at every depth of the walk, combined with the built-in `SKIP_DIRS`. CLI flags are merged with `[tool.pycodekg].exclude` from `pyproject.toml`. `load_exclude_dirs()` added to `config.py` alongside `load_include_dirs()`; both now share a private `_load_dir_list()` helper. `CodeGraph`, `iter_python_files`, and `extract_repo` all accept the new `exclude` parameter. `PyCodeKGAnalyzer` and analysis report metadata now record `exclude_dirs` alongside `include_dirs`.
- **DocKG MCP server registered** (`.mcp.json`) — `dockg` server entry added alongside `pycodekg`, enabling cross-querying of code and document knowledge graphs within the same Claude Code session.
- **`.dockg/` gitignore pattern** (`.gitignore`) — Transient DocKG artifacts (LanceDB vectors, SQLite graph, model cache) are excluded, mirroring the `.pycodekg/` pattern. `.dockg/snapshots/` is intentionally left untracked to allow snapshot commits once that feature is added to DocKG.
- **Structural Importance Ranking (SIR)** (`src/pycode_kg/analysis/centrality.py`, `src/pycode_kg/cli/cmd_centrality.py`, `src/pycode_kg/sql/004_add_centrality_table.sql`, `tests/test_centrality.py`) — Deterministic weighted PageRank over the sym-stub-resolved PyCodeKG graph. Edge weights are tuned per relation type (`CALLS` 1.0 > `INHERITS` 0.8 > `IMPORTS` 0.45 > `CONTAINS` 0.15) with a 1.5× cross-module boost and a 0.85× private-symbol penalty. Supports node-level and module-level (`--group-by module`) rankings, configurable top-N, and optional persistence to a `centrality_scores` SQLite table. Exposed as `pycodekg centrality` CLI command and `pycodekg-centrality` script entry point.
- **`centrality` MCP tool** (`mcp_server.py`) — New `centrality(top, kinds, group_by)` tool exposing SIR PageRank scores directly to AI agents. Returns a Markdown ranking table with scores, member counts, and module paths. Documented in CLAUDE.md MCP tools table and FastMCP instructions block.
- **`src/pycode_kg/analysis/` package** (`analysis/__init__.py`) — New analysis sub-package exporting `CentralityConfig`, `CentralityRecord`, `StructuralImportanceRanker`, and `aggregate_module_scores`.
- **SIR module-level ranking in `analyze_repo()` and analysis report** (`pycodekg_thorough_analysis.py`, `analysis/pycode_kg_analysis_20260311.md`) — Thorough analysis now includes a "Structural Importance Ranking" section showing per-module weighted PageRank scores. Analysis report regenerated against current graph (5503 nodes, 5372 edges).
- **SIR algorithm documentation** (`docs/structural_importance.md`) — Full specification of the SIR algorithm: graph construction, edge weighting, cross-module boosting, private-symbol penalty, module aggregation, and integration point in the build pipeline.
- **SIR integration notes and PR template** (`docs/integration_notes.md`, `docs/pull_request_template.md`) — Guides for wiring SIR into the PyCodeKG repo and a ready-made PR description.
- **GPT-4.1 and Haiku 4.5 assessments** (`assessments/PyCodeKG_assessment_gpt-4.1_2026-03-11.md`, `assessments/PyCodeKG_assessment_haiku_4-5_2026-03-11.md`) — Independent agent evaluations of all PyCodeKG MCP tools; both award 5/5 overall.
- **PyCodeKG Agent Assessment Protocol** (`assessments/AssessmentProtocol_PyCodeKG.md`) — Standardized evaluation framework for assessing PyCodeKG's utility across all MCP tools. Includes four phases (orientation, semantic search, structural navigation, temporal analysis), eight evaluation dimensions (accuracy, relevance, completeness, efficiency, insight generation, usability, architectural value, uniqueness), and required sections for reproducible agent-based assessments.
- **`list_nodes` MCP tool** (`mcp_server.py`, `docs/MCP.md`, `.claude/skills/pycodekg/SKILL.md`, `CHEATSHEET.md`) — New tool to list nodes filtered by module path prefix and/or kind (e.g. `function`, `class`), returning a JSON array of matching nodes. Useful for enumerating module contents before focused inspection.
- **Claude Sonnet 4.6 and GPT-5 assessments** (`assessments/`) — Two new independent agent evaluations of all PyCodeKG MCP tools against a real codebase, surfacing actionable weaknesses and confirming tool strengths.
- **Global CodeRank structural ranking** (`src/pycode_kg/ranking/`, `tests/test_coderank.py`) — New deterministic PageRank-based scoring over the repository graph, exposed via `pycodekg rank` CLI command and three MCP tools (`rank_nodes`, `query_ranked`, `explain_rank`). Includes support for hybrid/code-aware scoring, persistence metric option, and explanatory score components. A companion documentation bundle (`docs/CODERANK.md`, `docs/RANKING_INTEGRATION.md`, `docs/BUNDLE_NOTES.md`) explains usage and integration, while CLI helpers `cmd_bridges.py` and `cmd_framework_nodes.py` power bridge-centrality and framework-node analysis. Core algorithms live in `src/pycode_kg/ranking/` and new MCP helpers in `src/pycode_kg/mcp/bridge_tools.py` and `framework_tools.py`.
- **Embedder benchmark and canonical model selection** (`analysis/embedder_benchmark_summary.md`, `scripts/benchmark_embedders.py`) — Benchmarked five embedding models (`all-MiniLM-L6-v2`, `all-MiniLM-L12-v2`, `BAAI/bge-small-en-v1.5`, `all-mpnet-base-v2`, `microsoft/codebert-base`) across two independent runs (350 indexed nodes, three query types, all rerank modes). `BAAI/bge-small-en-v1.5` is confirmed as the canonical model — highest discriminative hybrid scores across all query types, compact 384-dim space, sub-1.5s build. `microsoft/codebert-base` produces a degenerate embedding space for metadata-based retrieval (uniform ~0.90 cosine scores; zero discrimination) and is explicitly ruled out. Results and rationale documented in `analysis/embedder_benchmark_summary.md`.
- **Claude Opus 4 assessment** (`analysis/PyCodeKG_assessment_claude_opus_4_2026-03-10.md`) — Independent multi-agent evaluation of all PyCodeKG MCP tools.
- **`_normalize_query_text` helper** (`kg.py`) — New preprocessing function that converts `_` and `-` separators to spaces before embedding, giving the sentence-transformer token-level signal for identifier-style and CLI queries such as `missing_lineno_policy` or `pycodekg-build-lancedb`.
- **Analysis report 2026-03-10** (`analysis/pycode_kg_analysis_20260310.md`) — Self-analysis of pycode_kg post-rebuild on `src/`-only graph. Grade A (100/100), 96.8% docstring coverage, zero orphaned functions.
- **Hybrid lexical reranking for `query_codebase` and `pack_snippets`** (`kg.py`, `mcp_server.py`) — Both query paths now accept `rerank_mode` (`legacy` / `semantic` / `hybrid`), `rerank_semantic_weight`, and `rerank_lexical_weight` parameters. `legacy` preserves existing hop-first ordering; `semantic` ranks by vector similarity score; `hybrid` blends semantic and lexical overlap scores using the supplied weights. Added `_query_tokens()`, `_docstring_signal()`, and `_lexical_overlap_score()` helper functions.
- **Per-result relevance metadata on returned nodes** (`kg.py`) — Each node in `QueryResult` and `SnippetPack` now carries a `relevance` dict with `score`, `semantic`, `lexical`, `docstring_signal`, `hop`, `via_seed`, and `mode` fields. `SnippetPack.to_markdown()` renders these as a relevance line per node header.
- **`missing_lineno_policy` and `SnippetPack.warnings`** (`kg.py`, `mcp_server.py`) — `pack_snippets` accepts a `missing_lineno_policy` parameter (`cap_or_skip` by default). When a non-module node lacks `lineno`, the policy falls back to the parent's span (capped to `min(max_lines, max(20, context * 4))`) or omits the snippet if no parent span is available. All such decisions emit a warning string collected in the new `warnings` field on `SnippetPack` and rendered in the Markdown output.
- **Edge provenance enrichment via `include_edge_provenance`** (`mcp_server.py`) — Both `query_codebase` and `pack_snippets` accept `include_edge_provenance: bool = False`. When enabled, inferred edges (RESOLVES_TO or edges involving `sym:` stubs) are annotated with `inferred`, `confidence`, and `provenance` fields derived from stored resolution evidence metadata.
- **Snapshot freshness indicators** (`mcp_server.py`) — `snapshot_list`, `snapshot_show`, and `snapshot_diff` responses now include a `freshness` payload comparing each snapshot's `total_nodes` count against the currently loaded graph DB: `snapshot_total_nodes`, `current_total_nodes`, `delta_nodes`, `is_fresh`, and `status` (`fresh` / `behind` / `ahead`).
- **Visitor now populates source metadata eagerly** (`visitor.py`, `pycodekg.py`) — `PyCodeKGVisitor._get_node_id()` initializes node records with `lineno`, `end_lineno`, and `docstring` fields (previously absent). New `_set_node_source_meta()` method patches these fields from the AST node on `visit_ClassDef` and function visits. `extract_repo()` reads and forwards `lineno`, `end_lineno`, and `docstring` from visitor props instead of hardcoding `None`.
- **GPT-5.3 Codex assessment** (`analysis/PyCodeKG_assessment_gpt_5_3_codex_2026-03-09.md`) — Independent evaluation of all PyCodeKG MCP tools by GPT-5.3 Codex, covering per-tool ratings, comparison vs. default workflow, and architectural observations.
- **Test: nested function nodes carry line metadata** (`tests/test_kg.py`) — New `test_nested_function_nodes_have_line_metadata` verifies that `outer.inner`-style nested function nodes have non-None `lineno` and `end_lineno` after graph construction.
- **Inheritance hierarchy analysis — Phase 10** (`pycodekg_thorough_analysis.py`) — `_analyze_inheritance()` queries all `INHERITS` edges from the SQLite store, resolves `sym:` stubs via `RESOLVES_TO`, computes per-class inheritance depth, detects multiple-inheritance usage, and flags diamond patterns (shared ancestors that can cause MRO surprises). Results are stored in `PyCodeKGAnalyzer.inheritance_analysis`, surfaced in `_generate_insights()` (diamonds → issue, multiple-inheritance-without-diamonds → strength), included in `to_dict()`, and rendered in full detail by both `to_markdown()` and the CLI print path.
- **Claude Sonnet 4.6 assessment** (`analysis/PyCodeKG_assessment_claude_sonnet_4_6_20260309.md`) — Independent evaluation of all PyCodeKG MCP tools using Claude Sonnet 4.6, including per-tool ratings, quantified comparison vs. default workflow, and architectural insights from the assessor's perspective.

### Changed

- **`doc-kg` dependency switched to editable path install** (`pyproject.toml`, `poetry.lock`) — Changed from `file://` URI snapshot to `{path = "../doc_kg", develop = true}`. Changes pushed to the `doc_kg` repo are now immediately live in the `pycode_kg` venv without reinstalling. Dependency name corrected from `dock-kg` to `doc-kg` to match the package name.
- **`[tool.dockg]` exclude config added to `pyproject.toml`** — Documents the active exclude list (`.dockg`, `.pycodekg`, `src`, etc.) for DocKG builds run from the `pycode_kg` repo root. This config is now read by DocKG's `load_exclude_dirs()` (added in the companion `doc_kg` change).
- **numpy analysis report refreshed** (`analysis/numpy_analysis_20260312.md`) — Re-run against a broader graph (126 666 nodes, 252 449 edges, 14 475 meaningful) after rebuilding with `--include-dir numpy --exclude-dir tests --exclude-dir benchmarks`. Elapsed time now included in report metadata.
- **Relevance score confidence tiers** (`kg.py`) — `SnippetPack.to_markdown()` now annotates each node's relevance score with a `[HIGH]`, `[MEDIUM]`, or `[LOW]` confidence label (thresholds: ≥0.60 HIGH, ≥0.45 MEDIUM, <0.45 LOW), making result quality immediately readable without requiring score interpretation.
- **`explain()` orchestrator detection** (`mcp_server.py`) — Role assessment now tracks callee count (fan-out) in addition to caller count. Nodes with ≥8 callees and at least one caller are labeled "🟡 Core orchestrator" — catching top-level entry points that have low fan-in but high coordination burden, rather than mis-classifying them as utilities.
- **`query_codebase` precision tip in MCP instructions** (`mcp_server.py`) — Tool description now recommends `min_score=0.5` for queries where the concept is well-known, to filter incidental docstring matches.
- **"Critical call chains" → "key call chains"** (`mcp_server.py`) — Toned down dramatic language in `analyze_repo()` tool description and docstring; matches terminology used in the analysis output.
- **`list_nodes` added to recommended workflow** (`mcp_server.py`) — "Explore unfamiliar code" workflow now includes `list_nodes` between `query_codebase` and `explain` for module enumeration.
- **Analysis report refreshed** (`analysis/pycode_kg_analysis_20260311.md`) — Re-generated against current graph (5503 nodes, 5372 edges, commit `3adc0f5`).
- **`get_node` returns Markdown instead of JSON** (`mcp_server.py`) — `get_node()` now renders a structured Markdown report (heading, module path, line range, stable ID, docstring) instead of a raw JSON blob. When `include_edges=True`, outgoing edges and incoming callers are rendered as labelled Markdown sections. The error response is also Markdown. Docstring, `:param:`, and `:return:` updated to match. The `FastMCP` instructions block and module-level `Tools` docstring updated accordingly (example workflow added; `graph_stats` and `callers` descriptions clarified).
- **`graph_stats` returns Markdown instead of JSON** (`mcp_server.py`) — `graph_stats()` now returns a formatted Markdown summary with bullet-point totals and two tables (nodes by kind, edges by relation). `meaningful_nodes` is highlighted with an explanatory annotation. Docstring and `FastMCP` instructions updated.
- **Default embedding model changed to `BAAI/bge-small-en-v1.5`** (`pycodekg.py`, `app.py`, `README.md`) — `DEFAULT_MODEL` and all UI defaults updated from `all-MiniLM-L6-v2`; `PYCODEKG_MODEL` env-var override is still supported.
- **`_query_tokens` splits snake_case for lexical matching** (`kg.py`) — Tokens like `missing_lineno_policy` now expand into constituent parts (`missing`, `lineno`, `policy`) in addition to the full token, improving hybrid lexical overlap scores for parameter-style and CLI queries.
- **`.gitignore` extended for alternative LanceDB directories** — Added `.pycodekg/lancedb-*` to cover variant index paths created during benchmarking and model comparison workflows.
- **Directory filtering replaced: `exclude` → `include`** (`config.py`, `graph.py`, `pycodekg.py`, `cli/options.py`, `cli/cmd_build.py`, `cli/cmd_build_full.py`, `cli/cmd_analyze.py`, `pycodekg_thorough_analysis.py`) — The `--exclude-dir`/`[tool.pycodekg].exclude` mechanism is replaced by `--include-dir`/`[tool.pycodekg].include`. Users now specify which top-level directories to index (allowlist) rather than which to skip (denylist). When no `include` is configured, all directories are walked, preserving backward-compatible defaults. `load_exclude_dirs()` → `load_include_dirs()`; `CodeGraph(exclude=...)` → `CodeGraph(include=...)`; `iter_python_files(exclude=...)` → `iter_python_files(include=...)`. `pyproject.toml` updated from `exclude = ["tests", "scripts"]` to `include = ["src"]`. README and CLAUDE.md updated accordingly.
- **`tests/test_exclusions.py` updated for include semantics** — All fixtures, test names, and assertions migrated from exclude to include model.
- **MCP tool signatures and instructions updated** (`mcp_server.py`, docs, skills, cheatsheets) — `query_codebase` and `pack_snippets` module docstring and `FastMCP` instructions block updated to reflect new parameters (`rerank_mode`, `rerank_semantic_weight`, `rerank_lexical_weight`, `missing_lineno_policy`, `include_edge_provenance`). All skills, cheatsheets, and documentation files updated to match.
- **MCP docs-sync policy made explicit for contributors** (`CLAUDE.md`, `README.md`, `.claude/commands/sync-mcp-docs.md`) — Added a required rule and checklist: any MCP API change in `src/pycode_kg/mcp_server.py` must update the module `Tools` docstring list and the `FastMCP(..., instructions=...)` block in the same commit.
- **Fan-in risk thresholds are now relative** (`pycodekg_thorough_analysis.py`) — The three fan-in risk bands (critical / high / medium) previously used hard-coded absolute thresholds (`>1000`, `>500`, `>100`) that were never triggered on realistic codebases. They are now computed as a fraction of the graph's `meaningful_nodes` count: critical ≥ 5%, high ≥ 2%, medium ≥ 0.5% (with sensible absolute floors of 15, 5, and 2 respectively).
- **`explain()` role assessment uses relative thresholds** (`mcp_server.py`) — The "high-value" and "important" labels in `explain()` now use the same relative threshold logic (top 5% / top 2% of meaningful nodes) instead of the previous static caller-count limits of 50 and 10. The emitted description now includes the computed threshold so readers understand the scale.
- **Analysis files consolidation** (`analysis/`) — Old dated analysis files from 2026-03-02 through 2026-03-06 removed; `pycode_kg_analysis_20260309.md` refreshed with latest run output (updated timestamps, relative-risk table, new inheritance section); assessment file renamed to canonical `snake_case` filename.
- **Snapshot API documentation finalized** (`README.md`, `docs/SNAPSHOTS.md`, `docs/MCP.md`, `docs/CHEATSHEET.md`) — All references updated to reflect tree-hash-only snapshot model; removed mentions of commit hash as snapshot key; clarified that tree hash is the sole stable identifier for snapshots.
- **Symbol resolution now prefers exact qualified matches and records confidence** (`store.py`) — `resolve_symbols()` now attempts dotted qualified-name matching before name-only fallback, supports `src/` layout module aliases, and writes evidence metadata (`resolution_mode`, `confidence`, and ambiguity count) on `RESOLVES_TO` edges.
- **Caller resolution uses import-aware filtering for ambiguous stubs** (`store.py`) — `callers_of()` now validates stub-based callers against the caller module's matching import symbols, reducing false-positive fan-in links when multiple same-name definitions exist.
- **Hybrid query and snippet pack gained precision controls** (`kg.py`, `mcp_server.py`) — Added `min_score` (seed threshold from `1 - distance`) and `max_per_module` (module diversity cap) to both query paths and exposed them via MCP tool signatures.
- **Legacy snapshot deltas are now backfilled on load** (`snapshots.py`) — `load_snapshot()` computes missing `vs_previous`/`vs_baseline` from manifest chronology so older snapshot files still return complete delta information.

### Removed

- **GitHub composite action removed** (`.github/actions/pycodekg-action/`) — The `action.yml` and `README.md` for the GitHub composite action have been removed; the pre-commit hook workflow is the supported snapshot capture path.
- **Backward compatibility for commit field in snapshots** (`snapshots.py`) — Removed `from_dict()` fallback that handled deserialization of old snapshot JSON containing a `commit` field. Snapshots now require `tree_hash` as the sole key. Old snapshot files should be migrated or regenerated using `pycodekg snapshot save`.

### Fixed

- **Snapshot diff explicit issue tracking** (`snapshots.py`, `mcp_server.py`, `cmd_snapshot.py`) — `snapshot_diff` and the `pycodekg snapshot diff` CLI now explicitly compute and list newly introduced and resolved issues between snapshots.
- **Snapshot freshness tolerance** (`mcp_server.py`) — `_snapshot_freshness` now reports a `near_fresh` status with an explanatory note when the node count delta is >0 but <50, reducing false "behind" signals caused by `sym:` stub accumulation between rebuilds.
- **Architectural analysis risk levels simplified** (`pycodekg_thorough_analysis.py`) — Removed arbitrary critical/high/medium risk tiering for fan-in and fan-out metrics. Functions are now ranked purely by absolute caller count for greater objectivity. Call chains spanning multiple modules are now reliably detected.
- **Snapshot list display now shows timestamps** (`cmd_snapshot.py`) — The `pycodekg snapshot list` table output now includes a `Timestamp` column formatted as `YYYY-MM-DD HH:MM`, improving usability when reviewing snapshot history. Table header and widths adjusted for readability.
- **Snapshot API field `tree_hash` renamed to `key`** (`snapshots.py`, `cmd_snapshot.py`, `mcp_server.py`, `tests/test_snapshots.py`) — Aligns snapshot serialization with MCP tool parameter naming (`snapshot_show`, `snapshot_diff` use `key`, `key_a`, `key_b`). Old snapshots with `tree_hash` field are automatically migrated to `key` on load, with backward-compatible deserialization.
- **`_semantic_score_from_distance` bounded transform** (`kg.py`) — Distance values from `BAAI/bge-small-en-v1.5` and other models can exceed 1.0; the previous `1 - distance` formula collapsed those scores to 0, silently dropping valid seeds. Changed to `1 / (1 + d)`, a monotonic bounded transform that keeps all seeds in `(0, 1]` and makes `min_score` filtering behave correctly for any metric.

## [0.7.1] - 2026-03-09

### Changed

- **Snapshot identifiers migrated fully to tree hashes** (`snapshots.py`, `cmd_snapshot.py`, `mcp_server.py`) — Removed the `commit` field from `Snapshot` entirely; `tree_hash` is now the sole stable key. `capture()` no longer accepts a `commit` parameter and auto-detects the tree hash via `git rev-parse HEAD^{tree}`. `snapshot_show` and `snapshot_diff` MCP tools rename their parameters from `commit`/`commit_a`/`commit_b` to `key`/`key_a`/`key_b`. CLI `snapshot show` and `snapshot diff` arguments likewise renamed. `from_dict()` handles backward-compat deserialization of old JSON that contained a `commit` field, using it as the `tree_hash` value when `tree_hash` is absent.
- **`pycodekg snapshot save` drops `--commit` option** (`cmd_snapshot.py`) — The `--commit` CLI flag is removed; commit hash is no longer stored or displayed. The save output now shows `Key:` instead of `Commit:`.
- **Default embedding model reverted to all-MiniLM-L6-v2** (`pycodekg.py`) — Changed from `microsoft/codebert-base` to `all-MiniLM-L6-v2` (default from `PYCODEKG_MODEL` env var). CodeBERT is a masked LM optimized for code understanding tasks, not semantic similarity retrieval; MiniLM provides better semantic search quality for query/pack operations.
- **Logging suppression refactored** (`index.py`) — `suppress_ingestion_logging()` no longer monkey-patches `tqdm.__init__`. Instead, sets `os.environ["TQDM_DISABLE"] = "1"` at runtime, which is more reliable and cleaner.
- **Module coupling Incoming/Outgoing now uses direct SQL** (`pycodekg_thorough_analysis.py`) — Replaced `callers(rel="IMPORTS")` and `kg.query("imports from …")` (both of which returned empty results because IMPORTS edges point to `sym:` stubs, not module nodes) with parameterized SQL queries that traverse the `IMPORTS → RESOLVES_TO` chain to find true inter-module dependencies. Incoming and outgoing dependency counts are now accurate.
- **Critical call chains trace forward through CALLS edges** (`pycodekg_thorough_analysis.py`) — `_analyze_critical_paths()` previously built chains by listing callers of a function in reverse, producing misleading output. It now follows `CALLS` edges forward from each high-fan-in function (resolving `sym:` stubs via `RESOLVES_TO`), building an actual execution path up to 4 nodes deep and prepending one representative caller for context.
- **`scripts/` excluded from analysis** (`pyproject.toml`) — Added `"scripts"` to `[tool.pycodekg] exclude` list alongside `"tests"` so utility scripts are not indexed into the knowledge graph.

### Removed

### Fixed

- **`explain()` callees no longer include builtins** (`mcp_server.py`) — Added `and dst_node.get("module_path")` guard to filter out stdlib/builtin symbol nodes from the callee list in natural-language node explanations.
- **`snapshot_list()` `vs_previous` deltas no longer null** (`snapshots.py`) — `list_snapshots()` now computes `vs_previous` on-the-fly for entries that lack persisted deltas, so all entries in the list carry accurate metric comparisons.
- **`snapshot_diff()` now includes per-kind node/edge breakdown** (`snapshots.py`) — `diff_snapshots()` returns `node_counts_delta` and `edge_counts_delta` dicts (by kind/relation) in addition to aggregate totals.
- **`analyze_repo()` public API detection expanded** (`pycodekg_thorough_analysis.py`) — Phase 8 now includes non-private classes with `fan_in >= 1` and performs a SQL scan of `__init__.py` `__all__` exports, in addition to top-level functions.
- **`analyze_repo()` fan-in phase uses `k=500`** (`pycodekg_thorough_analysis.py`) — Prevents silent cutoff of indexed nodes when the repository has more than the default `k` entries.
- **Embedding index text augmented with KEYWORDS** (`index.py`) — `_build_index_text()` now appends a `KEYWORDS:` section with snake_case tokens derived from the node's name and module path, improving recall for abstract queries.
- **Embedder initialization now suppresses ingestion logging** (`kg.py`) — `suppress_ingestion_logging()` is now called before initializing `SentenceTransformerEmbedder` in the embedder property getter, ensuring verbose model loading output is silenced.

## [0.7.0] - 2026-03-08

### Added

- **`--tree-hash` option for `pycodekg snapshot save`** (`cmd_snapshot.py`) — New CLI flag accepts a git tree hash as the snapshot file key, enabling pre-commit mode. The hook always passes `--tree-hash "$(git write-tree)"`, making tree hash the primary key; commit hash is auto-detected as display metadata only.
- **`Snapshot.key` property and `tree_hash` field** (`snapshots.py`) — `Snapshot` gains a `tree_hash: str` field and a `key` property (`tree_hash or commit`). `save_snapshot` uses `snapshot.key` as the filename; manifest entries now include `key` and `tree_hash` fields. All lookup methods (`get_previous`, `get_baseline`, `load_snapshot`, `diff_snapshots`) resolve by `key` with fallback to `commit` for backward compatibility.

### Changed

- **Git hook migrated from post-commit to pre-commit** (`cmd_hooks.py`) — `pycodekg install-hooks` now installs a `pre-commit` hook instead of `post-commit`. The hook uses `git write-tree` to key the snapshot by the staged tree hash (removing the dependency on the commit hash as the file key), then stages `.pycodekg/snapshots/` so the snapshot ships atomically inside the commit that produced it.
- **`.pycodekg/snapshots/` is now tracked in git** — Removed from `.gitignore`; the pre-commit hook stages snapshot files automatically, no manual `git add` needed. Added `.pycodekg/graph.sqlite*` to cover WAL/SHM sidecar files.
- **Removed GitHub Actions snapshot workflow** (`.github/workflows/snapshots.yml`) — CI capture workflow is superseded by the pre-commit hook; snapshots now ship with every commit.
- **Documentation updated throughout** (`docs/SNAPSHOTS.md`, `docs/MCP.md`, `docs/CHEATSHEET.md`) — All references to post-commit hook, commit-hash keys, and local-only artifacts updated to reflect pre-commit mode, tree-hash keys, and git-tracked snapshots.
- **VS Code pytest settings** (`.vscode/settings.json`) — Added `python.testing.pytestArgs`, `pytestEnabled`, and `unittestEnabled` for test discovery.
- **Analysis filtering fix** (`pycodekg_thorough_analysis.py`) — Excluded `@property` methods from orphan detection to prevent spurious warnings for decorated methods with minimal direct callers.

### Removed

### Fixed

## [0.6.1] - 2026-03-08

### Added

- **`snapshot_list`, `snapshot_show`, `snapshot_diff` MCP tools** (`mcp_server.py`) — Three new temporal snapshot tools exposed via the MCP server. At this release, the tool signatures used commit-style parameter names (`snapshot_show(commit)`, `snapshot_diff(commit_a, commit_b)`); these were later renamed to key-based parameters in `0.7.1` (`snapshot_show(key)`, `snapshot_diff(key_a, key_b)`). `snapshot_list(limit)` returns snapshots in reverse chronological order with per-snapshot deltas. `SnapshotManager` is now initialised in `main()` alongside `PyCodeKG`.
- **`get_node(include_edges)` enhancement** (`mcp_server.py`) — `get_node` gains an optional `include_edges: bool = False` parameter. When `True`, the response includes the node's immediate neighborhood: outgoing edges grouped by relation type (CALLS, CONTAINS, IMPORTS, INHERITS) and resolved incoming CALLS callers — eliminating a separate `callers()` round-trip for routine node inspection.
- **Snapshot types in public API** (`__init__.py`) — `Snapshot`, `SnapshotDelta`, `SnapshotManager`, and `SnapshotMetrics` are now exported from the top-level `pycode_kg` package.
- **Claude Opus 4.6 assessment** (`analysis/Opus_Assessment.md`) — New independent evaluation of all six PyCodeKG MCP tools by Claude Opus 4.6, including per-tool ratings, quantified comparison against the model's default (non-PyCodeKG) workflow (~5× tool-call reduction), and architectural analysis of the tool's design. Confirms PyCodeKG is unique among MCP code-analysis tools.
- **MCP server description updated** (`mcp_server.py`) — `FastMCP` instructions string extended with documentation for the three new snapshot tools and updated `get_node` description; recommended workflow updated to reflect `get_node(include_edges=True)` and the new `snapshot_list → snapshot_diff` pattern.

### Changed

- **Analysis report refreshed** (`analysis/pycode_kg_analysis_20260308.md`) — Metrics updated to latest rebuild: 4,911 nodes (+129), 4,834 edges (+109), 101 functions (+7), 167 methods (+1), 96.5% docstring coverage; commit ref updated to `7f80d09`.

## [0.6.0] - 2026-03-08

### Added

- **`viz` optional extra** — `streamlit`, `pyvis`, and `plotly` are now optional dependencies. Install with `pip install "pycode-kg[viz]"`. The `pycodekg viz` and `pycodekg viz-timeline` commands emit a clear error if the extra is not installed.
- **`publish` skill** (`.claude/skills/publish/SKILL.md`) — New skill documenting the step-by-step release workflow for publishing pycode-kg to PyPI using Poetry. Covers version bumping (semantic versioning), CHANGELOG updates, git tagging, building distributions, publishing, and rollback procedures.
- **`pycodekg install-hooks` CLI command** (`src/pycode_kg/cli/cmd_hooks.py`) — New command that, at this release, installed a post-commit git hook to capture a metrics snapshot automatically after every commit. The hook ran silently in the background, tagging each snapshot with the real commit hash and storing it in `.pycodekg/snapshots/` as a local artifact. Supports `PYCODEKG_SKIP_SNAPSHOT=1` env var to skip the hook. Use `--force` to overwrite an existing hook. (This behavior was later migrated to pre-commit tree-hash mode in `0.7.0`.)
- **`explain()` MCP tool** (`mcp_server.py`) — New tool that returns a natural-language explanation of a code node by its ID. Returns a markdown-formatted explanation with metadata (module, location), docstring, callers (top 10), and callees. Ideal for understanding node roles without reading full source code. Use with `pack_snippets()` for implementation details.
- **`pycodekg explain` CLI command** (`src/pycode_kg/cli/cmd_explain.py`) — New subcommand to explain code nodes from the command line. Accepts a node ID (e.g., `fn:src/pycode_kg/store.py:GraphStore.expand`) and outputs markdown-formatted explanation to stdout or file.
- **`GraphStore.edges_from()` method** (`store.py`) — New method to query edges originating from a node with a specific relation type. Supports `limit` parameter for capping results. Powers the `explain` tool's "Calls (Callees)" section.
- **`PyCodeKGAnalyzer.to_markdown()` method** (`pycodekg_thorough_analysis.py`) — New method to render architectural analysis results as a Markdown context document (similar to `SnippetPack.to_markdown()`). Returns sections for baseline metrics, complexity hotspots, high fan-out functions, module architecture, critical paths, public APIs, docstring coverage, issues, and strengths — optimized for LLM ingestion.
- **VS Code integration** (`.vscode/`) — Added `tasks.json` with PyCodeKG workflow tasks (Rebuild, Build SQLite, Build LanceDB, Query Interactive, List Snapshots, Save Snapshot, Generate Architecture, Run Thorough Analysis); `settings.json` pointing Python interpreter to `.venv`; `copilot-instructions.md` documenting available tasks and MCP tools for GitHub Copilot. `.vscode/` is now tracked in git (removed from `.gitignore`).

### Changed

- **Python version constraint** — Widened from `>=3.12,<3.13` to `>=3.12,<3.14`, adding support for Python 3.13.
- **`.gitignore`** — Simplified snapshot tracking: replaced `.pycodekg/*` + `!.pycodekg/snapshots/` with a flat `.pycodekg/` exclusion. Snapshots are local-only artifacts — no staging friction, no commit loop. Commit them manually at milestones with `PYCODEKG_SKIP_SNAPSHOT=1 git commit`. Removed `.vscode/` exclusion — project-specific VS Code config is now tracked.
- **Snapshot CI workflow** (`.github/workflows/snapshots.yml`) — Removed the auto-commit-and-push step. Snapshots are uploaded as build artifacts only; the post-commit hook handles local capture.
- **Snapshot documentation** (`docs/SNAPSHOTS.md`, `docs/MCP.md`, `.claude/skills/pycodekg/SKILL.md`) — Updated `.gitignore` guidance and best practices to reflect the local-only snapshot model. Untracked previously-committed snapshot JSON files from git index.
- **`analyze_repo()` MCP tool** (`mcp_server.py`) — Changed return type from JSON to Markdown-formatted string. Output is now optimized for LLM ingestion with clear sections for metrics, hotspots, issues, strengths, and recommendations — matching the format of `pack_snippets()` and `explain()` tools.
- **MCP server instructions** (`mcp_server.py`) — Expanded `FastMCP` `instructions` string from a brief 4-line summary to a full structured reference: per-tool documentation for all 7 tools (`graph_stats`, `query_codebase`, `pack_snippets`, `get_node`, `explain`, `callers`, `analyze_repo`) with parameter notes and usage guidance, plus recommended workflow patterns.
- **Documentation** — Updated README.md and docs/CHEATSHEET.md to document all six MCP tools (`graph_stats`, `query_codebase`, `pack_snippets`, `get_node`, `callers`, `explain`). Added dedicated sections in CHEATSHEET for `callers()` (fan-in lookup) and `explain()` (natural-language explanation). Renumbered sections accordingly.
- **PyCodeKG CLI rules** (`.claude/skills/pycodekg/clinerules.md`) — Added documentation for `explain()` and `analyze_repo()` MCP tools. Simplified build command examples from poetry-run format (`poetry run pycodekg-build-sqlite`) to direct CLI format (`pycodekg build-sqlite`), and added shorthand unified `pycodekg build` command.
- **PyCodeKG installation reference** (`.claude/skills/pycodekg/references/installation.md`) — Updated MCP configuration examples across GitHub Copilot, Claude Desktop, and Cline to use absolute venv path directly (e.g., `/absolute/path/to/venv/bin/pycodekg`) instead of routing through Poetry. Added guidance on retrieving venv path (`poetry env info --path`). Simplified config structure by removing `poetry run` wrapper and environment variables. Corrected Agent Config Matrix: Claude Code uses `.mcp.json` (not `.claude/claude_code_config.json`).
- **Copilot instructions** (`.vscode/copilot-instructions.md`) — Enhanced PyCodeKG MCP tool descriptions with parameter names and use cases. Added documentation for `explain()` and `analyze_repo()` tools. Updated `pack_snippets()` and `callers()` descriptions for clarity.
- **Skill documentation** (`.claude/skills/pycodekg/SKILL.md`) — Extended skill trigger description to include new CLI commands (`viz3d`, `viz-timeline`, `explain`, `snapshot`, `architecture`, `download-model`, `install-hooks`). Added "Additional CLI Commands" reference table.
- **Installation reference** (`.claude/skills/pycodekg/references/installation.md`) — Updated default embedding model from `all-MiniLM-L6-v2` to `microsoft/codebert-base` in both `build-lancedb` and `mcp` parameter tables.
- **Architecture analysis report** — Renamed `pycode_kg_analysis_20260307.md` → `pycode_kg_analysis_20260308.md` and refreshed metrics from latest rebuild (4,704 nodes, 4,666 edges, 97.6% docstring coverage).

### Removed

### Fixed

- **Type errors in `mcp_server.py`** — Fixed mypy union-type errors by adding local variable assignment after None checks to narrow types before method calls.
- **Type errors in `cmd_explain.py`** — Changed truthy checks (`if dst_id:`) to explicit None checks (`if dst_id is not None:`) to satisfy mypy's strict type narrowing requirements.
- **`detect-secrets` false positive on snapshot commit hashes** (`.pre-commit-config.yaml`) — Added `--exclude-files '\.pycodekg/snapshots/.*'` to the `detect-secrets` hook. Commit SHAs in snapshot JSON triggered `HexHighEntropyString` detection; the path exclusion prevents this permanently for all future snapshots.

## [0.5.2] - 2026-03-06

### Added

- **`analysis/` directory** — Analysis reports moved from the repo root into a dedicated `analysis/` subdirectory (`pycode_kg_analysis_20260302.md`, `pycode_kg_analysis_20260305.md`); new reports `pycode_kg_analysis_20260306.md` and `pycode_kg_analysis_20260306b.md` added documenting the v0.5.1 stale-graph investigation and the corrected clean-graph re-analysis.

### Changed

- **`query_codebase` MCP tool** (`mcp_server.py`) — New `paths` parameter (comma-separated module path prefixes) filters returned nodes and edges to the specified subtrees. Enables agents to scope queries to production code only (e.g. `paths="src/pycode_kg"`) without changing the underlying graph traversal.
- **`callers` MCP tool** (`mcp_server.py`) — New `paths` parameter mirrors the `query_codebase` filter, allowing callers to be restricted to specific path prefixes (e.g. `paths="src/"` to exclude test callers). Docstring expanded with `rel="INHERITS"` / `rel="IMPORTS"` usage examples.
- **`query_codebase` docstring** (`mcp_server.py`) — Added hop-heuristic guidance (`hop=0` pure semantic, `hop=1` default, `hop=2` broad coverage) to help agents choose the right expansion depth.
- **`GraphStore.graph_stats()`** (`store.py`) — Now returns a `meaningful_nodes` field (total nodes minus `sym:` infrastructure stubs) alongside `total_nodes`, giving agents an accurate count of real code entities.
- **`_compile_results()`** (`pycodekg_thorough_analysis.py`) — Function metrics are now sorted by risk descending (critical → high → medium → low) so the most dangerous functions appear first in JSON output. Module metrics exclude empty modules (zero fan-in and no outgoing deps) to avoid cluttering output with `__init__.py` stubs.
- **`_analyze_critical_paths()`** (`pycodekg_thorough_analysis.py`) — Dunder methods (`__init__`, `__str__`, etc.) are now excluded from the top-5 high-fan-in seed set; they appear everywhere and produced meaningless "critical path" entries.
- **`mcp_server.py` — MCP invocation docs** — Module docstring and `.mcp.json` example updated from `pycodekg-mcp --repo` to `pycodekg mcp --repo` (unified CLI form) and from bare `pycodekg-mcp` command to `/path/to/.venv/bin/pycodekg` with `["mcp", "--repo", ...]` args.
- **`cmd_model.py`** — Docstring corrected: `pycodekg-build-lancedb` / `pycodekg-query` references updated to `pycodekg build-lancedb` / `pycodekg query` (unified CLI subcommand form).
- **`PyCodeKGVisitor` class docstring** (`visitor.py`) — Added class-level docstring describing scope tracking, edge kinds emitted, and constructor parameters. `_qualname()` docstring expanded with `:param` / `:return:` annotations.
- **`index.py`** — Blank lines added around `_local_model_path()` and the `TYPE_CHECKING` guard for PEP 8 / ruff compliance.
- **`.gitignore`** — Replaced the two specific `.pycodekg/graph.sqlite-shm` / `.pycodekg/graph.sqlite-wal` entries with a blanket `.pycodekg/` exclusion; `commit.txt` entry deduplicated (was listed twice).

### Removed

### Fixed

## [0.5.1] - 2026-03-06

### Added

### Changed

- **Python version constraint** (`pyproject.toml`) — Relaxed from `^3.12,<3.13` to `>=3.12,<3.13` for better compatibility with Poetry resolvers.

### Removed

### Fixed

## [0.5.0] - 2026-03-04

### Added

- **Directory exclusion support** — New `--exclude-dir` CLI flag (repeatable) and `[tool.pycodekg].exclude` config option in `pyproject.toml` to skip directories during indexing. Useful for ignoring `vendor/`, `.venv/`, `node_modules/`, test fixtures, and other non-essential directories.
- **`src/pycode_kg/config.py`** — New module for loading and validating PyCodeKG configuration from `pyproject.toml`, including exclusion patterns and storage paths.
- **Comprehensive exclusion tests** (`tests/test_exclusions.py`) — 318 lines of unit tests covering directory matching, pattern validation, recursive filtering, and edge cases.
- **`pdoc` dev dependency** (`pyproject.toml`) — Added `pdoc >=14.0.0` to the dev group for generating API documentation. Documentation can be generated via `poe docs` task.
- **Generated API documentation** (`docs/pycode_kg.html`, `docs/index.html`, `docs/search.js`) — Initial pdoc-generated HTML documentation for the `pycode_kg` package, indexed and searchable.
- **`PyCodeKGAnalyzer._analyze_docstring_coverage()`** (`pycodekg_thorough_analysis.py`) — New Phase 9 in the analysis pipeline. Queries the SQLite `nodes` table directly to compute docstring coverage by kind (`function`, `method`, `class`, `module`) and overall. Results flow into `_generate_insights()` (issues/strengths thresholded at 50%/80%) and `_write_report()` (new "📝 Docstring Coverage" table section with per-kind breakdown and recommendation). Coverage data is also included in the JSON snapshot output via `_compile_results()`.
- **`[tool.pycodekg]` default exclude config** (`pyproject.toml`) — Added `exclude = ["tests"]` as the project default so every `pycodekg build` and `pycodekg analyze` run excludes the test suite automatically. Test directories skew architectural metrics: pytest entry points appear as orphaned code, test helpers dominate fan-in rankings, and undocumented test functions suppress docstring coverage well below production reality.
- **Docstrings for 5 previously undocumented functions** (`store.py`, `viz3d.py`) — `ProvMeta.__init__`, `KGVisualizer.visualize` nested `subtree`, `MainWindow.__init__` nested `_h2` and `_lbl`, and `MainWindow._stats_text`. Source `src/` function/method coverage is now 100%.
- **`mcp` promoted to base dependency** (`pyproject.toml`) — `mcp >=1.0.0` moved from optional extra to core dependencies; `poetry install --extras mcp` is no longer required.
- **Offline model cache** (`index.py`) — `SentenceTransformerEmbedder` now passes `cache_folder` to `SentenceTransformer`, defaulting to `.pycodekg/models/` relative to the repo root. Keeps embedding models local to the project and supports air-gapped environments.
- **`pycodekg-download-model` CLI command** (`src/pycode_kg/cli/cmd_model.py`) — New command to pre-download the embedding model into the local `.pycodekg/models/` cache before first use. Useful in CI/CD pipelines and offline environments.
- **`poetry.toml`** — Added `[virtualenvs] in-project = true` so Poetry creates the `.venv` directory inside the project root, giving a stable, predictable path for MCP client configuration.

### Changed

- **SQLite indexing** — `build-sqlite` now respects exclusion patterns from `[tool.pycodekg].exclude` in `pyproject.toml` and `--exclude-dir` CLI flags.
- **LanceDB indexing** — `build-lancedb` now respects exclusion patterns when filtering code snippets for semantic indexing.
- **`pycodekg_thorough_analysis.py`** — Updated to respect directory exclusions during analysis.
- **README.md** — Expanded with directory exclusion feature documentation and examples.
- **CLAUDE.md** — Added directory exclusion examples to CLI quick reference.
- **Architecture diagrams migrated to `assets/`** — Moved `pycode_kg_arch_*.png` and `pycode_kg_arch_*.jpg` from `docs/` to `assets/` for better organizational structure and easier asset management.
- **`docs/Architecture-brief.md`**, **`docs/Architecture-plain.md`**, **`docs/Architecture.md`** — Updated image references to reflect `assets/` reorganization; added retrieval quality notes documenting docstring coverage as the primary semantic retrieval quality lever.
- **README.md — exclude use cases** — Added `tests/` as the first and recommended entry in the exclude use-cases list, with an explanation of the three metric distortions it causes.
- **`docs/CHEATSHEET.md`** — Added new section 9 "Excluding Directories from Indexing". Old section 9 renumbered to 10.
- **`scripts/install-skill.sh` — Cline MCP entry uses resolved binary path** — Uses the fully-resolved `$PYCODEKG_BIN` path (from `command -v pycodekg`) instead of the bare string `"pycodekg"`, ensuring Cline can locate the executable regardless of `PATH` at launch time.
- **Python version pinned to `^3.12,<3.13`** (`pyproject.toml`) — Narrows the supported range to Python 3.12 only, matching `ruff`, `mypy`, and `pylint` target configurations.

### Removed

### Fixed

## [0.4.1] - 2026-03-02

### Added

- **`pycodekg-mcp` entry point** — `pyproject.toml` now exposes a dedicated `pycodekg-mcp` script (`pycode_kg.mcp_server:main`) alongside the unified `pycodekg` CLI. MCP clients invoke `pycodekg-mcp --repo /path/to/repo` directly, without going through the `pycodekg mcp` subcommand.
- **`src/pycode_kg/cli/` subpackage** — New Click-based CLI layer with one file per command group: `cmd_build.py` (`build-sqlite`, `build-lancedb`), `cmd_build_full.py` (`build`), `cmd_query.py` (`query`, `pack`), `cmd_viz.py` (`viz`, `viz3d`), `cmd_mcp.py` (`mcp`), `cmd_analyze.py` (`analyze`).
- **`src/pycode_kg/cli/options.py`** — Shared Click option decorators (`sqlite_option`, `lancedb_option`, `model_option`, `repo_option`) for consistent flag names and defaults across all subcommands.
- **`click >=8.1.0`** runtime dependency added to `pyproject.toml`.

### Changed

- **MCP configuration layout revised** — PyCodeKG MCP server config relocated to `.mcp.json` (shared by Claude Code and Kilo Code). `.claude/claude_code_config.json` is now reserved exclusively for Claude Copilot servers (copilot-memory, skills-copilot, task-copilot). This matches how each tool actually discovers per-project MCP servers and eliminates the previous split that required Claude Code users to maintain two files.
- **Simplified `pycodekg-mcp` invocation** — `--db` and `--lancedb` arguments are now optional; they default to `.pycodekg/graph.sqlite` and `.pycodekg/lancedb` relative to `--repo`. Per-project MCP config only requires `"args": ["--repo", "/absolute/path"]`.
- **Unified `pycodekg` entry point** — Eight separate `pycodekg-*` scripts replaced by a single `pycodekg` command with subcommands (`build-sqlite`, `build-lancedb`, `build`, `query`, `pack`, `viz`, `viz3d`, `mcp`, `analyze`). `pyproject.toml` `[tool.poetry.scripts]` consolidated accordingly.
- **`src/pycode_kg/__main__.py`** — Custom argparse dispatcher removed; now delegates directly to the Click CLI group (`from pycode_kg.cli.main import cli`).
- **`build_pycodekg_sqlite.py`, `build_pycodekg_lancedb.py`, `pycodekg_query.py`, `pycodekg_snippet_packer.py`, `pycodekg_viz.py`, `pycodekg_viz3d.py`, `pycodekg_thorough_analysis.py`** — `argparse`/`sys.argv` CLI boilerplate stripped out; modules now expose only their core logic functions. Entry points live exclusively in `cli/`.
- **`docs/MCP.md`** — Section 4 and the Claude Copilot integration section updated to reflect the revised config layout: `.mcp.json` for PyCodeKG, `.claude/claude_code_config.json` for Copilot servers. Config examples updated to use `pycodekg-mcp --repo` form.
- **`scripts/install-skill.sh`** — Updated to write the `pycodekg-mcp` command to `.mcp.json` for both Claude Code and Kilo Code selections. Separate `.claude/claude_code_config.json` generation step removed; that file is now managed by Claude Copilot setup, not this script.
- **`.claude/skills/pycodekg/references/installation.md`** — Updated agent config matrix to reflect new file locations and clarify which tools use which config files. Added full config templates for Claude Code and updated templates for all clients.
- **CLAUDE.md** — CLI examples updated from `poetry run pycodekg-*` to the unified `pycodekg <subcommand>` form.
- **`tests/test_index.py`** — Updated `SentenceTransformerEmbedder` mock assertion to include `local_files_only=True`.

### Removed

- **`pycodekg-build-sqlite`, `pycodekg-build-lancedb`, `pycodekg-query`, `pycodekg-pack`, `pycodekg-viz`, `pycodekg-analyze`, `pycodekg-viz3d`** script entry points removed from `pyproject.toml`.

### Fixed

## [0.4.0] - 2026-03-01

### Added

- **`src/pycode_kg/utils.py`** — New shared primitives module containing `rel_module_path()` and `node_id()`, extracted from `pycodekg.py` to break the `pycodekg ↔ visitor` circular import without relying on a local import inside the hot `extract_repo()` path.
- **Pylint dev dependency** (`pyproject.toml`, `.pre-commit-config.yaml`) — Added `pylint ^4.0.5` and a pre-commit hook targeting `src/` with a focused ruleset: `cyclic-import`, `broad-exception-caught`, `cell-var-from-loop`, `undefined-variable`, and `import-outside-toplevel`.
- **`_enclosing_def()` and `_owner_id()`** (`pycodekg.py`) — Nested closure helpers inside `extract_repo()` promoted to module-level functions, eliminating `cell-var-from-loop` lint violations and improving readability.

### Changed

- **`pycodekg.py`** — `PyCodeKGVisitor` and `Counter` imports moved to module top-level; `node_id` / `rel_module_path` now imported from `utils`; local import of `PyCodeKGVisitor` inside `extract_repo()` removed.
- **`visitor.py`** — `node_id` import source changed from `pycode_kg.pycodekg` to `pycode_kg.utils`, resolving the circular dependency cleanly.
- **`index.py`** — `GraphStore` forward reference replaced with a proper `TYPE_CHECKING` guard, eliminating `type: ignore[name-defined]` workarounds.
- **`app.py`, `pycodekg_thorough_analysis.py`** — Broad `except Exception` clauses replaced with specific exception types (`AttributeError`, `ValueError`, `RuntimeError`, `OSError`, etc.) throughout.
- **`pycodekg_thorough_analysis.py`** — `datetime.timezone.utc` replaced with `datetime.UTC` (Python 3.12 alias); `import argparse` / `import sys` moved to module top-level.
- **`pyproject.toml`** — `ruff` and `mypy` target versions bumped from py310 → py312; pylint `[tool.pylint.messages_control]` section added with selective enable/disable rules.
- **`LICENSE`** — Copyright year updated 2024 → 2026.

### Removed

- **`PyCodeKG_Analysis_Report.md`**, **`pycodekg_report.md`**, **`pycodekg_results.json`** — Stale analysis artifacts removed from the repository root; analysis outputs are now generated on demand and kept out of version control.

## [0.3.3] - 2026-02-28

### Added

- **`announcements/` directory** — HackerNews, Reddit, and GitHub release announcement posts highlighting deterministic knowledge graph approach, hybrid semantic+structural query model, source-grounded snippets with line numbers, symbol resolution for cross-module calls, MCP server integration, and comparison with probabilistic (GraphRAG) and embedding-only (Amplify) approaches.
- **3D Knowledge Graph Visualizer documentation** (`README.md`) — New section documenting PyVista/PyQt5-based 3D visualization with Allium (radial/onion) and LayerCake (hierarchical) layout strategies, interactive features (rotate, zoom, click nodes, filter edges), and export options (HTML, PNG).

### Changed

- **`.gitignore`** — Added `.pycodekg/graph.sqlite-shm`, `.pycodekg/graph.sqlite-wal`, and `.pycodekg/lancedb/` to ignore transient SQLite WAL/SHM files and derived semantic index, preventing them from being committed to version control.

---

## [0.3.2] - 2026-02-25

### Added

- **`docs/Architecture-brief.md`** — Comprehensive condensed architecture document (219 lines) covering design principles, layered architecture (primitives, CodeGraph, GraphStore, SemanticIndex, PyCodeKG), build pipeline, hybrid query model, ranking, deduplication, interfaces (Streamlit, MCP, CLI), data flow, and dependencies. Companion to the longer Architecture.md.
- **`docs/Architecture-plain.md`** — Plain-text version of the architecture (75 lines) formatted for accessibility without markdown. Covers design principles, layered architecture, orchestrator, result types, build pipeline phases, hybrid query model, ranking/deduplication, interfaces, source layout, data flow, and dependencies.
- **`docs/pycode_kg_arch_9x16.png`** and **`docs/pycode_kg_arch_banana.png`** — Architecture workflow diagrams generated via PaperBanana from PyCodeKG's own analysis output (`pycodekg-analyze`), demonstrating the system's ability to ingest its own structured output for visualization.
- **`.github/actions/pycodekg-action/`** — GitHub composite action for automated PyCodeKG analysis. Builds SQLite + LanceDB indexes, runs architectural analysis, caches the `.pycodekg/` directory, uploads artifacts, optionally posts PR comments, and can fail the workflow when issues are detected. Configurable via `python-version`, `repo-path`, `report-path`, `json-path`, `model`, `post-comment`, and `fail-on-issues` inputs.
- **`_get_report_metadata()` method** (`pycodekg_thorough_analysis.py`) — Generates a Markdown metadata block with generation timestamp (UTC), PyCodeKG package version, Git commit SHA (7-char short form), and branch. Falls back gracefully to "unknown" when Git is unavailable or running outside a Git repository. Detects CI environment variables (`GITHUB_SHA`, `GITHUB_REF`) for accurate metadata in GitHub Actions workflows.
- **`trame-vtk` dependency** (`pyproject.toml`) — Added optional visualization dependency for enhanced 3D rendering capabilities.
- **`scripts/rebuild-pycodekg.sh`** — Script to rebuild the SQLite knowledge graph and LanceDB semantic index on demand (invoked manually or via `/pycodekg-rebuild`).
- **`docs/analysis_v0.3.1.md`** — Versioned PyCodeKG architecture analysis (complexity hotspots, call chains, module coupling, orphaned code) stamped with v0.3.1.
- **Step 4c in `/release` workflow** (`.claude/commands/release.md`) — Rebuilds the index, runs `pycodekg-analyze`, writes `docs/analysis_v<version>.md`, and re-stages `.pycodekg/` artifacts as part of every release.
- **Cline MCP settings support** (`scripts/install-skill.sh`) — Installer now writes a repo-keyed entry (`pycodekg-<repo-name>`) to Cline's global `cline_mcp_settings.json` and installs `setup-mcp.md` as a Claude command.

### Changed

- **`README.md`** — Added architecture diagram image and references section. New "End-to-End Workflow" section embeds `pycode_kg_arch_9x16.png` with explanation from PaperBanana. New "References" section documents tools (PaperBanana) and related work (Microsoft GraphRAG, Amplify, LanceDB, Streamlit) with comparisons.
- **`LICENSE` field** (`pyproject.toml`) — Changed from `LicenseRef-PolyForm-Noncommercial-1.0.0` to `Elastic-2.0`, aligning with the project's Elastic License 2.0 adoption.
- **`.gitignore`** — Consolidated `.DS_Store` entries (removed redundant `.DS_Store/**` entry) and removed outdated PyCodeKG artifact placeholder comments.
- **DateTime handling** (`pycodekg_thorough_analysis.py`) — All datetime calls upgraded to use `datetime.datetime.now(datetime.timezone.utc)` for consistent UTC timestamps across local, CI, and cloud environments. Affects `_write_report()`, `main()`, `_default_report_name()`, and JSON snapshot generation.
- **Report generation** (`pycodekg_thorough_analysis.py`) — Markdown report now includes metadata block at the top (timestamp, version, commit ref) prepended to the analysis sections.
- **CLI error handling** (`pycodekg_thorough_analysis.py`) — `cli()` function wrapped in try-except, logging exceptions and exiting with status code 1 on failure. Explicit `sys.exit(0)` added on success.
- **3D visualization enhancements** (`viz3d.py`, `layout3d.py`) — Node sizes doubled for improved visibility (module: 0.6→1.2, class: 0.45→0.9, function: 0.35→0.7, method: 0.25→0.5, symbol: 0.2→0.4). Ground plane and cake stand geometry added to create_kg_visualization(). CONTAINS edge color darkened (#BDC3C7→#555555). Removed unused QTimer import and "Spin" button reference. Code formatting updated to ruff standards.
- **PyVista dependency** (`pyproject.toml`) — Added `jupyter` extras to enable enhanced PyVista features.
- **LayerCakeLayout default parameter** (`layout3d.py`) — Disc radius increased from 18.0 to 28.0 for better node spacing.
- **`PyCodeKG.__init__`** (`kg.py`) — `db_path` and `lancedb_dir` are now optional; both default to `<repo_root>/.pycodekg/graph.sqlite` and `<repo_root>/.pycodekg/lancedb`. Existing callers that pass explicit paths continue to work unchanged.
- **All CLI commands and MCP configs** (`pycodekg-rebuild.md`, `setup-mcp.md`, `install-skill.sh`, `README.md`) — Simplified to `--repo`-only invocation; `--db`, `--sqlite`, and `--lancedb` flags are now optional everywhere.
- **`.gitignore`** — Removed `.pycodekg/` so the pre-built knowledge graph and vector index are committed with the repo, enabling zero-setup MCP after cloning.
- **`README.md`** — Updated all CLI examples to reflect optional flags; added manual Cline setup instructions with repo-keyed server naming; simplified `.mcp.json` examples to use `poetry run`.
- **`cli()` upgraded to `argparse`** (`pycodekg_thorough_analysis.py`) — Replaced the manual `sys.argv` parser with `argparse.ArgumentParser` (using `ArgumentDefaultsHelpFormatter`), adding `--help` support and the new `--db`, `--lancedb`, `--output`, `--json`, and `--quiet` flags.
- **`main()` signature** (`pycodekg_thorough_analysis.py`) — All positional parameters are now keyword-only with sensible defaults; added `json_path` and `quiet`; JSON output variable renamed `output_file` → `json_out`.

### Removed

### Fixed

- **Removed `pycodekg-rebuild` pre-commit hook** (`.pre-commit-config.yaml`) — The hook generated new `.pycodekg/` artifacts on every commit attempt, causing a dirty-working-tree loop. Rebuild is now a manual step via `scripts/rebuild-pycodekg.sh` or `/pycodekg-rebuild`.
- **`.pycodekg/` WAL files cleaned up** — Stale `graph.sqlite-shm` and `graph.sqlite-wal` write-ahead log files removed from the committed index.

### Added

- **`scripts/rebuild-pycodekg.sh`** — Script to rebuild the SQLite knowledge graph and LanceDB semantic index on demand (invoked manually or via `/pycodekg-rebuild`).
- **`docs/analysis_v0.3.1.md`** — Versioned PyCodeKG architecture analysis (complexity hotspots, call chains, module coupling, orphaned code) stamped with v0.3.1.
- **Step 4c in `/release` workflow** (`.claude/commands/release.md`) — Rebuilds the index, runs `pycodekg-analyze`, writes `docs/analysis_v<version>.md`, and re-stages `.pycodekg/` artifacts as part of every release.
- **Cline MCP settings support** (`scripts/install-skill.sh`) — Installer now writes a repo-keyed entry (`pycodekg-<repo-name>`) to Cline's global `cline_mcp_settings.json` and installs `setup-mcp.md` as a Claude command.

### Fixed

- **Removed `pycodekg-rebuild` pre-commit hook** (`.pre-commit-config.yaml`) — The hook generated new `.pycodekg/` artifacts on every commit attempt, causing a dirty-working-tree loop. Rebuild is now a manual step via `scripts/rebuild-pycodekg.sh` or `/pycodekg-rebuild`.
- **`.pycodekg/` WAL files cleaned up** — Stale `graph.sqlite-shm` and `graph.sqlite-wal` write-ahead log files removed from the committed index.

### Changed

- **`PyCodeKG.__init__`** (`kg.py`) — `db_path` and `lancedb_dir` are now optional; both default to `<repo_root>/.pycodekg/graph.sqlite` and `<repo_root>/.pycodekg/lancedb`. Existing callers that pass explicit paths continue to work unchanged.
- **All CLI commands and MCP configs** (`pycodekg-rebuild.md`, `setup-mcp.md`, `install-skill.sh`, `README.md`) — Simplified to `--repo`-only invocation; `--db`, `--sqlite`, and `--lancedb` flags are now optional everywhere.
- **`.gitignore`** — Removed `.pycodekg/` so the pre-built knowledge graph and vector index are committed with the repo, enabling zero-setup MCP after cloning.
- **`README.md`** — Updated all CLI examples to reflect optional flags; added manual Cline setup instructions with repo-keyed server naming; simplified `.mcp.json` examples to use `poetry run`.

### Added

- **`_default_report_name()`** (`pycodekg_thorough_analysis.py`) — Helper that derives a timestamped markdown filename (`<repo>_analysis_<YYYYMMDD>.md`) from the resolved repo root, used as the automatic output name when `--output` is not supplied.
- **`pycodekg-analyze` — zero-argument invocation** (`pycodekg_thorough_analysis.py`) — `repo_root` is now optional (defaults to `"."`); `db_path` and `lancedb_path` default to `.pycodekg/graph.sqlite` and `.pycodekg/lancedb` respectively, matching the standard project layout.
- **`pycodekg-analyze --output`/`-o`** — Writes the markdown analysis report to the specified path (auto-named when omitted).
- **`pycodekg-analyze --json`/`-j`** — Overrides the JSON snapshot output path (default: `~/.claude/pycodekg_analysis_latest.json`).
- **`pycodekg-analyze --quiet`/`-q`** — Suppresses the Rich console summary table, useful in CI or scripted contexts.
- **DB existence pre-flight check** (`pycodekg_thorough_analysis.py`) — `main()` now warns and exits early when the SQLite database file is not found, rather than raising a cryptic import or file error.
- **Startup path summary** (`pycodekg_thorough_analysis.py`) — `main()` prints the resolved repo, DB, LanceDB, and report paths before analysis begins for easier debugging.

### Changed

- **`cli()` upgraded to `argparse`** (`pycodekg_thorough_analysis.py`) — Replaced the manual `sys.argv` parser with `argparse.ArgumentParser` (using `ArgumentDefaultsHelpFormatter`), adding `--help` support and the new `--db`, `--lancedb`, `--output`, `--json`, and `--quiet` flags.
- **`main()` signature** (`pycodekg_thorough_analysis.py`) — All positional parameters are now keyword-only with sensible defaults; added `json_path` and `quiet`; JSON output variable renamed `output_file` → `json_out`.

### Removed

### Fixed

---

## [0.3.1] - 2026-02-24

### Added

- **`pycodekg-analyze` CLI entry point** (`pyproject.toml`) — New Poetry script exposing `pycodekg_thorough_analysis:cli` as the `pycodekg-analyze` command. Runs a comprehensive structural and semantic analysis of a PyCodeKG knowledge graph and saves results to `~/.claude/pycodekg_analysis_latest.json`.
- **`cli()` entry point** (`pycodekg_thorough_analysis.py`) — Zero-argument wrapper around `main()` that parses `sys.argv` for `<repo_root>`, `<db_path>`, and `<lancedb_path>`, enabling the module to be registered as a Poetry script entry point. `__main__` block updated to call `cli()`.
- **`README.md` — CLI Usage section 7** — Documents `pycodekg-analyze` usage, arguments, and output location.

---

## [0.3.0] - 2026-02-23

### Added

- **`GraphStore.resolve_symbols()`** (`store.py`) — Post-build step that adds `RESOLVES_TO` edges from `sym:` stub nodes to their matching first-party definitions (`fn:`, `cls:`, `m:`, `mod:`) by name. Called automatically after `GraphStore.write()` in `PyCodeKG.build_graph()` and `pycodekg-build-sqlite`. Enables fan-in queries across module boundaries by connecting import-alias call sites to their canonical definition nodes. Idempotent.
- **`GraphStore.callers_of(node_id, *, rel="CALLS")`** (`store.py`) — Two-phase reverse lookup (fan-in): returns direct incoming `rel` edges plus callers that reach the target through `sym:` stubs resolved via `RESOLVES_TO`. Returns deduplicated caller node dicts.
- **`PyCodeKG.callers(node_id, *, rel="CALLS")`** (`kg.py`) — Thin orchestrator-level wrapper around `GraphStore.callers_of()`.
- **`callers(node_id, rel)` MCP tool** (`mcp_server.py`) — New fifth tool exposing precise fan-in lookup to agents. Returns JSON with `node_id`, `rel`, `caller_count`, and `callers` list. Cross-module callers (those referencing the target via an import alias) are resolved automatically.
- **`RESOLVES_TO` edge relation** — New graph edge type linking `sym:` stubs to in-repo definitions. Not emitted by the AST extractor; added by `resolve_symbols()` post-build.
- **`article/pycode_kg.tex`** — LaTeX source for the technical paper "PyCodeKG: Deterministic Code Navigation via Knowledge Graphs, Semantic Indexing, and Grounded Context Packing". Covers the four-layer architecture, hybrid query model, fan-in lookup, and a detailed comparison with Microsoft GraphRAG (Structural KG-RAG).
- **`article/pycode_kg_medium.md`** — Medium.com companion article "Your Codebase Has a Shape. Most Tools Can't See It." — an accessible overview of PyCodeKG's design, query model, and MCP integration.
- **`article/logo.png`** — Project logo added to the `article/` directory alongside the paper assets.

### Changed

- **`build_pycodekg_sqlite.py`** — Now calls `store.resolve_symbols()` after `store.write()` and reports the resolved edge count in the output line (`resolved=N`).
- **`docs/Architecture.md`** — Updated to document `RESOLVES_TO`, `resolve_symbols()`, `callers_of()`, `callers()`, the updated build pipeline data flow, and the new MCP tool.
- **`docs/MCP.md`** — Added `callers` tool reference section, updated overview (4 → 5 tools), added fan-in step to the typical workflow, updated summary table.
- **`.claude/skills/pycodekg/SKILL.md`** — Added `callers` to tools table and workflow; added `RESOLVES_TO` to rels reference.
- **`README.md`** — Added `RESOLVES_TO` edge to the edges table; expanded "Caller Lookup" section to "Caller Lookup (Fan-In)" with two-phase lookup explanation and code examples; added symbol resolution as build pipeline step 4; added `callers(node_id)` to the MCP tools table; updated docs file structure listing.

### Removed

- **`docs/pycode_kg.pdf`** — Moved to `article/pycode_kg.pdf` alongside the paper source.

### Fixed

- **`SemanticIndex._open_table()` LanceDB wipe bug** (`index.py`) — When `wipe=True`, the table is now dropped and recreated instead of deleting rows from the existing table. Row deletion preserved the stale schema, causing an Arrow `ListType → FixedSizeListType` cast error on the first `tbl.add()` call after an embedding model change. Dropping the table ensures a clean schema on every wipe.

---

## [0.2.3] - 2026-02-23

### Added

- **`.claude/commands/pycodekg-rebuild.md`** — New `/pycodekg-rebuild` slash command that wipes and rebuilds the PyCodeKG SQLite knowledge graph and LanceDB semantic index for any repository. Guides the agent through path resolution, `--wipe` builds of both layers, verification, and a structured summary report.
- **`docs/CHEATSHEET.md`** — Public-facing PyCodeKG query cheatsheet covering all four MCP tools (`graph_stats`, `query_codebase`, `pack_snippets`, `get_node`) with worked examples, data-flow query patterns, edge type reference table, parameter quick reference, and live codebase stats.
- **`.claude/skills/pycodekg/references/CHEATSHEET.md`** — Skill-level copy of the cheatsheet, co-located with the PyCodeKG skill for agent-side reference.
- **`README.md` — Caller Lookup section** — Documents bidirectional edge traversal in `expand()` for precise reverse call lookup.
- **`README.md` — Development section** — Clone + `poetry install --extras mcp` + `pytest` workflow for contributors.

### Changed

- **`scripts/install-skill.sh`** — New Step 2 installs both Claude Code slash commands (`pycodekg.md`, `pycodekg-rebuild.md`) to `~/.claude/commands/`, copying from the local repo or downloading from GitHub. Subsequent steps renumbered (3→4 through 7→8). Final summary now reports installed commands. Variable renamed `LOCAL_CMD` → `_LOCAL_CMD` to avoid collision with the new loop variable.
- **`README.md`** — `symbol` node description updated to mention the data-flow pass; `ATTR_ACCESS`, `READS`, and `WRITES` edge types added to the edges table; Phase 1 description expanded to cover the three sequential AST passes; embedding model updated to `jinaai/jina-embeddings-v3` in CLI examples; Installation section restructured (pip-first, Poetry simplified); MCP configuration section headings clarified; `visitor.py` added to file structure listing; redundant dev-workflow callouts removed.

### Removed

- **`docs/pycode_kg.pdf`** — Legacy PDF removed; superseded by `docs/CHEATSHEET.md` and `docs/Architecture.md`.

---

## [0.2.2] - 2026-02-23

### Added

- **`docs/pycode_kg.pdf`** — Technical paper added to repository and linked from README.
- **`.claude/commands/release.md`** — New `/release` slash command for the release workflow.
- **`tests/test_index.py` — `test_semanticindex_open_table_existing`** — Regression test that exercises the "table already exists" branch of `_open_table`, ensuring the `list_tables().tables` API check is covered on every run.

### Changed

- **`src/pycode_kg/pycodekg.py`** — `DEFAULT_MODEL` reverted to `all-MiniLM-L6-v2` (384-dim); `jinaai/jina-embeddings-v3` caused GPU memory exhaustion on large repositories.
- **`src/pycode_kg/index.py`** — Removed `trust_remote_code=True` (not needed for MiniLM); embedding dimension fallback reverted to `384`.
- **`src/pycode_kg/app.py`** — `all-MiniLM-L6-v2` restored as the first (default) option in the embedding model selector.
- **`LICENSE`** — Switched from PolyForm Noncommercial 1.0.0 to Elastic License 2.0.
- **`README.md`** — Embedding model updated to `all-MiniLM-L6-v2` in Phase 2 description and CLI example; license badge and footer updated to Elastic 2.0; version badge updated to `0.2.2`; technical paper link added.
- **`docs/CHEATSHEET.md`** + **`.claude/skills/pycodekg/references/CHEATSHEET.md`** — Model in sample `graph_stats` output updated to `all-MiniLM-L6-v2`.
- **`release-notes.md`** — Added v0.2.2 section; jina references scrubbed from v0.2.1.
- **`.gitignore`** — Removed `*.pdf` exclusion so `docs/pycode_kg.pdf` is tracked.
- **`pyproject.toml`** + **`src/pycode_kg/__init__.py`** — Version bumped to `0.2.2`; lancedb dependency tightened to `>=0.29.0`; `einops` and `transformers` removed (were only required by jina v3).

---

## [0.2.1] - 2026-02-23

### Added

- **`src/pycode_kg/pycodekg.py` — `DEFAULT_MODEL` constant** — Sentence-transformer model name centralised in a single constant (`jinaai/jina-embeddings-v3`), overridable via the `PYCODEKG_MODEL` environment variable. Exported from the top-level `pycode_kg` package.
- **`src/pycode_kg/pycodekg.py` — data-flow edge kinds** — Four new edge relation types added to `EDGE_KINDS`: `READS`, `WRITES`, `ATTR_ACCESS`, `DEPENDS_ON`, extending the knowledge graph beyond structural edges.
- **`src/pycode_kg/pycodekg.py` — Pass 3 data-flow extraction** — `extract_repo()` now runs a third AST pass using `PyCodeKGVisitor` to emit data-flow edges (`READS`, `WRITES`, `ATTR_ACCESS`) alongside the existing structural and call-graph passes. New symbol/var nodes and edges are merged non-destructively.
- **`src/pycode_kg/visitor.py` — `visit_AsyncFunctionDef`** — Async functions now receive the same scope-tracking, parameter-seeding, and data-flow extraction treatment as synchronous functions.
- **`src/pycode_kg/visitor.py` — `_seed_params`** — All function/method parameters (positional, keyword-only, `*args`, `**kwargs`) are seeded into the local variable scope at function entry, preventing spurious `READS` edges for parameter names.
- **`tests/test_visitor.py`** — New test suite (158 lines) for `PyCodeKGVisitor`, covering scope management, assignment tracking, `READS`/`WRITES`/`ATTR_ACCESS` edge emission, and async function handling.
- **`pyproject.toml`** — Added `einops ^0.8.2` and `transformers >=4.44,<5.0` as runtime dependencies (required by `jinaai/jina-embeddings-v3`).

### Changed

- **Default embedding model** — Switched from `all-MiniLM-L6-v2` (384-dim) to `jinaai/jina-embeddings-v3` (1024-dim) across `index.py`, `kg.py`, `mcp_server.py`, and `app.py`. Fallback embedding dimension updated from 384 → 1024.
- **`src/pycode_kg/index.py` — `SentenceTransformerEmbedder`** — `trust_remote_code=True` passed to `SentenceTransformer` constructor to support models that ship custom pooling code (e.g. Jina v3).
- **`src/pycode_kg/visitor.py` — `_get_node_id`** — Now uses the project's canonical `kind:module:qualname` node-ID convention via `node_id()` from `pycodekg.py`, replacing a placeholder string identity.
- **`src/pycode_kg/visitor.py` — `_qualname`** — Simplified to use `current_scope[-1]` as the parent prefix, fixing spurious double-scoping.
- **`src/pycode_kg/pycodekg.py` — `SKIP_DIRS`** — Added `.pycodekg` to the set of directories excluded from AST traversal.
- **`src/pycode_kg/app.py`** — `jinaai/jina-embeddings-v3` added as the first (default) option in the embedding model selector.
- **`README.md`** — Version badge updated to `0.2.1`; Streamlit visualizer port corrected from `8501` to `8500`; Docker section and docker-related project structure entries removed.
- **`docs/Architecture.md`** — Docker Image section removed; Streamlit visualizer port corrected from `8501` to `8500`; Docker files removed from source layout listing.
- **`docs/deployment.md`** — Fly.io `internal_port` corrected from `8501` to `8500`.
- **`pyproject.toml`** + **`src/pycode_kg/__init__.py`** — Version bumped to `0.2.1`.
- **`tests/test_index.py`** — Updated assertion for `SentenceTransformerEmbedder` initialisation to expect `trust_remote_code=True`.

### Removed

- **`docker/Dockerfile`** + **`docker/docker-compose.yml`** + **`.dockerignore`** — Docker deployment infrastructure removed entirely.
- **`docs/docker.md`** — Docker setup reference removed.
- **`docs/pycode_kg.md`** + **`docs/pycode_kg.tex`** + **`docs/pycode_kg_medium.md`** — Legacy design documents and LaTeX source removed; architecture is covered by `docs/Architecture.md`.

---

## [0.2.0] - 2026-02-21

### Added

- **`src/pycode_kg/__main__.py`** — Subcommand dispatcher enabling `python -m pycode_kg <subcommand>` invocation without an activated venv. Maps `build-sqlite`, `build-lancedb`, `query`, `pack`, `viz`, and `mcp` to their respective `main()` entry points; rewrites `sys.argv` so each module's argparse sees the correct `prog` name in `--help` output.
- **`src/pycode_kg/mcp_server.py`** — MCP server exposing `graph_stats`, `query_codebase`, `pack_snippets`, and `get_node` tools for AI agent integration via the Model Context Protocol. `query_codebase` now accepts a `max_nodes` parameter (default 25) that caps the number of nodes returned, preventing unbounded result sets from flooding agent context windows.
- **`src/pycode_kg/graph.py`** — `CodeGraph`: OOP wrapper around `extract_repo()` providing a cached, chainable interface to pure AST extraction with no side effects.
- **`src/pycode_kg/store.py`** — `GraphStore`: SQLite persistence layer replacing the removed `pycodekg_sqlite.py`; exposes `write()`, `query_neighbors()`, and provenance-aware graph traversal via `ProvMeta`.
- **`src/pycode_kg/index.py`** — `SemanticIndex` + pluggable `Embedder` abstraction replacing `pycodekg_lancedb.py`; includes `SentenceTransformerEmbedder` and `SeedHit` result type for typed semantic search results.
- **`src/pycode_kg/kg.py`** — `PyCodeKG` top-level orchestrator owning the full pipeline (repo → `CodeGraph` → `GraphStore` → `SemanticIndex` → results); defines structured result types `BuildStats`, `QueryResult`, `Snippet`, and `SnippetPack`.
- **`tests/test_index.py`** — Comprehensive test suite (348 lines) covering `Embedder` ABC, `SentenceTransformerEmbedder` (fully mocked), `_build_index_text`, `_escape`, `_extract_distance`, and `SemanticIndex` build/search/cache integration tests using a lightweight `FakeEmbedder`.
- **`tests/test_graph.py`**, **`tests/test_kg.py`**, **`tests/test_store.py`** — Full unit test suites for the three new layered classes.
- **`.github/workflows/ci.yml`** — CI pipeline: ruff format/lint, mypy type-check, and pytest on every push and PR to `main`.
- **`.github/workflows/publish.yml`** — Release workflow: triggered on `v*` tags; runs tests, builds wheel + sdist via `poetry build`, and creates a GitHub Release with both artifacts attached. Distribution via GitHub Releases (not PyPI).
- **`.pre-commit-config.yaml`** — Pre-commit hooks: trailing-whitespace, end-of-file-fixer, YAML/TOML validation, merge-conflict detection, large-file guard, debug-statement detection, ruff lint+format, local mypy and pytest hooks.
- **`.mcp.json`** — Project-level MCP server configuration for Claude Code, wiring `copilot-memory`, `skills-copilot`, `task-copilot`, and `pycodekg` servers.
- **`CLAUDE.md`** — Project instructions for Claude Code with "Agent Identity" section, agent roster, session management, and project-specific rules.
- **`.claude/agents/`** — Thirteen specialized Claude agent configurations: `cco`, `cw`, `do`, `doc`, `kc`, `me`, `qa`, `sd`, `sec`, `ta`, `uid`, `uids`, `uxd`.
- **`.claude/commands/`** — Custom Claude command definitions: `changelog-commit`, `continue`, `protocol`, `setup-mcp`.
- **`docs/Architecture.md`** — Comprehensive architecture document covering design principles, data model, build pipeline, hybrid query model, ranking, snippet packing, call-site extraction, MCP layer, and deployment topology.
- **`docs/MCP.md`** — MCP server reference documentation covering tool signatures, usage examples, and client configuration.
- **`docs/deployment.md`** — Deployment guide covering local, Docker, and Claude Desktop/Code integration.
- **`docs/docker.md`** — Docker setup and usage guide.
- **`docs/logo.png`** — Project logo added to repository and displayed in README.
- **`docker/Dockerfile`** + **`docker/docker-compose.yml`** — Containerized deployment for the Streamlit visualizer app.
- **`.vscode/extensions.json`** — Recommended VSCode extensions for the project.

### Changed

- **`src/pycode_kg/kg.py`**, **`src/pycode_kg/mcp_server.py`** — `pack_snippets` defaults tightened: `max_lines` reduced from 160 → 60 and `max_nodes` from 50 → 15, keeping snippet packs concise and token-efficient by default.
- **`app.py` → `src/pycode_kg/app.py`** — Moved Streamlit visualizer into the package so it is bundled in the wheel and accessible after `pip install`. Major enhancements: interactive pyvis graph with gold-bordered seed nodes, rich tooltips, floating detail panel, tabbed UI (Graph / Query / Snippets). Default port changed from 8501 to 8500.
- **`scripts/install-skill.sh`** — Full rewrite into an AI integration layer installer. Replaced `PYCODEKG_BIN`/`_POETRY_RUN` with `PYTHON_BIN` detection (`.venv/bin/python` → `python3` on PATH → `pip install`). Build commands use `"${PYTHON_BIN}" -m pycode_kg`. MCP configs written with absolute python path and `-m pycode_kg mcp` args. Added `--providers` flag (`claude`, `kilo`, `copilot`, `cline`, `all`), `--dry-run`, and `--wipe` flags. `LANCEDB_DIR` unconditionally set to `.pycodekg/lancedb`; removed legacy path detection.
- **`.pycodekg/` unified artifact directory** — All generated files (SQLite graph and LanceDB vector index) now live under `.pycodekg/` (`graph.sqlite`, `lancedb/`). Updated across all CLI tools, the MCP server, `.mcp.json`, skills docs, command definitions, `.gitignore`, and all documentation.
- **CLI defaults (zero-config)** — `--repo`, `--db`, `--lancedb`, and `--repo-root` args on all CLI entry points are no longer required; they default to `.` / `.pycodekg/graph.sqlite` / `.pycodekg/lancedb`.
- **`__init__.py`** — Public API overhauled to expose `CodeGraph`, `GraphStore`, `SemanticIndex`, `PyCodeKG`, and all result types as top-level imports; low-level `Node`/`Edge` primitives retained under the locked v0 contract.
- **`tests/test_kg.py`** — Extended with 341 lines of new tests: `_compute_span`, `_read_lines`, `Snippet.to_dict()`, `QueryResult.print_summary()`, `SnippetPack.to_markdown()`, and `PyCodeKG` lazy-property and pipeline-method tests with mocked `SemanticIndex`.
- **`pyproject.toml`** — Development status upgraded from `3 - Alpha` to `4 - Beta`; added MCP and Docker-related dependencies.
- **`README.md`** — Completely rewritten with full project overview, MCP server documentation, Docker deployment, Claude Code integration guide, and `python -m pycode_kg` as the primary CLI invocation.
- **`docs/Architecture.md`**, **`docs/MCP.md`**, **`docs/deployment.md`** — All CLI examples and artifact references updated to `.pycodekg/` paths; MCP layer architecture and deployment topology expanded.
- **`.github/workflows/ci.yml`** — Simplified test matrix to Python 3.12 only; coverage upload unconditional.
- **`.vscode/mcp.json`** — Updated PyCodeKG MCP server args to use `.pycodekg/graph.sqlite` and `.pycodekg/lancedb`.
- **`tests/test_pycodekg_v0.py`** — Renamed to `tests/test_primitives.py` to reflect its scope.
- **`__version__`** — Bumped to `0.2.0`.

### Removed

- **`pycodekg_sqlite.py`** — Replaced by `src/pycode_kg/store.py` (`GraphStore`).
- **`pycodekg_lancedb.py`** — Replaced by `src/pycode_kg/index.py` (`SemanticIndex`).
- **`.streamlit/config.toml`** — Streamlit server configuration no longer bundled; app is part of the installed package.
- **`pyproject.old.toml`** — Stale backup removed.
- **`docs/pycode_kg.synctex.gz`** — Generated LaTeX artifact removed from version control.

### Fixed

- **`src/pycode_kg/index.py`** — Fixed LanceDB table-existence check: replaced deprecated `db.table_names()` with `db.list_tables().tables`; added fallback (`or 384`) for `get_sentence_embedding_dimension()` which can return `None`.
- **`src/pycode_kg/app.py`** — vis-network 9.x+ renders string `title` values as plain text; added `fixHtmlTitles()` to replace HTML string titles with DOM elements so rich tooltips render correctly.
- **`src/pycode_kg/pycodekg.py`** — Tightened `enclosing_def`/`owner_id` type annotations; simplified `dst_id` assignment.
- **`src/pycode_kg/kg.py`** — Replaced `file_cache.get()` + re-assign pattern with `if mp not in file_cache` for correct cache population.

---

## [0.1.0] - 2026-02-21

Initial release. See [release notes](release-notes.md) for full details.
