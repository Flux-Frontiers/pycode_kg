"""lexical.py -- BM25 keyword search over source code.

The vector index embeds a node's name, path and docstring, never its body, so
an identifier, error message or config key that appears only inside a function
is invisible to it. This module indexes the source text itself in an FTS5
table inside ``graph.sqlite``, and :class:`ChannelIndex` lets ``query()`` and
``pack()`` seed from that table, from the vectors, or from both.

Author: Eric G. Suchanek, PhD

License: Elastic 2.0
"""

from __future__ import annotations

import re
from collections.abc import Callable
from pathlib import Path
from typing import Final

from kg_utils.devicepack import rrf_fuse
from kg_utils.pipeline import read_source

from pycode_kg.index import SeedHit, SemanticIndex
from pycode_kg.store import GraphStore

#: Where ``query()`` and ``pack()`` may take their seeds from.
CHANNELS: Final = ("hybrid", "dense", "lexical")

#: Node kinds with a body to search.
LEXICAL_KINDS: Final = ("module", "class", "function", "method")

#: How deep each channel is read before the two are fused, at least. Chosen on
#: 36 ContextBench tasks kept apart from the ones we report results on.
FUSION_DEPTH: Final = 15

_WORD_RE = re.compile(r"[^\W\d]\w*|\d+")
_PART_RE = re.compile(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+|\d+")

# Contentless: the source is on disk already, so only the inverted index is
# stored. code_fts_ids maps its rowids back to node ids.
_SCHEMA_SQL = """
DROP TABLE IF EXISTS code_fts;
DROP TABLE IF EXISTS code_fts_ids;
CREATE VIRTUAL TABLE code_fts USING fts5(
    text, content='', tokenize="unicode61 remove_diacritics 0 tokenchars '_'"
);
CREATE TABLE code_fts_ids (rowid INTEGER PRIMARY KEY, id TEXT NOT NULL);
"""


def code_words(text: str) -> list[str]:
    """Split code or prose into lower-cased search terms.

    An identifier yields itself and its parts, so ``parseHTTPHeader`` and
    ``parse_http_header`` both match a search for "http header".

    :param text: Source code or a query.
    :return: Terms in order, repeats kept.
    """
    out: list[str] = []
    for token in _WORD_RE.findall(text):
        out.append(token.lower())
        parts = [p.lower() for p in _PART_RE.findall(token) if len(p) > 1]
        if len(parts) > 1:
            out.extend(parts)
    return out


def build_lexical_index(store: GraphStore, repo_root: Path) -> int:
    """Rebuild the keyword index over every node's own source text.

    Lines inside a member that is a node itself count for the member only, so
    a class is found by its attributes and docstring, not by its methods. A
    module contributes its path and docstring; its other top-level code is not
    indexed, because a long module's snippet is a summary that would not show it.

    Runs in full on every build: it embeds nothing, so it costs little beside
    the extraction before it.

    :param store: The graph just written.
    :param repo_root: Root the nodes' module paths are relative to.
    :return: Number of nodes indexed.
    """
    con = store.con
    con.executescript(_SCHEMA_SQL)
    marks = ", ".join("?" * len(LEXICAL_KINDS))
    nodes = con.execute(
        "SELECT id, kind, module_path, lineno, end_lineno, docstring FROM nodes"
        f" WHERE kind IN ({marks}) AND module_path IS NOT NULL ORDER BY module_path, id",
        LEXICAL_KINDS,
    ).fetchall()
    inner = _member_spans(store)
    path, lines = None, []
    count = 0
    for node_id, kind, module_path, lineno, end_lineno, docstring in nodes:
        if module_path != path:
            path, lines = module_path, read_source(repo_root / module_path)[0]
        if kind == "module":
            body = docstring or ""
        elif lineno is None:
            continue
        else:
            own = lines[lineno - 1 : end_lineno or lineno]
            for start, end in inner.get(node_id, ()):
                own[start - lineno : end - lineno + 1] = [""] * (end - start + 1)
            body = "\n".join(own)
        count += 1
        text = " ".join(code_words(f"{module_path}\n{body}"))
        con.execute("INSERT INTO code_fts (rowid, text) VALUES (?, ?)", (count, text))
        con.execute("INSERT INTO code_fts_ids VALUES (?, ?)", (count, node_id))
    con.commit()
    return count


def _member_spans(store: GraphStore) -> dict[str, list[tuple[int, int]]]:
    """Line spans of the classes, functions and methods directly inside each node.

    :param store: The graph.
    :return: Container id mapped to its members' ``(first, last)`` lines.
    """
    spans: dict[str, list[tuple[int, int]]] = {}
    for src, start, end in store.con.execute(
        "SELECT e.src, n.lineno, n.end_lineno FROM edges e JOIN nodes n ON n.id = e.dst"
        " WHERE e.rel = 'CONTAINS' AND n.kind IN ('class', 'function', 'method')"
        " AND n.lineno IS NOT NULL AND n.end_lineno IS NOT NULL"
    ):
        spans.setdefault(src, []).append((start, end))
    return spans


def has_lexical_index(store: GraphStore) -> bool:
    """Whether the graph was built with a keyword index.

    :param store: The graph to look in.
    :return: False for a graph built before pycode-kg had one.
    """
    row = store.con.execute("SELECT 1 FROM sqlite_master WHERE name = 'code_fts'").fetchone()
    return row is not None


def search_lexical(store: GraphStore, q: str, k: int) -> list[tuple[str, float]]:
    """The best nodes for a query by BM25 over their source text.

    :param q: Raw query text; any term may match.
    :param store: The graph to search.
    :param k: Most nodes to return.
    :return: ``(node id, score)`` pairs, best first, higher is better.
    """
    terms = dict.fromkeys(code_words(q))
    if not terms:
        return []
    match = " OR ".join(f'"{t}"' for t in terms)
    rows = store.con.execute(
        "SELECT i.id, -bm25(code_fts) AS score FROM code_fts"
        " JOIN code_fts_ids i ON i.rowid = code_fts.rowid"
        " WHERE code_fts MATCH ? ORDER BY bm25(code_fts), i.id LIMIT ?",
        (match, k),
    ).fetchall()
    return [(r[0], float(r[1])) for r in rows]


class ChannelIndex:
    """Seeds one search from keywords, vectors or both.

    Stands in for the :class:`~pycode_kg.index.SemanticIndex` that
    ``KGModule.query()`` and ``pack()`` search.

    Those rank by distance, but a fused rank has none. So the n-th fused seed
    carries the n-th smallest vector distance: scores keep the scale that
    ``min_score`` expects, in the fused order. Keyword-only seeds get
    ``1 - score / best score``.

    :param dense: Returns the vector index. Called only when a channel needs
        it, so keyword search never loads the embedding model.
    :param store: The graph, which holds the keyword index.
    :param q: The query as typed; ``search()`` is given a normalized copy
        whose identifiers are already split.
    :param channels: One of :data:`CHANNELS`.
    """

    def __init__(
        self, dense: Callable[[], SemanticIndex], store: GraphStore, q: str, channels: str
    ) -> None:
        self._dense = dense
        self._store = store
        self._q = q
        self._channels = channels

    def search(self, query: str, k: int = 8) -> list[SeedHit]:
        """The ``k`` best seeds from the chosen channels.

        :param query: Normalized query, used for the vectors.
        :param k: Number of seeds.
        :return: Hits, best first.
        """
        if self._channels == "lexical":
            scored = search_lexical(self._store, self._q, k)
            return [
                self._hit(node_id, 1.0 - score / scored[0][1], rank)
                for rank, (node_id, score) in enumerate(scored)
            ]
        depth = max(k, FUSION_DEPTH)
        dense = self._dense().search(query, k=depth)
        if not dense:
            return []
        lexical = [node_id for node_id, _ in search_lexical(self._store, self._q, depth)]
        fused = rrf_fuse([h.id for h in dense], lexical, k)
        distances = sorted(h.distance for h in dense)
        return [
            self._hit(node_id, distances[min(rank, len(distances) - 1)], rank)
            for rank, node_id in enumerate(fused)
        ]

    def _hit(self, node_id: str, distance: float, rank: int) -> SeedHit:
        n = self._store.node(node_id) or {}
        return SeedHit(
            id=node_id,
            kind=n.get("kind") or "",
            name=n.get("name") or "",
            qualname=n.get("qualname") or "",
            module_path=n.get("module_path") or "",
            distance=distance,
            rank=rank,
        )
