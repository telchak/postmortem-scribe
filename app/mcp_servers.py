"""The MCP servers this agent uses, declared as data.

One entry per server. `registry_env_var` names the environment variable that
holds the server's Agent Registry resource name; when it is set, the endpoint
comes from the catalog, otherwise from `url`. `auth_secret` names the
credential to send, which app/secret_store.py turns into a value: the complete
Authorization header, so the same wiring works for Basic, Bearer, or whatever a
server expects.
"""

from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams

MCP_SERVERS = {
    # Official Atlassian Rovo MCP server (v2). `tools` is the allowlist handed
    # to the toolset, in the server's own tool names: Confluence read, search
    # and create only. Deliberately absent: `updateConfluenceContent` and the
    # generic `discover` / `execute*` tools that reach every other operation.
    "atlassian": {
        "url": "https://mcp.atlassian.com/v2/mcp",
        "registry_env_var": "ATLASSIAN_MCP_SERVER",
        "auth_secret": "atlassian-mcp-auth",
        "tools": [
            "getAccessibleAtlassianResources",  # the site's cloudId (read:me + read:account)
            "searchConfluence",  # CQL search
            "getConfluenceContent",  # read a page
            "createConfluenceContent",  # the ONE write action
        ],
    },
}


async def discover_tools(name: str, authorization: str) -> set[str]:
    """Connect to one registered server with a static header and list its tools.

    Diagnostics only: the agent itself resolves the header per turn through a
    header_provider (see agent.py). A bare script has no turn context, so it
    passes the header directly.
    """
    server = MCP_SERVERS[name]
    toolset = McpToolset(
        connection_params=StreamableHTTPConnectionParams(
            url=server["url"], headers={"Authorization": authorization}
        )
    )
    try:
        return {tool.name for tool in await toolset.get_tools()}
    finally:
        await toolset.close()
