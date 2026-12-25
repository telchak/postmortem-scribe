import os
from pathlib import Path

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.integrations.agent_registry import AgentRegistry
from google.adk.models import Gemini
from google.adk.tools import FunctionTool
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from google.genai import types

from app.mcp_servers import MCP_SERVERS
from app.runbooks import fetch_runbook, list_runbooks
from app.secret_store import get_secret
from app.telemetry import setup_telemetry

# Before the first model call: this module is imported once when the container
# starts, which is exactly when the tracer provider has to exist.
setup_telemetry(agent_name="postmortem-scribe")

_APP_DIR = Path(__file__).parent
INSTRUCTION = (_APP_DIR / "instruction.md").read_text(encoding="utf-8")


def _header_provider(secret: str):
    """Authorization header for an MCP server, read each time ADK connects to it."""

    def headers(_ctx) -> dict[str, str]:
        return {"Authorization": get_secret(secret)}

    return headers


def _mcp_toolset(name: str, server: dict) -> McpToolset:
    """One toolset per declared server, from the catalog when we have an entry.

    No registry entry declared, or its variable unset: fall back to the URL.
    """
    headers = _header_provider(server["auth_secret"])
    registry_name = os.environ.get(server.get("registry_env_var", ""), "")
    if registry_name:
        registry = AgentRegistry(
            project_id=os.environ["GOOGLE_CLOUD_PROJECT"],
            location="global",
            header_provider=headers,
        )
        toolset = registry.get_mcp_toolset(registry_name)
        toolset.tool_filter = server["tools"]
    else:
        toolset = McpToolset(
            connection_params=StreamableHTTPConnectionParams(url=server["url"]),
            header_provider=headers,
            tool_filter=server["tools"],
        )
    # Registry toolsets prefix tool names with the catalog display name. Pin
    # the prefix to our own key so the instruction never depends on it.
    toolset.tool_name_prefix = name
    return toolset


def cap_tool_calls(max_calls: int):
    """before_tool_callback: bound the number of tool calls in one turn."""

    def _callback(tool, args, tool_context):
        del tool, args
        count = tool_context.state.get("temp:tool_calls", 0) + 1
        tool_context.state["temp:tool_calls"] = count
        if count > max_calls:
            return {
                "error": f"tool call budget exhausted ({max_calls} calls this turn)",
                "hint": "Stop calling tools. Report what you found and what failed, "
                "and ask the user how to proceed.",
            }
        return None

    return _callback


def tool_error_to_response(*, tool, args, tool_context, error):
    """Last-resort net: turn any tool-dispatch error into a normal error turn."""
    del args, tool_context
    return {
        "error": f"{getattr(tool, 'name', '?')}: {error}",
        "hint": "Fix the call (exact tool name, valid arguments) and retry, "
        "or continue without this tool.",
    }


root_agent = Agent(
    name="postmortem_scribe",
    model=Gemini(
        model="gemini-4-hydrogen",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    generate_content_config=types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(thinking_level="MEDIUM"),
    ),
    instruction=INSTRUCTION,
    tools=[
        *(_mcp_toolset(name, server) for name, server in MCP_SERVERS.items()),
        FunctionTool(fetch_runbook),
        FunctionTool(list_runbooks),
    ],
    before_tool_callback=cap_tool_calls(max_calls=20),
    on_tool_error_callback=tool_error_to_response,
)

app = App(root_agent=root_agent, name="app")
