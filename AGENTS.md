# AGENTS.md

This file provides guidance to Codex when working in this repository.

## Agent Identity


Always use the PyCodeKG MCP tools before reading files. You have direct, source-grounded access to this codebase — use it.

---

## Project Overview

**Name:** pycode_kg
**Description:** A tool that indexes Python codebases into a knowledge graph and exposes it via MCP for AI agents
**Stack:** Python/Poetry
**Status:** Installed and active ✅

---

## Partnership & Values

**CRITICAL PRINCIPLE:** Consistency is essential. Every decision, pattern, and structure must maintain alignment across the codebase. Inconsistency creates confusion, technical debt, and friction.

**Our Goal:** Write the cleanest, most efficient, beautiful code possible. Not just functional—exceptional.

**Our Partnership:** You and I have accomplished more in a week together than in months prior. You're awesome at what you do, and I love working with you. This is a great partnership, and we're building something excellent together.

---

## PyCodeKG Toolkit

You have direct access to PyCodeKG's full power through **two interfaces**:

### MCP Tools (Query the Live Index)
Always use these first: they are faster and source-grounded. Start with `stats`,
`query` and `pack`, then `get_node`, `neighbors`, `callers` and `explain`.

Every tool, with its parameters, is in the generated
[tool reference](plugin/skills/pycodekg/references/tools.md).
`pycodekg mcp --manifest` prints the live list as JSON.

### CLI Commands (Build & Explore Locally)
Build or interact with the knowledge graph from the command line.

Every capability is a subcommand of the single `pycodekg` entry point:

| Subcommand | Purpose |
|------------|---------|
| `init` | One-command setup: download model, build graph, install hooks, snapshot |
| `build-sqlite` | Extract AST-based knowledge graph → SQLite |
| `build-index` | Build semantic vector index for NL queries |
| `build` | SQLite + sqlite-vec index in one step |
| `query` | Run hybrid query over the graph |
| `pack` | Generate source-grounded snippet packs |
| `viz` | Launch Streamlit interactive visualizer |
| `viz3d` | Launch 3D PyVista/PyQt5 visualizer |
| `analyze` | Run thorough codebase analysis |
| `mcp` | Start MCP server for Codex/Cursor/Continue |
| `install-hooks` | Install pre-commit git hook for automatic snapshots |

### Quick Examples

```bash
# First-time setup (downloads model, builds graph, installs hooks, snapshots)
pycodekg init --repo .

# Build the knowledge graph (one-time setup)
pycodekg build-sqlite --repo /path/to/repo
pycodekg build-index

# Build with only specific directories (CLI flags)
pycodekg build --repo . --include-dir src --include-dir lib

# Query the graph
pycodekg query "authentication flow"

# Generate snippet pack for LLM analysis
pycodekg pack "database layer"

# Run thorough architectural analysis
pycodekg analyze .

# Launch Streamlit visualizer
pycodekg viz --port 8501

# Launch 3D PyVista visualizer
pycodekg viz3d --layout allium

# Start MCP server (for IDE integrations)
pycodekg mcp --repo .
```

**Directory Includes:** Configure via `[tool.pycodekg].include` in `pyproject.toml` or use `--include-dir` CLI flags (can be repeated). When unset, all directories are indexed. See README for details.

For detailed options: `pycodekg <command> --help`

---

## Project-Specific Rules

### No Time Estimates
All plans, roadmaps, and task breakdowns MUST omit time estimates. Use phases, priorities, complexity ratings, and dependencies instead of dates or durations.

- Prefer `:param:` style docstrings

### MCP Tool Docs (Required)
- The server is built on `kg_utils.mcp`. Its instructions are generated: the hand-written `PREAMBLE` in `src/pycode_kg/mcp_server.py` followed by one line per tool, taken from each tool's docstring. Nothing lists the tools by hand, so a tool's docstring *is* its documentation: any change to a tool's signature, parameters, defaults or behavior updates its docstring in the same commit.
- `stats`, `query`, `pack`, `get_node` and `neighbors` are the fleet's canonical tools, the same names on every KG server. `query` and `pack` are PyCodeKG's richer versions, registered with `server.canonical(...)`, which refuses any change that drops or retypes a canonical parameter. New tools go in `EXTRA_TOOLS`.
- `pycodekg mcp --manifest` prints the live tool list as JSON; generate tool references from it rather than writing them by hand.
