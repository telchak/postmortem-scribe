"""The MCP wiring: allowlist, prefix, lazy credential. No network involved."""

from google.adk.tools.mcp_tool import McpToolset

from app import agent
from app.mcp_servers import MCP_SERVERS


def test_direct_toolset_carries_filter_and_prefix(monkeypatch):
    monkeypatch.delenv("ATLASSIAN_MCP_SERVER", raising=False)
    toolset = agent._mcp_toolset("atlassian", MCP_SERVERS["atlassian"])
    assert isinstance(toolset, McpToolset)
    assert toolset.tool_filter == MCP_SERVERS["atlassian"]["tools"]
    assert toolset.tool_name_prefix == "atlassian"


def test_allowlist_has_exactly_one_write_verb_and_no_generic_pathway():
    tools = MCP_SERVERS["atlassian"]["tools"]
    assert [t for t in tools if t.startswith(("create", "update", "delete"))] == [
        "createConfluenceContent"
    ]
    assert not any(t.startswith(("execute", "discover")) for t in tools)


def test_header_is_read_at_call_time(monkeypatch):
    values = iter(["Basic first", "Basic rotated"])
    monkeypatch.setattr(agent, "get_secret", lambda name: next(values))
    headers = agent._header_provider("atlassian-mcp-auth")
    assert headers(None) == {"Authorization": "Basic first"}
    assert headers(None) == {"Authorization": "Basic rotated"}


def test_tool_error_callback_returns_a_model_readable_dict():
    tool = type("Tool", (), {"name": "confluence_searcher"})()
    out = agent.tool_error_to_response(
        tool=tool, args={}, tool_context=None, error=ValueError("Tool not found")
    )
    assert set(out) == {"error", "hint"}
    assert "confluence_searcher" in out["error"]


def test_tool_call_budget_turns_into_an_error_after_the_cap():
    cap = agent.cap_tool_calls(max_calls=2)
    ctx = type("Ctx", (), {"state": {}})()
    tool = type("Tool", (), {"name": "atlassian_searchConfluence"})()
    assert cap(tool, {}, ctx) is None
    assert cap(tool, {}, ctx) is None
    out = cap(tool, {}, ctx)
    assert set(out) == {"error", "hint"}
    assert "budget" in out["error"]
