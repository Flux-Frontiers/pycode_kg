"""
cmd_snapshot.py

Click subcommands for managing temporal snapshots of PyCodeKG metrics:

  snapshot save   — capture current metrics and save snapshot
  snapshot list   — show all snapshots with key metrics
  snapshot show   — display full snapshot details
  snapshot diff   — compare two snapshots

Author: Eric G. Suchanek, PhD

License: Elastic 2.0
"""

from __future__ import annotations

import json
from pathlib import Path

import click
from click.core import ParameterSource

from pycode_kg.cli.main import cli
from pycode_kg.cli.options import require_graph, sqlite_option
from pycode_kg.kg import PyCodeKG
from pycode_kg.pycodekg import DEFAULT_MODEL
from pycode_kg.pycodekg_thorough_analysis import PyCodeKGAnalyzer
from pycode_kg.snapshots import (
    SnapshotDelta,
    SnapshotManager,
    delta_from_dict,
    metrics_from_dict,
)
from pycode_kg.store import GraphStore


def _graph_for_repo(sqlite: str, repo_root: Path) -> Path:
    """Resolve the graph path, anchoring the default to ``--repo``.

    ``--sqlite`` defaults to the relative ``.pycodekg/graph.sqlite``, which
    click resolves against the *current working directory*, while
    ``--repo`` decides where the snapshot is filed. Left alone, the two
    disagree: ``pycodekg snapshot save 1.0.0 --repo /other/project`` run from
    inside this repo reads *this* repo's graph and writes the result into
    */other/project*'s snapshots directory -- a snapshot whose metrics belong
    to one project and whose provenance claims another, with no error.

    An explicitly passed ``--sqlite`` is always honoured as given; only the
    default is re-anchored. The other commands sharing ``sqlite_option``
    (``query``, ``explain``) take no ``--repo``, so cwd is the right base for
    them and they are unaffected.

    :param sqlite: The ``--sqlite`` value, explicit or default.
    :param repo_root: The resolved ``--repo`` path.
    :return: The graph database path to read.
    """
    ctx = click.get_current_context(silent=True)
    source = ctx.get_parameter_source("sqlite") if ctx is not None else None
    if source is not None and source is not ParameterSource.DEFAULT:
        return Path(sqlite)
    return repo_root / ".pycodekg" / "graph.sqlite"


@cli.group("snapshot")
def snapshot() -> None:
    """Manage temporal snapshots of PyCodeKG metrics."""
    pass


