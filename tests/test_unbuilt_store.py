"""A command that reads a graph refuses one that was never built, and creates nothing."""

from __future__ import annotations

from pathlib import Path

import pytest
from click.testing import CliRunner
from kg_utils.store import GraphStore

from pycode_kg.cli.main import cli

COMMANDS = [
    ["query", "x"],
    ["pack", "x"],
    ["explain", "fn:a:b"],
    ["analyze"],
    ["architecture"],
    ["centrality"],
    ["build-index"],
    ["snapshot", "save", "0.1.0"],
    ["viz-export"],
    ["viz3d"],
    ["quilt"],
]


@pytest.fixture(autouse=True)
def _in_tmp(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Run from an empty folder, with a home of its own for the reports some commands write."""
    repo = tmp_path / "repo"
    repo.mkdir()
    monkeypatch.chdir(repo)
    monkeypatch.setenv("HOME", str(tmp_path / "home"))


def _files(root: Path) -> list[str]:
    return sorted(str(p.relative_to(root)) for p in root.rglob("*"))


@pytest.mark.parametrize("args", COMMANDS, ids=" ".join)
def test_an_unbuilt_folder_is_refused_and_left_alone(args: list[str]) -> None:
    result = CliRunner().invoke(cli, args)
    assert result.exit_code == 1, result.output
    assert isinstance(result.exception, SystemExit)
    assert "pycodekg build" in " ".join(result.output.split())
    assert _files(Path.cwd()) == []


@pytest.mark.parametrize("args", COMMANDS, ids=" ".join)
def test_an_empty_graph_is_refused_like_a_missing_one(args: list[str]) -> None:
    """An interrupted build leaves a graph file with no nodes."""
    db = Path.cwd() / ".pycodekg" / "graph.sqlite"
    db.parent.mkdir()
    with GraphStore(db) as store:
        store.write([], [], wipe=True)
    before = _files(Path.cwd())

    result = CliRunner().invoke(cli, args)
    assert result.exit_code == 1, result.output
    assert isinstance(result.exception, SystemExit)
    assert "pycodekg build" in " ".join(result.output.split())
    assert _files(Path.cwd()) == before
