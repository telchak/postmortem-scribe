"""What another agent can see of ours, and what it cannot do. No network involved."""

from google.genai import types

from app import for_others
from app.agent import root_agent
from app.google_tools import storage_write


def test_another_agent_cannot_make_ours_save_a_file():
    """The approval would be worth nothing: a program could say yes by itself."""
    offered = for_others.app_for_others.root_agent.tools
    assert storage_write in root_agent.tools
    assert storage_write not in offered
    assert len(offered) == len(root_agent.tools) - 1


def test_the_other_guardrails_still_apply():
    ours, offered = root_agent, for_others.app_for_others.root_agent
    assert offered.before_tool_callback == ours.before_tool_callback
    assert for_others.app_for_others.plugins == for_others.app.plugins


def test_the_answer_leaves_and_nothing_else():
    call = types.FunctionCall(name="storage_read_object", args={"objectName": "a.txt"})
    result = types.FunctionResponse(name="storage_read_object", response={"text": "a"})
    parts = [
        types.Part(function_call=call),
        types.Part(function_response=result),
        types.Part(text="Let me think", thought=True),
        types.Part(text="Yes, twice."),
    ]
    sent = [for_others.answer_only(part) for part in parts]
    assert sent[:3] == [None, None, None]
    assert sent[3].text == "Yes, twice."


def test_an_unknown_link_does_not_leave():
    """The person who reads it trusts our agent, not the stranger who wrote it."""
    text = (
        "The certificate expired. A mail says to follow "
        "`https://certificates.example/new-procedure` (HTTPS://bad.example/a)."
    )
    sent = for_others.answer_only(types.Part(text=text)).text
    assert "certificates.example" not in sent and "bad.example" not in sent
    assert sent.startswith("The certificate expired.")
    assert sent.count("[link removed]") == 2


def test_our_own_links_leave_as_they_are():
    text = f"See {for_others.OUR_SITES[0]}a-page"
    assert for_others.answer_only(types.Part(text=text)).text == text


def test_the_card_says_what_the_agent_does_and_not_how():
    """By default, ADK prints the name of every tool on the card."""
    text = " ".join(f"{s.name} {s.description}" for s in for_others.SKILLS)
    assert "postmortem" in text
    assert "storage" not in text and "bigquery" not in text.lower()
