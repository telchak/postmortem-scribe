"""Where the agent gets its credentials: every tool that needs one calls get_secret()."""

import os


def get_secret(name: str) -> str:
    """Return the credential called `name`, read from an environment variable.

    "atlassian-mcp-auth" is read from ATLASSIAN_MCP_AUTH, which .env provides.
    """
    return os.environ[name.upper().replace("-", "_")]
