"""The assistant and the agent that it can ask. No network involved."""

import asyncio

import pytest

from app import colleagues, show_pass
from app.agent import root_agent, who_is_on_call

CARD = "http://127.0.0.1:8000/a2a/app/.well-known/agent-card.json"


@pytest.fixture
def connections(monkeypatch):
    """The connections that were opened, with a fake agent at the other end."""
    opened = []

    class FakeAgent:
        def __init__(self, **options):
            self.options, self.closed = options, False
            opened.append(self)

        async def cleanup(self):
            self.closed = True

    class FakeTool:
        def __init__(self, agent):
            self.agent = agent

        async def run_async(self, *, args, tool_context):
            if "crash" in args["request"]:
                raise RuntimeError("no answer")
            return f"answer to: {args['request']}"

    monkeypatch.setenv("POSTMORTEM_AGENT_CARD", CARD)
    monkeypatch.setattr(colleagues, "RemoteA2aAgent", FakeAgent)
    monkeypatch.setattr(colleagues, "AgentTool", FakeTool)
    return opened


def ask(question):
    return asyncio.run(colleagues.ask_postmortem_scribe(question, None))


def test_it_says_who_looks_after_a_service():
    assert "#payments-on-call" in who_is_on_call("checkout-api")
    assert "nobody" in who_is_on_call("a-service-that-we-do-not-know")


def test_it_asks_and_keeps_the_lead():
    """The other agent is a tool here: the assistant writes the final answer itself."""
    assert colleagues.ask_postmortem_scribe in root_agent.tools
    assert root_agent.sub_agents == []


def test_each_question_gets_a_new_connection_that_is_closed(connections):
    """A connection that is kept shows yesterday's certificate, and is refused."""
    assert ask("one") == "answer to: one"
    assert ask("two") == "answer to: two"
    assert len(connections) == 2
    assert all(connection.closed for connection in connections)


def test_the_connection_is_closed_even_after_a_failure(connections):
    with pytest.raises(RuntimeError):
        ask("crash")
    assert connections[0].closed


def test_it_shows_its_pass_to_read_the_card_and_to_ask(connections):
    ask("one")
    [connection] = connections
    assert connection.options["agent_card"] == CARD
    assert connection.options["config"] is show_pass.SHOW_PASS
    assert show_pass.SHOW_PASS.card_request_interceptors
    assert show_pass.SHOW_PASS.request_interceptors


def test_the_pass_is_a_new_one_each_time(monkeypatch):
    class Me:
        issued = 0

        def refresh(self, _request):
            Me.issued += 1
            self.token = f"pass-{Me.issued}"

    monkeypatch.setattr(show_pass.google.auth, "default", lambda scopes: (Me(), None))
    first = asyncio.run(show_pass._with_the_card(None)).headers
    second = asyncio.run(show_pass._with_the_card(None)).headers
    assert first == {"Authorization": "Bearer pass-1"}
    assert second == {"Authorization": "Bearer pass-2"}
