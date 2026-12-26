> **Analysis Report Metadata**
> - **Generated:** 2026-12-26T19:26:05Z
> - **Version:** pycode-kg 0.33.0
> - **Commit:** eae886e (claude/project-thread-h1y8o7)
> - **Index freshness:** [OK] working tree clean
> - **Platform:** Linux 6.18.44-fc-v5705 | x86_64 (x86_64) | vm | Python 3.12.3
> - **Graph:** 7122 nodes · 5728 edges (422 meaningful)
> - **Included directories:** src
> - **Excluded directories:** none
> - **Elapsed time:** 6s

# pycode_kg Analysis

**Generated:** 2026-12-26 19:26:05 UTC

---

## Executive Summary

This report provides a comprehensive architectural analysis of the **pycode_kg** repository using PyCodeKG's knowledge graph. The analysis covers complexity hotspots, module coupling, key call chains, and code quality signals to guide refactoring and architecture decisions.

| Overall Quality | Grade | Score |
| :--- | :--- | :--- |
| [B] **Good** | **B** | 82.2 / 100 |

Score components:

| Component | Points | Max | Basis |
| :--- | ---: | ---: | :--- |
| Docstring coverage | 40.0 | 40 | 94.3% documented (full marks at 90%) |
| Dead code | 7.2 | 25 | 13 candidates / 365 definitions scanned (3.6%; zero points at 5%) |
| High fan-out | 20.0 | 20 | 0 orchestrator(s); −4 pts each |
| Circular dependencies | 15.0 | 15 | 0 cycle(s); −5 pts each |

---

## Baseline Metrics

| Metric | Value |
| :--- | :--- |
| **Total Nodes** | 7122 |
| **Total Edges** | 5728 |
| **Modules** | 57 (of 57 total) |
| **Functions** | 179 |
| **Classes** | 33 |
| **Methods** | 153 |

### Edge Distribution

| Relationship Type | Count |
| :--- | ---: |
| CALLS | 2447 |
| CONTAINS | 365 |
| IMPORTS | 531 |
| ATTR_ACCESS | 2248 |
| INHERITS | 11 |

_Excludes 126 `RESOLVES_TO` edges: internal symbol-stub resolutions, not relationships between two pieces of code. This table therefore does not sum to Total Edges._

---

## Fan-In Ranking

Most-called functions and methods — potential bottlenecks or core functionality.  Classes are omitted: instantiation counts are not architectural fan-in.

| # | Kind | Function | Module | Callers |
| ---: | :--- | :--- | ---: | :--- |
| 1 | function | `compute_coderank()` | src/pycode_kg/ranking/coderank.py | **7** |
| 2 | method | `to_markdown()` | src/pycode_kg/pycodekg_thorough_analysis.py | **6** |
| 3 | method | `_add_edge()` | src/pycode_kg/visitor.py | **5** |
| 4 | method | `_get_node_id()` | src/pycode_kg/visitor.py | **5** |
| 5 | method | `_add_var_edge()` | src/pycode_kg/visitor.py | **5** |
| 6 | function | `_snapshots()` | src/pycode_kg/mcp_server.py | **4** |
| 7 | method | `_h2()` | src/pycode_kg/viz3d.py | **4** |
| 8 | method | `_extract_reads()` | src/pycode_kg/visitor.py | **4** |
| 9 | method | `_get_package_root()` | src/pycode_kg/pycodekg_thorough_analysis.py | **4** |
| 10 | function | `_run_pipeline()` | src/pycode_kg/cli/cmd_build_full.py | **3** |
| 11 | function | `load_snapshots_timeline()` | src/pycode_kg/viz3d_timeline.py | **3** |
| 12 | method | `nodes()` | src/pycode_kg/graph.py | **3** |
| 13 | method | `reset_actor_appearances()` | src/pycode_kg/viz3d.py | **3** |
| 14 | method | `update_status_display()` | src/pycode_kg/viz3d.py | **3** |

**Insight:** Functions with high fan-in are either core APIs or bottlenecks. Review these for:

- Thread safety and performance
- Clear documentation and contracts
- Potential for breaking changes

---

## High Fan-Out Functions (Orchestrators)

