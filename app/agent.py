import os
from pathlib import Path

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.tools import FunctionTool
from google.genai import types

from app.google_tools import bigquery, storage, storage_write
from app.guardrails import only_our_links, scanner
from app.runbooks import fetch_runbook, list_runbooks
from app.telemetry import setup_telemetry

# Before the first model call: this module is imported once when the container
# starts, which is exactly when the tracer provider has to exist.
setup_telemetry(agent_name="postmortem-scribe")

# In the instruction, a name such as $INCIDENTS_PROJECT stands for the setting of
# that name in .env.
_TEXT = (Path(__file__).parent / "instruction.md").read_text(encoding="utf-8")
INSTRUCTION = os.path.expandvars(_TEXT)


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
    description="Knows the past incidents of the shop, and drafts their postmortems.",
    model=Gemini(
        model="gemini-4-hydrogen",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    generate_content_config=types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(thinking_level="MEDIUM"),
    ),
    instruction=INSTRUCTION,
    tools=[
        storage,
        storage_write,
        bigquery,
        FunctionTool(fetch_runbook),
        FunctionTool(list_runbooks),
    ],
    before_tool_callback=[cap_tool_calls(max_calls=20), only_our_links],
    on_tool_error_callback=tool_error_to_response,
)

app = App(root_agent=root_agent, name="app", plugins=[scanner])
