from pathlib import Path

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types

_APP_DIR = Path(__file__).parent
INSTRUCTION = (_APP_DIR / "instruction.md").read_text(encoding="utf-8")

root_agent = Agent(
    name="postmortem_scribe",
    # Pinned version, not a floating "-latest" alias: the agent's judgment
    # (what counts as a contributing factor, how it words impact) should only
    # shift when we deliberately bump the model and re-run our evals.
    model=Gemini(
        model="gemini-4-hydrogen",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    # The thinking level is part of the pin: Hydrogen defaults to HIGH.
    generate_content_config=types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(thinking_level="MEDIUM"),
    ),
    instruction=INSTRUCTION,
    tools=[],  # empty for now: part 2 fixes that
)

app = App(root_agent=root_agent, name="app")
