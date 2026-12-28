"""The on-call assistant: it helps the person who is on call, at any hour."""

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types

from app.colleagues import ask_postmortem_scribe

# Who looks after each service. In real life, this comes from your on-call tool.
ON_CALL = {
    "checkout-api": "the payments team, in the channel #payments-on-call",
    "search-api": "the search team, in the channel #search-on-call",
}


def who_is_on_call(service: str) -> str:
    """Say which team looks after a service, and where to reach it.

    Args:
        service: The name of the service, such as checkout-api.
    """
    return ON_CALL.get(service, "nobody is listed for this service")


root_agent = Agent(
    name="on_call_assistant",
    model=Gemini(
        model="gemini-4-hydrogen",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=(
        "You help the person who is on call. This person is in a hurry: answer in "
        "a few short sentences, with the names, the times and the figures you have."
    ),
    tools=[who_is_on_call, ask_postmortem_scribe],
)

app = App(root_agent=root_agent, name="app")
