#!/usr/bin/env python3
"""
kg.py

PyCodeKG — concrete KGModule implementation for Python codebases.

Owns the Python-specific extraction layer (CodeGraph / AST) and delegates
all generic infrastructure (SQLite, sqlite-vec, hybrid query, snippet packing)
to the KGModule base class.

Also re-exports the result types (BuildStats, QueryResult, Snippet,
SnippetPack) from module.types for backwards API compatibility.

Author: Eric G. Suchanek, PhD

License: Elastic 2.0
"""

from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path
from typing import Any, cast

from pycode_kg.graph import CodeGraph
from pycode_kg.index import Embedder, SemanticIndex
from pycode_kg.lexical import CHANNELS, ChannelIndex, has_lexical_index
from pycode_kg.module.base import KGModule
from pycode_kg.module.extractor import KGExtractor, PyCodeKGExtractor
from pycode_kg.module.types import (
    BuildStats,
    QueryResult,
    Snippet,
    SnippetPack,
)
from pycode_kg.pycodekg import DEFAULT_MODEL
from pycode_kg.store import DEFAULT_K, CodeStore, GraphStore

# ---------------------------------------------------------------------------
# Re-export result types for backwards compatibility
# (code that does ``from pycode_kg.kg import BuildStats`` keeps working)
# ---------------------------------------------------------------------------

__all__ = [
    "PyCodeKG",
    "BuildStats",
    "QueryResult",
    "Snippet",
    "SnippetPack",
]

# ---------------------------------------------------------------------------
# Python-specific kind priority
# ---------------------------------------------------------------------------

_PYCODEKG_KIND_PRIORITY: dict[str, int] = {
    "function": 0,
    "method": 1,
    "class": 2,
    "module": 3,
    "symbol": 4,
}


# The query being seeded and its channels, set only while query() or pack()
# runs. A context variable, because one server thread must not see another's.
_SEEDING: ContextVar[tuple[str, str] | None] = ContextVar("pycodekg_seeding", default=None)


# ---------------------------------------------------------------------------
# PyCodeKG — concrete KGModule for Python
# ---------------------------------------------------------------------------


