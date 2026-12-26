"""A healthy handshake proves nothing; the discovered tool list is the evidence.

Runs only when a real credential is present (never in CI without one).
"""

import asyncio
import os

import pytest
from dotenv import load_dotenv

from app.mcp_servers import MCP_SERVERS, discover_tools

load_dotenv()


@pytest.mark.parametrize("name", list(MCP_SERVERS))
def test_server_exposes_every_allowlisted_tool(name):
    server = MCP_SERVERS[name]
    authorization = os.environ.get(server["auth_env_var"])
    if not authorization:
        pytest.skip(f"{server['auth_env_var']} not set")
    discovered = asyncio.run(discover_tools(name, authorization))
    missing = set(server["tools"]) - discovered
    assert not missing, f"{name} is missing {sorted(missing)}: allowlist out of date?"