Functions that call many others may indicate complex orchestration logic or poor separation of concerns.  Only repo-internal callees are counted — stdlib and third-party calls are not orchestration.

No extreme high fan-out functions detected. Well-balanced architecture.

---

## Module Architecture

Top modules by dependency coupling and cohesion (showing 10 of 57 with activity).
Cohesion = incoming / (incoming + outgoing + 1); higher = more internally focused.  Modules with no in-repo callers are externally driven (MCP router, CLI, GUI event loop) — their 0.00 cohesion is expected, not a coupling problem.

| Module | Functions | Classes | Incoming | Outgoing | Cohesion | Note |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| `src/pycode_kg/viz3d.py` | 9 | 3 | 0 | 1 | 0.00 | externally driven |
| `src/pycode_kg/pycodekg_thorough_analysis.py` | 17 | 4 | 4 | 3 | 0.50 |  |
| `src/pycode_kg/mcp_server.py` | 23 | 0 | 0 | 3 | 0.00 | externally driven |
| `src/pycode_kg/visitor.py` | 1 | 1 | 1 | 1 | 0.33 |  |
| `src/pycode_kg/architecture.py` | 0 | 4 | 1 | 0 | 0.50 |  |
| `src/pycode_kg/app.py` | 14 | 0 | 0 | 2 | 0.00 | externally driven |
| `src/pycode_kg/analysis/centrality.py` | 1 | 5 | 3 | 0 | 0.75 |  |
| `src/pycode_kg/kg.py` | 0 | 1 | 6 | 6 | 0.46 |  |
| `src/pycode_kg/ranking/coderank.py` | 12 | 1 | 1 | 0 | 0.50 |  |
| `src/pycode_kg/pycodekg.py` | 8 | 2 | 3 | 2 | 0.50 |  |

---

## Key Call Chains

Deepest call chains in the codebase.

**Chain 1** (depth: 4)

```
pycodekg_thorough_analysis.py:_write_report → pycodekg_thorough_analysis.py:to_markdown → report.py:render_markdown → report.py:_bar
```

**Chain 2** (depth: 3)

```
visitor.py:_add_var_edge → visitor.py:_get_node_id → utils.py:node_id
```

---

## Public API Surface

Definitions re-exported from an `__init__.py` or otherwise reachable as public entry points, ranked by fan-in.  Top 10 of 31 shown.

| Name | Module | Fan-In | Kind |
| :--- | :--- | ---: | :--- |
| `SnapshotManager` | src/pycode_kg/snapshots.py | 9 | class |
| `PyCodeKG` | src/pycode_kg/kg.py | 8 | class |
| `StructuralImportanceRanker` | src/pycode_kg/analysis/centrality.py | 7 | class |
| `compute_coderank()` | src/pycode_kg/ranking/coderank.py | 7 | function |
| `build_graph_html()` | src/pycode_kg/graph_html.py | 5 | function |
| `aggregate_module_scores()` | src/pycode_kg/analysis/centrality.py | 4 | function |
| `FunctionMetrics` | src/pycode_kg/pycodekg_thorough_analysis.py | 4 | class |
| `PyCodeKGExtractor` | src/pycode_kg/module/extractor.py | 3 | class |
| `load_snapshots_timeline()` | src/pycode_kg/viz3d_timeline.py | 3 | function |
| `CentralityRecord` | src/pycode_kg/analysis/centrality.py | 2 | class |

---

## Docstring Coverage

Docstring coverage directly determines semantic retrieval quality. Nodes without docstrings embed only structured identifiers (`KIND/NAME/QUALNAME/MODULE`), where keyword search is as effective as vector embeddings. The semantic model earns its value only when a docstring is present.

| Kind | Documented | Total | Coverage |
| :--- | ---: | ---: | :--- |
| `function` | 164 | 179 | [OK] 91.6% |
| `method` | 146 | 153 | [OK] 95.4% |
| `class` | 31 | 33 | [OK] 93.9% |
| `module` | 57 | 57 | [OK] 100.0% |
| **total** | **398** | **422** | **[OK] 94.3%** |

---

## Structural Importance Ranking (SIR)