class PyCodeKG(KGModule):
    """
    Top-level orchestrator for the Code Knowledge Graph.

    Subclasses :class:`~pycode_kg.module.base.KGModule` and provides the
    Python-AST-specific extraction layer via :class:`PyCodeKGExtractor`.
    All generic infrastructure — SQLite persistence, sqlite-vec indexing,
    hybrid query, snippet packing, snapshots — is inherited from
    :class:`~pycode_kg.module.base.KGModule`.

    Typical usage::

        kg = PyCodeKG(repo_root="/path/to/repo")
        stats = kg.build(wipe=True)
        print(stats)

        result = kg.query("database connection setup")
        result.print_summary()

        pack = kg.pack("configuration loading")
        pack.save("context.md")

    :param repo_root: Repository root directory.
    :param db_path: SQLite database path (defaults to
        ``<repo_root>/.pycodekg/graph.sqlite``).
    :param vectors_path: sqlite-vec vector store path (defaults to
        ``<repo_root>/.pycodekg/vectors.sqlite``).
    :param model: Sentence-transformer model name.
    :param embedder: An embedder to use in place of loading ``model``; a
        caller that serves many KGs passes the one it already holds.
    """

    _default_dir = ".pycodekg"

    def __init__(
        self,
        repo_root: str | Path,
        db_path: str | Path | None = None,
        vectors_path: str | Path | None = None,
        *,
        model: str = DEFAULT_MODEL,
        embedder: Embedder | None = None,
    ) -> None:
        """Initialise ``PyCodeKG`` and resolve all paths.

        :param repo_root: Repository root directory; resolved to an absolute path.
        :param db_path: Path to the SQLite database file.
        :param vectors_path: Path to the sqlite-vec vector store file.
        :param model: Sentence-transformer model name used for embedding.
        :param embedder: An embedder to use in place of loading ``model``.
        """
        super().__init__(
            repo_root,
            db_path=db_path,
            model=model,
            vector_backend="sqlite-vec",
            embedder=embedder,
        )
        if vectors_path is not None:
            self.vectors_path = Path(vectors_path)
        # Backwards-compatible cached CodeGraph (direct access still works)
        self._graph: CodeGraph | None = None

    # ------------------------------------------------------------------
    # KGModule abstract interface
    # ------------------------------------------------------------------

    def make_extractor(self) -> KGExtractor:
        """Return a PyCodeKGExtractor for this repository.

        :return: :class:`PyCodeKGExtractor` targeting :attr:`repo_root`.
        """
        return PyCodeKGExtractor(self.repo_root)

    def kind(self) -> str:
        """Return the KG kind string.

        :return: ``"code"``
        """
        return "code"

    def analyze(self, *, include_edge_provenance: bool = False) -> str:
        """Run full nine-phase architectural analysis and return Markdown.

        Delegates to :class:`~pycode_kg.pycodekg_thorough_analysis.PyCodeKGAnalyzer`.
        This is the same analysis produced by ``pycodekg analyze``.

        :param include_edge_provenance: Annotate edges with confidence metadata.
        :return: Markdown-formatted architectural analysis report.
        """
        try:
            from io import StringIO  # noqa: PLC0415

            from rich.console import Console  # noqa: PLC0415

            from pycode_kg.pycodekg_thorough_analysis import (  # noqa: PLC0415
                PyCodeKGAnalyzer,
            )

            silent = Console(file=StringIO(), highlight=False)
            analyzer = PyCodeKGAnalyzer(self, console=silent)
            analyzer.run_analysis()
            return analyzer.to_markdown()
        except Exception as exc:  # noqa: BLE001
            return f"# PyCodeKG Analysis\n\nAnalysis failed: {exc}\n"

    @property
    def store(self) -> GraphStore:
        """The graph store, lazily opened, whose expansion crosses files."""
        if self._store is None:
            self._store = CodeStore(self.db_path)
        return self._store

    # ------------------------------------------------------------------
    # Search channels
    # ------------------------------------------------------------------

    @property
    def index(self) -> SemanticIndex:
        """The vector index, or a view over the chosen channels during a search."""
        request = _SEEDING.get()
        if request is None:
            return super().index
        view = ChannelIndex(lambda: super(PyCodeKG, self).index, self.store, *request)
        return cast(SemanticIndex, view)

    @contextmanager
    def _seeding(self, q: str, channels: str) -> Generator[None]:
        """Make :attr:`index` seed from *channels* inside the ``with`` block.

        :param q: The query as typed.
        :param channels: One of :data:`~pycode_kg.lexical.CHANNELS`.
        :raises ValueError: If *channels* is unknown, or is ``"lexical"`` on a
            graph built without a keyword index.
        """
        if channels not in CHANNELS:
            raise ValueError(f"channels must be one of {', '.join(CHANNELS)}; got {channels!r}")
        if channels != "dense" and not has_lexical_index(self.store):
            if channels == "lexical":
                raise ValueError("this graph has no keyword index; run `pycodekg build` again")
            channels = "dense"
        token = _SEEDING.set((q, channels) if channels != "dense" else None)
        try:
            yield
        finally:
            _SEEDING.reset(token)

    def query(
        self, q: str, *, k: int = DEFAULT_K, channels: str = "dense", **kwargs: Any
    ) -> QueryResult:
        """Search the graph: seed, then expand along its edges.

        :param q: Natural-language query, or code: an identifier, an error message.
        :param k: Number of seeds.
        :param channels: ``"dense"`` (default) seeds from vectors; ``"lexical"``
            from keywords in the source code, without loading the model;
            ``"hybrid"`` from both, fused by rank. A graph built without a
            keyword index answers ``"hybrid"`` as ``"dense"``.
        :param kwargs: Passed to :meth:`kg_utils.pipeline.KGModule.query`.
        :return: :class:`~kg_utils.types.QueryResult`.
        """
        with self._seeding(q, channels):
            return super().query(q, k=k, **kwargs)

    def pack(
        self, q: str, *, k: int = DEFAULT_K, channels: str = "dense", **kwargs: Any
    ) -> SnippetPack:
        """Search the graph and return source snippets.

        :param q: Natural-language query, or code: an identifier, an error message.
        :param k: Number of seeds.
        :param channels: Where seeds come from; see :meth:`query`.
        :param kwargs: Passed to :meth:`kg_utils.pipeline.KGModule.pack`.
        :return: :class:`~kg_utils.types.SnippetPack`.
        """
        with self._seeding(q, channels):
            return super().pack(q, k=k, **kwargs)

    # ------------------------------------------------------------------
    # Python-specific overrides
    # ------------------------------------------------------------------

    def _kind_priority(self, kind: str) -> int:
        """Return Python-specific node kind sort priority.

        :param kind: Node kind string.
        :return: Integer priority (lower = ranked first).
        """
        return _PYCODEKG_KIND_PRIORITY.get(kind, 99)

    # _post_build_hook is inherited from module.base.KGModule, which runs
    # resolve_symbols_pruned() — resolution plus builtin-method-lookalike
    # pruning (see pycode_kg.resolution).  A local override existed here that
    # merely duplicated the base behaviour; it is gone.

    # ------------------------------------------------------------------
    # Backwards-compatible CodeGraph property
    # ------------------------------------------------------------------

    @property
    def graph(self) -> CodeGraph:
        """Python AST extraction layer (lazy, cached).

        Kept for backwards compatibility with code that accesses
        ``kg.graph`` directly.  The build pipeline uses
        :meth:`make_extractor` instead.
        """
        if self._graph is None:
            self._graph = CodeGraph(self.repo_root)
        return self._graph

    # ------------------------------------------------------------------
    # Repr
    # ------------------------------------------------------------------

    def __repr__(self) -> str:
        """Return an unambiguous string representation.

        :return: ``PyCodeKG(repo_root=..., db_path=..., vectors_path=..., model=...)``.
        """
        return (
            f"PyCodeKG(repo_root={self.repo_root!r}, "
            f"db_path={self.db_path!r}, "
            f"vectors_path={self.vectors_path!r}, "
            f"model={self.model_name!r})"
        )
