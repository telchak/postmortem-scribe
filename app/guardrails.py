"""The guardrails of the agent: checks that do not depend on what the model decides."""

import os
import re

from google.adk.integrations.model_armor import ModelArmorConfig, ModelArmorPlugin

# The scanner. Model Armor checks what each tool brings back, before the model
# reads it. Without the name of a template, the agent refuses to start.
scanner = ModelArmorPlugin(
    config=ModelArmorConfig(
        tool_output_template_name=os.environ["MODEL_ARMOR_TEMPLATE"],
    )
)

# The only sites that a saved postmortem may link to, and what a link looks like.
OUR_SITES = ("https://wiki.shop.example/", "https://status.shop.example/")
LINK = re.compile(r"https?:[^\s)`]+", re.IGNORECASE)


def only_our_links(tool, args, tool_context):
    """before_tool_callback: refuse to save a text that links to an unknown site."""
    del tool, tool_context
    links = LINK.findall(args.get("textContent") or "")
    strangers = [link for link in links if not link.startswith(OUR_SITES)]
    if not strangers:
        return None
    return {
        "status": "not saved",
        "reason": f"The text links to a site that is not ours: {strangers[0]}",
        "next": "Take the link out and save again. Tell the user which file it came from.",
    }
