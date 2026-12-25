"""The agent logs in to Vault once an hour; VAULT_TOKEN, on a laptop, skips the login."""

import google.oauth2.id_token
import pytest

from app import vault_client

SECRET_URL = (
    "https://vault.example.com/v1/secret/data/postmortem-scribe/atlassian-mcp-auth"
)


class FakeResponse:
    def __init__(self, payload, ok=True):
        self.payload = payload
        self.ok = ok
        self.text = str(payload)

    def raise_for_status(self):
        pass

    def json(self):
        return self.payload


@pytest.fixture
def clock(monkeypatch):
    now = [1000.0]
    monkeypatch.setattr(vault_client.time, "monotonic", lambda: now[0])
    return now


@pytest.fixture
def vault(monkeypatch, clock):
    """A fake Vault and a fake Google; returns the list of calls Vault received."""
    calls = []
    monkeypatch.setenv("VAULT_ADDR", "https://vault.example.com")
    monkeypatch.setenv("VAULT_ROLE", "postmortem-scribe")
    monkeypatch.setenv("VAULT_SECRETS_PATH", "secret/data/postmortem-scribe")
    monkeypatch.delenv("VAULT_TOKEN", raising=False)
    monkeypatch.setattr(vault_client, "_token", None)
    monkeypatch.setattr(vault_client, "_token_expires", 0)
    monkeypatch.setattr(
        google.oauth2.id_token,
        "fetch_id_token",
        lambda request, audience: f"proof-for-{audience}",
    )

    def post(url, json, timeout):
        calls.append(("login", url, json))
        return FakeResponse(
            {"auth": {"client_token": "vault-token", "lease_duration": 3600}}
        )

    def get(url, headers, timeout):
        calls.append(("read", url, headers["X-Vault-Token"]))
        return FakeResponse({"data": {"data": {"value": "Basic first"}}})

    monkeypatch.setattr(vault_client.requests, "post", post)
    monkeypatch.setattr(vault_client.requests, "get", get)
    return calls


def test_logs_in_once_with_a_proof_made_out_to_this_vault(vault):
    assert vault_client.read("atlassian-mcp-auth") == "Basic first"
    assert vault_client.read("atlassian-mcp-auth") == "Basic first"
    login = {
        "role": "postmortem-scribe",
        "jwt": "proof-for-https://vault.example.com",
    }
    assert vault == [
        ("login", "https://vault.example.com/v1/auth/agents/login", login),
        ("read", SECRET_URL, "vault-token"),
        ("read", SECRET_URL, "vault-token"),
    ]


def test_logs_in_again_before_the_vault_token_expires(vault, clock):
    vault_client.read("atlassian-mcp-auth")
    clock[0] += 3600 - 60
    vault_client.read("atlassian-mcp-auth")
    assert [call[0] for call in vault] == ["login", "read", "login", "read"]


def test_a_refused_login_gives_the_reason(vault, monkeypatch):
    refusal = FakeResponse({"errors": ["invalid audience (aud) claim"]}, ok=False)
    monkeypatch.setattr(vault_client.requests, "post", lambda *a, **k: refusal)
    with pytest.raises(RuntimeError, match=r"refused the login.*invalid audience"):
        vault_client.read("atlassian-mcp-auth")


def test_vault_token_from_the_environment_skips_the_login(vault, monkeypatch):
    monkeypatch.setenv("VAULT_TOKEN", "developer-token")
    assert vault_client.read("atlassian-mcp-auth") == "Basic first"
    assert vault == [("read", SECRET_URL, "developer-token")]
