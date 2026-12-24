"""The runbook tools' contract: normalise the ID, cap the body, never raise."""

import pytest
import requests

from app import runbooks

BASE = "https://runbooks.example.test"


@pytest.fixture(autouse=True)
def _configured(monkeypatch):
    monkeypatch.setenv("RUNBOOKS_BASE_URL", BASE)


class _Response:
    def __init__(self, status_code: int, text: str = ""):
        self.status_code = status_code
        self.text = text
        self.encoding = None

    @property
    def ok(self) -> bool:
        return self.status_code < 400


def test_fetch_runbook_normalises_the_id_and_returns_content(monkeypatch):
    urls = []

    def fake_get(url, timeout):
        urls.append(url)
        return _Response(200, "# Checkout latency")

    monkeypatch.setattr(runbooks.requests, "get", fake_get)
    out = runbooks.fetch_runbook("  Checkout-Latency.md ")
    assert out == {"runbook_id": "checkout-latency", "content": "# Checkout latency"}
    assert urls == [f"{BASE}/runbooks/checkout-latency.md"]


def test_unknown_runbook_points_the_model_at_the_catalogue(monkeypatch):
    monkeypatch.setattr(runbooks.requests, "get", lambda url, timeout: _Response(404))
    out = runbooks.fetch_runbook("database-meltdown")
    assert "database-meltdown" in out["error"]
    assert "list_runbooks" in out["hint"]


def test_network_failure_never_raises(monkeypatch):
    def boom(url, timeout):
        raise requests.ConnectionError("name resolution failed")

    monkeypatch.setattr(runbooks.requests, "get", boom)
    out = runbooks.fetch_runbook("checkout-latency")
    assert set(out) == {"error", "hint"}
    assert "retry once" in out["hint"].lower()


def test_content_is_capped(monkeypatch):
    monkeypatch.setattr(
        runbooks.requests, "get", lambda url, timeout: _Response(200, "x" * 50_000)
    )
    out = runbooks.fetch_runbook("checkout-latency")
    assert len(out["content"]) == 20_000


def test_missing_configuration_is_an_error_not_an_exception(monkeypatch):
    monkeypatch.delenv("RUNBOOKS_BASE_URL")
    out = runbooks.list_runbooks()
    assert set(out) == {"error", "hint"}
    assert "RUNBOOKS_BASE_URL" in out["error"]
