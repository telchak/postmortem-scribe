"""The agent's safety nets: failed tools and tool-call loops. No network involved."""

from app import agent


def test_a_failed_tool_becomes_an_answer_the_model_can_read():
    tool = type("Tool", (), {"name": "runbook_searcher"})()
    out = agent.tool_error_to_response(
        tool=tool, args={}, tool_context=None, error=ValueError("Tool not found")
    )
    assert set(out) == {"error", "hint"}
    assert "runbook_searcher" in out["error"]


def test_too_many_tool_calls_in_one_turn_are_refused():
    cap = agent.cap_tool_calls(max_calls=2)
    context = type("Context", (), {"state": {}})()
    assert cap(None, {}, context) is None
    assert cap(None, {}, context) is None
    out = cap(None, {}, context)
    assert set(out) == {"error", "hint"}
    assert "budget" in out["error"]
