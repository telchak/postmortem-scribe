"""The production condition in miniature: two requests, two event loops.

ADK builds the Gemini client once per event loop (since ADK 2.10), which is
what a runtime that opens a fresh loop per request needs. These tests keep it
that way, for the model our agent actually uses.
"""

import asyncio

import pytest

from app.agent import root_agent


@pytest.fixture(autouse=True)
def vertex_ai_settings(monkeypatch):
    """The client is built here, never called: it only has to know where it would go."""
    monkeypatch.setenv("GOOGLE_GENAI_USE_ENTERPRISE", "true")
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "test-project")
    monkeypatch.setenv("GOOGLE_CLOUD_LOCATION", "global")


def _client_per_request(model, requests: int = 2) -> list:
    async def one_request():
        return model.api_client

    # asyncio.run closes its loop on exit, so each call is a fresh loop.
    return [asyncio.run(one_request()) for _ in range(requests)]


def test_client_is_rebuilt_when_the_event_loop_changes():
    first, second = _client_per_request(root_agent.model)
    assert first is not second


def test_client_is_reused_within_one_event_loop():
    async def twice():
        return root_agent.model.api_client, root_agent.model.api_client

    first, second = asyncio.run(twice())
    assert first is second
