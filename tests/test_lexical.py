"""Keyword search over source code, alone and fused with the vector index."""

from __future__ import annotations

from pathlib import Path

import pytest
from kg_utils.testing import HashEmbedder

from pycode_kg import PyCodeKG
from pycode_kg.lexical import code_words, search_lexical

_FILES = {
    "store.py": '''
def load(path):
    """Read settings."""
    raise RuntimeError("quota ledger exhausted")


def save(path):
    """Write settings."""
    return parseHTTPHeader(path)
''',
    "other.py": '''
class Other:
    """Unrelated."""

    def run(self):
        """Read settings from somewhere."""
        return retry_budget_ms
''',
}


class _NoModel(HashEmbedder):
    def embed_texts(self, texts: list[str], encode_batch_size: int = 64) -> list[list[float]]:
        raise AssertionError("the embedding model was used")


def _ids(result) -> list[str]:
    return [n["id"] for n in result.nodes]


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    for name, source in _FILES.items():
        (tmp_path / name).write_text(source)
    return tmp_path


@pytest.fixture
def kg(repo: Path):
    with PyCodeKG(repo, embedder=HashEmbedder()) as graph:
        graph.build(wipe=True)
        yield graph


def test_code_words_keeps_the_identifier_and_its_parts():
    assert code_words("parseHTTPHeader(max_len)") == [
        "parsehttpheader",
        "parse",
        "http",
        "header",
        "max_len",
        "max",
        "len",
    ]


@pytest.mark.parametrize("q", ["retry_budget_ms", "retry budget", "RETRY_BUDGET_MS"])
def test_lexical_finds_text_only_in_a_body(kg, q):
    assert "m:other.py:Other.run" in _ids(kg.query(q, channels="lexical", hop=0, k=2))


def test_exact_identifier_ranks_its_definition_first(kg):
    assert _ids(kg.query("Other.run", channels="lexical", hop=0, k=3))[0].startswith(
        ("m:other.py", "cls:other.py")
    )


def test_lexical_never_uses_the_model(repo, kg):
    with PyCodeKG(repo, embedder=_NoModel()) as graph:
        pack = graph.pack("quota ledger exhausted", channels="lexical", hop=1)
    assert pack.nodes[0]["id"] == "fn:store.py:load"


def test_hybrid_adds_keyword_hits(kg):
    q = "quota ledger exhausted"
    assert _ids(kg.query(q, channels="hybrid", hop=0, k=1)) == ["fn:store.py:load"]


def test_default_is_dense(kg):
    q = "quota ledger exhausted"
    assert _ids(kg.query(q, hop=0, k=2)) == _ids(kg.query(q, hop=0, k=2, channels="dense"))


def test_hybrid_scores_fall_with_rank(kg):
    scores = [
        n["relevance"]["score"]
        for n in kg.query("read settings", channels="hybrid", hop=0, k=5).nodes
    ]
    assert scores == sorted(scores, reverse=True)


def test_dense_is_the_vector_index_unchanged(kg):
    hits = [h.id for h in kg.index.search("read settings", k=3)]
    assert _ids(kg.query("read settings", channels="dense", hop=0, k=3, max_nodes=3)) == hits


def test_query_text_is_never_fts_syntax(kg):
    assert _ids(kg.query('NEAR("quota" AND ledger*) OR -x:', channels="lexical", hop=0))
    assert _ids(kg.query("?!", channels="lexical", hop=0)) == []


def test_graph_without_a_keyword_index(kg):
    before = _ids(kg.query("read settings", channels="dense", hop=0))
    kg.store.con.executescript("DROP TABLE code_fts; DROP TABLE code_fts_ids;")
    assert _ids(kg.query("read settings", channels="hybrid", hop=0)) == before
    with pytest.raises(ValueError, match="pycodekg build"):
        kg.query("read settings", channels="lexical")


def test_unknown_channel(kg):
    with pytest.raises(ValueError, match="hybrid, dense, lexical"):
        kg.pack("x", channels="keyword")


def test_rebuild_replaces_the_keyword_index(repo, kg):
    (repo / "store.py").write_text("def load():\n    return new_marker\n")
    kg.build(wipe=True)
    assert search_lexical(kg.store, "ledger", 5) == []
    assert [i for i, _ in search_lexical(kg.store, "new_marker", 5)] == ["fn:store.py:load"]


def test_a_method_body_does_not_count_for_its_class(kg):
    assert [i for i, _ in search_lexical(kg.store, "retry_budget_ms", 5)] == [
        "m:other.py:Other.run"
    ]
