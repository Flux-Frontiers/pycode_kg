"""
test_snapshots.py

Tests for temporal snapshot capture, storage, and comparison:
  SnapshotMetrics, SnapshotDelta, Snapshot, SnapshotManager
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from kg_utils.snapshots import Snapshot as _SharedSnapshot

from pycode_kg.cli.options import sqlite_option
from pycode_kg.module.extractor import NodeSpec
from pycode_kg.snapshots import (
    Snapshot,
    SnapshotDelta,
    SnapshotManager,
    SnapshotManifest,
    SnapshotMetrics,
    delta_from_dict,
    delta_to_dict,
    metrics_from_dict,
    metrics_to_dict,
)
from pycode_kg.store import GraphStore


def _metrics_dict(**kwargs: Any) -> dict[str, Any]:
    """Build the metrics dict a Snapshot stores.

    A Snapshot holds plain dicts; ``SnapshotMetrics`` is a converter for
    callers that want attribute access, never the stored value.
    """
    return metrics_to_dict(SnapshotMetrics(**kwargs))


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def snapshot_dir(tmp_path: Path) -> Path:
    """Create temporary snapshots directory."""
    snapshots_path = tmp_path / "snapshots"
    snapshots_path.mkdir(parents=True, exist_ok=True)
    return snapshots_path


@pytest.fixture
def sample_metrics() -> SnapshotMetrics:
    """Create sample metrics for testing."""
    return SnapshotMetrics(
        total_nodes=100,
        total_edges=150,
        meaningful_nodes=80,
        docstring_coverage=0.85,
        node_counts={"function": 30, "class": 10, "method": 40},
        edge_counts={"CALLS": 80, "CONTAINS": 50, "IMPORTS": 20},
        critical_issues=2,
        complexity_median=3.5,
    )


@pytest.fixture
def sample_snapshot(sample_metrics: SnapshotMetrics) -> Snapshot:
    """Create sample snapshot for testing."""
    return Snapshot(
        branch="develop",
        timestamp="2026-03-07T12:00:00+00:00",
        version="0.5.1",
        metrics=metrics_to_dict(sample_metrics),
        hotspots=[{"name": "func_a", "callers": 5}, {"name": "func_b", "callers": 3}],
        tree_hash="abc123def456",  # pragma: allowlist secret
    )


# ---------------------------------------------------------------------------
# SnapshotMetrics Tests
# ---------------------------------------------------------------------------


def test_snapshot_metrics_creation(sample_metrics: SnapshotMetrics) -> None:
    """Test SnapshotMetrics creation and properties."""
    assert sample_metrics.total_nodes == 100
    assert sample_metrics.total_edges == 150
    assert sample_metrics.meaningful_nodes == 80
    assert sample_metrics.docstring_coverage == 0.85
    assert sample_metrics.critical_issues == 2
    assert sample_metrics.complexity_median == 3.5


def test_snapshot_metrics_node_counts(sample_metrics: SnapshotMetrics) -> None:
    """Test node count breakdown."""
    assert sample_metrics.node_counts["function"] == 30
    assert sample_metrics.node_counts["class"] == 10
    assert sample_metrics.node_counts["method"] == 40


def test_snapshot_metrics_edge_counts(sample_metrics: SnapshotMetrics) -> None:
    """Test edge count breakdown."""
    assert sample_metrics.edge_counts["CALLS"] == 80
    assert sample_metrics.edge_counts["CONTAINS"] == 50
    assert sample_metrics.edge_counts["IMPORTS"] == 20


# ---------------------------------------------------------------------------
# SnapshotDelta Tests
# ---------------------------------------------------------------------------


def test_snapshot_delta_creation() -> None:
    """Test SnapshotDelta creation."""
    delta = SnapshotDelta(nodes=10, edges=15, coverage_delta=0.02, critical_issues_delta=-1)
    assert delta.nodes == 10
    assert delta.edges == 15
    assert delta.coverage_delta == 0.02
    assert delta.critical_issues_delta == -1


def test_snapshot_delta_defaults() -> None:
    """Test SnapshotDelta defaults."""
    delta = SnapshotDelta()
    assert delta.nodes == 0
    assert delta.edges == 0
    assert delta.coverage_delta == 0.0
    assert delta.critical_issues_delta == 0


# ---------------------------------------------------------------------------
# Snapshot Tests
# ---------------------------------------------------------------------------


def test_snapshot_creation(sample_snapshot: Snapshot) -> None:
    """Test Snapshot creation and properties."""
    assert sample_snapshot.tree_hash == "abc123def456"  # pragma: allowlist secret
    assert sample_snapshot.key == "abc123def456"  # pragma: allowlist secret
    assert sample_snapshot.branch == "develop"
    assert sample_snapshot.version == "0.5.1"
    assert sample_snapshot.metrics["total_nodes"] == 100
    assert len(sample_snapshot.hotspots) == 2


def test_snapshot_to_dict(sample_snapshot: Snapshot) -> None:
    """Test Snapshot serialization to dict."""
    snap_dict = sample_snapshot.to_dict()
    assert snap_dict["key"] == "abc123def456"  # pragma: allowlist secret
    assert "commit" not in snap_dict
    assert snap_dict["branch"] == "develop"
    assert snap_dict["version"] == "0.5.1"
    assert snap_dict["metrics"]["total_nodes"] == 100
    assert len(snap_dict["hotspots"]) == 2


def test_snapshot_from_dict(sample_snapshot: Snapshot) -> None:
    """Test Snapshot deserialization from dict."""
    snap_dict = sample_snapshot.to_dict()
    restored = Snapshot.from_dict(snap_dict)
    assert restored.tree_hash == sample_snapshot.tree_hash
    assert restored.branch == sample_snapshot.branch
    assert restored.version == sample_snapshot.version
    assert restored.metrics["total_nodes"] == sample_snapshot.metrics["total_nodes"]


def test_snapshot_roundtrip(sample_snapshot: Snapshot) -> None:
    """Test Snapshot serialize/deserialize roundtrip."""
    original_dict = sample_snapshot.to_dict()
    # Make a copy since from_dict modifies the input dict via pop()
    dict_copy = json.loads(json.dumps(original_dict))
    restored = Snapshot.from_dict(dict_copy)
    restored_dict = restored.to_dict()
    assert original_dict == restored_dict


def test_snapshot_with_deltas() -> None:
    """Test Snapshot with delta information."""
    metrics = _metrics_dict(
        total_nodes=100,
        total_edges=150,
        meaningful_nodes=80,
        docstring_coverage=0.85,
        node_counts={},
        edge_counts={},
        critical_issues=2,
        complexity_median=3.5,
    )
    vs_prev = SnapshotDelta(nodes=10, edges=5, coverage_delta=0.01)
    vs_base = SnapshotDelta(nodes=20, edges=30, coverage_delta=0.05)

    snap = Snapshot(
        branch="develop",
        timestamp="2026-03-07T12:00:00+00:00",
        version="0.5.1",
        metrics=metrics,
        vs_previous=delta_to_dict(vs_prev),
        vs_baseline=delta_to_dict(vs_base),
        tree_hash="abc123",
    )

    snap_dict = snap.to_dict()
    assert snap_dict["vs_previous"] is not None
    assert snap_dict["vs_baseline"] is not None

    restored = Snapshot.from_dict(snap_dict)
    assert restored.vs_previous is not None
    assert restored.vs_baseline is not None
    assert restored.vs_previous["nodes"] == 10


# ---------------------------------------------------------------------------
# SnapshotManager Tests
# ---------------------------------------------------------------------------


def test_snapshot_manager_creation(snapshot_dir: Path) -> None:
    """Test SnapshotManager initialization."""
    mgr = SnapshotManager(snapshot_dir)
    assert mgr.snapshots_dir == snapshot_dir
    assert mgr.manifest_path == snapshot_dir / "manifest.json"


def test_snapshot_manager_creates_directory(tmp_path: Path) -> None:
    """Saving a snapshot creates the directory if it is missing."""
    snapshots_path = tmp_path / "new_snapshots"
    assert not snapshots_path.exists()

    mgr = SnapshotManager(snapshots_path)
    mgr.save_snapshot(_minimal_snap(mgr, nodes=1, tree_hash="h1", key="k1"))
    assert snapshots_path.is_dir()


def test_snapshot_manager_capture(snapshot_dir: Path, sample_metrics: SnapshotMetrics) -> None:
    """Test snapshot capture."""
    mgr = SnapshotManager(snapshot_dir)

    with patch(
        "pycode_kg.snapshots.SnapshotManager._get_current_tree_hash",
        return_value="abc123tree",  # pragma: allowlist secret
    ):
        with patch(
            "pycode_kg.snapshots.SnapshotManager._get_current_branch",
            return_value="develop",
        ):
            snap = mgr.capture(
                version="0.5.1",
                graph_stats_dict={
                    "total_nodes": 100,
                    "total_edges": 150,
                    "meaningful_nodes": 80,
                    "node_counts": {},
                    "edge_counts": {},
                },
                docstring_coverage=0.85,
                critical_issues=2,
                complexity_median=3.5,
            )

    assert snap.tree_hash == "abc123tree"  # pragma: allowlist secret
    assert snap.branch == "develop"
    assert snap.version == "0.5.1"
    assert snap.metrics["total_nodes"] == 100


def test_snapshot_manager_capture_coverage_counts(
    snapshot_dir: Path, sample_metrics: SnapshotMetrics
) -> None:
    """coverage_documented/coverage_total ride alongside the coverage fraction."""
    mgr = SnapshotManager(snapshot_dir)

    with patch(
        "pycode_kg.snapshots.SnapshotManager._get_current_tree_hash",
        return_value="abc123tree",  # pragma: allowlist secret
    ):
        with patch(
            "pycode_kg.snapshots.SnapshotManager._get_current_branch",
            return_value="develop",
        ):
            snap = mgr.capture(
                version="0.5.1",
                graph_stats_dict={"total_nodes": 100, "total_edges": 150},
                docstring_coverage=0.85,
                coverage_documented=68,
                coverage_total=80,
                critical_issues=0,
                complexity_median=1.0,
            )

    assert snap.metrics["coverage_documented"] == 68
    assert snap.metrics["coverage_total"] == 80


def test_snapshot_metrics_coverage_counts_default_to_zero() -> None:
    """A SnapshotMetrics built without the new fields (old call sites) stays valid."""
    m = SnapshotMetrics(
        total_nodes=1,
        total_edges=1,
        meaningful_nodes=1,
        docstring_coverage=0.5,
        node_counts={},
        edge_counts={},
        critical_issues=0,
        complexity_median=0.0,
    )
    assert m.coverage_documented == 0
    assert m.coverage_total == 0


def test_snapshot_metrics_from_dict_missing_coverage_counts() -> None:
    """A snapshot saved before this field existed loads with zero defaults, not KeyError."""
    from pycode_kg.snapshots import metrics_from_dict

    m = metrics_from_dict({"total_nodes": 1, "docstring_coverage": 0.5})
    assert m.coverage_documented == 0
    assert m.coverage_total == 0


def test_snapshot_manager_save_and_load(snapshot_dir: Path, sample_snapshot: Snapshot) -> None:
    """Test saving and loading snapshots."""
    mgr = SnapshotManager(snapshot_dir)

    # Save snapshot
    saved_path = mgr.save_snapshot(sample_snapshot)
    assert saved_path.exists()
    assert saved_path.name == f"{sample_snapshot.key}.json"

    # Load snapshot
    loaded = mgr.load_snapshot(sample_snapshot.key)
    assert loaded is not None
    assert loaded.tree_hash == sample_snapshot.tree_hash
    assert loaded.version == sample_snapshot.version


def test_snapshot_manager_manifest_created(snapshot_dir: Path, sample_snapshot: Snapshot) -> None:
    """Test manifest.json is created."""
    mgr = SnapshotManager(snapshot_dir)
    mgr.save_snapshot(sample_snapshot)

    assert mgr.manifest_path.exists()
    with open(mgr.manifest_path) as f:
        manifest_data = json.load(f)

    assert manifest_data["format"] == "1.0"
    assert len(manifest_data["snapshots"]) == 1
    assert manifest_data["snapshots"][0]["key"] == sample_snapshot.key


def test_snapshot_manager_list_snapshots(snapshot_dir: Path) -> None:
    """Test listing snapshots."""
    mgr = SnapshotManager(snapshot_dir)

    metrics = _metrics_dict(
        total_nodes=100,
        total_edges=150,
        meaningful_nodes=80,
        docstring_coverage=0.85,
        node_counts={},
        edge_counts={},
        critical_issues=2,
        complexity_median=3.5,
    )

    # Create and save multiple snapshots
    snap1 = Snapshot(
        branch="develop",
        timestamp="2026-03-07T10:00:00+00:00",
        version="0.5.0",
        metrics=metrics,
        tree_hash="treehash1",
    )
    snap2 = Snapshot(
        branch="develop",
        timestamp="2026-03-07T12:00:00+00:00",
        version="0.5.1",
        metrics=metrics,
        tree_hash="treehash2",
    )

    mgr.save_snapshot(snap1)
    mgr.save_snapshot(snap2)

    snapshots = mgr.list_snapshots()
    assert len(snapshots) == 2
    # Should be in reverse chronological order
    assert snapshots[0]["timestamp"] > snapshots[1]["timestamp"]


def test_snapshot_manager_diff_snapshots(snapshot_dir: Path) -> None:
    """Test snapshot diff."""
    mgr = SnapshotManager(snapshot_dir)

    metrics1 = _metrics_dict(
        total_nodes=100,
        total_edges=150,
        meaningful_nodes=80,
        docstring_coverage=0.85,
        node_counts={},
        edge_counts={},
        critical_issues=2,
        complexity_median=3.5,
    )
    metrics2 = _metrics_dict(
        total_nodes=120,
        total_edges=170,
        meaningful_nodes=95,
        docstring_coverage=0.87,
        node_counts={},
        edge_counts={},
        critical_issues=1,
        complexity_median=3.8,
    )

    snap1 = Snapshot(
        branch="develop",
        timestamp="2026-03-07T10:00:00+00:00",
        version="0.5.0",
        metrics=metrics1,
        tree_hash="treehash1",
    )
    snap2 = Snapshot(
        branch="develop",
        timestamp="2026-03-07T12:00:00+00:00",
        version="0.5.1",
        metrics=metrics2,
        tree_hash="treehash2",
    )

    mgr.save_snapshot(snap1)
    mgr.save_snapshot(snap2)

    diff = mgr.diff_snapshots("treehash1", "treehash2")
    assert "a" in diff
    assert "b" in diff
    assert "delta" in diff
    assert diff["delta"]["nodes"] == 20
    assert diff["delta"]["edges"] == 20
    assert diff["delta"]["critical_issues_delta"] == -1


def test_snapshot_manager_get_previous(snapshot_dir: Path) -> None:
    """Test getting previous snapshot."""
    mgr = SnapshotManager(snapshot_dir)

    metrics = _metrics_dict(
        total_nodes=100,
        total_edges=150,
        meaningful_nodes=80,
        docstring_coverage=0.85,
        node_counts={},
        edge_counts={},
        critical_issues=2,
        complexity_median=3.5,
    )

    snap1 = Snapshot(
        branch="develop",
        timestamp="2026-03-07T10:00:00+00:00",
        version="0.5.0",
        metrics=metrics,
        tree_hash="treehash1",
    )
    snap2 = Snapshot(
        branch="develop",
        timestamp="2026-03-07T12:00:00+00:00",
        version="0.5.1",
        metrics=metrics,
        tree_hash="treehash2",
    )

    mgr.save_snapshot(snap1)
    mgr.save_snapshot(snap2)

    prev = mgr.get_previous("treehash2")
    assert prev is not None
    assert prev.tree_hash == "treehash1"


def test_snapshot_manager_get_baseline(snapshot_dir: Path) -> None:
    """Test getting baseline (oldest) snapshot."""
    mgr = SnapshotManager(snapshot_dir)

    metrics = _metrics_dict(
        total_nodes=100,
        total_edges=150,
        meaningful_nodes=80,
        docstring_coverage=0.85,
        node_counts={},
        edge_counts={},
        critical_issues=2,
        complexity_median=3.5,
    )

    snap1 = Snapshot(
        branch="develop",
        timestamp="2026-03-07T10:00:00+00:00",
        version="0.5.0",
        metrics=metrics,
        tree_hash="treehash1",
    )
    snap2 = Snapshot(
        branch="develop",
        timestamp="2026-03-07T12:00:00+00:00",
        version="0.5.1",
        metrics=metrics,
        tree_hash="treehash2",
    )

    mgr.save_snapshot(snap1)
    mgr.save_snapshot(snap2)

    baseline = mgr.get_baseline()
    assert baseline is not None
    assert baseline.tree_hash == "treehash1"


def test_snapshot_manager_delta_computation(snapshot_dir: Path) -> None:
    """Test automatic delta computation on capture."""
    mgr = SnapshotManager(snapshot_dir)

    metrics1 = _metrics_dict(
        total_nodes=100,
        total_edges=150,
        meaningful_nodes=80,
        docstring_coverage=0.85,
        node_counts={},
        edge_counts={},
        critical_issues=2,
        complexity_median=3.5,
    )

    snap1 = Snapshot(
        branch="develop",
        timestamp="2026-03-07T10:00:00+00:00",
        version="0.5.0",
        metrics=metrics1,
        tree_hash="treehash1",
    )
    mgr.save_snapshot(snap1)

    # Capture second snapshot - should compute deltas
    snap2 = mgr.capture(
        version="0.5.1",
        branch="develop",
        graph_stats_dict={
            "total_nodes": 110,
            "total_edges": 160,
            "meaningful_nodes": 88,
            "node_counts": {},
            "edge_counts": {},
        },
        docstring_coverage=0.87,
        critical_issues=1,
        complexity_median=3.7,
    )

    # The captured snapshot should have deltas computed (it finds previous by timestamp)
    # But since capture uses current time, we need to check vs_baseline instead
    # which is computed regardless
    assert snap2.vs_baseline is not None
    assert snap2.vs_baseline["nodes"] == 10
    assert snap2.vs_baseline["edges"] == 10
    assert abs(snap2.vs_baseline["coverage_delta"] - 0.02) < 0.01
    assert snap2.vs_baseline["critical_issues_delta"] == -1


# ---------------------------------------------------------------------------
# SnapshotManifest Tests
# ---------------------------------------------------------------------------


def test_snapshot_manifest_creation() -> None:
    """Test SnapshotManifest creation."""
    manifest = SnapshotManifest(format_version="1.0", last_update="2026-03-07T12:00:00+00:00")
    assert manifest.format_version == "1.0"
    assert len(manifest.snapshots) == 0


def test_snapshot_manifest_roundtrip() -> None:
    """Test SnapshotManifest serialize/deserialize."""
    manifest = SnapshotManifest(
        format_version="1.0",
        last_update="2026-03-07T12:00:00+00:00",
        snapshots=[{"key": "abc123tree", "version": "0.5.1"}],
    )

    manifest_dict = manifest.to_dict()
    restored = SnapshotManifest.from_dict(manifest_dict)

    assert restored.format_version == manifest.format_version
    assert len(restored.snapshots) == 1
    assert restored.snapshots[0]["key"] == "abc123tree"


# ---------------------------------------------------------------------------
# Tests for recent changes (tree-hash-only migration)
# ---------------------------------------------------------------------------


def test_snapshot_from_dict_drops_legacy_commit_field(
    sample_metrics: SnapshotMetrics,
) -> None:
    """from_dict silently discards the legacy 'commit' field."""
    snap_dict = {
        "tree_hash": "newhash123",
        "commit": "oldhash456",  # legacy — must be dropped
        "branch": "main",
        "timestamp": "2026-03-07T12:00:00+00:00",
        "version": "0.5.0",
        "metrics": {
            "total_nodes": 100,
            "total_edges": 150,
            "meaningful_nodes": 80,
            "docstring_coverage": 0.85,
            "node_counts": {},
            "edge_counts": {},
            "critical_issues": 2,
            "complexity_median": 3.5,
        },
        "hotspots": [],
        "vs_previous": None,
        "vs_baseline": None,
    }
    snap = Snapshot.from_dict(snap_dict)
    assert snap.tree_hash == "newhash123"
    assert snap.key == "newhash123"


def test_save_snapshot_manifest_has_full_metrics(
    snapshot_dir: Path, sample_snapshot: Snapshot
) -> None:
    """Manifest entry stores the full SnapshotMetrics dict, not a summary."""
    mgr = SnapshotManager(snapshot_dir)
    mgr.save_snapshot(sample_snapshot)

    with open(mgr.manifest_path) as f:
        manifest_data = json.load(f)

    metrics = manifest_data["snapshots"][0]["metrics"]
    # Full metrics fields must be present
    assert "total_nodes" in metrics
    assert "total_edges" in metrics
    assert "docstring_coverage" in metrics
    assert "node_counts" in metrics
    assert "edge_counts" in metrics
    # Old summary-only keys must not appear at the top level
    assert "nodes" not in metrics
    assert "edges" not in metrics
    assert "coverage" not in metrics


def test_save_snapshot_zero_nodes_raises(snapshot_dir: Path) -> None:
    """save_snapshot raises ValueError for a degenerate (0-node) snapshot."""
    mgr = SnapshotManager(snapshot_dir)
    empty_metrics = _metrics_dict(
        total_nodes=0,
        total_edges=0,
        meaningful_nodes=0,
        docstring_coverage=0.0,
        node_counts={},
        edge_counts={},
        critical_issues=0,
        complexity_median=0.0,
    )
    snap = Snapshot(
        branch="develop",
        timestamp="2026-03-07T12:00:00+00:00",
        version="0.5.0",
        metrics=empty_metrics,
        tree_hash="emptyhash",
    )
    with pytest.raises(ValueError, match="0 nodes"):
        mgr.save_snapshot(snap)


def test_save_snapshot_same_key_updates_manifest_entry(
    snapshot_dir: Path, sample_metrics: SnapshotMetrics
) -> None:
    """Saving a snapshot with the same tree_hash updates the manifest entry in place."""
    mgr = SnapshotManager(snapshot_dir)

    snap_v1 = Snapshot(
        branch="develop",
        timestamp="2026-03-07T12:00:00+00:00",
        version="0.5.0",
        metrics=metrics_to_dict(sample_metrics),
        tree_hash="samehash",
    )
    mgr.save_snapshot(snap_v1)

    snap_v2 = Snapshot(
        branch="develop",
        timestamp="2026-03-07T12:00:00+00:00",
        version="0.5.1",  # updated version
        metrics=metrics_to_dict(sample_metrics),
        tree_hash="samehash",  # same key
    )
    mgr.save_snapshot(snap_v2)

    with open(mgr.manifest_path) as f:
        manifest_data = json.load(f)

    assert len(manifest_data["snapshots"]) == 1
    assert manifest_data["snapshots"][0]["version"] == "0.5.1"


def test_list_snapshots_with_limit(snapshot_dir: Path) -> None:
    """list_snapshots(limit=N) returns at most N entries."""
    mgr = SnapshotManager(snapshot_dir)
    metrics = _metrics_dict(
        total_nodes=100,
        total_edges=150,
        meaningful_nodes=80,
        docstring_coverage=0.85,
        node_counts={},
        edge_counts={},
        critical_issues=0,
        complexity_median=1.0,
    )
    for i in range(5):
        mgr.save_snapshot(
            Snapshot(
                branch="develop",
                timestamp=f"2026-03-0{i + 1}T12:00:00+00:00",
                version=f"0.5.{i}",
                metrics=metrics,
                tree_hash=f"hash{i}",
            )
        )

    assert len(mgr.list_snapshots(limit=3)) == 3
    assert len(mgr.list_snapshots()) == 5


def test_list_snapshots_branch_filter(snapshot_dir: Path) -> None:
    """list_snapshots(branch=...) returns only snapshots for that branch."""
    mgr = SnapshotManager(snapshot_dir)
    metrics = _metrics_dict(
        total_nodes=100,
        total_edges=150,
        meaningful_nodes=80,
        docstring_coverage=0.85,
        node_counts={},
        edge_counts={},
        critical_issues=0,
        complexity_median=1.0,
    )
    mgr.save_snapshot(
        Snapshot(
            branch="main",
            timestamp="2026-03-01T12:00:00+00:00",
            version="0.5.0",
            metrics=metrics,
            tree_hash="main1",
        )
    )
    mgr.save_snapshot(
        Snapshot(
            branch="develop",
            timestamp="2026-03-02T12:00:00+00:00",
            version="0.5.1",
            metrics=metrics,
            tree_hash="dev1",
        )
    )
    mgr.save_snapshot(
        Snapshot(
            branch="main",
            timestamp="2026-03-03T12:00:00+00:00",
            version="0.5.2",
            metrics=metrics,
            tree_hash="main2",
        )
    )

    main_snaps = mgr.list_snapshots(branch="main")
    assert len(main_snaps) == 2
    assert all(s["branch"] == "main" for s in main_snaps)

    dev_snaps = mgr.list_snapshots(branch="develop")
    assert len(dev_snaps) == 1
    assert dev_snaps[0]["key"] == "dev1"


def test_diff_snapshots_missing_key_returns_error(snapshot_dir: Path) -> None:
    """diff_snapshots returns an error dict when a key is not found."""
    mgr = SnapshotManager(snapshot_dir)
    result = mgr.diff_snapshots("nonexistent_a", "nonexistent_b")
    assert "error" in result


def test_diff_snapshots_node_edge_kind_breakdown(snapshot_dir: Path) -> None:
    """diff_snapshots includes per-kind node and edge count deltas."""
    mgr = SnapshotManager(snapshot_dir)

    snap1 = Snapshot(
        branch="develop",
        timestamp="2026-03-07T10:00:00+00:00",
        version="0.5.0",
        metrics=_metrics_dict(
            total_nodes=100,
            total_edges=150,
            meaningful_nodes=80,
            docstring_coverage=0.85,
            node_counts={"function": 30, "class": 10},
            edge_counts={"CALLS": 80, "IMPORTS": 20},
            critical_issues=2,
            complexity_median=3.5,
        ),
        tree_hash="kinda1",
    )
    snap2 = Snapshot(
        branch="develop",
        timestamp="2026-03-07T12:00:00+00:00",
        version="0.5.1",
        metrics=_metrics_dict(
            total_nodes=120,
            total_edges=160,
            meaningful_nodes=90,
            docstring_coverage=0.90,
            node_counts={"function": 40, "class": 10},
            edge_counts={"CALLS": 90, "IMPORTS": 20},
            critical_issues=1,
            complexity_median=3.8,
        ),
        tree_hash="kinda2",
    )
    mgr.save_snapshot(snap1)
    mgr.save_snapshot(snap2)

    diff = mgr.diff_snapshots("kinda1", "kinda2")
    assert "node_counts_delta" in diff
    assert "edge_counts_delta" in diff
    assert diff["node_counts_delta"]["function"] == 10
    assert diff["node_counts_delta"]["class"] == 0
    assert diff["edge_counts_delta"]["CALLS"] == 10


def test_get_previous_oldest_returns_none(snapshot_dir: Path) -> None:
    """get_previous on the oldest snapshot returns None (no predecessor)."""
    mgr = SnapshotManager(snapshot_dir)
    metrics = _metrics_dict(
        total_nodes=100,
        total_edges=150,
        meaningful_nodes=80,
        docstring_coverage=0.85,
        node_counts={},
        edge_counts={},
        critical_issues=0,
        complexity_median=1.0,
    )
    snap = Snapshot(
        branch="develop",
        timestamp="2026-03-07T10:00:00+00:00",
        version="0.5.0",
        metrics=metrics,
        tree_hash="onlyhash",
    )
    mgr.save_snapshot(snap)
    assert mgr.get_previous("onlyhash") is None


def test_get_baseline_empty_manifest_returns_none(snapshot_dir: Path) -> None:
    """get_baseline with no snapshots returns None."""
    mgr = SnapshotManager(snapshot_dir)
    assert mgr.get_baseline() is None


def test_capture_none_graph_stats_defaults_to_empty(snapshot_dir: Path) -> None:
    """capture(graph_stats_dict=None) uses empty dict without crashing."""
    mgr = SnapshotManager(snapshot_dir)
    with patch(
        "pycode_kg.snapshots.SnapshotManager._get_current_tree_hash",
        return_value="treehashX",
    ):
        with patch("pycode_kg.snapshots.SnapshotManager._get_current_branch", return_value="main"):
            snap = mgr.capture(version="0.5.0", graph_stats_dict=None, docstring_coverage=0.9)
    assert metrics_from_dict(snap.metrics).total_nodes == 0
    assert snap.tree_hash == "treehashX"


def test_capture_computes_vs_previous_when_prior_snapshot_exists(
    snapshot_dir: Path,
) -> None:
    """capture sets vs_previous delta when a snapshot with matching tree_hash exists."""
    mgr = SnapshotManager(snapshot_dir)
    metrics = _metrics_dict(
        total_nodes=100,
        total_edges=150,
        meaningful_nodes=80,
        docstring_coverage=0.85,
        node_counts={},
        edge_counts={},
        critical_issues=2,
        complexity_median=3.5,
    )
    existing = Snapshot(
        branch="develop",
        timestamp="2026-03-07T10:00:00+00:00",
        version="0.5.0",
        metrics=metrics,
        tree_hash="prevhash",
    )
    mgr.save_snapshot(existing)

    # Capture a new snapshot whose previous lookup will resolve to 'prevhash'
    with patch(
        "pycode_kg.snapshots.SnapshotManager._get_current_tree_hash",
        return_value="nexthash",
    ):
        with patch(
            "pycode_kg.snapshots.SnapshotManager._get_current_branch",
            return_value="develop",
        ):
            with patch("pycode_kg.snapshots.SnapshotManager.get_previous", return_value=existing):
                snap = mgr.capture(
                    version="0.5.1",
                    graph_stats_dict={
                        "total_nodes": 110,
                        "total_edges": 160,
                        "meaningful_nodes": 88,
                        "node_counts": {},
                        "edge_counts": {},
                    },
                    docstring_coverage=0.87,
                    critical_issues=1,
                    complexity_median=3.7,
                )

    assert snap.vs_previous is not None
    assert snap.vs_previous["nodes"] == 10
    assert snap.vs_previous["edges"] == 10


def test_get_current_tree_hash_git_failure_returns_empty(snapshot_dir: Path) -> None:
    """_get_current_tree_hash returns '' when git is unavailable."""

    mgr = SnapshotManager(snapshot_dir)
    with patch("subprocess.check_output", side_effect=FileNotFoundError):
        result = mgr._get_current_tree_hash()
    assert result == ""


def test_get_current_branch_git_failure_returns_unknown(snapshot_dir: Path) -> None:
    """_get_current_branch returns 'unknown' when git is unavailable."""
    mgr = SnapshotManager(snapshot_dir)
    with patch("subprocess.check_output", side_effect=subprocess.CalledProcessError(1, "git")):
        result = mgr._get_current_branch()
    assert result == "unknown"


def test_load_snapshot_backfills_missing_vs_previous(snapshot_dir: Path) -> None:
    """load_snapshot computes vs_previous from manifest ordering when missing in file."""
    mgr = SnapshotManager(snapshot_dir)
    metrics_old = _metrics_dict(
        total_nodes=100,
        total_edges=150,
        meaningful_nodes=80,
        docstring_coverage=0.85,
        node_counts={},
        edge_counts={},
        critical_issues=2,
        complexity_median=3.5,
    )
    metrics_new = _metrics_dict(
        total_nodes=120,
        total_edges=170,
        meaningful_nodes=95,
        docstring_coverage=0.87,
        node_counts={},
        edge_counts={},
        critical_issues=1,
        complexity_median=3.8,
    )

    old_snap = Snapshot(
        branch="develop",
        timestamp="2026-03-07T10:00:00+00:00",
        version="0.5.0",
        metrics=metrics_old,
        tree_hash="older",
    )
    new_snap = Snapshot(
        branch="develop",
        timestamp="2026-03-07T12:00:00+00:00",
        version="0.5.1",
        metrics=metrics_new,
        tree_hash="newer",
    )

    mgr.save_snapshot(old_snap)
    mgr.save_snapshot(new_snap)

    loaded = mgr.load_snapshot("newer")
    assert loaded is not None
    assert loaded.vs_previous is not None
    assert loaded.vs_previous["nodes"] == 20
    assert loaded.vs_previous["edges"] == 20


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_pycodekg_snapshot(tree_hash: str, timestamp: str, nodes: int = 10) -> Snapshot:
    metrics = _metrics_dict(
        total_nodes=nodes,
        total_edges=nodes * 2,
        meaningful_nodes=nodes,
        docstring_coverage=0.5,
        node_counts={},
        edge_counts={},
        critical_issues=0,
        complexity_median=1.0,
    )
    return Snapshot(
        branch="main", timestamp=timestamp, version="0.1.0", metrics=metrics, tree_hash=tree_hash
    )


# ---------------------------------------------------------------------------
# SnapshotManifest — from_dict missing keys
# ---------------------------------------------------------------------------


def test_snapshot_manifest_from_dict_missing_keys() -> None:
    """from_dict({}) should fall back to safe defaults without raising."""
    restored = SnapshotManifest.from_dict({})
    assert restored.format_version == "1.0"
    assert restored.last_update == ""
    assert restored.snapshots == []


# ---------------------------------------------------------------------------
# SnapshotManager — list_snapshots empty
# ---------------------------------------------------------------------------


def test_list_snapshots_empty(snapshot_dir: Path) -> None:
    """list_snapshots returns [] when no snapshots have been saved."""
    mgr = SnapshotManager(snapshot_dir)
    assert mgr.list_snapshots() == []


# ---------------------------------------------------------------------------
# SnapshotManager — capture does not auto-save
# ---------------------------------------------------------------------------


def test_capture_does_not_auto_save(snapshot_dir: Path) -> None:
    """capture() returns a Snapshot but does NOT persist it to disk."""
    mgr = SnapshotManager(snapshot_dir)
    with patch(
        "pycode_kg.snapshots.SnapshotManager._get_current_tree_hash", return_value="unsaved_hash"
    ):
        with patch("pycode_kg.snapshots.SnapshotManager._get_current_branch", return_value="main"):
            mgr.capture(version="0.1.0")
    assert mgr.load_snapshot("unsaved_hash") is None
    assert mgr.list_snapshots() == []


# ---------------------------------------------------------------------------
# SnapshotManager — diff coverage_delta
# ---------------------------------------------------------------------------


def test_diff_snapshots_coverage_delta(snapshot_dir: Path) -> None:
    """diff_snapshots includes coverage_delta and critical_issues_delta."""
    mgr = SnapshotManager(snapshot_dir)

    def _metrics(cov: float, issues: int) -> dict[str, Any]:
        return _metrics_dict(
            total_nodes=50,
            total_edges=80,
            meaningful_nodes=50,
            docstring_coverage=cov,
            node_counts={},
            edge_counts={},
            critical_issues=issues,
            complexity_median=2.0,
        )

    s1 = Snapshot(
        branch="main",
        timestamp="2026-01-01T00:00:00+00:00",
        version="0.1.0",
        metrics=_metrics(0.60, 5),
        tree_hash="cov_a",
    )
    s2 = Snapshot(
        branch="main",
        timestamp="2026-02-01T00:00:00+00:00",
        version="0.2.0",
        metrics=_metrics(0.80, 2),
        tree_hash="cov_b",
    )
    mgr.save_snapshot(s1)
    mgr.save_snapshot(s2)

    result = mgr.diff_snapshots("cov_a", "cov_b")
    assert result["delta"]["coverage_delta"] == pytest.approx(0.20)
    assert result["delta"]["critical_issues_delta"] == -3


# ---------------------------------------------------------------------------
# SnapshotManager._compute_delta — negative regression
# ---------------------------------------------------------------------------


def test_compute_delta_negative_regression(snapshot_dir: Path) -> None:
    """Delta is negative when the new snapshot has fewer nodes/edges."""
    mgr = SnapshotManager(snapshot_dir)
    s_big = _make_pycodekg_snapshot("big", "2026-01-01T00:00:00+00:00", nodes=100)
    s_small = _make_pycodekg_snapshot("small", "2026-02-01T00:00:00+00:00", nodes=60)
    mgr.save_snapshot(s_big)
    mgr.save_snapshot(s_small)

    result = mgr.diff_snapshots("big", "small")
    assert result["delta"]["nodes"] == -40
    assert result["delta"]["edges"] < 0


# ---------------------------------------------------------------------------
# module_node_counts — collection and diff
# ---------------------------------------------------------------------------


def test_module_node_counts_default_empty() -> None:
    """SnapshotMetrics.module_node_counts defaults to empty dict."""
    m = SnapshotMetrics(
        total_nodes=10,
        total_edges=5,
        meaningful_nodes=8,
        docstring_coverage=0.5,
        node_counts={},
        edge_counts={},
        critical_issues=0,
        complexity_median=1.0,
    )
    assert m.module_node_counts == {}


def test_module_node_counts_from_dict_legacy() -> None:
    """from_dict on a legacy snapshot without module_node_counts deserializes cleanly."""
    data = {
        "key": "abc",
        "branch": "main",
        "timestamp": "2026-01-01T00:00:00+00:00",
        "version": "0.1.0",
        "metrics": {
            "total_nodes": 10,
            "total_edges": 5,
            "meaningful_nodes": 8,
            "docstring_coverage": 0.5,
            "node_counts": {},
            "edge_counts": {},
            "critical_issues": 0,
            "complexity_median": 1.0,
            # no module_node_counts key — legacy snapshot
        },
        "hotspots": [],
        "issues": [],
        "tree_hash": "abc",
        "vs_previous": None,
        "vs_baseline": None,
    }
    snap = Snapshot.from_dict(data)
    assert metrics_from_dict(snap.metrics).module_node_counts == {}


def test_diff_snapshots_module_node_counts_delta(snapshot_dir: Path) -> None:
    """diff_snapshots returns module_node_counts_delta with only changed modules."""
    mgr = SnapshotManager(snapshot_dir)

    def _m(module_counts: dict) -> dict[str, Any]:
        return _metrics_dict(
            total_nodes=sum(module_counts.values()),
            total_edges=10,
            meaningful_nodes=sum(module_counts.values()),
            docstring_coverage=0.8,
            node_counts={},
            edge_counts={},
            critical_issues=0,
            complexity_median=1.0,
            module_node_counts=module_counts,
        )

    s1 = Snapshot(
        branch="main",
        timestamp="2026-01-01T00:00:00+00:00",
        version="0.1.0",
        metrics=_m({"src/a.py": 5, "src/b.py": 10}),
        tree_hash="mod_a",
    )
    s2 = Snapshot(
        branch="main",
        timestamp="2026-02-01T00:00:00+00:00",
        version="0.2.0",
        metrics=_m({"src/a.py": 5, "src/b.py": 12, "src/c.py": 3}),
        tree_hash="mod_b",
    )
    mgr.save_snapshot(s1)
    mgr.save_snapshot(s2)

    result = mgr.diff_snapshots("mod_a", "mod_b")
    delta = result["module_node_counts_delta"]

    # src/a.py unchanged — must not appear
    assert "src/a.py" not in delta
    # src/b.py grew by 2
    assert delta["src/b.py"] == 2
    # src/c.py is new
    assert delta["src/c.py"] == 3


def test_collect_module_node_counts_no_db(snapshot_dir: Path) -> None:
    """_collect_module_node_counts returns {} when no db_path is set."""
    mgr = SnapshotManager(snapshot_dir)
    assert mgr._collect_module_node_counts() == {}


def test_collect_module_node_counts_missing_db(snapshot_dir: Path, tmp_path: Path) -> None:
    """_collect_module_node_counts returns {} when db_path does not exist."""
    mgr = SnapshotManager(snapshot_dir, db_path=tmp_path / "nonexistent.sqlite")
    assert mgr._collect_module_node_counts() == {}


def test_collect_module_node_counts_from_sqlite(snapshot_dir: Path, tmp_path: Path) -> None:
    """_collect_module_node_counts queries SQLite and returns per-module counts."""
    import sqlite3

    db = tmp_path / "graph.sqlite"
    with sqlite3.connect(db) as conn:
        conn.execute("CREATE TABLE nodes (module_path TEXT)")
        conn.executemany(
            "INSERT INTO nodes VALUES (?)",
            [
                ("src/a.py",),
                ("src/a.py",),
                ("src/b.py",),
                ("src/b.py",),
                ("src/b.py",),
                (None,),  # null module_path should be ignored
            ],
        )
    mgr = SnapshotManager(snapshot_dir, db_path=db)
    counts = mgr._collect_module_node_counts()
    assert counts == {"src/a.py": 2, "src/b.py": 3}


# ---------------------------------------------------------------------------
# Converter layer: a Snapshot holds dicts, SnapshotMetrics/Delta convert them
# ---------------------------------------------------------------------------


def test_snapshot_stores_metrics_as_a_plain_dict(sample_metrics: SnapshotMetrics) -> None:
    """A Snapshot stores what it was given; there is no property layer."""
    stored = metrics_to_dict(sample_metrics)
    snap = Snapshot(
        branch="main",
        timestamp="2026-01-01T00:00:00+00:00",
        version="1.0",
        metrics=stored,
        tree_hash="h1",
    )
    assert snap.metrics is stored
    assert snap.metrics["total_nodes"] == sample_metrics.total_nodes


def test_metrics_from_dict_gives_attribute_access(sample_metrics: SnapshotMetrics) -> None:
    """Callers that want attribute access convert, and get the dataclass defaults."""
    snap = Snapshot(
        branch="main",
        timestamp="2026-01-01T00:00:00+00:00",
        version="1.0",
        metrics={"total_nodes": 10},
        tree_hash="h1",
    )
    m = metrics_from_dict(snap.metrics)
    assert isinstance(m, SnapshotMetrics)
    assert m.total_nodes == 10
    assert m.module_node_counts == {}
    assert m.docstring_coverage == 0.0

    roundtripped = metrics_from_dict(metrics_to_dict(sample_metrics))
    assert roundtripped == sample_metrics


def test_delta_from_dict_gives_attribute_access() -> None:
    """Deltas convert the same way, and None stays None."""
    delta_dict = {"nodes": 5, "edges": 10, "coverage_delta": 0.05, "critical_issues_delta": -1}
    snap = Snapshot(
        branch="main",
        timestamp="2026-01-01T00:00:00+00:00",
        version="1.0",
        metrics=_metrics_dict(
            total_nodes=10,
            total_edges=20,
            meaningful_nodes=8,
            docstring_coverage=0.9,
            node_counts={},
            edge_counts={},
            critical_issues=0,
            complexity_median=1.0,
        ),
        tree_hash="h1",
        vs_previous=delta_dict,
    )
    assert snap.vs_previous is delta_dict
    delta = delta_from_dict(snap.vs_previous)
    assert isinstance(delta, SnapshotDelta)
    assert delta.nodes == 5
    assert delta.coverage_delta == pytest.approx(0.05)
    assert delta.critical_issues_delta == -1

    assert snap.vs_baseline is None
    assert delta_from_dict(snap.vs_baseline) is None


# ---------------------------------------------------------------------------
# save_snapshot dedup and force
# ---------------------------------------------------------------------------


def _minimal_snap(
    mgr: SnapshotManager,
    *,
    nodes: int,
    tree_hash: str,
    version: str = "1.0",
    branch: str = "main",
    key: str = "",
) -> Snapshot:
    return mgr.capture(
        version=version,
        branch=branch,
        tree_hash=tree_hash,
        key=key,
        graph_stats_dict={
            "total_nodes": nodes,
            "total_edges": nodes * 2,
            "meaningful_nodes": nodes,
            "node_counts": {},
            "edge_counts": {},
        },
    )


def test_save_dedup_same_version_same_metrics(snapshot_dir: Path) -> None:
    """Saving identical version+metrics under a new key adds no entry.

    Which of the two keys stays is kgmodule-utils' rule and is tested there.
    """
    mgr = SnapshotManager(snapshot_dir)
    s1 = _minimal_snap(mgr, nodes=100, tree_hash="h1", key="k1")
    mgr.save_snapshot(s1)
    s2 = _minimal_snap(mgr, nodes=100, tree_hash="h2", key="k2")  # same metrics
    mgr.save_snapshot(s2)
    manifest = mgr.load_manifest()
    assert len(manifest.snapshots) == 1, "dedup must keep only one entry"


def test_the_snapshot_count_does_not_read_as_a_change(tmp_path: Path) -> None:
    """``GraphStore.stats()`` counts saved snapshots; a second save adds no entry."""
    store = GraphStore(tmp_path / "graph.sqlite")
    store.write(
        [
            NodeSpec(
                node_id="fn:m.py:f", kind="function", name="f", qualname="f", source_path="m.py"
            )
        ],
        [],
    )
    mgr = SnapshotManager(tmp_path / "snapshots")
    counts = []
    for key in ("k1", "k2"):
        stats = store.stats()
        counts.append(stats["snapshot_count"])
        mgr.save_snapshot(mgr.capture(version="1.0", key=key, graph_stats_dict=stats))
    store.close()
    assert counts == [0, 1], "the count is in the stats, so it has to be ignored"
    assert len(mgr.load_manifest().snapshots) == 1


def test_save_snapshot_preserves_key_subject_and_tool(snapshot_dir: Path) -> None:
    """save_snapshot must not drop snapshot_key/subject/tool/tool_version.

    Regression test: save_snapshot rebuilds a bare ``_BaseSnapshot`` to
    normalize typed properties back to raw dicts before delegating to the
    base implementation. That rebuild used to list every base field except
    these four, so every saved file silently fell back to a tree-hash key
    with empty provenance regardless of what the caller passed to capture().
    """
    mgr = SnapshotManager(snapshot_dir)
    snap = _minimal_snap(mgr, nodes=100, tree_hash="h1", key="v0.25.0")
    snap.subject = "repo:pycode-kg"
    mgr.save_snapshot(snap)

    on_disk = json.loads((snapshot_dir / "v0.25.0.json").read_text())
    assert on_disk["key"] == "v0.25.0"
    assert on_disk["subject"] == "repo:pycode-kg"
    assert on_disk["tool"] == "pycode-kg"
    assert on_disk["tool_version"]

    manifest = mgr.load_manifest()
    assert manifest.snapshots[0]["key"] == "v0.25.0"
    assert manifest.snapshots[0]["subject"] == "repo:pycode-kg"


def test_save_force_bypasses_dedup(snapshot_dir: Path) -> None:
    """save_snapshot(force=True) always creates a new manifest entry."""
    mgr = SnapshotManager(snapshot_dir)
    s1 = _minimal_snap(mgr, nodes=100, tree_hash="h1")
    mgr.save_snapshot(s1)
    s2 = _minimal_snap(mgr, nodes=100, tree_hash="h2")
    mgr.save_snapshot(s2, force=True)
    assert len(mgr.load_manifest().snapshots) == 2


def test_save_different_metrics_creates_new_entry(snapshot_dir: Path) -> None:
    """Changing any metric (nodes, coverage, etc.) must produce a new history entry."""
    mgr = SnapshotManager(snapshot_dir)
    s1 = _minimal_snap(mgr, nodes=100, tree_hash="h1")
    mgr.save_snapshot(s1)
    s2 = _minimal_snap(mgr, nodes=150, tree_hash="h2")  # node count changed
    mgr.save_snapshot(s2)
    assert len(mgr.load_manifest().snapshots) == 2


# ---------------------------------------------------------------------------
# prune_snapshots
# ---------------------------------------------------------------------------


def _save_seq(mgr: SnapshotManager, specs: list[dict]) -> None:
    """Save a sequence of snapshots from spec dicts (nodes, tree_hash, version)."""
    for spec in specs:
        snap = Snapshot(
            branch="main",
            timestamp=spec["ts"],
            version=spec.get("version", "1.0"),
            metrics=_metrics_dict(
                total_nodes=spec["nodes"],
                total_edges=spec["nodes"] * 2,
                meaningful_nodes=spec["nodes"],
                docstring_coverage=0.8,
                node_counts={},
                edge_counts={},
                critical_issues=0,
                complexity_median=1.0,
            ),
            tree_hash=spec["hash"],
        )
        mgr.save_snapshot(snap, force=True)


def test_prune_dry_run_changes_nothing(snapshot_dir: Path) -> None:
    """prune_snapshots(dry_run=True) must not delete any files or manifest entries."""
    mgr = SnapshotManager(snapshot_dir)
    _save_seq(
        mgr,
        [
            {"nodes": 100, "hash": "h0", "ts": "2026-01-01T00:00:00+00:00"},
            {"nodes": 100, "hash": "h1", "ts": "2026-01-02T00:00:00+00:00"},  # duplicate
            {"nodes": 200, "hash": "h2", "ts": "2026-01-03T00:00:00+00:00"},
        ],
    )
    result = mgr.prune_snapshots(dry_run=True)
    assert result.dry_run is True
    assert len(mgr.load_manifest().snapshots) == 3, "dry_run must not mutate manifest"


def test_prune_removes_metric_duplicate_interior(snapshot_dir: Path) -> None:
    """Metric-duplicate interior entries (same nodes+edges as predecessor) are pruned."""
    mgr = SnapshotManager(snapshot_dir)
    _save_seq(
        mgr,
        [
            {"nodes": 100, "hash": "h0", "ts": "2026-01-01T00:00:00+00:00"},
            {"nodes": 100, "hash": "h1", "ts": "2026-01-02T00:00:00+00:00"},  # duplicate interior
            {"nodes": 200, "hash": "h2", "ts": "2026-01-03T00:00:00+00:00"},
        ],
    )
    result = mgr.prune_snapshots()
    assert "h1" in result.removed
    keys = {e["key"] for e in mgr.load_manifest().snapshots}
    assert "h1" not in keys
    assert "h0" in keys  # baseline preserved
    assert "h2" in keys  # latest preserved


def test_prune_preserves_baseline_and_latest(snapshot_dir: Path) -> None:
    """Baseline (oldest) and latest entries are never pruned even if metrics match."""
    mgr = SnapshotManager(snapshot_dir)
    _save_seq(
        mgr,
        [
            {"nodes": 100, "hash": "base", "ts": "2026-01-01T00:00:00+00:00"},
            {"nodes": 100, "hash": "last", "ts": "2026-01-02T00:00:00+00:00"},
        ],
    )
    result = mgr.prune_snapshots()
    assert "base" not in result.removed
    assert "last" not in result.removed


def test_prune_removes_orphaned_json_files(snapshot_dir: Path) -> None:
    """JSON files in the snapshots directory with no manifest entry must be deleted."""
    mgr = SnapshotManager(snapshot_dir)
    _save_seq(mgr, [{"nodes": 100, "hash": "h0", "ts": "2026-01-01T00:00:00+00:00"}])
    orphan = mgr.snapshots_dir / "orphan_deadbeef.json"
    orphan.write_text('{"key": "orphan"}')
    result = mgr.prune_snapshots()
    assert "orphan_deadbeef.json" in result.orphaned_files
    assert not orphan.exists()


def test_prune_cleans_broken_manifest_entries(snapshot_dir: Path) -> None:
    """Manifest entries whose JSON file is missing are marked broken and removed."""
    mgr = SnapshotManager(snapshot_dir)
    _save_seq(mgr, [{"nodes": 100, "hash": "h0", "ts": "2026-01-01T00:00:00+00:00"}])
    manifest = mgr.load_manifest()
    manifest.snapshots.append(
        {
            "key": "ghost",
            "branch": "main",
            "timestamp": "2020-01-01T00:00:00+00:00",
            "file": "ghost.json",
            "version": "0.1",
            "metrics": {},
        }
    )
    mgr._save_manifest(manifest)
    result = mgr.prune_snapshots()
    assert "ghost" in result.broken_entries


# ---------------------------------------------------------------------------
# diff_snapshots — issues_delta (introduced / resolved)
# ---------------------------------------------------------------------------


def test_diff_snapshots_issues_delta_introduced(snapshot_dir: Path) -> None:
    """diff_snapshots must report issues present in B but not A as 'introduced'."""
    mgr = SnapshotManager(snapshot_dir)

    def _snap_with_issues(nodes, tree_hash, ts, issues):
        snap = Snapshot(
            branch="main",
            timestamp=ts,
            version="1.0",
            metrics=_metrics_dict(
                total_nodes=nodes,
                total_edges=nodes * 2,
                meaningful_nodes=nodes,
                docstring_coverage=0.9,
                node_counts={},
                edge_counts={},
                critical_issues=len(issues),
                complexity_median=1.0,
            ),
            tree_hash=tree_hash,
            issues=issues,
        )
        mgr.save_snapshot(snap, force=True)
        return snap

    _snap_with_issues(100, "a", "2026-01-01T00:00:00+00:00", ["orphan module: foo"])
    _snap_with_issues(
        120, "b", "2026-01-02T00:00:00+00:00", ["orphan module: foo", "high coupling: bar"]
    )

    diff = mgr.diff_snapshots("a", "b")
    assert "issues_delta" in diff
    assert "high coupling: bar" in diff["issues_delta"]["introduced"]
    assert "orphan module: foo" not in diff["issues_delta"]["introduced"]


def test_diff_snapshots_issues_delta_resolved(snapshot_dir: Path) -> None:
    """diff_snapshots must report issues present in A but not B as 'resolved'."""
    mgr = SnapshotManager(snapshot_dir)

    def _snap_with_issues(nodes, tree_hash, ts, issues):
        snap = Snapshot(
            branch="main",
            timestamp=ts,
            version="1.0",
            metrics=_metrics_dict(
                total_nodes=nodes,
                total_edges=nodes * 2,
                meaningful_nodes=nodes,
                docstring_coverage=0.9,
                node_counts={},
                edge_counts={},
                critical_issues=len(issues),
                complexity_median=1.0,
            ),
            tree_hash=tree_hash,
            issues=issues,
        )
        mgr.save_snapshot(snap, force=True)

    _snap_with_issues(
        100, "a", "2026-01-01T00:00:00+00:00", ["orphan module: foo", "high coupling: bar"]
    )
    _snap_with_issues(120, "b", "2026-01-02T00:00:00+00:00", ["orphan module: foo"])

    diff = mgr.diff_snapshots("a", "b")
    assert "high coupling: bar" in diff["issues_delta"]["resolved"]
    assert "orphan module: foo" not in diff["issues_delta"]["resolved"]


# ---------------------------------------------------------------------------
# Key scheme (kgmodule-utils >= 0.19.0)
# ---------------------------------------------------------------------------


def test_capture_does_not_key_on_the_tree_hash(snapshot_dir: Path) -> None:
    """The tree hash is provenance, not an identifier.

    It is read before ``git add`` stages the snapshot, so it names a tree that
    is never committed.
    """
    mgr = SnapshotManager(snapshot_dir)
    snap = mgr.capture(
        version="0.25.0",
        branch="main",
        graph_stats_dict={"total_nodes": 3, "total_edges": 2},
        tree_hash="a" * 40,
    )
    assert snap.key != "a" * 40
    assert snap.tree_hash == "a" * 40


def test_capture_forwards_an_explicit_release_key(snapshot_dir: Path) -> None:
    mgr = SnapshotManager(snapshot_dir)
    snap = mgr.capture(
        version="0.25.0",
        branch="main",
        graph_stats_dict={"total_nodes": 3, "total_edges": 2},
        key="v0.25.0",
        subject="repo:pycode-kg",
    )
    assert snap.key == "v0.25.0"
    assert snap.subject == "repo:pycode-kg"


def test_snapshot_is_the_shared_class_and_uses_the_current_key(snapshot_dir: Path) -> None:
    """A local Snapshot subclass is what let the 0.25.0 key regression through.

    Subclassing it here to expose typed properties forces a hand-written copy
    of every shared manager method that reads those fields, and one of those
    copies dropped the key on the way to disk.
    """
    assert Snapshot is _SharedSnapshot

    mgr = SnapshotManager(snapshot_dir)
    snap = mgr.capture(
        version="0.25.0",
        branch="main",
        graph_stats_dict={"total_nodes": 3, "total_edges": 2},
        docstring_coverage=0.5,
        key="v0.25.0",
    )
    d = snap.to_dict()
    assert d["key"] == "v0.25.0"
    assert d["metrics"]["docstring_coverage"] == 0.5


# ---------------------------------------------------------------------------
# The deleted overrides: each behaviour now comes from a base extension point
#
# 0.27.0 removed __init__, capture and diff_snapshots from this module. These
# tests pin the behaviour those overrides used to provide, so a regression in
# the shared SDK surfaces here rather than in a released snapshot file.
# ---------------------------------------------------------------------------


def test_package_name_comes_from_the_class_attribute(snapshot_dir: Path) -> None:
    """Replaces the deleted __init__, whose only job was this string."""
    mgr = SnapshotManager(snapshot_dir)
    assert mgr.package_name == "pycode-kg"
    assert mgr.capture(graph_stats_dict={"total_nodes": 1}, key="k").tool == "pycode-kg"


def test_save_and_reload_persists_key_subject_and_tool(snapshot_dir: Path) -> None:
    """The round trip the 0.25.0 regression would have failed.

    save_snapshot used to rebuild the base Snapshot field by field, dropping
    key, subject, tool and tool_version on the way to disk. Assert them from
    the file, not from the in-memory object, and again after a reload.
    """
    mgr = SnapshotManager(snapshot_dir)
    snap = mgr.capture(
        version="9.9.9",
        branch="main",
        graph_stats_dict={"total_nodes": 3, "total_edges": 2},
        tree_hash="e" * 40,
        key="v9.9.9",
        subject="repo:pycode-kg",
    )
    saved = mgr.save_snapshot(snap)
    assert saved is not None and saved.name == "v9.9.9.json"

    on_disk = json.loads(saved.read_text(encoding="utf-8"))
    assert on_disk["key"] == "v9.9.9"
    assert on_disk["subject"] == "repo:pycode-kg"
    assert on_disk["tree_hash"] == "e" * 40
    assert on_disk["tool"] == "pycode-kg"
    assert on_disk["tool_version"]

    reloaded = mgr.load_snapshot("v9.9.9")
    assert reloaded is not None
    assert reloaded.key == "v9.9.9"
    assert reloaded.subject == "repo:pycode-kg"
    assert reloaded.tool == "pycode-kg"


def test_domain_metrics_collects_module_node_counts(snapshot_dir: Path, tmp_path: Path) -> None:
    """Replaces the collection the deleted capture() did inline."""
    import sqlite3

    db = tmp_path / "graph.sqlite"
    with sqlite3.connect(db) as conn:
        conn.execute("CREATE TABLE nodes (module_path TEXT)")
        conn.executemany("INSERT INTO nodes VALUES (?)", [("src/a.py",), ("src/a.py",)])

    snap = SnapshotManager(snapshot_dir, db_path=db).capture(
        graph_stats_dict={"total_nodes": 2}, key="k"
    )
    assert snap.metrics["module_node_counts"] == {"src/a.py": 2}


def test_capture_signature_is_the_base_signature(snapshot_dir: Path) -> None:
    """The trap the _domain_metrics hook exists to close.

    A capture() override restating the signature is what let ``key=`` fall into
    **extra_metrics and ship 0.25.0 keyed on a tree hash. With no override, an
    unnamed keyword cannot shadow a named base parameter.
    """
    mgr = SnapshotManager(snapshot_dir)
    snap = mgr.capture(graph_stats_dict={"total_nodes": 1}, key="v1.2.3", subject="repo:x")
    assert snap.key == "v1.2.3"
    assert snap.subject == "repo:x"
    assert "key" not in snap.metrics
    assert "subject" not in snap.metrics


def _save_pair(mgr: SnapshotManager, m_a: dict, m_b: dict, i_a: list, i_b: list) -> None:
    """Save two snapshots. Metric dicts are passed as extra_metrics keywords.

    Not through ``graph_stats_dict``: ``_domain_metrics`` runs between the two
    and overwrites ``module_node_counts`` with what SQLite reports, which is
    empty in a test with no database. An explicit keyword wins over both, which
    is the documented precedence.
    """
    for key, metrics, issues in (("dl_a", m_a, i_a), ("dl_b", m_b, i_b)):
        mgr.save_snapshot(mgr.capture(key=key, issues=issues, **metrics), force=True)


def test_diff_carries_timestamp_and_issues_delta(snapshot_dir: Path) -> None:
    """Replaces two of the three things the deleted diff_snapshots added."""
    mgr = SnapshotManager(snapshot_dir)
    _save_pair(
        mgr,
        {"total_nodes": 1},
        {"total_nodes": 2},
        ["kept", "gone"],
        ["kept", "new"],
    )
    result = mgr.diff_snapshots("dl_a", "dl_b")
    assert result["a"]["timestamp"] and result["b"]["timestamp"]
    assert result["issues_delta"] == {"introduced": ["new"], "resolved": ["gone"]}


def test_diff_carries_module_node_counts_delta(snapshot_dir: Path) -> None:
    """Replaces the third: the hand-rolled changed-keys-only dict diff."""
    mgr = SnapshotManager(snapshot_dir)
    _save_pair(
        mgr,
        {"total_nodes": 1, "module_node_counts": {"a.py": 5, "same.py": 2, "gone.py": 4}},
        {"total_nodes": 2, "module_node_counts": {"a.py": 8, "same.py": 2, "new.py": 1}},
        [],
        [],
    )
    result = mgr.diff_snapshots("dl_a", "dl_b")
    assert result["module_node_counts_delta"] == {"a.py": 3, "gone.py": -4, "new.py": 1}


def test_domain_metrics_overrides_a_stale_stats_value(snapshot_dir: Path, tmp_path: Path) -> None:
    """SQLite is the source of truth for module_node_counts, not graph stats.

    Precedence is graph_stats_dict, then _domain_metrics, then extra_metrics.
    """
    import sqlite3

    db = tmp_path / "graph.sqlite"
    with sqlite3.connect(db) as conn:
        conn.execute("CREATE TABLE nodes (module_path TEXT)")
        conn.execute("INSERT INTO nodes VALUES ('src/real.py')")

    mgr = SnapshotManager(snapshot_dir, db_path=db)
    snap = mgr.capture(
        graph_stats_dict={"total_nodes": 1, "module_node_counts": {"stale.py": 99}}, key="k"
    )
    assert snap.metrics["module_node_counts"] == {"src/real.py": 1}

    explicit = mgr.capture(key="k2", module_node_counts={"caller.py": 7})
    assert explicit.metrics["module_node_counts"] == {"caller.py": 7}


def test_legacy_coverage_keyword_still_works_and_warns(snapshot_dir: Path) -> None:
    """``coverage=`` was this class's public keyword until 0.27.0.

    The capture() override that renamed it is gone. Without capture_aliases the
    old name would land in metrics as a dead ``coverage`` key with no error and
    ``docstring_coverage`` missing entirely.
    """
    mgr = SnapshotManager(snapshot_dir)
    with pytest.warns(DeprecationWarning, match="docstring_coverage"):
        snap = mgr.capture(graph_stats_dict={"total_nodes": 1}, key="k", coverage=0.85)
    assert snap.metrics["docstring_coverage"] == 0.85
    assert "coverage" not in snap.metrics


# ---------------------------------------------------------------------------
# --sqlite must anchor to --repo, not to the working directory
# ---------------------------------------------------------------------------


def test_graph_default_anchors_to_repo_not_cwd(tmp_path: Path) -> None:
    """``--repo`` decides the graph read, not the directory you happen to be in.

    ``--sqlite`` defaults to the relative ``.pycodekg/graph.sqlite``, which
    click resolves against the cwd, while ``--repo`` decides where the snapshot
    is filed. Before this was anchored, running
    ``pycodekg snapshot save 1.0.0 --repo /other/project`` from inside this repo
    read *this* repo's graph and wrote the result into */other/project*'s
    snapshots directory: metrics from one project, provenance claiming another,
    and no error either way.
    """
    from pycode_kg.cli.cmd_snapshot import _graph_for_repo

    repo_root = tmp_path / "other-project"
    repo_root.mkdir()
    assert _graph_for_repo(".pycodekg/graph.sqlite", repo_root) == (
        repo_root / ".pycodekg" / "graph.sqlite"
    )


def test_graph_default_is_repo_relative_through_the_cli(tmp_path: Path) -> None:
    """Same rule, exercised through click so the parameter source is real."""
    import click
    from click.testing import CliRunner

    seen: dict[str, Path] = {}

    @click.command()
    @click.option("--repo", default=".")
    @sqlite_option
    def probe(repo: str, sqlite: str) -> None:
        from pycode_kg.cli.cmd_snapshot import _graph_for_repo

        seen["path"] = _graph_for_repo(sqlite, Path(repo).resolve())

    other = tmp_path / "other-project"
    other.mkdir()
    runner = CliRunner()

    # Default: anchored to --repo.
    assert runner.invoke(probe, ["--repo", str(other)]).exit_code == 0
    assert seen["path"] == other / ".pycodekg" / "graph.sqlite"

    # Explicit: honoured verbatim, even when it matches the default string.
    assert (
        runner.invoke(probe, ["--repo", str(other), "--sqlite", ".pycodekg/graph.sqlite"]).exit_code
        == 0
    )
    assert seen["path"] == Path(".pycodekg/graph.sqlite")

    # Explicit absolute path elsewhere: honoured.
    elsewhere = tmp_path / "elsewhere.sqlite"
    assert runner.invoke(probe, ["--repo", str(other), "--sqlite", str(elsewhere)]).exit_code == 0
    assert seen["path"] == elsewhere