Weighted PageRank aggregated by module — reveals architectural spine. Cross-module edges boosted 1.5×; private symbols penalized 0.85×. Node-level detail: `pycodekg centrality --top 25`

| Rank | Score | Members | Module |
| ---: | ---: | ---: | :--- |
| 1 | 0.110355 | 57 | `src/pycode_kg/viz3d.py` |
| 2 | 0.092198 | 54 | `src/pycode_kg/pycodekg_thorough_analysis.py` |
| 3 | 0.064255 | 11 | `src/pycode_kg/pycodekg.py` |
| 4 | 0.050702 | 14 | `src/pycode_kg/analysis/centrality.py` |
| 5 | 0.048547 | 11 | `src/pycode_kg/snapshots.py` |
| 6 | 0.046477 | 24 | `src/pycode_kg/mcp_server.py` |
| 7 | 0.040415 | 20 | `src/pycode_kg/visitor.py` |
| 8 | 0.037248 | 18 | `src/pycode_kg/architecture.py` |
| 9 | 0.034011 | 4 | `src/pycode_kg/graph_html.py` |
| 10 | 0.032206 | 14 | `src/pycode_kg/kg.py` |
| 11 | 0.032127 | 14 | `src/pycode_kg/ranking/coderank.py` |
| 12 | 0.031635 | 10 | `src/pycode_kg/lexical.py` |
| 13 | 0.031108 | 9 | `src/pycode_kg/graph.py` |
| 14 | 0.023165 | 15 | `src/pycode_kg/app.py` |
| 15 | 0.021732 | 3 | `src/pycode_kg/ranking/cli_rank.py` |

---

## Code Quality Issues

- [WARN] 13 dead-code candidates found (`pycodekg_thorough_analysis.py:_analyze_inheritance`, `pycodekg_thorough_analysis.py:_generate_insights`, `pycodekg_thorough_analysis.py:_analyze_concerns`, `pycodekg_thorough_analysis.py:_analyze_fan_in`, `pycodekg_thorough_analysis.py:_analyze_critical_paths`, `pycodekg_thorough_analysis.py:_identify_public_apis`, `pycodekg_thorough_analysis.py:_compute_coderank`, `pycodekg_thorough_analysis.py:_analyze_fan_out` and 5 more) -- no callers in code or tests; verify against downstream consumers, then remove or archive
- [INFO] 7 definitions are unused in production code but exercised by tests -- likely public API for downstream packages; not counted against the quality grade
- [WARN] `viz3d.py` has 56 functions/methods/classes -- consider splitting into focused submodules
- [WARN] `pycodekg_thorough_analysis.py` has 53 functions/methods/classes -- consider splitting into focused submodules

---

## Architectural Strengths

- Well-structured with 15 core functions identified
- No god objects or god functions detected
- Good docstring coverage: 94.3% of functions/methods/classes/modules documented

---

## Recommendations

### Immediate Actions
1. **Triage dead-code candidates** — `_analyze_inheritance`, `_generate_insights`, `_analyze_concerns`, `_analyze_fan_in`, `_analyze_critical_paths` (and 8 more) have zero callers in code and tests; confirm no downstream package consumes them, then remove

### Medium-term Refactoring
1. **Harden high fan-in functions** — `compute_coderank`, `to_markdown`, `_add_edge` are widely depended upon; review for thread safety, clear contracts, and stable interfaces
2. **Reduce module coupling** — consider splitting tightly coupled modules or introducing interface boundaries
3. **Add tests for key call chains** — the identified call chains represent well-traveled execution paths that benefit most from regression coverage

### Long-term Architecture
1. **Version and stabilize the public API** — document breaking-change policies for `SnapshotManager`, `PyCodeKG`, `StructuralImportanceRanker`
2. **Enforce layer boundaries** — add linting or CI checks to prevent unexpected cross-module dependencies as the codebase grows
3. **Monitor hot paths** — instrument the high fan-in functions identified here to catch performance regressions early

---

## Inheritance Hierarchy

**11** INHERITS edges across **11** classes. Max depth: **1**.