@snapshot.command("save")
@click.argument("version", metavar="VERSION", default="", required=False)
@click.option(
    "--repo",
    default=".",
    type=click.Path(exists=True),
    show_default=True,
    help="Repository root path.",
)
@sqlite_option
@click.option(
    "--snapshots-dir",
    default=None,
    type=click.Path(),
    help="Snapshots directory (default: .pycodekg/snapshots).",
)
@click.option(
    "--branch",
    default=None,
    type=str,
    help="Branch name; auto-detected if not provided.",
)
@click.option(
    "--tree-hash",
    default="",
    type=str,
    help="Git tree hash, recorded as provenance; auto-detected if not provided.",
)
@click.option(
    "--subject",
    default="",
    type=str,
    help="What was measured, e.g. 'repo:pycode-kg' or 'corpus:pepys'.",
)
def save_snapshot(
    version: str | None,
    repo: str,
    sqlite: str,
    snapshots_dir: str | None,
    branch: str | None,
    tree_hash: str,
    subject: str,
) -> None:
    """
    Capture current PyCodeKG metrics and save as a temporal snapshot.

    Reads graph statistics, docstring coverage, and complexity metrics from
    the SQLite graph, then saves a snapshot keyed on VERSION.

    **Pass VERSION explicitly at release time.** An omitted VERSION is
    auto-detected from the installed pycode-kg package, which names the
    measuring tool rather than the repo being measured -- in any repo other
    than this one that is the wrong number, so it is recorded as the version
    but never used as the key. Omitting it keys the snapshot on a UTC
    timestamp instead, which is the right answer for a corpus.

    Snapshots are stored in .pycodekg/snapshots/{key}.json, with a
    manifest.json tracking all snapshots and their metrics. The git tree hash
    is recorded as provenance and is no longer the key: it is read before
    `git add` stages the snapshot, so it names a tree that is never committed.

    Example:
        pycodekg snapshot save 0.5.1 --repo .
    """
    repo_root = Path(repo).resolve()
    db_path = _graph_for_repo(sqlite, repo_root)
    require_graph(db_path)
    snapshots_path = (
        Path(snapshots_dir).resolve() if snapshots_dir else (repo_root / ".pycodekg" / "snapshots")
    )

    # Load graph stats
    store = GraphStore(db_path)
    try:
        stats = store.stats()
    finally:
        store.close()

    # Load PyCodeKG and get docstring coverage + complexity metrics
    kg = PyCodeKG(
        repo_root=repo_root,
        db_path=db_path,
        model=DEFAULT_MODEL,
    )
    snap_mgr = SnapshotManager(snapshots_path, db_path=db_path)
    try:
        analyzer = PyCodeKGAnalyzer(kg, snapshot_mgr=snap_mgr)
        analysis = analyzer.run_analysis()

        # Extract metrics from analysis results
        docstring_cov = analysis.get("docstring_coverage", {})
        coverage = docstring_cov.get("coverage_pct", 0.0) / 100.0 if docstring_cov else 0.0
        coverage_documented = docstring_cov.get("with_doc", 0)
        coverage_total = docstring_cov.get("total", 0)
        issue_strings = analysis.get("issues", [])
        critical_issues = len(issue_strings)

        # Compile hotspots from function metrics
        fn_metrics = analysis.get("function_metrics", {})
        hotspots = [
            {
                "name": name,
                "callers": metrics.get("fan_in", 0),
                "callees": metrics.get("fan_out", 0),
                "risk_level": metrics.get("risk_level", "low"),
            }
            for name, metrics in list(fn_metrics.items())[:10]
        ]

        # Calculate complexity median from function metrics
        fan_ins = [m.get("fan_in", 0) for m in fn_metrics.values()]
        complexity_median = (
            (sorted(fan_ins)[len(fan_ins) // 2] if len(fan_ins) > 0 else 0.0) if fan_ins else 0.0
        )
    finally:
        kg.close()

    # Capture snapshot
    snapshot_obj = snap_mgr.capture(
        version=version,
        branch=branch,
        graph_stats_dict=stats,
        docstring_coverage=coverage,
        coverage_documented=coverage_documented,
        coverage_total=coverage_total,
        critical_issues=critical_issues,
        complexity_median=complexity_median,
        hotspots=hotspots,
        issues=issue_strings,
        tree_hash=tree_hash,
        # An explicit VERSION is a release tag and becomes the key. An
        # auto-detected one is the measuring tool's version and must not be.
        key=version or "",
        subject=subject or "",
    )

    snapshot_file = snap_mgr.save_snapshot(snapshot_obj)
    if snapshot_file is None:
        click.echo("Unchanged since the last snapshot; nothing saved.")
        return
    click.echo(f"OK Snapshot saved: {snapshot_file}")
    click.echo(f"  Key:     {snapshot_obj.key}")
    click.echo(f"  Version: {snapshot_obj.version}")
    saved_metrics = metrics_from_dict(snapshot_obj.metrics)
    click.echo(f"  Nodes:   {saved_metrics.total_nodes}")
    click.echo(f"  Edges:   {saved_metrics.total_edges}")
    click.echo(f"  Coverage: {saved_metrics.docstring_coverage:.1%}")


@snapshot.command("list")
@click.option(
    "--snapshots-dir",
    default=None,
    type=click.Path(exists=True),
    help="Snapshots directory (default: .pycodekg/snapshots).",
)
@click.option(
    "--limit",
    type=int,
    default=None,
    help="Max snapshots to show.",
)
@click.option(
    "--json",
    "output_json",
    is_flag=True,
    help="Output as JSON.",
)
def list_snapshots(snapshots_dir: str | None, limit: int | None, output_json: bool) -> None:
    """
    List all temporal snapshots in reverse chronological order.

    Shows key, timestamp, version, and key metrics (nodes, edges, coverage)
    for each snapshot.
    """
    snapshots_path = (
        Path(snapshots_dir).resolve() if snapshots_dir else (Path.cwd() / ".pycodekg" / "snapshots")
    )
    mgr = SnapshotManager(snapshots_path)
    snapshots = mgr.list_snapshots(limit=limit)

    if not snapshots:
        click.echo("No snapshots found.")
        return

    if output_json:
        click.echo(json.dumps(snapshots, indent=2))
    else:
        # Table output
        click.echo(
            f"{'Key':<12} {'Timestamp':<20} {'Branch':<12} {'Version':<8} {'Nodes':<6} {'Edges':<6} {'Coverage':<9}"
        )
        click.echo("-" * 85)
        for snap in snapshots:
            key = snap["key"][:12]
            # Parse ISO timestamp and format as YYYY-MM-DD HH:MM
            ts = snap["timestamp"]
            ts_display = ts[:16].replace("T", " ") if ts else "unknown"[:20]
            branch = snap["branch"][:12]
            version = snap["version"][:8]
            nodes = snap["metrics"]["total_nodes"]
            edges = snap["metrics"]["total_edges"]
            coverage = snap["metrics"]["docstring_coverage"]
            click.echo(
                f"{key:<12} {ts_display:<20} {branch:<12} {version:<8} {nodes:<6} {edges:<6} {coverage:>6.1%}"
            )


@snapshot.command("show")
@click.argument("key", metavar="KEY")
@click.option(
    "--snapshots-dir",
    default=None,
    type=click.Path(exists=True),
    help="Snapshots directory (default: .pycodekg/snapshots).",
)
def show_snapshot(key: str, snapshots_dir: str | None) -> None:
    """
    Display full details for a single snapshot by key (tree hash).

    Shows all metrics, hotspots, and deltas vs. previous and baseline snapshots.
    """
    snapshots_path = (
        Path(snapshots_dir).resolve() if snapshots_dir else (Path.cwd() / ".pycodekg" / "snapshots")
    )
    mgr = SnapshotManager(snapshots_path)
    snapshot_obj = mgr.load_snapshot(key)

    if not snapshot_obj:
        click.echo(f"Snapshot not found: {key}", err=True)
        raise click.Abort()

    # Print snapshot details
    click.echo(f"Key:       {snapshot_obj.key}")
    click.echo(f"Branch:    {snapshot_obj.branch}")
    click.echo(f"Timestamp: {snapshot_obj.timestamp}")
    click.echo(f"Version:   {snapshot_obj.version}")
    click.echo()

    click.echo("Metrics:")
    metrics = metrics_from_dict(snapshot_obj.metrics)
    click.echo(f"  Total Nodes:       {metrics.total_nodes}")
    click.echo(f"  Total Edges:       {metrics.total_edges}")
    click.echo(f"  Meaningful Nodes:  {metrics.meaningful_nodes}")
    click.echo(f"  Docstring Coverage: {metrics.docstring_coverage:.1%}")
    click.echo(f"  Critical Issues:   {metrics.critical_issues}")
    click.echo(f"  Complexity Median: {metrics.complexity_median:.2f}")
    click.echo()

    click.echo("Node/Edge Breakdown:")
    for kind, count in sorted(metrics.node_counts.items()):
        click.echo(f"  {kind}: {count}")
    click.echo()
    for rel, count in sorted(metrics.edge_counts.items()):
        click.echo(f"  {rel}: {count}")
    click.echo()

    if snapshot_obj.hotspots:
        click.echo("Top Hotspots (Fan-In):")
        for i, hotspot in enumerate(snapshot_obj.hotspots[:5], 1):
            name = hotspot.get("name", "unknown")
            callers = hotspot.get("callers", 0)
            click.echo(f"  {i}. {name} ({callers} callers)")
        click.echo()

    if snapshot_obj.vs_previous:
        click.echo("Delta vs. Previous:")
        delta = delta_from_dict(snapshot_obj.vs_previous) or SnapshotDelta()
        click.echo(f"  Nodes:       {delta.nodes:+d}")
        click.echo(f"  Edges:       {delta.edges:+d}")
        click.echo(f"  Coverage:    {delta.coverage_delta:+.1%}")
        click.echo(f"  Issues:      {delta.critical_issues_delta:+d}")
        click.echo()

    if snapshot_obj.vs_baseline:
        click.echo("Delta vs. Baseline:")
        delta = delta_from_dict(snapshot_obj.vs_baseline) or SnapshotDelta()
        click.echo(f"  Nodes:       {delta.nodes:+d}")
        click.echo(f"  Edges:       {delta.edges:+d}")
        click.echo(f"  Coverage:    {delta.coverage_delta:+.1%}")
        click.echo(f"  Issues:      {delta.critical_issues_delta:+d}")


@snapshot.command("prune")
@click.option(
    "--snapshots-dir",
    default=None,
    type=click.Path(),
    help="Snapshots directory (default: .pycodekg/snapshots).",
)
@click.option(
    "--dry-run",
    is_flag=True,
    help="Show what would be removed without deleting anything.",
)
def prune_snapshots(snapshots_dir: str | None, dry_run: bool) -> None:
    """
    Remove vestigial snapshots that carry no new metric information.

    Cleans up three categories:

    \b
    1. Metric-duplicates — interior snapshots with unchanged metrics.
    2. Broken entries — manifest entries whose JSON file is missing.
    3. Orphaned files — JSON files on disk not referenced by the manifest.

    The oldest (baseline) and newest (latest) snapshots are always kept.

    Example:
        pycodekg snapshot prune --dry-run
        pycodekg snapshot prune
    """
    snapshots_path = (
        Path(snapshots_dir).resolve() if snapshots_dir else (Path.cwd() / ".pycodekg" / "snapshots")
    )
    mgr = SnapshotManager(snapshots_path)
    result = mgr.prune_snapshots(dry_run=dry_run)

    prefix = "[dry-run] " if dry_run else ""
    if result.total_cleaned == 0:
        click.echo("Nothing to prune.")
        return

    if result.removed:
        click.echo(f"{prefix}Metric-duplicates removed: {len(result.removed)}")
        for key in result.removed:
            click.echo(f"  - {key}")
    if result.broken_entries:
        click.echo(f"{prefix}Broken manifest entries removed: {len(result.broken_entries)}")
        for key in result.broken_entries:
            click.echo(f"  - {key}")
    if result.orphaned_files:
        click.echo(f"{prefix}Orphaned JSON files removed: {len(result.orphaned_files)}")
        for fname in result.orphaned_files:
            click.echo(f"  - {fname}")

    action = "would be" if dry_run else "were"
    click.echo(f"\nTotal: {result.total_cleaned} item(s) {action} cleaned.")


@snapshot.command("diff")
@click.argument("key_a", metavar="KEY_A")
@click.argument("key_b", metavar="KEY_B")
@click.option(
    "--snapshots-dir",
    default=None,
    type=click.Path(exists=True),
    help="Snapshots directory (default: .pycodekg/snapshots).",
)
@click.option(
    "--json",
    "output_json",
    is_flag=True,
    help="Output as JSON.",
)
def diff_snapshots(key_a: str, key_b: str, snapshots_dir: str | None, output_json: bool) -> None:
    """
    Compare two snapshots side-by-side.

    Shows metrics from both snapshots and computed deltas (B - A).

    Example:
        pycodekg snapshot diff 660e4f0a 3487ed5b
    """
    snapshots_path = (
        Path(snapshots_dir).resolve() if snapshots_dir else (Path.cwd() / ".pycodekg" / "snapshots")
    )
    mgr = SnapshotManager(snapshots_path)
    diff_result = mgr.diff_snapshots(key_a, key_b)

    if "error" in diff_result:
        click.echo(f"Error: {diff_result['error']}", err=True)
        raise click.Abort()

    if output_json:
        click.echo(json.dumps(diff_result, indent=2))
    else:
        # Table output
        a = diff_result["a"]
        b = diff_result["b"]

        click.echo(f"Comparing {a['key'][:10]} vs {b['key'][:10]}")
        click.echo()
        click.echo(f"{'Metric':<20} {'A':<12} {'B':<12} {'Δ':<12}")
        click.echo("-" * 56)

        metrics_a = a["metrics"]
        metrics_b = b["metrics"]

        for key in ["total_nodes", "total_edges", "meaningful_nodes"]:
            val_a = metrics_a[key]
            val_b = metrics_b[key]
            delta_val = val_b - val_a
            click.echo(f"{key:<20} {val_a:<12} {val_b:<12} {delta_val:+d}")

        cov_a = metrics_a["docstring_coverage"]
        cov_b = metrics_b["docstring_coverage"]
        cov_delta = cov_b - cov_a
        click.echo(f"{'docstring_coverage':<20} {cov_a:<12.1%} {cov_b:<12.1%} {cov_delta:+.1%}")

        issues_a = metrics_a["critical_issues"]
        issues_b = metrics_b["critical_issues"]
        issues_delta = issues_b - issues_a
        click.echo(f"{'critical_issues':<20} {issues_a:<12} {issues_b:<12} {issues_delta:+d}")

        issues_data = diff_result.get("issues_delta", {})
        introduced = issues_data.get("introduced", [])
        resolved = issues_data.get("resolved", [])

        if introduced or resolved:
            click.echo()
            click.echo("Issue Changes:")
            for issue in introduced:
                click.echo(f"  [+] {issue}")
            for issue in resolved:
                click.echo(f"  [-] {issue}")
