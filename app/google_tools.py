"""Tools that Google hosts for us. The agent opens them with its own identity."""

from functools import cache

import google.auth
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from google.auth.transport.requests import Request

SCOPES = ["https://www.googleapis.com/auth/cloud-platform"]


@cache
def _me():
    """Who runs this code: you on your laptop, the agent itself once deployed."""
    credentials, _ = google.auth.default(scopes=SCOPES)
    return credentials


def _show_pass(_context) -> dict[str, str]:
    """The header that Google's servers check: a pass, renewed when it expires."""
    me = _me()
    if not me.valid:
        me.refresh(Request())
    return {"Authorization": f"Bearer {me.token}"}


storage = McpToolset(
    connection_params=StreamableHTTPConnectionParams(
        url="https://storage.mtls.googleapis.com/storage/mcp", timeout=30
    ),
    header_provider=_show_pass,
    tool_filter=["list_objects", "read_object"],  # reading only
    tool_name_prefix="storage",
)

storage_write = McpToolset(
    connection_params=StreamableHTTPConnectionParams(
        url="https://storage.mtls.googleapis.com/storage/mcp", timeout=30
    ),
    header_provider=_show_pass,
    tool_filter=["write_text"],  # saving a text, nothing else
    tool_name_prefix="storage",
    require_confirmation=True,  # a person says yes first
)

bigquery = McpToolset(
    connection_params=StreamableHTTPConnectionParams(
        url="https://bigquery.mtls.googleapis.com/mcp", timeout=30
    ),
    header_provider=_show_pass,
    tool_filter=["execute_sql_readonly"],
    tool_name_prefix="bigquery",
)
