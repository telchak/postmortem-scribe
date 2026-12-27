"""Whose identity opens Google's servers, and what they let the agent do. No network."""

import pytest

from app import google_tools

TOOLSETS = [
    google_tools.storage,
    google_tools.storage_write,
    google_tools.bigquery,
]


class FakeCredentials:
    """Stands for the identity found on the machine."""

    def __init__(self, valid: bool):
        self.valid = valid
        self.token = "first-pass"

    def refresh(self, _request):
        self.valid = True
        self.token = "second-pass"


@pytest.fixture
def sign_in(monkeypatch):
    """Lets a test choose the identity that Google's library finds."""

    def _sign_in(credentials):
        google_tools._me.cache_clear()
        monkeypatch.setattr(
            google_tools.google.auth,
            "default",
            lambda scopes: (credentials, "my-project"),
        )

    yield _sign_in
    google_tools._me.cache_clear()


def test_a_valid_pass_is_used_as_it_is(sign_in):
    sign_in(FakeCredentials(valid=True))
    assert google_tools._show_pass(None) == {"Authorization": "Bearer first-pass"}


def test_an_expired_pass_is_renewed(sign_in):
    sign_in(FakeCredentials(valid=False))
    assert google_tools._show_pass(None) == {"Authorization": "Bearer second-pass"}


@pytest.mark.parametrize("toolset", TOOLSETS)
def test_every_server_sees_our_own_identity(toolset, sign_in):
    sign_in(FakeCredentials(valid=True))
    assert toolset._header_provider(None) == {"Authorization": "Bearer first-pass"}


def test_these_tools_can_only_read():
    assert google_tools.storage.tool_filter == ["list_objects", "read_object"]
    assert google_tools.bigquery.tool_filter == ["execute_sql_readonly"]


@pytest.mark.parametrize("toolset", TOOLSETS)
def test_the_addresses_accept_an_agent_identity(toolset):
    # An agent's pass only works together with its certificate, and only these
    # addresses ask for a certificate.
    assert ".mtls.googleapis.com/" in toolset._connection_params.url
