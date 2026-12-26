"""Every way to search starts from the same number of seeds."""

import inspect

import pytest

from pycode_kg import mcp_server
from pycode_kg.cli.cmd_query import pack as pack_command
from pycode_kg.cli.cmd_query import query as query_command
from pycode_kg.kg import PyCodeKG
from pycode_kg.store import DEFAULT_K


@pytest.mark.parametrize(
    "function", [PyCodeKG.query, PyCodeKG.pack, mcp_server.query, mcp_server.pack]
)
def test_functions_share_the_default(function) -> None:
    assert inspect.signature(function).parameters["k"].default == DEFAULT_K


@pytest.mark.parametrize("command", [query_command, pack_command])
def test_commands_share_the_default(command) -> None:
    assert next(p.default for p in command.params if p.name == "k") == DEFAULT_K


@pytest.mark.parametrize("function", [mcp_server.query, mcp_server.pack])
def test_tool_docs_name_the_default(function) -> None:
    assert f"default {DEFAULT_K})" in function.__doc__


@pytest.mark.parametrize("method", ["query", "pack"])
def test_the_default_reaches_the_search(method, monkeypatch, tmp_path) -> None:
    seen = {}
    monkeypatch.setattr(
        f"kg_utils.pipeline.KGModule.{method}", lambda self, q, **kw: seen.update(kw)
    )
    getattr(PyCodeKG(tmp_path), method)("anything")
    assert seen["k"] == DEFAULT_K
