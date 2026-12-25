"""A healthy handshake proves nothing; the discovered tool list is the evidence.

Runs only when the credential can be read (never in CI without one).
"""

import asyncio

import pytest
from dotenv import load_dotenv

from app.mcp_servers import MCP_SERVERS, discover_tools
from app.secret_store import get_secret

load_dotenv()


@pytest.mark.parametrize("name", list(MCP_SERVERS))
def test_server_exposes_every_allowlisted_tool(name):
    server = MCP_SERVERS[name]
    try:
        authorization = get_secret(server["auth_secret"])
    except Exception as exc:
        pytest.skip(f"credential {server['auth_secret']} unavailable: {exc!r}")
    discovered = asyncio.run(discover_tools(name, authorization))
    missing = set(server["tools"]) - discovered
    assert not missing, f"{name} is missing {sorted(missing)}: allowlist out of date?"
