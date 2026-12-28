"""What our agent offers to other agents."""

from a2a.types import AgentSkill
from google.adk.a2a.converters.part_converter import convert_genai_part_to_a2a_part
from google.adk.apps import App
from google.genai import types

from app.agent import app, root_agent
from app.google_tools import storage_write
from app.guardrails import LINK, OUR_SITES

# What the card says that we can do.
SKILLS = [
    AgentSkill(
        id="past_incidents",
        name="Answer a question about past incidents",
        description="Whether something has happened before, its impact, and its fix.",
        tags=["incidents"],
        examples=["Has checkout-api been slow before? How was it fixed?"],
    ),
    AgentSkill(
        id="postmortem",
        name="Draft a postmortem",
        description="The postmortem of an incident, from its number.",
        tags=["incidents", "postmortem"],
        examples=["Draft the postmortem of INC-2031."],
    ),
]


def _hide_if_unknown(link) -> str:
    return link[0] if link[0].startswith(OUR_SITES) else "[link removed]"


def answer_only(part):
    """What leaves our agent: the text of its answer, without any unknown link."""
    if not part.text or part.thought:
        return None
    text = LINK.sub(_hide_if_unknown, part.text)
    return convert_genai_part_to_a2a_part(types.Part(text=text))


# Other agents cannot make ours save a file: a program must not say yes in place
# of a person.
tools = [tool for tool in root_agent.tools if tool is not storage_write]
app_for_others = App(
    root_agent=root_agent.clone(update={"tools": tools}),
    name=app.name,
    plugins=app.plugins,
)