| Class | Module | Depth | Parents | Children |
| :--- | :--- | ---: | ---: | ---: |
| `PyCodeKG` | src/pycode_kg/kg.py | 1 | 1 | 0 |
| `FunnelLayout` | src/pycode_kg/layout3d.py | 0 | 1 | 0 |
| `KGModule` | src/pycode_kg/module/base.py | 0 | 1 | 1 |
| `PyCodeKGExtractor` | src/pycode_kg/module/extractor.py | 0 | 1 | 0 |
| `CodeTreeLayout` | src/pycode_kg/scene3d.py | 0 | 1 | 0 |
| `SnapshotManager` | src/pycode_kg/snapshots.py | 0 | 1 | 0 |
| `CodeStore` | src/pycode_kg/store.py | 0 | 1 | 0 |
| `PyCodeKGVisitor` | src/pycode_kg/visitor.py | 0 | 1 | 0 |
| `DocstringPopup` | src/pycode_kg/viz3d.py | 0 | 1 | 0 |
| `KGVisualizer` | src/pycode_kg/viz3d.py | 0 | 1 | 0 |
| `MainWindow` | src/pycode_kg/viz3d.py | 0 | 1 | 0 |

---

## Snapshot History

Recent snapshots in reverse chronological order. Δ columns show change vs. the immediately preceding snapshot.  2 unchanged snapshot(s) elided.

| # | Timestamp | Branch | Version | Nodes | Edges | Coverage | Δ Nodes | Δ Edges | Δ Coverage |
| ---: | :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 2026-12-19 20:32:43 | release/0.32.0 | 0.32.0 | 6892 | 5557 | 94.6% (382/404) | +0 | +0 | +0.0% |
| 2 | 2026-12-10 17:27:56 | main | 0.31.0 | 6892 | 5557 | 94.6% (382/404) | +1 | +1 | +0.0% |
| 3 | 2026-11-25 00:09:30 | main | 0.30.0 | 6891 | 5556 | 94.6% (382/404) | +3 | +4 | +0.0% |
| 6 | 2026-11-01 05:10:53 | main | 0.29.1 | 6888 | 5552 | 94.6% (382/404) | +1 | -789 | +0.0% |
| 7 | 2026-10-26 04:00:08 | feat/mcp-server-base | 0.29.0 | 6887 | 6341 | 94.6% (382/404) | -56 | -87 | -0.5% |
| 8 | 2026-10-15 12:53:46 | main | 0.28.2 | 6943 | 6428 | 95.1% (387/407) | +19 | +16 | +0.0% |
| 9 | 2026-09-24 01:19:57 | main | 0.28.1 | 6924 | 6412 | 95.1% (386/406) | +14 | +12 | +0.0% |
| 10 | 2026-09-21 00:09:46 | main | 0.28.0 | 6910 | 6400 | 95.1% (386/406) | +6 | +5 | +0.0% |

---

## Orphaned Code

13 definitions have no callers in code or tests (dead-code candidates).  Framework-dispatched entry points — dunder/protocol methods, properties, Click commands, MCP tools, `ast.NodeVisitor` dispatch, SDK protocol overrides, console scripts, `__main__` guards — are already excluded.

| Name | Kind | Module | Lines |
| :--- | :--- | :--- | ---: |
| `_analyze_inheritance()` | method | src/pycode_kg/pycodekg_thorough_analysis.py | 161 |
| `_generate_insights()` | method | src/pycode_kg/pycodekg_thorough_analysis.py | 156 |
| `_analyze_concerns()` | method | src/pycode_kg/pycodekg_thorough_analysis.py | 129 |
| `_analyze_fan_in()` | method | src/pycode_kg/pycodekg_thorough_analysis.py | 107 |
| `_analyze_critical_paths()` | method | src/pycode_kg/pycodekg_thorough_analysis.py | 98 |
| `_identify_public_apis()` | method | src/pycode_kg/pycodekg_thorough_analysis.py | 75 |
| `_compute_coderank()` | method | src/pycode_kg/pycodekg_thorough_analysis.py | 67 |
| `_analyze_fan_out()` | method | src/pycode_kg/pycodekg_thorough_analysis.py | 57 |
| `_analyze_docstring_coverage()` | method | src/pycode_kg/pycodekg_thorough_analysis.py | 53 |
| `_detect_patterns()` | method | src/pycode_kg/pycodekg_thorough_analysis.py | 39 |
| `_analyze_centrality()` | method | src/pycode_kg/pycodekg_thorough_analysis.py | 33 |
| `_analyze_snapshots()` | method | src/pycode_kg/pycodekg_thorough_analysis.py | 17 |
| `_analyze_baseline()` | method | src/pycode_kg/pycodekg_thorough_analysis.py | 15 |

