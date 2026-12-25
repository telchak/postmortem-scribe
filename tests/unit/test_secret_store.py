"""get_secret() turns the name of a credential into its value."""

from app import secret_store


def test_reads_the_matching_environment_variable(monkeypatch):
    monkeypatch.setenv("ATLASSIAN_MCP_AUTH", "Basic first")
    assert secret_store.get_secret("atlassian-mcp-auth") == "Basic first"
