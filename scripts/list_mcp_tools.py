"""Print the tools an MCP server exposes to us, with the credential we have.

    uv run python scripts/list_mcp_tools.py atlassian

Reads the server from app.mcp_servers and its credential through get_secret(),
as the agent does. Exits 1 if any allowlisted tool is missing, 2 if the
credential could not be read or no session could be opened at all.
"""

import asyncio
import logging
import sys
import warnings

from dotenv import load_dotenv

from app.mcp_servers import MCP_SERVERS, discover_tools
from app.secret_store import get_secret

# Cosmetic: ADK's experimental-feature notices and transport logging would
# bury the two lines we care about; failures are reported below instead.
warnings.filterwarnings("ignore", message=".*EXPERIMENTAL.*")
logging.getLogger("google_adk").setLevel(logging.CRITICAL)


async def main(name: str) -> int:
    load_dotenv()
    server = MCP_SERVERS[name]
    try:
        authorization = get_secret(server["auth_secret"])
    except Exception as exc:
        print(f"Cannot read the credential {server['auth_secret']!r}: {exc!r}")
        return 2
    try:
        discovered = await discover_tools(name, authorization)
    except ConnectionError as exc:
        reason = (
            str(exc).rsplit("Failed to create MCP session: ", 1)[-1].splitlines()[0]
        )
        print(f"No MCP session for {name!r}: {reason}")
        print(
            "401/403 means the server rejected the credential itself: check the header "
            "shape (Basic base64(email:token), no line breaks), that the token is the "
            "kind and scope this endpoint expects, and that your admin enabled "
            "API-token authentication."
        )
        return 2
    expected = set(server["tools"])
    for tool in sorted(discovered):
        print(("* " if tool in expected else "  ") + tool)
    print(f"\n{len(discovered)} tools discovered; * = in our allowlist")
    missing = expected - discovered
    if missing:
        print("MISSING from the server's list: " + ", ".join(sorted(missing)))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "atlassian")))