7 further definitions are unused in production code but exercised by tests — likely public API consumed by downstream packages.  Not counted against the quality grade; review for intentional export.

| Name | Kind | Module | Lines |
| :--- | :--- | :--- | ---: |
| `_analyze_dependencies()` | method | src/pycode_kg/pycodekg_thorough_analysis.py | 115 |
| `_analyze_module_coupling()` | method | src/pycode_kg/pycodekg_thorough_analysis.py | 80 |
| `compute()` | method | src/pycode_kg/analysis/centrality.py | 25 |
| `with_alpha()` | function | src/pycode_kg/theme.py | 20 |
| `rel_color()` | function | src/pycode_kg/theme.py | 8 |
| `color_for()` | function | src/pycode_kg/theme.py | 6 |
| `shape_for()` | function | src/pycode_kg/theme.py | 6 |

19 further methods override a base class outside the indexed graph — the caller may live in that dependency, so these cannot be judged dead or alive.  Not counted against the quality grade.  Top 15 of 19 by size shown.

| Name | Kind | Module | Lines |
| :--- | :--- | :--- | ---: |
| `on_pick()` | method | src/pycode_kg/viz3d.py | 70 |
| `cast_to_looking_glass()` | method | src/pycode_kg/viz3d.py | 68 |
| `save_current_view()` | method | src/pycode_kg/viz3d.py | 23 |
| `visualize()` | method | src/pycode_kg/viz3d.py | 20 |
| `show_selected_docstring()` | method | src/pycode_kg/viz3d.py | 19 |
| `_domain_metrics()` | method | src/pycode_kg/snapshots.py | 14 |
| `_compute_delta_from_metrics()` | method | src/pycode_kg/snapshots.py | 13 |
| `reset_settings()` | method | src/pycode_kg/viz3d.py | 10 |
| `_on_centrality_changed()` | method | src/pycode_kg/viz3d.py | 9 |
| `run()` | method | src/pycode_kg/viz3d.py | 9 |
| `closeEvent()` | method | src/pycode_kg/viz3d.py | 8 |
| `update_db_path()` | method | src/pycode_kg/viz3d.py | 6 |
| `reset_picking_state()` | method | src/pycode_kg/viz3d.py | 5 |
| `closeEvent()` | method | src/pycode_kg/viz3d.py | 4 |
| `update_module_selector()` | method | src/pycode_kg/viz3d.py | 4 |

---

## CodeRank — Global Structural Importance

Weighted PageRank over CALLS + IMPORTS + INHERITS edges (test paths excluded). Scores are normalized to sum to 1.0. This ranking seeds fan-in discovery and the concern queries below.  Top 20 of 25 shown.

