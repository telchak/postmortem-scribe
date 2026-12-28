"""The agents that ours can ask."""

import os

from google.adk.agents.remote_a2a_agent import RemoteA2aAgent
from google.adk.tools import AgentTool, ToolContext

from app.show_pass import SHOW_PASS


async def ask_postmortem_scribe(request: str, tool_context: ToolContext):
    """Ask the agent that knows the past incidents: what happened, how it was fixed.

    Args:
        request: A complete question: this agent does not see your conversation.
    """
    # A new connection for each question. The certificate of a deployed agent
    # changes every day, and a connection that we keep would show the old one.
    postmortem_scribe = RemoteA2aAgent(
        name="postmortem_scribe",
        agent_card=os.environ["POSTMORTEM_AGENT_CARD"],
        config=SHOW_PASS,
    )
    try:
        return await AgentTool(postmortem_scribe).run_async(
            args={"request": request}, tool_context=tool_context
        )
    finally:
        await postmortem_scribe.cleanup()
