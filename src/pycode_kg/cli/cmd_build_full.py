"""
cmd_build_full.py

Click subcommand for building the full PyCodeKG pipeline in one step:

    build   - repo -> AST -> graph store -> vector index (full pipeline, always wipes)
    update  - repo -> AST -> graph store -> vector index (incremental upsert, no wipe)

Author: Eric G. Suchanek, PhD

License: Elastic 2.0
"""

from __future__ import annotations

import time
from pathlib import Path

import click
from kg_utils.semantic import META_COLUMNS
from kg_utils.vector_backend import SqliteVecBackend

from pycode_kg.cli.main import cli
from pycode_kg.cli.options import (
    exclude_option,
    include_option,
    model_option,
    repo_option,
)
from pycode_kg.config import load_exclude_dirs, load_include_dirs
from pycode_kg.index import (
    SemanticIndex,
    SentenceTransformerEmbedder,
    suppress_ingestion_logging,
)
from pycode_kg.lexical import build_lexical_index
from pycode_kg.module.extractor import EdgeSpec, NodeSpec, PyCodeKGExtractor
from pycode_kg.resolution import resolve_symbols_pruned
from pycode_kg.store import GraphStore


def _banner(repo_root: Path, label: str) -> None:
    """Print the build header banner."""
    click.echo()
    click.echo(f"  PyCodeKG  {label}")
    click.echo("  repo - AST - graph store - vector index")
    click.echo(f"  repo  {repo_root}")
    click.echo()


def _step_result(n: int, label: str, pairs: list[tuple[str, str]], elapsed: float) -> None:
    """Print a single-line step result after the step completes."""
    kv = "  ".join(f"{k}={v}" for k, v in pairs)
    click.echo(f"  Step {n}  {label}  {kv}  ({elapsed:.1f}s)")


def _done(elapsed: float) -> None:
    """Print a compact build-complete summary."""
    click.echo()
    click.echo(f"  done  ({elapsed:.1f}s)")
    click.echo()


def _common_options(fn):
    """Shared Click options for build and update commands."""
    fn = repo_option(fn)
    fn = click.option(
        "--db",
        default=None,
        type=click.Path(),
        show_default=False,
        help="SQLite database path (default: <repo>/.pycodekg/graph.sqlite).",
    )(fn)
    fn = click.option(
        "--vectors",
        default=None,
        type=click.Path(),
        show_default=False,
        help="sqlite-vec store path (default: <repo>/.pycodekg/vectors.sqlite).",
    )(fn)
    fn = model_option(fn)
    fn = click.option("-v", "--verbose", is_flag=True, help="Show embedder progress output.")(fn)
    fn = click.option(
        "--kinds",
        default="module,class,function,method",
        show_default=True,
        help="Comma-separated node kinds to index.",
    )(fn)
    fn = click.option(
        "--batch",
        type=int,
        default=256,
        show_default=True,
        help="Embedding batch size.",
    )(fn)
    fn = include_option(fn)
    fn = exclude_option(fn)
    return fn


def _run_pipeline(
    repo: str,
    db: str | None,
    vectors: str | None,
    model: str,
    verbose: bool,
    kinds: str,
    batch: int,
    include_dir: tuple[str, ...],
    exclude_dir: tuple[str, ...],
    *,
    wipe: bool,
    label: str,
) -> None:
    """Execute the full build pipeline (shared by build and update)."""
    repo_root = Path(repo).resolve()
    db_path = Path(db) if db else repo_root / ".pycodekg" / "graph.sqlite"
    vectors_path = Path(vectors) if vectors else repo_root / ".pycodekg" / "vectors.sqlite"

    include = load_include_dirs(repo_root) | set(include_dir)
    exclude = load_exclude_dirs(repo_root) | set(exclude_dir)

    _banner(repo_root, label)
    t_total = time.monotonic()

    # Step 1: Build graph store
    t1 = time.monotonic()
    extractor = PyCodeKGExtractor(
        repo_root,
        include=include if include else None,
        exclude=exclude if exclude else None,
    )
    node_specs: list[NodeSpec] = []
    edge_specs: list[EdgeSpec] = []
    for item in extractor.extract():
        if isinstance(item, NodeSpec):
            node_specs.append(item)
        else:
            edge_specs.append(item)

    store = GraphStore(db_path)
    store.write(node_specs, edge_specs, wipe=wipe)
    resolved = resolve_symbols_pruned(store)
    build_lexical_index(store, repo_root)
    # Hash each source file so pack() omits snippets from files edited since
    # this build (kg_utils 0.32.0, sweep item 97).
    store.record_sources(repo_root)
    store.close()

    _step_result(
        1,
        "graph store",
        [
            ("nodes", str(len(node_specs))),
            ("edges", str(len(edge_specs))),
            ("resolved", str(resolved)),
        ],
        elapsed=time.monotonic() - t1,
    )

    # Step 2: Build vector index
    if not verbose:
        suppress_ingestion_logging()

    t2 = time.monotonic()
    kinds_tuple = tuple(k.strip() for k in kinds.split(",") if k.strip())
    embedder = SentenceTransformerEmbedder(model)

    store = GraphStore(db_path)
    backend = SqliteVecBackend(vectors_path, dim=embedder.dim, meta_columns=META_COLUMNS)
    idx = SemanticIndex(
        vectors_path.parent,
        embedder=embedder,
        index_kinds=kinds_tuple,
        backend=backend,
    )
    stats = idx.build(store, wipe=wipe, batch_size=batch, quiet=not verbose)
    store.close()

    _step_result(
        2,
        "vector index",
        [
            ("indexed", str(stats["indexed_rows"])),
            ("model", Path(model).name),
        ],
        elapsed=time.monotonic() - t2,
    )

    _done(elapsed=time.monotonic() - t_total)


@cli.command("build")
@_common_options
def build(
    repo: str,
    db: str | None,
    vectors: str | None,
    model: str,
    verbose: bool,
    kinds: str,
    batch: int,
    include_dir: tuple[str, ...],
    exclude_dir: tuple[str, ...],
) -> None:
    """Build knowledge graph from scratch: wipes existing data, then extracts AST -> graph store -> vector index."""
    _run_pipeline(
        repo,
        db,
        vectors,
        model,
        verbose,
        kinds,
        batch,
        include_dir,
        exclude_dir,
        wipe=True,
        label="Full Build",
    )


@cli.command("update")
@_common_options
def update(
    repo: str,
    db: str | None,
    vectors: str | None,
    model: str,
    verbose: bool,
    kinds: str,
    batch: int,
    include_dir: tuple[str, ...],
    exclude_dir: tuple[str, ...],
) -> None:
    """Update knowledge graph incrementally: upserts changes without wiping existing data."""
    _run_pipeline(
        repo,
        db,
        vectors,
        model,
        verbose,
        kinds,
        batch,
        include_dir,
        exclude_dir,
        wipe=False,
        label="Update",
    )