| Rank | Score | Kind | Name | Module |
| ---: | ---: | :--- | :--- | :--- |
| 1 | 0.000507 | method | `CodeGraph.extract()` | src/pycode_kg/graph.py |
| 2 | 0.000453 | function | `expr_to_name()` | src/pycode_kg/pycodekg.py |
| 3 | 0.000362 | function | `_load_dir_list()` | src/pycode_kg/config.py |
| 4 | 0.000316 | method | `PyCodeKGVisitor._get_node_id()` | src/pycode_kg/visitor.py |
| 5 | 0.000316 | method | `PyCodeKGVisitor._add_edge()` | src/pycode_kg/visitor.py |
| 6 | 0.000299 | function | `_own_scope_nodes()` | src/pycode_kg/pycodekg.py |
| 7 | 0.000286 | function | `_run_pipeline()` | src/pycode_kg/cli/cmd_build_full.py |
| 8 | 0.000279 | function | `_format_table()` | src/pycode_kg/cli/cmd_centrality.py |
| 9 | 0.000257 | method | `PyCodeKGVisitor._add_var_edge()` | src/pycode_kg/visitor.py |
| 10 | 0.000253 | function | `_load_store()` | src/pycode_kg/app.py |
| 11 | 0.000248 | method | `PyCodeKG._seeding()` | src/pycode_kg/kg.py |
| 12 | 0.000248 | method | `SnapshotManager._collect_module_node_counts()` | src/pycode_kg/snapshots.py |
| 13 | 0.000245 | function | `load_snapshots_timeline()` | src/pycode_kg/viz3d_timeline.py |
| 14 | 0.000242 | function | `_annotation_class_name()` | src/pycode_kg/pycodekg.py |
| 15 | 0.000233 | function | `_snapshots()` | src/pycode_kg/mcp_server.py |
| 16 | 0.000232 | method | `PyCodeKG.store()` | src/pycode_kg/kg.py |
| 17 | 0.000231 | method | `MainWindow._h2()` | src/pycode_kg/viz3d.py |
| 18 | 0.000229 | method | `PyCodeKGVisitor._extract_reads()` | src/pycode_kg/visitor.py |
| 19 | 0.000223 | function | `_remove_highlight_actors()` | src/pycode_kg/viz3d.py |
| 20 | 0.000221 | method | `KGVisualizer._load_scores()` | src/pycode_kg/viz3d.py |

---

## Concern-Based Hybrid Ranking

Top structurally-dominant nodes per architectural concern (0.60 × semantic + 0.25 × CodeRank + 0.15 × graph proximity).

### Configuration Loading Initialization Setup

| Rank | Score | Kind | Name | Module |
| ---: | ---: | :--- | :--- | :--- |
| 1 | 0.7528 | function | `_load_kg()` | src/pycode_kg/app.py |
| 2 | 0.7521 | function | `_init_state()` | src/pycode_kg/app.py |
| 3 | 0.7461 | method | `PyCodeKGExtractor.__init__()` | src/pycode_kg/module/extractor.py |
| 4 | 0.7396 | method | `MainWindow.__init__()` | src/pycode_kg/viz3d.py |
| 5 | 0.739 | method | `StructuralImportanceRanker.__init__()` | src/pycode_kg/analysis/centrality.py |

### Data Persistence Storage Database

| Rank | Score | Kind | Name | Module |
| ---: | ---: | :--- | :--- | :--- |
| 1 | 0.7742 | function | `_load_store()` | src/pycode_kg/app.py |
| 2 | 0.7401 | method | `PyCodeKG.store()` | src/pycode_kg/kg.py |
| 3 | 0.7328 | function | `_get_store()` | src/pycode_kg/app.py |
| 4 | 0.7306 | method | `ArchitectureAnalyzer.__init__()` | src/pycode_kg/architecture.py |
| 5 | 0.7256 | function | `_load_kg()` | src/pycode_kg/app.py |

### Query Search Retrieval Semantic

| Rank | Score | Kind | Name | Module |
| ---: | ---: | :--- | :--- | :--- |
| 1 | 0.75 | function | `query()` | src/pycode_kg/cli/cmd_query.py |
| 2 | 0.7478 | function | `query_ranked()` | src/pycode_kg/mcp_server.py |
| 3 | 0.7473 | function | `query()` | src/pycode_kg/mcp_server.py |
| 4 | 0.746 | function | `search_lexical()` | src/pycode_kg/lexical.py |
| 5 | 0.7373 | method | `ChannelIndex.search()` | src/pycode_kg/lexical.py |

### Graph Traversal Node Edge

| Rank | Score | Kind | Name | Module |
| ---: | ---: | :--- | :--- | :--- |
| 1 | 0.7631 | method | `PyCodeKGVisitor._add_edge()` | src/pycode_kg/visitor.py |
| 2 | 0.75 | method | `CodeStore.expand()` | src/pycode_kg/store.py |
| 3 | 0.7346 | method | `CodeGraph.edges()` | src/pycode_kg/graph.py |
| 4 | 0.7292 | function | `induce_query_subgraph()` | src/pycode_kg/ranking/coderank.py |
| 5 | 0.7236 | function | `compute_seed_proximity()` | src/pycode_kg/ranking/coderank.py |

---

*Report generated by PyCodeKG Thorough Analysis Tool — analysis completed in 6.6s*
