"""Graph expansion follows a call into the file that defines the callee."""

from __future__ import annotations

from pathlib import Path

import pytest
from kg_utils.testing import HashEmbedder

from pycode_kg import PyCodeKG

_FILES = {
    "pkg/__init__.py": "",
    "pkg/store.py": '''
def write_ledger(row):
    """Persist a row."""
    return checksum_row(row)


def checksum_row(row):
    """Hash it."""
    return hash(row)
''',
    "pkg/api.py": '''
from pkg.store import write_ledger


def handle_request(req):
    """Entry point."""
    print(req)
    return write_ledger(req)


def other_entry(req):
    """Second entry point."""
    return write_ledger(req)
''',
}
API = "fn:pkg/api.py:handle_request"
OTHER = "fn:pkg/api.py:other_entry"
WRITE = "fn:pkg/store.py:write_ledger"
CHECKSUM = "fn:pkg/store.py:checksum_row"


@pytest.fixture
def kg(tmp_path: Path):
    for name, source in _FILES.items():
        path = tmp_path / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(source)
    with PyCodeKG(tmp_path, embedder=HashEmbedder()) as graph:
        graph.build(wipe=True)
        yield graph


def test_one_hop_reaches_the_callee_in_another_file(kg):
    meta = kg.store.expand([API], hop=1)
    assert (meta[WRITE].best_hop, meta[WRITE].via_seed) == (1, API)
    assert CHECKSUM not in meta


def test_the_second_hop_goes_on_from_the_callee(kg):
    meta = kg.store.expand([API], hop=2)
    assert (meta[CHECKSUM].best_hop, meta[CHECKSUM].via_seed) == (2, API)


def test_callers_in_another_file_are_not_pulled_in(kg):
    assert API not in kg.store.expand([WRITE], hop=1)


def test_only_with_calls_among_the_relations(kg):
    assert WRITE not in kg.store.expand([API], hop=1, rels=("CONTAINS", "IMPORTS"))


def test_hop_zero_is_the_seeds_alone(kg):
    assert list(kg.store.expand([API, WRITE], hop=0)) == [API, WRITE]


def test_a_node_two_seeds_reach_is_credited_to_the_better_one(kg):
    assert kg.store.expand([OTHER, API], hop=1)[WRITE].via_seed == OTHER


def test_pack_shows_the_callee(kg):
    pack = kg.pack("entry point request", channels="lexical", k=1)
    assert pack.nodes[0]["module_path"] == "pkg/api.py"
    assert WRITE in {n["id"] for n in pack.nodes}
