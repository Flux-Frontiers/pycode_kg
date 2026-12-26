"""pycode_kg/store.py — The graph store, with expansion that follows calls across files.

Re-exports GraphStore from kg_utils.store and adds :class:`CodeStore`, the
store PyCodeKG searches.

Author: Eric G. Suchanek, PhD

License: Elastic 2.0
"""

from collections.abc import Iterable

from kg_utils.store import (  # noqa: F401
    DEFAULT_RELS,
    GraphStore,
    ProvMeta,
)

# Seeds per search. kg_utils defaults to 8; on the ContextBench retrieval tasks
# 15 found more of the needed files (kgrag_priv docs/benchmarks/CONTEXTBENCH.md).
DEFAULT_K = 15


class CodeStore(GraphStore):
    """A graph store whose expansion follows a call to the definition it names.

    A call into another file points at a ``sym:`` stub, and a ``RESOLVES_TO``
    edge joins the stub to the definition. The base class stops at the stub,
    so its expansion never leaves the file it starts in.
    """

    def expand(
        self,
        seed_ids: Iterable[str],
        *,
        hop: int = 1,
        rels: tuple[str, ...] = DEFAULT_RELS,
    ) -> dict[str, ProvMeta]:
        """Expand the graph from *seed_ids* up to *hop* hops.

        A call and the stub it resolves through count as one hop, from caller
        to callee only: the callers of a node's name are what ``callers()`` is
        for, and a popular name has too many to add to a search.

        :param seed_ids: Starting node IDs (hop 0), best match first.
        :param hop: Maximum number of hops to traverse.
        :param rels: Edge relation types to follow. Calls are followed into
            other files only when this includes ``CALLS``.
        :return: ``{node_id: ProvMeta}`` for all reachable nodes.
        """
        meta = super().expand(seed_ids, hop=0, rels=rels)
        frontier = list(meta)
        for h in range(1, hop + 1):
            reached = {
                node_id: prov.via_seed
                for node_id, prov in super().expand(frontier, hop=1, rels=rels).items()
            }
            if "CALLS" in rels:
                for node_id in frontier:
                    for callee in self._resolved_callees(node_id):
                        reached.setdefault(callee, node_id)
            new = [n for n in reached if n not in meta]
            for node_id in new:
                via_seed = meta[reached[node_id]].via_seed
                meta[node_id] = ProvMeta(best_hop=h, via_seed=via_seed)
            frontier = new
        return meta

    def _resolved_callees(self, node_id: str) -> list[str]:
        """Definitions that a node's calls resolve to through ``sym:`` stubs.

        :param node_id: The calling node.
        :return: Definition ids, sorted.
        """
        rows = self.con.execute(
            "SELECT DISTINCT r.dst FROM edges c"
            " JOIN edges r ON r.src = c.dst AND r.rel = 'RESOLVES_TO'"
            " WHERE c.src = ? AND c.rel = 'CALLS' ORDER BY r.dst",
            (node_id,),
        ).fetchall()
        return [row[0] for row in rows]
