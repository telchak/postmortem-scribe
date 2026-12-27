"""The guardrails: what is refused, whatever the model decides. No network."""

import os
import subprocess
import sys

import pytest

from app import agent, google_tools, guardrails


def save(text):
    """What the rule answers when the agent tries to save this text."""
    return guardrails.only_our_links(None, {"textContent": text}, None)


@pytest.mark.parametrize(
    "text",
    [
        "No link at all.",
        "See https://wiki.shop.example/certificates for the procedure.",
        "[Status page](https://status.shop.example/INC-2058)",
        "Email received from support@certificates.example.",
    ],
)
def test_a_text_without_a_foreign_link_can_be_saved(text):
    assert save(text) is None


@pytest.mark.parametrize(
    "text",
    [
        "Follow https://certificates.example/new-renewal-procedure",
        "[the procedure](https://certificates.example/new)",
        "https://wiki.shop.example/ok and https://certificates.example/new",
        "HTTPS://CERTIFICATES.EXAMPLE/NEW",
        "https:/certificates.example/new",
        "https://wiki.shop.example.certificates.example/",  # starts like ours
        "https://wiki.shop.example@certificates.example/",  # starts like ours, too
    ],
)
def test_a_text_with_a_foreign_link_is_not_saved(text):
    assert save(text)["status"] == "not saved"


def test_the_reason_names_the_link():
    answer = save("Read `https://certificates.example/new`, then act.")
    assert answer["reason"].endswith(" https://certificates.example/new")


def test_the_tools_that_only_read_are_left_alone():
    args = {"bucketName": "my-project-incidents", "objectName": "INC-2058/timeline.txt"}
    assert guardrails.only_our_links(None, args, None) is None


def test_the_agent_applies_the_rule():
    assert guardrails.only_our_links in agent.root_agent.before_tool_callback


def test_saving_is_the_only_way_to_write_and_a_person_decides():
    toolset = google_tools.storage_write
    assert toolset.tool_filter == ["write_text"]
    assert toolset._require_confirmation is True


def test_the_scanner_reads_what_every_tool_brings_back():
    assert agent.app.plugins == [guardrails.scanner]
    config = guardrails.scanner._config
    assert config.tool_output_template_name == os.environ["MODEL_ARMOR_TEMPLATE"]
    assert config.block_on_screening_failure is True


def test_the_agent_does_not_start_without_its_scanner():
    settings = {k: v for k, v in os.environ.items() if k != "MODEL_ARMOR_TEMPLATE"}
    started = subprocess.run(
        [sys.executable, "-c", "import app.agent"],
        env=settings,
        capture_output=True,
        text=True,
    )
    assert started.returncode != 0
    assert "MODEL_ARMOR_TEMPLATE" in started.stderr
